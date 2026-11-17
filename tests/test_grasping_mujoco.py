import pytest
pytest.importorskip('mujoco')
from physical_ai_lab.grasping import GraspLab, run_protocol
from physical_ai_lab.dataset import collect_episode, replay_episode


def test_object_has_free_joint_and_cannot_be_successfully_lifted_with_open_jaws():
    result=run_protocol(close=False)
    assert result['final']['object_elevation_m'] < .025, result['final']
    assert not result['final']['success'], result['final']


def test_missed_grasp_and_no_lift_are_negative_controls():
    miss = run_protocol(object_x=.18)
    no_lift = run_protocol(lift=False)
    assert not miss['final']['success'], miss['final']
    assert not no_lift['final']['success'], no_lift['final']
    assert miss['final']['object_elevation_m'] < .025, miss['final']
    assert no_lift['final']['object_elevation_m'] < .025, no_lift['final']


def test_real_contact_lift_success_default():
    positive = run_protocol()
    final = positive['final']
    assert final['success'], final
    assert all(final['jaw_contacts']), final
    assert final['object_elevation_m'] > .05, final
    assert final['gripper_lift_m'] > .08, final


def test_time_aligned_logged_actions_replay_in_new_mujoco_sim():
    episode = collect_episode(stride=25)
    assert len(episode['rows']) > 30
    result = replay_episode(episode)
    assert result['within_tolerance'], result
    assert result['outcome_agrees'], result
