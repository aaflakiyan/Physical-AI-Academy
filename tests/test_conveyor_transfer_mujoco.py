import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.conveyor_transfer import protocol,benchmark

def test_nominal_contact_pick_and_place_in_actual_mujoco():
    result=protocol()
    assert result["object_kinematically_attached"] is False
    assert result["grasp_verified"], [(s["stage"], [round(v,3) for v in s["object_xyz_m"]],s["jaw_contacts"],s["max_elevation_m"]) for s in result["stages"]]
    assert result["placement_verified"], result["final"]
    assert result["success"]
    assert len(result["stages"])>=7

def test_negative_controls_cannot_fake_placement():
    results=benchmark()
    assert results["nominal"]["success"]
    assert not results["no_grip"]["success"]
    assert not results["no_transfer"]["success"]

def test_missing_camera_estimate_does_not_use_privileged_object_position():
    result=protocol(position_estimator=lambda sim: None)
    assert result["success"] is False
    assert result["pickup_sensor"]=="external_position_estimator"
    assert result["grasp_verified"] is False

def test_out_of_workspace_camera_estimate_cannot_trigger_grasp():
    result=protocol(position_estimator=lambda sim: 1.0)
    assert result["success"] is False
    assert result["failure"]=="estimated_pickup_outside_workspace"
