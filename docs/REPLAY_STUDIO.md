# Replay Studio: understand every contact and robot action

**What it provides:** a browser timeline backed by real MuJoCo state snapshots sampled every 25 physics ticks, including gripper travel and height, free-block position, jaw contacts, elapsed simulation time and the first evidence of a successful lift. It **does not** generate or invent video frames, interpolate between recorded physics states, or use a pretrained model.

![Lab 14 physical event stages](../physical_ai_lab/web/conveyor-stages.svg)

## Run a measured experiment (approximately 15 minutes)

1. Install the Academy with `python -m pip install -e ".[dev]"` and start `python -m uvicorn physical_ai_lab.app:app --port 8000`.
2. Open `http://localhost:8000/replay`, select **Nominal**, and click **Run MuJoCo and record frames**.
3. Move the slider from the force-driven approach through align, close, lift, transfer, lower, release and settle. Each point is a real sampled MuJoCo state, **not an interpolated motion**.
4. Check exactly when the jaw-contact flags turn true and the block rises. Compare the block x coordinate to the carriage x during transfer. Finally inspect the release point and destination tolerance.
5. Repeat with **No grip** and **No transfer**. Explain why a plausible-looking robot movement does not count as successful placement.
6. Download each run's original JSON and use the evidence in your Robot Skill Passport. An honest write-up includes failed trials.

## What to compare

| Event | Recorded field | Meaning |
| --- | --- | --- |
| Free object movement | `object_xyz_m`, `time_s` | State integrated by MuJoCo; no object teleport after reset |
| Contact | `jaw_contacts` | Current physical contacts, evaluated at each physics tick |
| Pickup | `object_ever_lifted`, `max_elevation_m` | Evidence that both jaws contacted and lifted the block |
| Robot response | `gripper_x_m`, `gripper_lift_m` | Actual achieved carriage position rather than command alone |
| Placement | `success`, `final.object_xyz_m` | Independent destination check after release and settling |

## Test the claim

The Lab 14 nominal scenario must reach its destination with verified physical grasp. The two negative controls must fail. The Replay Studio does not claim a camera-based detector, a mechanical conveyor belt, 6-DOF motion, certified robot safety or real pretrained policy inference.

To produce an externally reproducible report, preserve the exact repository revision, MuJoCo dependency and full replay JSON.

## Next engineering challenge

Implement pixel-based object detection using an actual MuJoCo camera frame, delay/noise modelling, and camera-derived closed-loop interception. Compare that to privileged ground-truth control under held-out object initial positions and speeds.
