import pytest
from physical_ai_lab.conveyor_transfer import validate_settings,placement_success,STAGES

def test_placement_needs_grasp_and_real_destination():
    assert placement_success(picked_up=True,final_x=.22,final_z=.029)
    assert not placement_success(picked_up=False,final_x=.22,final_z=.029)
    assert not placement_success(picked_up=True,final_x=0,final_z=.029)
    assert not placement_success(picked_up=True,final_x=.22,final_z=.14)

def test_bad_infeed_or_switch_rejected():
    with pytest.raises(ValueError):validate_settings(belt_speed=float("nan"))
    with pytest.raises(ValueError):validate_settings(object_start_x=.1)
    with pytest.raises(ValueError):validate_settings(close=1)

def test_explicit_physics_stages_exist():
    assert set(("approach","close","lift","transfer","lower","release","settle"))==set(STAGES)

def test_invalid_sensor_adapter_rejected_before_physics():
    from physical_ai_lab.conveyor_transfer import protocol
    with pytest.raises(ValueError):
        protocol(position_estimator="not a camera")
