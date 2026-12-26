import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.agentic_robot import run_episode,fixture_proposal

def test_four_agents_ground_real_robot_actions():
    r=run_episode(steps=200)
    assert r["success"] and r["execution_authorised"]
    assert r["proposal_source"]=="deterministic_fixture"
    assert not r["foundation_model_inference_verified"]
    assert len(r["trace"])>0
    assert all(p["action_schema"]=="academy.embodiment.v1" for p in r["trace"])

def test_ungrounded_instruction_never_actuates():
    p=fixture_proposal({"target_xy_m":[.45,.35]})
    p["target_xy_m"]=[.3,.2]
    r=run_episode(proposal_override=p)
    assert not r["execution_authorised"] and not r["trace"]


def test_goal_substitution_rejected():
    p=fixture_proposal({'target_xy_m':[.45,.35]},'inspect_target')
    r=run_episode(goal='stop',proposal_override=p)
    assert not r['execution_authorised'] and not r['trace'] and not r['success']
