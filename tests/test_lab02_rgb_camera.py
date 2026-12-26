"""A real MuJoCo RGB image-perception tutorial, with pure image tests.

Pure colour/geometry tests run without MuJoCo or an OpenGL context. Native
rendering tests run only in a Docker environment with MUJOCO_GL=osmesa.
"""
from __future__ import annotations

from io import BytesIO
import importlib.util
import os
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

from physical_ai_lab import app as app_module
from physical_ai_lab.rgb_perception import (
    detect_orange, backproject_to_plane, describe_real_image
)
from physical_ai_lab.ur10e_engine import collision_fallback_xml


def synthetic_image():
    rgb = np.full((360, 640, 3), [212, 225, 228], dtype=np.uint8)
    rgb[165:195, 305:335] = [248, 104, 41]
    return rgb


def test_lab02_camera_is_declared_in_real_and_fallback_mujoco_models():
    roots = [
        ET.fromstring(collision_fallback_xml("02")),
        ET.parse(Path(__file__).resolve().parents[1] /
                 "physical_ai_lab/models/ur10e/academy_vision.xml").getroot(),
    ]
    for root in roots:
        camera = root.find(".//camera[@name='academy_rgb_camera']")
        assert camera is not None
        assert camera.get("fovy") == "65"
        assert camera.get("xyaxes") == "1 0 0 0 1 0"
        assert camera.get("pos") == "0.00 0.65 2.00"


def test_orange_detection_uses_only_pixels_and_reports_failure():
    rgb = synthetic_image()
    detection, mask = detect_orange(rgb)
    assert detection is not None
    assert detection["pixel_count"] == 30 * 30
    np.testing.assert_allclose(detection["centroid_uv_px"], [319.5, 179.5], atol=0.01)
    assert detection["bbox_xyxy_px"] == [305, 165, 334, 194]
    assert mask[170, 320] and not mask[20, 20]
    none, empty = detect_orange(np.zeros_like(rgb))
    assert none is None
    assert not empty.any()
    with pytest.raises(ValueError):
        detect_orange(rgb.astype(np.float64))


def test_known_plane_pinhole_projection_and_invalid_depth():
    R = np.eye(3)
    p = backproject_to_plane(
        [319.5, 179.5], (360, 640),
        np.array([0., 0., 2.]), R, 65, 0.7
    )
    np.testing.assert_allclose(p, [0., 0., 0.7], atol=1e-8)
    with pytest.raises(ValueError, match="not in front"):
        backproject_to_plane(
            [319.5, 179.5], (360, 640),
            np.array([0., 0., 2.]), R, 65, 3
        )
    # Only the *fixed-height* intersection is identifiable with one RGB ray.
    centred = backproject_to_plane(
        [419.5, 179.5], (360, 640),
        np.array([0., 0., 2.]), R, 65, 0.7
    )
    farther = backproject_to_plane(
        [419.5, 179.5], (360, 640),
        np.array([0., 0., 2.]), R, 65, 0.3
    )
    assert farther[0] > centred[0]


@pytest.mark.parametrize("pixel,position,rotation,message", [
    ([319.5, 179.5], [float("nan"), 0, 2], np.eye(3), "finite"),
    ([float("inf"), 179.5], [0, 0, 2], np.eye(3), "finite pixel"),
    ([640, 179.5], [0, 0, 2], np.eye(3), "outside"),
    ([319.5, 179.5], [0, 0, 2], np.diag([1, 1, 2]), "proper camera rotation"),
    ([319.5, 179.5], [0, 0, 2], np.diag([1, 1, -1]), "proper camera rotation"),
])
def test_backprojection_rejects_invalid_calibration_and_pixels(pixel, position, rotation, message):
    with pytest.raises(ValueError, match=message):
        backproject_to_plane(pixel, (360, 640), np.array(position), rotation, 65, 0.7)


def test_capture_report_contains_real_pixels_and_truth_only_in_scoring():
    rgb = synthetic_image()
    report = describe_real_image(
        rgb, np.array([0., 0., 2.]), np.eye(3), 65,
        0.7, np.array([0., 0., 0.7]), 0.5
    )
    assert report["status"] == "detected"
    assert report["uses_rgb_pixels"] is True
    assert report["controls_robot"] is False
    assert report["trained_detector"] is False
    assert report["localisation_error_m"] < 0.001
    assert report["detection"]["pixel_count"] == 900
    import base64
    photo = Image.open(BytesIO(base64.b64decode(report["rgb_jpeg_base64"])))
    mask = Image.open(BytesIO(base64.b64decode(report["segmentation_png_base64"])))
    assert photo.size == mask.size == (640, 360)

    fail = describe_real_image(
        np.zeros_like(rgb), np.array([0., 0., 2.]),
        np.eye(3), 65, 0.7, np.array([0., 0., 0.7]), 0.5
    )
    assert fail["status"] == "no_detection"
    assert fail["estimated_target_xyz_m"] is None
    assert fail["localisation_error_m"] is None


def test_rgb_estimate_is_independent_of_scoring_truth():
    rgb = synthetic_image()
    args = (rgb, np.array([0., 0., 2.]), np.eye(3), 65, 0.7)
    baseline = describe_real_image(*args, np.array([0., 0., 0.7]), 0.5)
    shifted = describe_real_image(*args, np.array([0.3, 0., 0.7]), 0.5)
    assert baseline["detection"] == shifted["detection"]
    assert baseline["estimated_target_xyz_m"] == shifted["estimated_target_xyz_m"]
    assert baseline["localisation_error_m"] == pytest.approx(0)
    assert shifted["localisation_error_m"] == pytest.approx(0.3)


def test_rgb_inspect_endpoint_serialises_fixture_and_full_source(monkeypatch):
    from physical_ai_lab import ur10e_camera as camera

    monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: object())
    monkeypatch.setattr(camera, "render_lab02_rgb_sensor", lambda *args: (
        synthetic_image(), np.array([0., 0., 2.]),
        np.eye(3), 65., np.array([0., 0., 0.7]), 0.7, 1.
    ))
    with TestClient(app_module.app) as client:
        result = client.get("/api/ur10e/02/rgb-inspect")
        assert result.status_code == 200, result.text
        body = result.json()
        assert body["uses_rgb_pixels"]
        assert body["detection"]["pixel_count"] == 900
        assert body["estimated_target_xyz_m"] is not None
        assert body["localisation_error_m"] < 0.001
        source = client.get("/api/ur10e/02/rgb-perception.py")
        assert source.status_code == 200
        assert "def detect_orange(" in source.text
        assert "def backproject_to_plane(" in source.text
        page = client.get("/lab02")
        assert 'id="rgb-capture"' in page.text
        assert 'id="rgb-mask"' in page.text
        assert 'data-lab02-step="camera"' in page.text
        js = client.get("/static/ur10e.js").text
        assert 'endpoint + "/rgb-inspect"' in js


def test_real_mujoco_fixed_camera_sees_orange_pixels():
    if importlib.util.find_spec("mujoco") is None or os.environ.get("MUJOCO_GL") not in {"osmesa", "egl"}:
        if os.environ.get("ACADEMY_REAL_RENDER_TESTS") == "1":
            pytest.fail("Required native RGB validation needs MuJoCo and MUJOCO_GL=osmesa or egl")
        pytest.skip("Actual MuJoCo named-camera RGB needs OSMesa/EGL")
    from threading import RLock
    from physical_ai_lab.ur10e_engine import UR10eLab
    from physical_ai_lab.ur10e_camera import (
        render_lab02_rgb_sensor, close_renderers
    )

    lab = UR10eLab("02", seed=42)
    try:
        rgb, pose, rot, fovy, truth, plane, stamp = render_lab02_rgb_sensor(
            lab, RLock()
        )
        assert rgb.shape == (360, 640, 3)
        assert rgb.std() > 5
        assert fovy == pytest.approx(65)
        assert np.all(np.isfinite(pose))
        assert np.all(np.isfinite(rot))
        report = describe_real_image(rgb, pose, rot, fovy, plane, truth, stamp)
        # If visibility changes, this test reveals the actual failure rather
        # than inventing a detection from known object coordinates.
        assert report["detection"] is not None, report["detail"]
        assert report["localisation_error_m"] < 0.40, report
        # Reuse the exact captured pixels: remove colour without changing truth.
        grey = np.repeat(rgb.mean(axis=2).astype(np.uint8)[..., None], 3, axis=2)
        negative = describe_real_image(grey, pose, rot, fovy, plane, truth, stamp)
        assert negative["detection"] is None
        assert negative["estimated_target_xyz_m"] is None
        assert negative["localisation_error_m"] is None
        # A plane above this downward-facing camera cannot be intersected in front.
        invalid = describe_real_image(rgb, pose, rot, fovy, float(pose[2]) + 1, truth, stamp)
        assert invalid["detection"] == report["detection"]
        assert invalid["estimated_target_xyz_m"] is None
        assert invalid["localisation_error_m"] is None
    finally:
        close_renderers()
