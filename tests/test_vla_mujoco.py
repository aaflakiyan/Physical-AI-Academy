"""Real MuJoCo tests; must run on GitHub Actions, skipped without wheel."""
import pytest

pytest.importorskip('mujoco')
from physical_ai_lab.vla_bridge import compare, rollout, RailReach, control_period, observation, execute, action_chunk, ContractError


def test_scripted_reach_on_real_physics():
    result = rollout(seed=42, start_m=-0.2, target_m=0.2)
    assert result['success'], result
    assert result['final_error_m'] < 0.032
    assert result['decision_steps'] <= 36
    assert len(result['trace']) > 2


def test_hold_negative_control_real_physics():
    result = rollout(mode='hold', seed=42, start_m=-0.2, target_m=0.2)
    assert result['success'] is False
    assert result['final_error_m'] > 0.15


def test_rejected_actions_leave_physics_unchanged():
    env = RailReach()
    env.reset(seed=12, start_m=-0.2, target_m=0.2)
    o = observation(env.snapshot(), control_period_s=control_period(env))
    cmd = action_chunk(o, [10.0], provider='malformed')
    before = env.snapshot()
    with pytest.raises(ContractError):
        execute(env, o, cmd)
    assert env.snapshot() == before


def test_paired_reference_vs_hold():
    result = compare(seed=42, episodes=8)
    assert result['comparisons']['reference']['success_rate'] >= 0.75
    assert result['comparisons']['reference']['success_rate'] > result['comparisons']['hold']['success_rate']
