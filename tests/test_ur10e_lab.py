"""Lab 01 UR10e contracts plus optional actual MuJoCo integration tests."""
import importlib.util
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from physical_ai_lab.app import app
from physical_ai_lab.ur10e_lab import JOINT_NAMES, LINK_NAMES, MODEL_PATH


client = TestClient(app)


def test_scene_is_six_axis_ur10e_and_self_contained():
    root = ET.parse(MODEL_PATH).getroot()
    joints = {j.attrib.get("name") for j in root.findall(".//body/joint")}
    assert joints == set(JOINT_NAMES)
    assert len(LINK_NAMES) == 7
    assert root.find('.//site[@name="tcp"]') is not None
    assert root.find('.//site[@name="target"]') is not None
    assert not root.findall(".//mesh"), "Core UR10e must work without separate mesh downloads"
    assert (MODEL_PATH.parent / "LICENSE").is_file()


def test_lab01_page_includes_actual_3d_view_and_lesson():
    page = client.get("/")
    assert page.status_code == 200
    for required in ('id="scene"', 'id="lesson-content"', 'id="history"',
                     'id="native-camera"', 'UR10e', 'ur10e_lab.py'):
        assert required in page.text
    assert client.get('/api/health').json()['robot'] == 'UR10e'
    assert client.post('/api/config', json={"x":0.5}).status_code == 422
    assert client.post('/api/config', json={"noise":-0.001}).status_code == 422


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None, reason="Install mujoco-core for true physics tests")
def test_ur10e_feedback_moves_six_joints_in_physics():
    import numpy as np
    from physical_ai_lab.ur10e_lab import UR10eReachingLab
    lab = UR10eReachingLab()
    start = lab.snapshot()
    assert len(start['joints_rad']) == 6
    assert len(start['tcp_xyz_m']) == 3
    assert start['engine'] == 'mujoco'
    assert start['simulation_only'] is True
    assert start['time_s'] == 0
    for _ in range(90):
        lab.step(25)
    end = lab.snapshot()
    assert end['time_s'] > 0
    assert np.isfinite(end['error_m'])
    assert end['error_m'] < start['error_m'], (start['error_m'],end['error_m'])
    assert not np.allclose(end['joints_rad'], start['joints_rad'])
    assert end['control_period_s'] == pytest.approx(0.02)


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None, reason="Install mujoco-core for true physics tests")
def test_ur10e_negative_control_and_reset():
    from physical_ai_lab.ur10e_lab import UR10eReachingLab
    lab = UR10eReachingLab()
    lab.configure(gain=0.0)
    initial = lab.snapshot()
    for _ in range(90):
        lab.step(25)
    off = lab.snapshot()
    assert abs(off['error_m']-initial['error_m']) < 0.08  # gravity/servo transient allowed
    restored=lab.reset()
    assert restored['time_s']==0
    assert restored['error_m']==pytest.approx(initial['error_m'],abs=1e-5)
    assert restored['history']==[]
    with pytest.raises(ValueError):
        lab.configure(offset=(0.5, 0, 0))
    with pytest.raises(ValueError):
        lab.configure(gain=-1)
