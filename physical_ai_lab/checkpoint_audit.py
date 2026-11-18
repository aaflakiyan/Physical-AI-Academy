"""Offline metadata compatibility audit for the selected LeRobot SmolVLA checkpoint.

Does not download weights, run inference, modify robot state or certify semantics.
Use --config to inspect a user-supplied checkpoint config.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Mapping

class CheckpointAuditError(ValueError):
    pass

# Metadata transcribed from official published smolvla_libero config.json.
# This fixture is intentionally descriptive, not a downloaded or pinned checkpoint.
PUBLISHED_METADATA = {
    "type": "smolvla",
    "input_features": {
        "observation.state": {"type": "STATE", "shape": [8]},
        "observation.images.camera1": {"type": "VISUAL", "shape": [3, 256, 256]},
        "observation.images.camera2": {"type": "VISUAL", "shape": [3, 256, 256]},
    },
    "output_features": {"action": {"type": "ACTION", "shape": [7]}},
    "chunk_size": 50,
    "n_action_steps": 50,
    "normalization_mapping": {"STATE": "MEAN_STD", "ACTION": "MEAN_STD", "VISUAL": "IDENTITY"},
}
# LIBERO is an intended evaluation environment, not a verified robot action binding.
PROFILES = {
    "libero": {"state_dim": 8, "action_dim": 7, "image_keys": ("camera1", "camera2")},
    "academy": {"state_dim": 2, "action_dim": 2, "image_keys": ("top",)},
}

def _shape(feature: object, label: str) -> list[int]:
    if not isinstance(feature, Mapping) or not isinstance(feature.get("shape"), list):
        raise CheckpointAuditError(f"{label}: missing shape")
    dims = feature["shape"]
    if not dims or any(type(v) is not int or v <= 0 for v in dims):
        raise CheckpointAuditError(f"{label}: invalid shape")
    return dims

def audit(config: Mapping, profile: str = "libero") -> dict:
    if not isinstance(config, Mapping):
        raise CheckpointAuditError("config must be an object")
    if profile not in PROFILES:
        raise CheckpointAuditError("unknown robot profile")
    p = PROFILES[profile]
    inputs = config.get("input_features")
    outputs = config.get("output_features")
    if not isinstance(inputs, Mapping) or not isinstance(outputs, Mapping):
        raise CheckpointAuditError("checkpoint features missing")
    state = _shape(inputs.get("observation.state"), "observation.state")
    action = _shape(outputs.get("action"), "action")
    cameras = {k.removeprefix("observation.images."): _shape(v, k) for k, v in inputs.items()
               if isinstance(k, str) and k.startswith("observation.images.")}
    problems = []
    if state != [p["state_dim"]]:
        problems.append(f"state dimension: checkpoint {state}, profile [{p['state_dim']}]")
    if action != [p["action_dim"]]:
        problems.append(f"action dimension: checkpoint {action}, profile [{p['action_dim']}]")
    for name in p["image_keys"]:
        if name not in cameras:
            problems.append(f"required camera missing: {name}")
        elif len(cameras[name]) != 3 or cameras[name][0] != 3:
            problems.append(f"camera {name} must have CHW RGB shape")
    # Extra required checkpoint cameras must not silently disappear.
    for name in cameras:
        if name not in p["image_keys"]:
            problems.append(f"checkpoint camera not available in profile: {name}")
    if config.get("type") != "smolvla":
        problems.append("not a SmolVLA config")
    if config.get("normalization_mapping", {}).get("ACTION") != "MEAN_STD":
        problems.append("action normalisation differs from selected checkpoint")
    if config.get("chunk_size") != 50:
        problems.append("chunk size differs from selected checkpoint")
    return {
        "profile": profile,
        "checkpoint_type": config.get("type"),
        "state_shape": state,
        "action_shape": action,
        "camera_shapes": cameras,
        "shape_compatible": not problems,
        "problems": problems,
        "semantics_verified": False,
        "checkpoint_weights_loaded": False,
        "execution_verified": False,
        "next_gate": "Pin real checkpoint/config and validate actual LIBERO actions and rendered observations",
    }

def main() -> None:
    parser = argparse.ArgumentParser(description="Offline SmolVLA feature audit; no inference")
    parser.add_argument("--profile", choices=tuple(PROFILES), default="libero")
    parser.add_argument("--config", type=Path, help="Optional local config.json to inspect")
    args = parser.parse_args()
    config = PUBLISHED_METADATA
    if args.config:
        if not args.config.is_file() or args.config.stat().st_size > 1_000_000:
            parser.error("config file missing or exceeds 1MB")
        try:
            config = json.loads(args.config.read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        except (ValueError, UnicodeError) as exc:
            parser.error(f"invalid JSON config: {exc}")
    try:
        result = audit(config, args.profile)
    except (CheckpointAuditError, AttributeError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    if not result["shape_compatible"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
