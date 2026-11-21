"""Lab 01 contract: first-run page, measured 3-D state and actual MuJoCo step.

Docker's image build runs these checks; optional Studio is not a prerequisite.
"""
from __future__ import annotations

import importlib.util

import pytest
from fastapi.testclient import TestClient

from physical_ai_lab.app import app


def test_lab01_page_starts_without_studio():
    with TestClient(app) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert 'id="state-view"' in page.text
        assert 'id="feedback-visual"' in page.text
        assert 'id="loop-error"' in page.text
        assert 'id="real-code"' in page.text
        js = client.get("/static/ur10e.js")
        assert js.status_code == 200
        assert "function drawStateView(data)" in js.text
        assert '"links_xyz_m"' in js.text or "data.links_xyz_m" in js.text
        assert 'isFeedbackLab' in js.text


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo package")
def test_lab01_endpoint_moves_real_ur10e_physics():
    with TestClient(app) as client:
        response = client.get("/api/ur10e/health")
        assert response.status_code == 200, response.text
        assert response.json()["robot"] == "Universal Robots UR10e"
        reset = client.post("/api/ur10e/01/reset")
        assert reset.status_code == 200, reset.text
        start = reset.json()
        assert len(start["q_rad"]) == 6
        assert len(start["links_xyz_m"]) == 8
        stepped = client.post("/api/ur10e/01/step", json={"steps": 100})
        assert stepped.status_code == 200, stepped.text
        state = stepped.json()
        assert state["time_s"] > start["time_s"]
        assert state["steps"] > start["steps"]
        assert len(state["q_rad"]) == 6
        assert len(state["links_xyz_m"]) == 8
        assert state["error_m"] >= 0
        assert state["tcp_xyz_m"] == state["links_xyz_m"][-1]


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo package")
def test_lab01_zero_gain_is_accepted_as_negative_control():
    with TestClient(app) as client:
        resp = client.post("/api/ur10e/01/config", json={
            "dx_m": 0.10, "dy_m": 0, "dz_m": 0.06,
            "gain": 0, "noise_m": 0, "occlusion": 0,
        })
        assert resp.status_code == 200, resp.text
        assert resp.json()["gain"] == 0
        # Restore original settings for subsequent tests/single-user session.
        client.post("/api/ur10e/01/config", json={
            "dx_m": 0.10, "dy_m": 0, "dz_m": 0.06,
            "gain": 2.5, "noise_m": 0, "occlusion": 0,
        })
        client.post("/api/ur10e/01/reset")
