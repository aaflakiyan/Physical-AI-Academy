# Lab 15 — XR/VR teleoperation: from tracked hand pose to robot motion

[← Lab 14](LESSON_14.md) · **[All 15 labs](WHAT_NEXT.md)** · [Shared-autonomy capstone](SHARED_AUTONOMY_CAPSTONE.md)

> **Fast path:** XR/VR pose retargeting. Run `physical-ai-xr --out results/xr_lab15.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** XR frame/velocity validation and reanchoring before robot action. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**50–75 minutes · prerequisites:** Labs 08, 10 and 14.

![XR tracking to MuJoCo retargeting](../physical_ai_lab/web/xr-retargeting.svg)

## The experiment

Read an XR-controller recording with 3D position `[x,y,z]`, quaternion `[x,y,z,w]`, timestamp, trigger and clutch. Retarget **rightward x → robot x** and **forward −z → robot y** at configurable scale. The quaternion is **validated for finite, near-unit orientation but is not used to command tool orientation**, because the Academy teaching robot has only two planar joints. Convert pose increments into bounded Cartesian velocity and reuse Lab 14's deadman-and-clutch action gate.

This is a genuine **pose-to-MuJoCo robot adapter**, not a native OpenXR runtime or stereo video application. Without a compatible headset and connection, the default input is explicitly synthetic; the Academy does not label its recorded data as a real person's movements.

## First 15-minute experiment

```bash
pip install -e ".[dev]"
physical-ai-xr --out results/xr_lab15.json
pytest -q tests/test_xr_bridge.py tests/test_xr_bridge_mujoco.py
```

Inspect `mapping`, `simulation.trace`, and `source` in the output. During clutch, the robot must hold. On clutch release, the adapter re-anchors to prevent a discontinuous movement. A malformed quaternion, non-monotonic timestamp or excessive input speed must be rejected.

## Bring your own pose recording

```json
[
  {"schema":"academy.xr_pose.v1","time_s":0.0,"position_xyz_m":[0,1,0],"orientation_xyzw":[0,0,0,1],"trigger":false,"clutch":false},
  {"schema":"academy.xr_pose.v1","time_s":0.05,"position_xyz_m":[0.001,1,-0.001],"orientation_xyzw":[0,0,0,1],"trigger":true,"clutch":false}
]
```

Save this as `recorded_xr.json`, and run:

```bash
physical-ai-xr --input recorded_xr.json --scale 0.7 --out results/recorded_xr_sim.json
```

The sample above is an illustrative schema example, **not genuine headset data**.

## Choose a real XR integration

- [XRoboToolkit](https://xr-robotics.github.io/) and [XR Robotics code](https://github.com/XR-Robotics): OpenXR-oriented cross-platform toolkit and robot applications.
- [Open-TeleVision](https://github.com/OpenTeleVision/TeleVision): immersive stereoscopic robot teleoperation.
- [Unitree XR Teleoperate](https://github.com/unitreerobotics/xr_teleoperate): documented headset/robot combination; only use its exact supported simulation and platform.
- [OpenXR specification](https://registry.khronos.org/OpenXR/): frames, tracked spaces, action inputs and headset-specific runtime requirements.

## The important engineering challenges

Add a real OpenXR capture app that exports **time-synchronised poses**, define headset-to-robot extrinsics, distinguish head pose from hand/controller pose, and verify hand/joystick handedness. Then test measured end-to-end delay, jitter, clutch continuity, reach limits, singularities, and operator stop responsiveness. Stereo feedback and haptic force return must be implemented and measured separately.

**Boundary:** this lab has validated pose schemas and a simulator retargeting bridge. It does not contain a live headset session, native VR rendering, or force feedback.

In `/lab15`, vary the translation scale or inject an invalid quaternion. The invalid recording is rejected before replay. Re-enabling the trigger reanchors the pose just as clutch release does. In the integrated capstone, an exhausted recording enters a deadman-off hold during the remainder of the override phase rather than cycling the old samples. This is offline simulation; calibrated live device timestamps, refresh watchdog and independent hardware commissioning remain pending.

**Optional laboratory hardware studio (in development):** [dual UR16e, two Phantom Touch devices, Pimax VR and ROS 2](HARDWARE_STUDIO.md). Read-only pose capture and offline planar replay are the first implementation; dual-arm physics, live XR and physical commissioning remain separate pending gates.
