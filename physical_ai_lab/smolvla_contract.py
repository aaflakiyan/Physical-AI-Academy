"""Pretrained SmolVLA feature inspection; strict opt-in, no implicit hardware actions.

This module never downloads checkpoints unless the learner explicitly calls
load_policy(). It does not claim unfinetuned base weights control our robot.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class CheckpointMismatch(ValueError):
    pass


def describe_checkpoint_features(features: Mapping[str, Any]) -> dict:
    """Summarise a LeRobot checkpoint's input/output features without guessing."""
    result = {}
    for key, feature in features.items():
        if isinstance(feature, Mapping):
            shape = feature.get('shape')
            typ = feature.get('type')
        else:
            shape = getattr(feature, 'shape', None)
            typ = getattr(feature, 'type', None)
        if shape is None:
            raise CheckpointMismatch(f'{key}: missing feature shape')
        try:
            shape = tuple(int(n) for n in shape)
        except (TypeError, ValueError) as exc:
            raise CheckpointMismatch(f'{key}: malformed shape') from exc
        if any(n <= 0 for n in shape):
            raise CheckpointMismatch(f'{key}: invalid shape')
        result[str(key)] = {'shape': list(shape), 'type': str(typ)}
    return result


def validate_checkpoint_mapping(feature_summary: dict, *, state_key: str,
                                action_key: str, image_key: str) -> dict:
    """Only accept demonstrably matching 2-joint output/state and RGB camera tensors.

    This is necessary but NOT sufficient for checkpoint compatibility: action
    semantics, image preprocessing, robot embodiment and normalisation must
    independently match the finetuning dataset.
    """
    if len({state_key, action_key, image_key}) != 3:
        raise CheckpointMismatch('feature mappings must be distinct')
    missing = {state_key, action_key, image_key} - set(feature_summary)
    if missing:
        raise CheckpointMismatch(f'missing features: {sorted(missing)}')
    state = feature_summary[state_key]['shape']
    action = feature_summary[action_key]['shape']
    image = feature_summary[image_key]['shape']
    if state != [2]:
        raise CheckpointMismatch(f'expected 2-joint state, got {state}')
    if action != [2] and not (len(action) == 2 and action[-1] == 2):
        raise CheckpointMismatch(f'expected 2-joint action, got {action}')
    if len(image) != 3 or image[0] != 3:
        raise CheckpointMismatch(f'expected CHW RGB image, got {image}')
    return {'shape_compatible': True, 'semantics_verified': False,
            'executable': False, 'reason': 'Robot/action semantics and normalisation require dataset evidence'}


def load_policy(checkpoint_id: str, *, device: str = 'cpu'):
    """Explicit optional heavyweight inference, from official LeRobot API.

    Merely loading a checkpoint cannot establish action compatibility.
    No policy actions are executed by this function.
    """
    if not isinstance(checkpoint_id, str) or not checkpoint_id.strip():
        raise ValueError('checkpoint_id must be nonempty')
    if device not in {'cpu', 'cuda', 'mps'}:
        raise ValueError('device must be cpu, cuda or mps')
    try:
        from lerobot.policies.smolvla.modeling_smolvla import SmolVLAPolicy  # type: ignore
    except ImportError as exc:
        raise RuntimeError('Install a compatible LeRobot version separately; see official instructions') from exc
    policy = SmolVLAPolicy.from_pretrained(checkpoint_id).to(device).eval()
    return policy
