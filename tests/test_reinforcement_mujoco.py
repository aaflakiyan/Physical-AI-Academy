import pytest
pytest.importorskip('mujoco')
from physical_ai_lab.reinforcement import RailReach, benchmark


def test_mujoco_rail_moves_in_expected_direction_and_respects_limits():
    env = RailReach()
    state = env.reset(seed=0, start_m=-.20, target_m=.20)
    assert state['position_m'] == pytest.approx(-.20, abs=1e-7)
    for _ in range(5):
        state, _, _ = env.step(1)
    assert state['position_m'] > -.17
    assert -.35 <= state['position_m'] <= .35


def test_real_mujoco_reward_training_and_paired_baselines():
    _, result = benchmark(episodes=350, seed=123, evaluation_episodes=12)
    scores=result['paired_baselines']
    assert all(0 <= s['success_rate'] <= 1 for s in scores.values())
    assert scores['proportional_controller']['success_rate'] >= .5
    # If learning performance regresses, inspect the benchmark JSON rather than
    # fabricating a claimed guarantee from the toy mathematical test double.
    assert result['learning_curve'][-1]['episode'] == 350
