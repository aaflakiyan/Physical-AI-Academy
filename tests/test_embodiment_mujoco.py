import pytest
mujoco=pytest.importorskip('mujoco')
from physical_ai_lab.embodiment import CameraReaching,reference_controller,reference_rollout,EmbodimentError


def test_actual_simulation():
    result=reference_rollout(steps=250)
    assert result['success'], result['final_error_m']
    assert result['is_vla'] is False


def test_rejection_does_not_advance_physics():
    env=CameraReaching()
    try:
        state=env.observe()
        invalid=reference_controller(state)
        invalid['unit']='degrees'
        with pytest.raises(EmbodimentError):env.step(invalid)
        assert env.observe()['time_s']==state['time_s']
    finally:env.close()
