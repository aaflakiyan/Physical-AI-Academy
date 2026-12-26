"""Optional read-only dual-device capture contract. No robot/force output."""
from __future__ import annotations
import math
from copy import deepcopy

SCHEMA = "academy.dual_pose.v1"
DEVICES = ("left", "right")
MAX_SAMPLES = 20000

def _number(x):
    return type(x) in (int, float) and math.isfinite(x)

def validate_sample(sample, *, previous=None):
    if not isinstance(sample, dict) or set(sample) != {
        "schema", "device", "frame_id", "time_s", "position_xyz_m",
        "orientation_xyzw", "deadman", "clutch"
    }:
        raise ValueError("Pose fields must match the dual-device contract")
    if sample["schema"] != SCHEMA or sample["device"] not in DEVICES:
        raise ValueError("Unknown schema or device")
    if not isinstance(sample["frame_id"], str) or not sample["frame_id"].strip():
        raise ValueError("Missing tracking frame")
    if type(sample["deadman"]) is not bool or type(sample["clutch"]) is not bool:
        raise ValueError("Control flags must be booleans")
    t = sample["time_s"]
    if not _number(t) or t < 0:
        raise ValueError("Invalid source timestamp")
    for key, size in (("position_xyz_m", 3), ("orientation_xyzw", 4)):
        v = sample[key]
        if not isinstance(v, list) or len(v) != size or not all(_number(x) for x in v):
            raise ValueError("Invalid " + key)
    q = sample["orientation_xyzw"]
    if not .98 <= math.sqrt(sum(x*x for x in q)) <= 1.02:
        raise ValueError("Quaternion must be normalised")
    if previous is not None:
        if sample["device"] != previous["device"] or sample["frame_id"] != previous["frame_id"]:
            raise ValueError("Tracking frame changed; start a new capture")
        if t <= previous["time_s"]:
            raise ValueError("Non-monotonic device timestamp")
    return deepcopy(sample)

class Capture:
    """Preserve source timestamps independently for each hand."""
    def __init__(self):
        self.rows = []
        self.last = {}
    def append(self, sample):
        if len(self.rows) >= MAX_SAMPLES:
            raise ValueError("Capture limit reached")
        key = sample.get("device") if isinstance(sample, dict) else None
        if key not in DEVICES:
            raise ValueError("Unknown device")
        row = validate_sample(sample, previous=self.last.get(key))
        self.last[key] = row
        self.rows.append(row)
    def report(self):
        return {"schema": SCHEMA, "rows": deepcopy(self.rows),
                "counts": {d: sum(r["device"] == d for r in self.rows) for d in DEVICES},
                "robot_commands_sent": False, "force_commands_sent": False}

def simulation_commands(rows, *, device, scale=.3, max_gap_s=.12):
    """Map one recording into existing planar Lab 14 commands; not 6D control.

    Tracking coordinates must first be expressed as right/up/forward(-z).
    Gaps and deadman/clutch transitions suppress the next command.
    """
    if device not in DEVICES or not _number(scale) or not .1 <= scale <= 1:
        raise ValueError("Invalid device or translation scale")
    if not _number(max_gap_s) or not .05 <= max_gap_s <= .2:
        raise ValueError("Invalid maximum sample gap")
    capture = Capture()
    for row in rows:
        capture.append(row)
    selected = [r for r in capture.rows if r["device"] == device]
    if not 2 <= len(selected) <= 500:
        raise ValueError("Select a recording of 2–500 samples per device")
    origin = selected[0]["time_s"]
    commands = []
    previous = None
    for row in selected:
        t = row["time_s"]
        active = row["deadman"] and not row["clutch"]
        vx = vy = 0.
        if previous is not None:
            dt = t - previous["time_s"]
            active = active and previous["deadman"] and not previous["clutch"] and .005 <= dt <= max_gap_s
            if active:
                a, b = row["position_xyz_m"], previous["position_xyz_m"]
                vx, vy = scale*(a[0]-b[0])/dt, -scale*(a[2]-b[2])/dt
                if math.hypot(vx, vy) > .18 + 1e-9:
                    raise ValueError("Mapped speed exceeds planar simulation limit")
        else:
            active = False
        commands.append({"schema": "academy.teleop_command.v1", "time_s": t-origin,
                         "velocity_xy_m_s": [vx,vy], "deadman": bool(active),
                         "clutch": row["clutch"]})
        previous = row
    return commands

def replay_capture(recording, *, device, scale=.3):
    """Explicitly separate single-hand planar simulation from a dual-arm cell."""
    from .teleoperation import replay
    return replay(simulation_commands(recording["rows"], device=device, scale=scale))
