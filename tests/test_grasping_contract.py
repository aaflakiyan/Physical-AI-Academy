"""Pure checks that run even without the MuJoCo binary package."""
import math
import pytest
from physical_ai_lab.grasping import grasp_success, PROTOCOL, MODEL_PATH


def test_contact_both_jaws_and_physical_elevation_required():
    assert grasp_success((True, True), .090, .029, .12)
    assert not grasp_success((True, False), .090, .029, .12)
    assert not grasp_success((False, True), .090, .029, .12)
    assert not grasp_success((True, True), .029, .029, .12)
    assert not grasp_success((True, True), .090, .029, .00)
    assert not grasp_success((True, True), math.nan, .029, .12)


def test_mjcf_and_protocol_are_part_of_source():
    assert MODEL_PATH.is_file()
    data = MODEL_PATH.read_text()
    assert '<freejoint name="object_free"' in data
    assert '<geom name="left_pad"' in data
    assert '<geom name="right_pad"' in data
    assert '<weld' not in data
    assert tuple(p[0] for p in PROTOCOL) == ('settle', 'close', 'lift', 'hold')
