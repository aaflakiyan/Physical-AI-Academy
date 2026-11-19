import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.industry_tracking import benchmark,PROFILES
@pytest.mark.parametrize("industry",tuple(PROFILES))
def test_actual_mujoco_moving_target_tracking(industry):
    result=benchmark(profile=industry,steps=100)
    methods=result["method_comparison"]
    assert set(methods)=={"reactive","feedforward"}
    for data in methods.values():
        assert len(data["trajectory"])==100
        assert data["marker_is_kinematic"] is True
        assert data["grasping"] is False
        assert data["final_tracking_error_m"]<0.15
        assert data["control_hz"]==20
