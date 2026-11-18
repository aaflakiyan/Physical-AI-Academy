"""Offline compatibility checks for the planned actual pretrained checkpoint task."""
import copy
import pytest
from physical_ai_lab.checkpoint_audit import PUBLISHED_METADATA, audit, CheckpointAuditError

def test_libero_metadata_shapes_match_but_never_claim_execution():
    result = audit(PUBLISHED_METADATA, "libero")
    assert result["shape_compatible"] is True
    assert result["execution_verified"] is False
    assert result["semantics_verified"] is False
    assert result["checkpoint_weights_loaded"] is False

def test_academy_joint_arm_is_explicitly_rejected():
    result = audit(PUBLISHED_METADATA, "academy")
    assert not result["shape_compatible"]
    assert any("action dimension" in p for p in result["problems"])
    assert any("state dimension" in p for p in result["problems"])

def test_missing_camera_cannot_be_silently_ignored():
    conf = copy.deepcopy(PUBLISHED_METADATA)
    del conf["input_features"]["observation.images.camera2"]
    assert not audit(conf)["shape_compatible"]

def test_wrong_action_normalisation_is_rejected():
    conf = copy.deepcopy(PUBLISHED_METADATA)
    conf["normalization_mapping"]["ACTION"] = "MIN_MAX"
    assert not audit(conf)["shape_compatible"]

def test_wrong_action_chunk_is_rejected():
    conf = copy.deepcopy(PUBLISHED_METADATA)
    conf["chunk_size"] = 10
    assert not audit(conf)["shape_compatible"]

def test_malformed_state_shape_fails_closed():
    conf = copy.deepcopy(PUBLISHED_METADATA)
    conf["input_features"]["observation.state"]["shape"] = [True]
    with pytest.raises(CheckpointAuditError):
        audit(conf)
