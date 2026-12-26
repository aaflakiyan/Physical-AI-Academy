import numpy as np
import pytest
from physical_ai_lab.reinforcement import QPolicy, train, evaluate, compare_rollouts, MAX_DECISIONS, INNER_STEPS

@pytest.mark.parametrize("options", [{"alpha":0}, {"gamma":1.1}, {"epsilon_initial":.1,"epsilon_floor":.2}])
def test_invalid_training_options(options):
    with pytest.raises(ValueError):
        train(2, **options)

def test_native_training_coverage_and_seed_separation():
    pytest.importorskip("mujoco")
    policy, report = train(20, seed=42, epsilon_initial=0, epsilon_floor=0)
    visits = np.asarray(report["state_action_visits"])
    assert visits.shape == policy.q.shape
    assert visits.sum() >= 20
    assert report["visited_fraction"] == pytest.approx(np.mean(visits > 0))
    results = evaluate(policy, seed=42, episodes=4)["paired_baselines"]
    seeds = [row["seed"] for row in results["q_learning"]["episodes"]]
    assert not set(seeds).intersection(range(42*100003,42*100003+20))
    for result in results.values():
        assert [row["seed"] for row in result["episodes"]] == seeds

def test_native_rollout_contract_and_hold_negative_control():
    pytest.importorskip("mujoco")
    report = compare_rollouts(QPolicy(), seed=42, start_m=-.18, target_m=.18)
    assert report["decision_period_s"] == pytest.approx(report["physics_timestep_s"] * INNER_STEPS)
    assert set(report["traces"]) == {"q_learning","untrained_random","proportional_controller","hold"}
    for trace in report["traces"].values():
        rows = trace["rows"]
        assert 2 <= len(rows) <= MAX_DECISIONS+1
        assert rows[0]["action"] is None
        assert rows[0]["position_m"] == pytest.approx(-.18)
        assert rows[0]["time_s"] == 0
        assert trace["return"] == pytest.approx(sum(row["reward"] for row in rows[1:]))
        for i,row in enumerate(rows[1:],1):
            assert row["time_s"] == pytest.approx(i*report["decision_period_s"])
            assert row["action"] in (-1,0,1)
            assert row["error_m"] == pytest.approx(.18-row["position_m"])
    assert not report["traces"]["hold"]["success"]
    assert all(row["action"] == 0 for row in report["traces"]["hold"]["rows"][1:])


@pytest.mark.parametrize("weight,bonus", [(-1,5),(6,5),(1,-1),(1,21),(float("nan"),5)])
def test_reward_bounds(weight, bonus):
    from physical_ai_lab.reinforcement import reward_value
    with pytest.raises(ValueError):
        reward_value(.1, 1, False, distance_weight=weight, success_bonus=bonus)


def test_reward_components():
    from physical_ai_lab.reinforcement import reward_value
    assert reward_value(-.2, 1, False) == pytest.approx(-.24)
    assert reward_value(.2, 0, True, distance_weight=0, success_bonus=2) == pytest.approx(1.97)


def test_native_reward_changes_return_not_fixed_policy_physics():
    pytest.importorskip("mujoco")
    from physical_ai_lab.reinforcement import reward_value
    policy = QPolicy()
    a = compare_rollouts(policy, seed=42)
    b = compare_rollouts(policy, seed=42, distance_weight=0, success_bonus=2)
    for mode in a["traces"]:
        first, second = a["traces"][mode], b["traces"][mode]
        assert first["success"] == second["success"]
        assert len(first["rows"]) == len(second["rows"])
        for x, y in zip(first["rows"][1:], second["rows"][1:]):
            assert x["position_m"] == pytest.approx(y["position_m"])
            assert x["action"] == y["action"]
            assert y["reward"] == pytest.approx(reward_value(
                y["error_m"], y["action"], y["success"], distance_weight=0, success_bonus=2))
    assert a["traces"]["hold"]["return"] != pytest.approx(b["traces"]["hold"]["return"])


def test_native_decision_frame():
    import os
    from io import BytesIO
    from physical_ai_lab.reinforcement import render_decision
    with pytest.raises(ValueError):
        render_decision(start_m=0, target_m=.2, actions=[2])
    if os.environ.get('MUJOCO_GL') not in {'osmesa', 'egl'}:
        if os.environ.get('ACADEMY_REAL_RENDER_TESTS') == '1':
            pytest.fail('OSMesa required')
        pytest.skip('Native renderer requires OSMesa/EGL')
    pytest.importorskip('mujoco')
    from PIL import Image
    a = np.asarray(Image.open(BytesIO(render_decision(start_m=-.18, target_m=.18, actions=[]))))
    b = np.asarray(Image.open(BytesIO(render_decision(start_m=-.18, target_m=.18, actions=[1,1,1]))))
    assert a.shape == b.shape == (360,640,3)
    assert a.std() > 5
    assert np.mean(np.abs(a.astype(float)-b.astype(float))) > .05
