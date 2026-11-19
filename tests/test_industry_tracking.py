import pytest
import numpy as np
from physical_ai_lab.industry_tracking import PROFILES,validate_profile,control_target

def test_industry_presets_have_valid_reachable_targets():
    for name in PROFILES:
        start,velocity=validate_profile(name,1.,120)
        assert start.shape==(2,) and np.isfinite(velocity).all()

def test_invalid_speeds_are_rejected():
    for scale in (float("nan"),float("inf"),0,9):
        with pytest.raises(ValueError):validate_profile("manufacturing",scale,120)
    with pytest.raises(ValueError):validate_profile("not_an_industry",1.,120)

def test_predictive_and_reactive_commands_are_bounded():
    from physical_ai_lab.embodiment import reference_controller,validate_joint_action
    state={"q_rad":[-0.65,1.35],"target_xy_m":[.36,.27],"control_period_s":.05,"time_s":0}
    for mode in ("reactive","feedforward"):
        command=control_target(state,np.array([.36,.27]),np.array([.018,0.]),mode)
        current={"q_rad":[-0.65,1.35],"time_s":0}
        validate_joint_action(command,current)
    with pytest.raises(ValueError):
        control_target(state,np.array([.36,.27]),np.array([.018,0.]),"wrong")

def test_reading_never_claims_pick_and_place():
    from pathlib import Path
    source=Path("docs/archive/LEGACY_LESSON_13.md").read_text(encoding="utf8")
    assert "not pick-and-place" in source.lower()
