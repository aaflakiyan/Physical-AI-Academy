"""Optional full graphics integration, deliberately not claimed by headless CI.

Run with: ACADEMY_REAL_RENDER_TESTS=1 MUJOCO_GL=egl pytest -q tests/test_conveyor_vision_render.py
"""
import os
import pytest
if os.getenv("ACADEMY_REAL_RENDER_TESTS")!="1":
    pytest.skip("Opt-in actual RGB renderer requires a configured OpenGL/EGL context",allow_module_level=True)
pytest.importorskip("mujoco")
from physical_ai_lab.conveyor_vision import camera_probe,camera_guided_transfer

def test_real_mujoco_rgb_pixels_localise_free_block():
    report=camera_probe(steps=25)
    assert report["sensor"]=="actual_rendered_MuJoCo_RGB"
    assert report["detections"]>=20
    assert report["mean_absolute_localisation_error_m"]<.04

def test_real_rgb_driven_infeed_and_alignment_with_contact_transfer():
    result=camera_guided_transfer()
    assert result["camera_sensor"]=="actual_rendered_MuJoCo_RGB"
    assert result["success"],result.get("failure")
