"""Lab 01 must remain visual and testable without the optional Studio package."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from physical_ai_lab.app import app
from physical_ai_lab.ur10e_engine import UR10eLab


client = TestClient(app)


def test_default_page_has_local_three_dimensional_fallback():
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="state-view"' in response.text
    assert 'id="start-viewer"' in response.text
    assert "MuJoCo" in response.text
    js = client.get("/static/ur10e.js")
    assert js.status_code == 200
    assert "function drawStateView(data)" in js.text
    assert "data.links_xyz_m" in js.text
    assert "/api/studio/start" in js.text  # optional higher-detail mode


def test_ur10e_state_view_draws_from_physics_not_playback():
    code = (Path(__file__).resolve().parents[1] /
            "physical_ai_lab" / "ur10e_engine.py").read_text(encoding="utf-8")
    assert '"links_xyz_m"' in code
    assert "self.data.body(name).xpos" in code
    assert "for name in (" in code


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="MuJoCo physics package not installed")
def test_browser_links_equal_actual_mujoco_body_positions():
    import numpy as np
    lab = UR10eLab(lesson="01")
    result = lab.snapshot()
    assert len(result["links_xyz_m"]) == 8  # 7 body frames + TCP
    np.testing.assert_allclose(result["links_xyz_m"][-1],
                               result["tcp_xyz_m"], atol=1e-4)
    for i, body in enumerate((
        "base", "shoulder_link", "upper_arm_link", "forearm_link",
        "wrist_1_link", "wrist_2_link", "wrist_3_link"
    )):
        np.testing.assert_allclose(result["links_xyz_m"][i],
                                   lab.data.body(body).xpos, atol=1e-4)
    lab.step(10)
    after = lab.snapshot()
    assert after["time_s"] > result["time_s"]
    assert all(np.isfinite(after["tcp_xyz_m"]))
