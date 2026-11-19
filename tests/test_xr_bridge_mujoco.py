import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.xr_bridge import evaluate

def test_virtual_controller_trace_passes_actual_mujoco_action_contract():
    r=evaluate()
    assert len(r["simulation"]["trace"])==120
    assert not r["live_openxr_connected"]
    assert r["simulation"]["deadman_and_clutch_enforced"]
    assert any(p["held"] for p in r["simulation"]["trace"])
