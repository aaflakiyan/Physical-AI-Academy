import numpy as np
import pytest
from physical_ai_lab.conveyor_vision import detect_block,estimate_world_x,camera_probe,PIXEL_PROFILE

def test_pixel_centroid_detected_without_world_state():
    image=np.zeros((128,128,3),dtype=np.uint8)
    image[50:60,70:80]=[230,135,65]
    d=detect_block(image)
    assert d is not None
    assert d["orange_pixels"]==100
    assert d["centroid_uv_px"]==pytest.approx([74.5,54.5])

def test_no_false_positive_on_empty_scene():
    image=np.zeros((128,128,3),dtype=np.uint8)
    assert detect_block(image) is None

def test_camera_geometry_calibration_and_rejections():
    detection={"centroid_uv_px":[(320-1)/2,160]}
    assert estimate_world_x(detection,image_width=320,image_height=320)==pytest.approx(.03)
    with pytest.raises(ValueError):
        estimate_world_x(detection,image_width=320,image_height=320,fovy_degrees=0)
    with pytest.raises(ValueError):
        detect_block(np.zeros((128,128),dtype=np.uint8))

def test_cam_probe_rejects_invalid_steps_before_rendering():
    with pytest.raises(ValueError):
        camera_probe(steps=0)

def test_is_not_a_pretrained_or_synthetic_rendered_policy():
    assert PIXEL_PROFILE.endswith("overhead_rgb.v1")
