import pytest
from physical_ai_lab.grasping import run_protocol


@pytest.mark.parametrize("kwargs", [{"friction": -1}, {"friction": float("nan")}, {"closure_m": .058}])
def test_invalid_grasp_parameters(kwargs):
    pytest.importorskip("mujoco")
    with pytest.raises(ValueError):
        run_protocol(**kwargs)


def test_open_jaw_hold_negative_control():
    pytest.importorskip("mujoco")
    report = run_protocol(close=False, friction=.5)
    hold = report["hold_metrics"]
    assert hold["samples"] == 200
    assert hold["sample_period_s"] > 0
    assert 0 <= hold["bilateral_contact_fraction"] <= 1
    assert not hold["stable_success"]
    assert not report["final"]["success"]
    assert report["stages"][-1]["stage"] == "hold"


def test_hold_metrics_reproducible():
    pytest.importorskip("mujoco")
    a = run_protocol(friction=.8, closure_m=.052)
    b = run_protocol(friction=.8, closure_m=.052)
    assert a["hold_metrics"] == b["hold_metrics"]
    assert a["hold_metrics"]["stable_success"] <= a["final"]["success"]
