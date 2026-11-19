import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.shared_autonomy import run_capstone

def test_single_robot_human_takeover_and_autonomous_recovery():
    result=run_capstone()
    assert result["same_robot_state_across_handoffs"]
    assert result["mode_counts"]=={"agent_autonomy":40,"human_override":120,"agent_recovery":60}
    assert any(x["mode"]=="human_override" and not x["operator_action_applied"] for x in result["trace"])
    assert result["pretrained_llm_verified"] is False
    assert result["native_openxr_verified"] is False
    assert result["success"],result["final_error_m"]
