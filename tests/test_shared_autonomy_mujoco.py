import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.shared_autonomy import run_capstone

def test_single_robot_human_takeover_and_autonomous_recovery():
    result=run_capstone()
    assert result["same_robot_state_across_handoffs"]
    assert result["mode_counts"]=={"agent_autonomy":40,"human_override":120,"agent_recovery":90}
    assert any(x["mode"]=="human_override" and not x["operator_action_applied"] for x in result["trace"])
    assert result["pretrained_llm_verified"] is False
    assert result["native_openxr_verified"] is False
    assert result["success"],result["final_error_m"]


def test_exhausted_xr_stream_does_not_cycle():
    from physical_ai_lab.shared_autonomy import run_capstone
    from physical_ai_lab.xr_bridge import xr_fixture
    r=run_capstone(xr_frames=xr_fixture(10))
    assert all(not row['operator_action_applied'] for row in r['trace'][50:160])
