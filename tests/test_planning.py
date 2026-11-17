import numpy as np
from physical_ai_lab.kinematics import forward
from physical_ai_lab.planning import (CircleObstacle, inverse_kinematics,
    safe_configuration, safe_edge, link_clearance, plan_joint_path, smooth_path)


def test_both_ik_branches_match_xy():
    xy = np.array([0.43, 0.32])
    answers = inverse_kinematics(xy)
    assert len(answers) == 2
    for q in answers:
        np.testing.assert_allclose(forward(q), xy, atol=1e-12)


def test_ik_rejects_unreachable_and_nonfinite():
    assert not inverse_kinematics([2, 0])
    assert not inverse_kinematics([float('nan'), 0])


def test_link_collision_detects_midpoint_even_with_free_tip():
    q = np.array([0.0, 0.0])
    obstacle = CircleObstacle(0.20, 0.02, 0.05)
    assert link_clearance(q, obstacle) < 0
    assert not safe_configuration(q, obstacle)
    assert not safe_edge([-0.5, 0.0], [0.5, 0.0], obstacle)


def test_swept_collision_not_just_endpoints():
    obstacle = CircleObstacle(0.25, 0.0, 0.04)
    assert safe_configuration([-0.9, 1.1], obstacle)
    assert safe_configuration([0.9, 1.1], obstacle)
    assert not safe_edge([-0.9, 1.1], [0.9, 1.1], obstacle)


def test_plan_returns_collision_free_start_to_target():
    start = np.array([-0.65, 1.35])
    xy = np.array([0.45, 0.35])
    result = plan_joint_path(start, xy)
    assert result.success, result.reason
    np.testing.assert_allclose(result.path[0], start)
    np.testing.assert_allclose(forward(result.path[-1]), xy, atol=1e-7)
    assert all(safe_edge(a, b) for a, b in zip(result.path, result.path[1:]))
    assert result.as_dict()['joint_path_length_rad'] > 0


def test_plan_rejects_colliding_start_and_infeasible_goal():
    assert not plan_joint_path([0.2, 0], [0.45, 0.35]).success
    assert not plan_joint_path([-0.65, 1.35], [2, 0]).success


def test_planner_reproducible():
    a = plan_joint_path([-0.65, 1.35], [0.45, 0.35]).as_dict()
    b = plan_joint_path([-0.65, 1.35], [0.45, 0.35]).as_dict()
    assert a == b


def test_smoothing_never_introduces_collision():
    obs = CircleObstacle(0.25, 0, 0.04)
    path = [np.array([-1., 1.1]), np.array([-0.6, 1.1]), np.array([-0.5, 1.15])]
    if all(safe_edge(a, b, obs) for a,b in zip(path,path[1:])):
        out = smooth_path(path, obs)
        assert all(safe_edge(a, b, obs) for a,b in zip(out,out[1:]))
