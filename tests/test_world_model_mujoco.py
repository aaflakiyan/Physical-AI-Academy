import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.world_model import benchmark

def test_actual_mujoco_dynamics_mpc_on_heldout_seeds():
    r=benchmark(seed=14,episodes=10,train_episodes=50,horizon=3)
    assert r["heldout_prediction"]["n"]>=30
    assert r["heldout_prediction"]["position_rmse_m"]<.06
    mpc=r["paired_controllers"]["mpc"]
    hold=r["paired_controllers"]["hold"]
    assert mpc["mean_final_error_m"]<hold["mean_final_error_m"]
    assert r["world_action_foundation_model"] is False
