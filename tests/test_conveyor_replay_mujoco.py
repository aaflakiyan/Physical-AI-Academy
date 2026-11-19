import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.conveyor_transfer import protocol

def test_replay_is_real_monotonic_physics_and_same_nominal_outcome():
    result=protocol(capture_trace=True)
    frames=result["replay"]["frames"]
    assert result["success"] is True
    assert len(frames)>80
    assert result["replay"]["origin"]=="actual_mujoco_state_samples"
    assert result["replay"]["visual_kind"]=="state_derived_schematic_not_rendered_video"
    assert all(frames[i]["time_s"]<frames[i+1]["time_s"] for i in range(len(frames)-1))
    assert frames[-1]["object_xyz_m"]==pytest.approx(result["final"]["object_xyz_m"])
    assert any(f["object_ever_lifted"] for f in frames)
    assert any(all(f["jaw_contacts"]) for f in frames)
    assert len({f["stage"] for f in frames})>=7

@pytest.mark.parametrize("option",["no_grip","no_transfer"])
def test_replay_negative_control_still_fails(option):
    result=protocol(capture_trace=True,close=option!="no_grip",transfer=option!="no_transfer")
    assert result["success"] is False
    assert result["replay"]["frames"]
