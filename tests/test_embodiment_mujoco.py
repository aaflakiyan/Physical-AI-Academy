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


def test_paired_hold_and_wrong_unit():
    from physical_ai_lab.embodiment import compare_embodiment
    r = compare_embodiment()
    assert r['comparisons']['reference']['success']
    assert not r['comparisons']['hold']['success']
    assert r['wrong_unit']['state_unchanged'] and r['wrong_unit']['rejected']
    assert r['comparisons']['reference']['trace'][0] == r['comparisons']['hold']['trace'][0]
    assert not r['pretrained_vla_verified']
