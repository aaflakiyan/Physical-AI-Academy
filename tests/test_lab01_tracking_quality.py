"""Guard against the reported Lab 01 failure: a simulated UR10e sagging
away from a user-controlled moving goal is not a successful tracking lab.

These are REAL MuJoCo tests, not mocks. They must fail the Docker build if
tracking accuracy, setpoint stability or user jog commands regress.
"""
from __future__ import annotations

import importlib.util
from html.parser import HTMLParser

import numpy as np
import pytest
from fastapi.testclient import TestClient

from physical_ai_lab.app import app


class ElementCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.parents = {}
        self.jog_buttons = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.parents[data["id"]] = tuple(self.stack)
        if "data-jog" in data:
            self.jog_buttons.append(data["data-jog"])
        if tag not in ("meta", "link", "input", "br", "hr", "img"):
            self.stack.append((tag, data.get("class", ""), data.get("id", "")))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                self.stack = self.stack[:index]
                break


def test_xyz_target_controls_are_actually_beside_the_mujoco_viewer():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        html = response.text
        collector = ElementCollector()
        collector.feed(html)
        assert len(collector.jog_buttons) == 6
        assert set(collector.jog_buttons) == {
            "dx:-1", "dx:1", "dy:-1", "dy:1", "dz:-1", "dz:1"
        }
        viewer_parents = collector.parents["webgl-view"]
        jog_parents = collector.parents["jog-controls"]
        assert any("scene-jog-layout" in classes for _, classes, _ in viewer_parents)
        assert any("scene-jog-layout" in classes for _, classes, _ in jog_parents)
        assert not any(tag == "aside" for tag, _, _ in jog_parents)

        assert 'id="math-fundamentals"' in html
        assert 'id="controller-walkthrough"' in html
        assert 'href="https://www.youtube.com/watch?v=VhUA0jf7tI8"' in html
        js = client.get("/static/ur10e.js").text
        assert 'document.querySelectorAll("[data-jog]")' in js
        assert 'new Event("change"' in js
        assert '(!isTrackingLab && result.success)' in js
        assert 'const isCameraLab = isTrackingLab || lesson === "03";' in js
        assert '["dx", "dy", "dz"].includes(id) && !playing' in js


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo six-joint physics")
def test_servo_setpoint_is_not_rebuilt_from_gravity_driven_joint_position():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab("01", seed=42)
    home_reference = lab.command_q.copy()
    assert np.allclose(home_reference, lab.data.ctrl[lab.actuator_ids])
    # A small measured joint deviation must NOT drag the command reference
    # after it: a common cause of slow gravity sag with position actuators.
    lab.data.qpos[lab.qpos_idx] += np.array([0.01, -0.008, 0.006, 0, 0, 0])
    lab.mujoco.mj_forward(lab.model, lab.data)
    lab._command(np.zeros(6), 10 * lab.model.opt.timestep)
    np.testing.assert_allclose(lab.command_q, home_reference, atol=1e-9)
    np.testing.assert_allclose(lab.data.ctrl[lab.actuator_ids],
                               home_reference, atol=1e-9)
    # A large measured deviation under gravity is more revealing: the
    # reference must still NOT creep towards the falling joint.
    lab.data.qpos[lab.qpos_idx] = home_reference + np.array(
        [0.18, -0.22, 0.19, 0, 0, 0]
    )
    lab.mujoco.mj_forward(lab.model, lab.data)
    lab._command(np.zeros(6), 10 * lab.model.opt.timestep)
    np.testing.assert_allclose(lab.command_q, home_reference, atol=1e-9)
    # When a joint is already lagging, block more command in that direction.
    lab._command(np.array([-0.25, 0.25, -0.25, 0, 0, 0]),
                 10 * lab.model.opt.timestep)
    np.testing.assert_allclose(lab.command_q, home_reference, atol=1e-9)
    lab.reset()
    np.testing.assert_allclose(lab.command_q, home_reference, atol=1e-9)


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo six-joint physics")
def test_fixed_target_feedback_reduces_position_error_vs_zero_gain():
    from physical_ai_lab.ur10e_engine import UR10eLab

    def rollout(gain):
        lab = UR10eLab("01", seed=42)
        lab.configure(offsets_m=(0.06, 0.00, 0.03), gain=gain)
        initial_error = lab.snapshot()["error_m"]
        for _ in range(15):
            lab.step(100)
        result = lab.snapshot()
        assert np.isfinite(result["q_rad"]).all()
        assert np.isfinite(result["error_m"])
        assert result["time_s"] > 0
        assert result["max_joint_following_error_rad"] < 0.4
        return initial_error, result["error_m"]

    initial, controlled_error = rollout(2.5)
    _, negative_control_error = rollout(0)
    # This test deliberately rejects a robot that simply moves while the
    # goal/error gets farther away, even if both trajectories are finite.
    assert controlled_error < initial - 0.008, (
        f"Controller failed to approach: initial {initial:.3f} m, "
        f"controlled {controlled_error:.3f} m"
    )
    assert controlled_error < negative_control_error - 0.008, (
        f"Feedback did not beat no-feedback baseline: "
        f"control {controlled_error:.3f} m, zero gain {negative_control_error:.3f} m"
    )


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires actual MuJoCo six-joint physics")
def test_following_moving_target_beats_open_loop_no_feedback():
    from physical_ai_lab.ur10e_engine import UR10eLab

    def measured_errors(gain):
        lab = UR10eLab("01", seed=42)
        lab.configure(offsets_m=(0.07, 0, 0.04), gain=gain)
        lab.set_target_tracking(True)
        errors = []
        for _ in range(18):
            lab.step(100)
            result = lab.snapshot()
            assert result["tracking_enabled"]
            assert np.isfinite(result["error_m"])
            errors.append(result["error_m"])
        return np.asarray(errors)

    feedback = measured_errors(2.5)
    zero_gain = measured_errors(0)
    # Compare identical seeded target paths over equal MuJoCo duration.
    assert feedback.mean() < zero_gain.mean() - 0.008, (
        f"Moving target was not followed better than the zero-gain control: "
        f"feedback mean {feedback.mean():.3f}, no-feedback mean {zero_gain.mean():.3f}"
    )


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires real MuJoCo gravity and actuator dynamics")
def test_gravity_does_not_cause_sustained_arm_collapse_with_zero_feedback():
    from physical_ai_lab.ur10e_engine import UR10eLab

    lab = UR10eLab("01", seed=42)
    initial_q = lab._q().copy()
    initial_tcp = lab.snapshot()["tcp_xyz_m"]
    # Test position-servo holding under gravity, independent of target IK.
    lab.configure(offsets_m=(0, 0, 0), gain=0)
    for _ in range(20):
        lab.step(100)
    current = lab.snapshot()
    assert np.max(np.abs(lab._q() - initial_q)) < 0.11, (
        "UR10e joint servos sagged more than 0.11 rad under gravity"
    )
    assert abs(current["tcp_xyz_m"][2] - initial_tcp[2]) < 0.12, (
        "UR10e TCP dropped more than 12 cm despite zero feedback setpoint hold"
    )
    np.testing.assert_allclose(lab.command_q, initial_q, atol=1e-8)
