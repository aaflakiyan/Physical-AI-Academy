# Lab 14 — Teleoperation, clutch and shared autonomy

[← Lab 13](LESSON_13.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 15 →](LESSON_15.md)

> **Fast path:** Safe human teleoperation. Run `physical-ai-teleop --out results/teleop_lab14.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Recorded clutch/deadman hold and actual simulated tip motion. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**45–65 minutes · prerequisites:** Labs 01, 06, 08 and 10.

![Teleoperation mapping and action safety](../physical_ai_lab/web/teleop-control-loop.svg)

## What you build

An operator supplies bounded **Cartesian velocity** `[vx, vy]` in metres/second. The controller maps it through the Jacobian to a 2-joint robot, limits the incremental joint commands, and passes every command through the existing strict MuJoCo action validator.

Each message contains a monotonic timestamp, a **deadman trigger** and a **clutch** flag. Releasing deadman or holding clutch means holding the current joint target. This is a meaningful simulated control foundation, **not** a connected haptic device, a force-feedback session, leader arm or real robot.

## Run and inspect

```bash
pip install -e ".[dev]"
physical-ai-teleop --out results/teleop_lab14.json
pytest -q tests/test_teleoperation.py tests/test_teleoperation_mujoco.py
```

The command generates an **explicitly synthetic** operator input trace. Pass `--input recording.json` to use your own array of messages with the documented schema. The output records achieved joint angles, end-effector XY, input velocity, active deadman/clutch state and final task error from **real MuJoCo physics**.

## Four fast experiments

1. Move the virtual joystick slowly and identify the Cartesian tip velocity relative to the requested velocity.
2. Hold the clutch while moving the input: the robot should stay still.
3. Release deadman: movement must stop even if an input velocity remains nonzero.
4. Insert a very fast, stale or malformed command: the validator must fail before acting, rather than clipping an obviously broken command without explanation.

## Shared autonomy extension

Use Lab 13's grounded planner to select the *goal*, but let the human retain the deadman and clutch. Compare manual Cartesian commands against an optional DLS reference controller from Lab 10 on identical start/target states. **Do not claim that this currently executes simultaneous learned policy arbitration**; that is an extension task.

## Real teleoperation integrations to study

- [GELLO open-source low-cost leader-follower teleoperation](https://github.com/wuphilipp/gello_software)
- [Open-TeleVision](https://github.com/OpenTeleVision/TeleVision)
- [LeRobot](https://github.com/huggingface/lerobot) for demonstrations, datasets, action policy training
- [XRoboToolkit](https://xr-robotics.github.io/) for cross-device XR command transport
- [ROS 2](https://docs.ros.org/en/rolling/) for transport and robot interfaces

Next: integrate a specific device by recording its original sample timestamps and coordinate frames, then test measured latency, drift, operator clutching and safe stop behaviour. Never assume that Cartesian teleop on a planar fixture proves a 6-DOF haptic system.

The `/lab14` browser includes a deadman-off comparison and a deliberately disconnected sample gap. Offline replay rejects gaps greater than 0.12 s before any action; every accepted sample advances one 0.05 s MuJoCo interval. This is **not** a live wall-clock watchdog or proof of instantaneous physical braking. The input timestamps are relative recording time; the hold controller commands current joint position and physical inertia can still produce residual motion.

**Optional laboratory hardware studio (in development):** [dual UR16e, two Phantom Touch devices, Pimax VR and ROS 2](HARDWARE_STUDIO.md). Read-only pose capture and offline planar replay are the first implementation; dual-arm physics, live XR and physical commissioning remain separate pending gates.
