"""Lab 02 tests: real MuJoCo vision scene, reproducible noisy Cartesian
observations, true TCP metrics, no-observation negative control and UI.
The default core is not a pixel detector or a pretrained vision model.
"""
from __future__ import annotations

from io import BytesIO
import importlib.util
import os
from pathlib import Path
from threading import RLock
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from physical_ai_lab import app as app_module
from physical_ai_lab.ur10e_engine import collision_fallback_xml


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "physical_ai_lab" / "web"


def test_lab02_model_has_real_truth_and_noisy_observation_bodies():
    for root in (
        ET.fromstring(collision_fallback_xml("02")),
        ET.parse(ROOT / "physical_ai_lab/models/ur10e/academy_vision.xml").getroot(),
    ):
        truth = root.find(".//body[@name='academy_truth_object']")
        observed = root.find(".//body[@name='academy_observed_marker']")
        assert truth is not None and truth.get("mocap") == "true"
        assert observed is not None and observed.get("mocap") == "true"
        assert root.find(".//site[@name='academy_target']") is not None
        for geom in (truth.find("geom"), observed.find("geom")):
            assert geom is not None
            assert geom.get("contype") == geom.get("conaffinity") == "0"
    # The known-good Lab 01 camera and its reach XML are not modified.


def test_lab02_reuses_actual_camera_endpoint_and_full_source(monkeypatch):
    def jpeg(*args, **kwargs):
        buffer = BytesIO()
        Image.new("RGB", (8, 8), (214, 115, 48)).save(buffer, format="JPEG")
        return buffer.getvalue()

    with TestClient(app_module.app) as client:
        monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: object())
        monkeypatch.setattr(app_module, "render_camera_jpeg", jpeg)
        page = client.get("/lab02")
        assert page.status_code == 200
        assert 'id="mujoco-frame"' in page.text
        assert 'id="jog-controls"' in page.text
        assert 'id="lab02-perception-panel"' in page.text
        assert 'id="lab02-guided"' in page.text
        assert 'id="lab02-notebook"' in page.text
        assert 'id="lab02-explanation"' in page.text
        assert page.text.count('data-lab02-step="') == 5
        assert page.text.count('data-perception-preset="') == 4
        assert 'href="/api/ur10e/01/controller.py"' in page.text
        frame = client.get("/api/ur10e/02/frame.jpg")
        assert frame.status_code == 200
        assert frame.content.startswith(bytes((255, 216, 255)))
        assert frame.headers["x-academy-renderer"] == "MuJoCo offscreen RGB"
        assert client.get("/api/ur10e/03/frame.jpg").status_code == 200
        assert client.get("/api/ur10e/04/frame.jpg").status_code == 404
        assert client.get("/api/ur10e/02/frame.jpg?elevation=100").status_code == 422


def test_lab02_browser_experiment_uses_real_state_and_explicit_uncertainty():
    js = (WEB / "ur10e.js").read_text(encoding="utf-8")
    html = (WEB / "ur10e.html").read_text(encoding="utf-8")
    assert 'const isPerceptionLab = lesson === "02";' in js
    assert 'const isCameraLab = isTrackingLab || lesson === "03";' in js
    assert 'if (!isCameraLab || cameraUnavailable) return;' in js
    assert '"/frame.jpg?"' in js
    assert 'if (!isCameraLab) return;' in js
    assert 'updateLab02Perception(data)' in js
    assert 'state.tracking_mean_error_m' in js
    assert 'state.noise_m' in js and 'state.occlusion_probability' in js
    assert "data.observation_rmse_m" in js
    assert 'data.last_observation_xyz_m' in js
    assert 'data.observations_received' in js
    assert 'data.missed_observations' in js
    assert 'data-perception-preset="missing"' in html
    assert 'id="lab02-explanation"' in html
    assert "synthetic observation" in html.lower()
    assert 'id="lab02-record"' in html
    assert 'id="observation-error-plot"' in html
    assert 'lesson === "03"' in js  # Planning and other labs still exist.


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo six-joint physics")
def test_lab02_clean_observations_are_truthful_and_repeatable():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab("02", seed=42)
    assert lab.truth_mocap_id >= 0
    assert lab.observation_mocap_id >= 0
    lab.configure(offsets_m=(0.07, 0, 0.04), noise_m=0, occlusion=0)
    lab.set_target_tracking(True)
    for _ in range(5):
        lab.step(100)
    state = lab.snapshot()
    assert state["tracking_enabled"]
    assert state["observation_source"] == "seeded synthetic Cartesian noise/dropout"
    assert state["observation_count"] > 0
    assert state["observations_received"] == state["observation_count"]
    assert state["missed_observations"] == 0
    assert state["observation_valid"]
    assert state["observation_error_m"] == 0
    assert state["observation_rmse_m"] == 0
    assert state["tracking_mean_error_m"] is not None
    assert np.isfinite(state["tracking_mean_error_m"])
    np.testing.assert_allclose(
        lab.data.mocap_pos[lab.truth_mocap_id], lab.target, atol=1e-6
    )
    np.testing.assert_allclose(
        lab.data.site_xpos[lab.target_site_id], lab.target, atol=1e-6
    )
    np.testing.assert_allclose(
        lab.data.mocap_pos[lab.observation_mocap_id],
        state["last_observation_xyz_m"], atol=1e-5
    )
    first = state["tracking_mean_error_m"]
    lab.reset(seed=42)
    lab.set_target_tracking(True)
    for _ in range(5):
        lab.step(100)
    assert abs(lab.snapshot()["tracking_mean_error_m"] - first) < 1e-5


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo six-joint physics")
def test_lab02_noise_is_observable_and_full_dropout_has_no_new_ik():
    from physical_ai_lab.ur10e_engine import UR10eLab

    noisy = UR10eLab("02", seed=42)
    noisy.configure(offsets_m=(0.07, 0, 0.04), noise_m=0.03, occlusion=0)
    noisy.set_target_tracking(True)
    for _ in range(4):
        noisy.step(100)
    state = noisy.snapshot()
    assert state["observation_count"] > 0
    assert state["observations_received"] == state["observation_count"]
    assert state["observation_rmse_m"] > 0.001
    assert state["tracking_mean_error_m"] >= 0
    assert np.isfinite(state["error_m"])
    assert np.linalg.norm(
        noisy.data.mocap_pos[noisy.observation_mocap_id] -
        np.asarray(state["last_observation_xyz_m"])
    ) < 2e-5

    missing = UR10eLab("02", seed=42)
    missing.configure(offsets_m=(0.07, 0, 0.04), noise_m=0.03, occlusion=1)
    missing.set_target_tracking(True)
    reference = missing.command_q.copy()
    start_goal = missing.target.copy()
    for _ in range(4):
        missing.step(100)
    lost = missing.snapshot()
    assert lost["observation_count"] > 0
    assert lost["observations_received"] == 0
    assert lost["missed_observations"] == lost["observation_count"]
    assert lost["last_observation_xyz_m"] is None
    assert lost["observation_error_m"] is None
    assert lost["observation_rmse_m"] is None
    assert not lost["observation_valid"]
    assert missing.data.mocap_pos[missing.observation_mocap_id, 2] < -3
    np.testing.assert_allclose(missing.command_q, reference, atol=1e-9)
    assert np.linalg.norm(missing.target - start_goal) > 0.001


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires real MuJoCo joint actuators")
def test_dropout_after_real_observation_keeps_previous_motor_reference():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab("02", seed=42)
    lab.configure(offsets_m=(0.12, 0, 0.06), noise_m=0, occlusion=0)
    for _ in range(2):
        lab.step(100)
    assert lab.snapshot()["observations_received"] > 0
    reference = lab.command_q.copy()
    lab.configure(occlusion=1.0)
    for _ in range(2):
        lab.step(100)
    lost = lab.snapshot()
    assert lost["last_observation_xyz_m"] is None
    assert not lost["observation_valid"]
    np.testing.assert_allclose(lab.command_q, reference, atol=1e-9)
    np.testing.assert_allclose(lab.data.ctrl[lab.actuator_ids],
                               reference, atol=1e-9)


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None
                    or os.environ.get("MUJOCO_GL") not in {"osmesa", "egl"},
                    reason="Needs real MuJoCo software OpenGL camera")
def test_lab02_actual_mujoco_rgb_frame_shows_moving_truth():
    from physical_ai_lab.ur10e_engine import UR10eLab
    from physical_ai_lab.ur10e_camera import render_camera_jpeg, close_renderers

    lab = UR10eLab("02", seed=42)
    first = render_camera_jpeg(lab, RLock())
    image0 = np.asarray(Image.open(BytesIO(first)).convert("RGB"))
    assert image0.shape == (360, 640, 3)
    assert image0.std() > 5
    lab.configure(offsets_m=(0.16, 0.02, 0.11), noise_m=0.01)
    lab.step(100)
    second = render_camera_jpeg(lab, RLock())
    image1 = np.asarray(Image.open(BytesIO(second)).convert("RGB"))
    assert np.mean(np.abs(image0.astype(float) -
                          image1.astype(float))) > 0.1
    close_renderers()
