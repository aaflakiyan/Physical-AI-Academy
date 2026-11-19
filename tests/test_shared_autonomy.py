import pytest
from physical_ai_lab.shared_autonomy import run_capstone

def test_capstone_rejects_invalid_horizon_before_mujoco():
    with pytest.raises(ValueError):run_capstone(steps=10)
