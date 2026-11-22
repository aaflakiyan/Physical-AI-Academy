"""The Academy must show actual MuJoCo offscreen RGB, not only a 3D sketch.

The API/HTML tests run with fixtures; real-camera tests use native MuJoCo
and the software OpenGL backend provided by the Docker image.
"""
from __future__ import annotations

from io import BytesIO
import os
from pathlib import Path
import importlib.util
from threading import RLock

import numpy as np
from PIL import Image
import pytest
from fastapi.testclient import TestClient

from physical_ai_lab import app as app_module


def test_cpu_camera_quality_presets_are_explicit_and_bounded():
    from physical_ai_lab.ur10e_camera import QUALITY_PRESETS

    assert QUALITY_PRESETS == {
        "fast": (640, 360, 78),
        "balanced": (960, 540, 88),
        "sharp": (1280, 720, 92),
    }
    assert all(width / height == 16 / 9 for width, height, _ in QUALITY_PRESETS.values())


def sample_jpeg() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (4, 4), (223, 120, 44)).save(buffer, format="JPEG")
    return buffer.getvalue()


def test_actual_camera_and_full_controller_source_are_served_on_8000(monkeypatch):
    with TestClient(app_module.app) as client:
        monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: object())
        received_qualities = []
        def fake_camera(*args, **kwargs):
            received_qualities.append(kwargs["quality"])
            return sample_jpeg()
        monkeypatch.setattr(app_module, "render_camera_jpeg", fake_camera)
        frame = client.get("/api/ur10e/01/frame.jpg")
        assert frame.status_code == 200, frame.text
        assert frame.headers["content-type"] == "image/jpeg"
        assert frame.headers["x-academy-renderer"] == "MuJoCo offscreen RGB"
        assert frame.content.startswith(b"\xff\xd8\xff")
        assert received_qualities[-1] == "balanced"
        assert client.get("/api/ur10e/01/frame.jpg?quality=sharp").status_code == 200
        assert received_qualities[-1] == "sharp"
        assert client.get("/api/ur10e/01/frame.jpg?quality=fast").status_code == 200
        assert received_qualities[-1] == "fast"
        assert client.get("/api/ur10e/01/frame.jpg?quality=unknown").status_code == 422
        assert client.get("/api/ur10e/02/frame.jpg").status_code == 404
        assert client.get("/api/ur10e/01/frame.jpg?distance=100").status_code == 422
        assert client.get("/api/ur10e/01/frame.jpg?elevation=90").status_code == 422
        source = client.get("/api/ur10e/01/controller.py")
        assert source.status_code == 200
        real = (Path(__file__).resolve().parents[1] /
                "physical_ai_lab" / "ur10e_engine.py").read_text(encoding="utf-8")
        assert source.text == real
        for method in ("__init__", "_place_target", "_jacobian", "_dls",
                       "_command", "step", "snapshot"):
            assert "def " + method + "(" in source.text
        page = client.get("/").text
        assert 'id="mujoco-frame"' in page
        assert 'id="jog-controls"' in page
        assert 'id="lesson-fast-track"' in page
        assert 'id="code-study"' in page
        assert 'id="lesson-takeaways"' in page
        assert 'id="camera-quality"' in page
        assert 'class="source-open"' in page
        assert 'href="/api/ur10e/01/controller.py"' in page
        assert 'id="source-complete-code"' not in page
        js = client.get("/static/ur10e.js").text
        assert '"/frame.jpg?"' in js
        assert '"Schematic fallback — not MuJoCo camera"' in js
        assert '"/api/ur10e/01/controller.py"' in js
        assert "targetKey !== lastCameraTarget" in js
        assert "renderSourceHighlights" in js
        assert 'quality: cameraQuality' in js
        assert 'loadCompleteSource' not in js


@pytest.mark.skipif(
    importlib.util.find_spec("mujoco") is None or os.environ.get("MUJOCO_GL") != "osmesa",
    reason="Actual RGB camera test requires the Docker CPU/OSMesa rendering environment",
)
def test_real_mujoco_renders_its_object_and_pixels_change_when_jogged():
    from physical_ai_lab.ur10e_engine import UR10eLab
    from physical_ai_lab.ur10e_camera import render_camera_jpeg, close_renderers

    lab = UR10eLab("01", seed=42)
    assert lab.object_mocap_id >= 0
    # Real TCP visual site is visible in RGB but changes no robot geometry.
    assert lab.model.site_group[lab.tcp_site_id] == 0
    assert lab.model.site_size[lab.tcp_site_id, 0] >= 0.018
    goal0 = lab.data.mocap_pos[lab.object_mocap_id].copy()
    first = render_camera_jpeg(lab, RLock())
    img0 = np.asarray(Image.open(BytesIO(first)).convert("RGB"))
    assert img0.shape == (540, 960, 3)
    assert img0.std() > 5, "Actual MuJoCo scene is blank/constant-colour"

    lab.configure(offsets_m=(0.14, 0.03, 0.06))
    goal1 = lab.data.mocap_pos[lab.object_mocap_id].copy()
    assert np.linalg.norm(goal1 - goal0) > 0.02
    assert np.allclose(lab.data.site_xpos[lab.target_site_id], lab.target)
    second = render_camera_jpeg(lab, RLock())
    img1 = np.asarray(Image.open(BytesIO(second)).convert("RGB"))
    assert np.mean(np.abs(img1.astype(np.float32) - img0.astype(np.float32))) > 0.05, (
        "The real MuJoCo scene did not update after the object moved"
    )
    lab.set_target_tracking(True)
    lab.step(100)
    assert np.linalg.norm(
        lab.data.mocap_pos[lab.object_mocap_id] - goal1
    ) > 0.001
    third = render_camera_jpeg(lab, RLock())
    assert third.startswith(b"\xff\xd8\xff")
    close_renderers()


def test_html_retains_one_jog_area_directly_beside_the_real_camera():
    from html.parser import HTMLParser

    class Scan(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack = []
            self.ancestors = {}
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if "id" in attrs:
                self.ancestors[attrs["id"]] = tuple(self.stack)
            if tag not in ("meta", "link", "input", "img", "hr", "br"):
                self.stack.append((tag, attrs.get("class", "")))
        def handle_endtag(self, tag):
            for index in range(len(self.stack)-1, -1, -1):
                if self.stack[index][0] == tag:
                    self.stack = self.stack[:index]
                    break

    with TestClient(app_module.app) as client:
        page = client.get("/").text
        parser = Scan()
        parser.feed(page)
        assert "mujoco-frame" in parser.ancestors
        assert "jog-controls" in parser.ancestors
        assert any("scene-jog-layout" in cls for _, cls in parser.ancestors["mujoco-frame"])
        assert any("scene-jog-layout" in cls for _, cls in parser.ancestors["jog-controls"])
        css = client.get("/static/ur10e.css").text
        assert "@media(min-width:760px)" in css


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires native MuJoCo models")
@pytest.mark.parametrize("lesson", ("01", "02", "03"))
def test_target_updates_use_correct_mujoco_state_in_all_beginner_labs(lesson):
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab(lesson, seed=42)
    previous = lab.snapshot()["target_xyz_m"]
    lab.configure(offsets_m=(0.04, 0.02, 0.07))
    current = lab.snapshot()["target_xyz_m"]
    assert np.linalg.norm(np.asarray(current) - np.asarray(previous)) > 0.01
    np.testing.assert_allclose(
        lab.data.site_xpos[lab.target_site_id], lab.target, atol=1e-6
    )
    if lesson == "01":
        assert lab.object_mocap_id >= 0
        np.testing.assert_allclose(
            lab.data.mocap_pos[lab.object_mocap_id], lab.target, atol=1e-6
        )
    else:
        assert lab.object_mocap_id == -1
        np.testing.assert_allclose(
            lab.model.site_pos[lab.target_site_id], lab.target, atol=1e-6
        )
