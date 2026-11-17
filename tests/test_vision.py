import importlib.util
import numpy as np
import pytest
from physical_ai_lab.vision import Camera, synthetic_rgb, locate_orange_marker, observe


def test_projection_and_inverse_in_metres():
    camera = Camera()
    for target in [(0.45, 0.35), (0.2, -0.4), (0.0, 0.0)]:
        pixel = camera.project(target)
        assert np.allclose(camera.backproject(pixel), target, atol=1e-12)


def test_clean_image_estimate_is_close_to_ground_truth():
    cam = Camera()
    frame, pixel, estimate = observe(cam, (0.45, 0.35))
    assert frame.shape == (256, 256, 3)
    assert frame.dtype == np.uint8
    assert pixel is not None
    assert np.linalg.norm(estimate - (0.45, 0.35)) < 0.01
    assert np.array_equal(pixel, locate_orange_marker(frame))


def test_calibration_bias_measurably_degrades_estimate():
    cam = Camera()
    _, _, clean = observe(cam, (0.45, 0.35))
    _, _, biased = observe(cam, (0.45, 0.35), calibration_bias_px=12)
    assert np.linalg.norm(biased - (0.45, 0.35)) > 0.09
    assert np.linalg.norm(clean - (0.45, 0.35)) < 0.01


def test_100_percent_occlusion_loses_detection():
    _, uv, xy = observe(Camera(), (0.45, 0.35), occlusion=1)
    assert uv is None and xy is None


def test_partial_occlusion_has_measurable_bias():
    cam = Camera()
    _, _, clean = observe(cam, (0.45, 0.35))
    _, _, partially_hidden = observe(cam, (0.45, 0.35), occlusion=0.75)
    assert partially_hidden is not None
    assert np.linalg.norm(partially_hidden-clean) > 0.01


def test_seeded_noise_reproducible():
    cam = Camera()
    first = observe(cam, (0.45, 0.35), jitter_px=5, rng=np.random.default_rng(7))[2]
    second = observe(cam, (0.45, 0.35), jitter_px=5, rng=np.random.default_rng(7))[2]
    assert np.array_equal(first, second)


def test_invalid_camera_input_rejected():
    with pytest.raises(ValueError):
        synthetic_rgb(Camera(), (0.3, 0.3), occlusion=1.1)
    with pytest.raises(ValueError):
        locate_orange_marker(np.ones((256, 256)))


@pytest.mark.skipif(importlib.util.find_spec('mujoco') is None, reason='Requires MuJoCo physics')
def test_lab02_real_physics_sensor_and_safe_occlusion():
    from physical_ai_lab.vision_engine import VisionReachingLab
    lab = VisionReachingLab()
    start = lab.snapshot()
    assert start['engine'] == 'mujoco'
    assert start['vision']['detected']
    assert start['vision']['localisation_error_m'] < 0.01
    lab.configure_vision(occlusion=1.0)
    q_before = lab.data.ctrl.copy()
    lab.step(10)
    assert not lab.snapshot()['vision']['detected']
    assert np.array_equal(q_before, lab.data.ctrl)
    lab.configure_vision(occlusion=0.0)
    for _ in range(80):
        lab.step(10)
    assert lab.snapshot()['error_m'] < start['error_m']
