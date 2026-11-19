import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.conveyor_transfer import protocol,benchmark

def test_nominal_contact_pick_and_place_in_actual_mujoco():
    result=protocol()
    assert result["object_kinematically_attached"] is False
    assert result["grasp_verified"]
    assert result["placement_verified"]
    assert result["success"]
    assert len(result["stages"])>=7

def test_negative_controls_cannot_fake_placement():
    results=benchmark()
    assert results["nominal"]["success"]
    assert not results["no_grip"]["success"]
    assert not results["no_transfer"]["success"]
