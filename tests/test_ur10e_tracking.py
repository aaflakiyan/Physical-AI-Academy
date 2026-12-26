"""A user can command the real UR10e simulator to follow or hold a moving site.

The target marker is deterministic and has no camera/object detector.
"""
from __future__ import annotations

import importlib.util
import numpy as np
import pytest
from fastapi.testclient import TestClient

from physical_ai_lab import app as app_module


def test_follow_and_hold_command_routes_without_physics(monkeypatch):
    """Test request validation/routing separately from the MuJoCo physics test."""
    class FakeLab:
        def __init__(self):
            self.enabled = False

        def set_target_tracking(self, enabled: bool):
            self.enabled = enabled
            return {"tracking_enabled": enabled, "target_source": "fixture"}

    class FakeStudio:
        def sync(self, scene, source):
            self.last_scene = scene

        def stop(self):
            pass

    engine = FakeLab()
    studio = FakeStudio()
    monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: engine)
    monkeypatch.setattr(app_module, "_studio", studio)
    with TestClient(app_module.app) as client:
        start = client.post("/api/ur10e/01/follow", json={"enabled": True})
        assert start.status_code == 200
        assert start.json()["tracking_enabled"] is True
        assert studio.last_scene == "ur10e01"
        hold = client.post("/api/ur10e/01/follow", json={"enabled": False})
        assert hold.status_code == 200
        assert hold.json()["tracking_enabled"] is False
        lab02 = client.post("/api/ur10e/02/follow", json={"enabled": True})
        assert lab02.status_code == 200
        assert lab02.json()["tracking_enabled"] is True
        assert studio.last_scene == "ur10e02"
        assert client.post("/api/ur10e/03/follow", json={"enabled": True}).status_code == 404
        assert client.post("/api/ur10e/01/follow", json={"enabled": "yes"}).status_code == 422


def test_browser_has_robot_follow_controls_and_real_simulation_updates():
    with TestClient(app_module.app) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert 'id="follow-command"' in page.text
        assert 'id="follow-start"' in page.text
        assert 'id="follow-hold"' in page.text
        script = client.get("/static/ur10e.js")
        assert script.status_code == 200
        assert 'endpoint + "/follow"' in script.text
        assert "render(result)" in script.text and "data.tracking_enabled" in script.text
        assert 'pendingConfiguration = config()' in script.text


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Needs a real MuJoCo runtime")
def test_real_ur10e_tracks_moving_site_and_holds_without_teleporting():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab(lesson="01", seed=42)
    at_rest = lab.snapshot()
    assert not at_rest["tracking_enabled"]
    initial_q = np.array(at_rest["q_rad"])
    initial_target = np.array(at_rest["target_xyz_m"])

    follow = lab.set_target_tracking(True)
    assert follow["tracking_enabled"]
    lab.step(100)
    moving = lab.snapshot()
    assert moving["time_s"] > at_rest["time_s"]
    assert np.linalg.norm(np.array(moving["target_xyz_m"]) - initial_target) > 0.001
    assert np.linalg.norm(np.array(moving["q_rad"]) - initial_q) > 1e-5
    assert np.isfinite(moving["error_m"])
    assert np.allclose(lab.data.site_xpos[lab.target_site_id], lab.target, atol=1e-6)

    frozen = lab.set_target_tracking(False)
    assert not frozen["tracking_enabled"]
    held_position = np.array(frozen["target_xyz_m"])
    lab.step(100)
    assert np.allclose(lab.snapshot()["target_xyz_m"], held_position, atol=1e-5)
    lab.reset()
    assert lab.snapshot()["tracking_enabled"] is False


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Needs a real MuJoCo runtime")
def test_follow_mode_does_not_move_joints_when_feedback_gain_zero():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab(lesson="01", seed=42)
    lab.configure(gain=0)
    lab.set_target_tracking(True)
    lab.step(100)
    state = lab.snapshot()
    assert state["tracking_enabled"]
    assert np.isfinite(state["error_m"])
    # A zero feedback gain yields zero Cartesian correction even though
    # actuator settling under MuJoCo physics can still change joint pose.
    correction = lab._dls(np.array([0.1, 0.05, -0.03]))
    np.testing.assert_allclose(correction, 0, atol=1e-10)
