"""UR10e mechanical provenance and offline fallback checks, no MuJoCo needed."""
import hashlib
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from physical_ai_lab.ur10e_assets import ASSETS, SOURCE_COMMIT, git_blob_digest
from physical_ai_lab.ur10e_engine import (
    ACTUATOR_NAMES, HOME_Q, JOINT_NAMES, SCENE_FILES, collision_fallback_xml,
)


def test_pinned_menagerie_manifest_has_all_20_meshes():
    assert len(ASSETS) == 20
    assert len(SOURCE_COMMIT) == 40
    assert all(filename.endswith(".obj") and len(sha) == 40
               for filename, sha in ASSETS.items())
    data = b"robot"
    assert git_blob_digest(data) == hashlib.sha1(
        b"blob 5\0robot"
    ).hexdigest()


@pytest.mark.parametrize("lesson", ("01", "02", "03"))
def test_offline_fallback_keeps_real_ur10e_mechanics(lesson):
    root = ET.fromstring(collision_fallback_xml(lesson))
    source_joints = {joint.get("name") for joint in root.findall(".//joint")}
    source_actuators = {a.get("name") for a in root.findall("./actuator/*")}
    assert set(JOINT_NAMES).issubset(source_joints)
    assert set(ACTUATOR_NAMES).issubset(source_actuators)
    assert len(JOINT_NAMES) == len(ACTUATOR_NAMES) == len(HOME_Q) == 6
    assert all(geom.get("mesh") is None for geom in root.findall(".//geom"))
    if lesson == "01":
        prop = root.find("./worldbody/body[@name='academy_object']")
        assert prop is not None and prop.get("mocap") == "true"
        assert prop.find("./geom[@name='academy_object_visual']") is not None
        assert prop.find("./site[@name='academy_target']") is not None
    else:
        assert root.find("./worldbody/site[@name='academy_target']") is not None
    assert root.find(".//site[@name='attachment_site']") is not None
    obstacle = root.find("./worldbody/geom[@name='academy_obstacle']")
    assert (obstacle is not None) == (lesson == "03")


def test_offline_xml_rejects_unknown_lesson_without_hidden_fake_scene():
    with pytest.raises(ValueError, match="Unknown"):
        collision_fallback_xml("15")


def test_ur10e_asset_and_scene_paths_are_declared():
    assert SCENE_FILES == {
        "01": "academy_reach.xml",
        "02": "academy_vision.xml",
        "03": "academy_plan.xml",
    }
    for lesson, filename in SCENE_FILES.items():
        from physical_ai_lab.ur10e_assets import ROOT
        scene = ET.parse(ROOT / filename).getroot()
        assert scene.find("include").get("file") == "ur10e.xml"
        if lesson == "01":
            prop = scene.find("./worldbody/body[@name='academy_object']")
            assert prop is not None and prop.get("mocap") == "true"
            assert prop.find("./site[@name='academy_target']") is not None
        else:
            assert scene.find("./worldbody/site[@name='academy_target']") is not None
            if lesson == "02":
                truth = scene.find("./worldbody/body[@name='academy_truth_object']")
                sensor = scene.find("./worldbody/body[@name='academy_observed_marker']")
                assert truth is not None and truth.get("mocap") == "true"
                assert sensor is not None and sensor.get("mocap") == "true"
                for body in (truth, sensor):
                    geom = body.find("geom")
                    assert geom is not None
                    assert geom.get("contype") == geom.get("conaffinity") == "0"
        assert (scene.find("./worldbody/geom[@name='academy_obstacle']") is not None) == (lesson == "03")


def test_ur10e_home_joint_angles_are_finite():
    assert np.all(np.isfinite(HOME_Q))
    assert abs(HOME_Q[0] + np.pi / 2) < 1e-6
