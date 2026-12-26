# Optional hardware studio — dual UR16e, Touch and Pimax

**Status (26 December 2026): capture/replay adapter integrated; both synthetic hand streams independently replayed through actual MuJoCo (40 samples each, 13 held decisions per stream). ROS 2 runtime, native device capture, dual UR16e physics and physical commissioning remain pending. Physical commissioning belongs to the laboratory owner.** This is an optional extension to Labs 05, 06, 10, 14 and 15, not a new numbered lab or a prerequisite for the CPU course.

## Target system

| Component | Planned interface | Current boundary |
|---|---|---|
| UR16e A, suction | UR ROS 2 driver + tool-specific IO/vacuum sensor | Actual valve, pressure sensor, payload, TCP and IO assignment unknown |
| UR16e B, two-finger | UR ROS 2 driver + gripper-specific adapter | Actual gripper make, model, stroke, force and driver unknown |
| Two Phantom Touch devices | OpenHaptics-compatible driver, separate stamped pose/button streams | Read-only PoseStamped capture provided; button mapping and force output not integrated |
| Pimax VR | Runtime compatible with exact headset and controller model; OpenXR action/pose capture | Recorded pose interface only; live OpenXR, stereo video and controller mapping pending |
| Simulation | MuJoCo core; dual-cell MuJoCo physics plus ROS 2 mock hardware / URSim to be integrated | Existing planar replay only in this patch; no claim of dual UR16e physics |

Proposed ROS 2 distribution: Jazzy on Ubuntu 24.04. Verify driver/SDK/runtime compatibility before installing; legacy Touch SDKs may require a separate supported host. Do not assume every Pimax model supports the same runtime or tracking features.

## Start with no robot attached

Install the existing Academy in the Python environment used for the simulation. ROS 2 is not needed for offline replay.

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_hardware_capture.py
python integrations/ros2/replay_capture.py --device left --out results/touch-left-fixture.json
python integrations/ros2/replay_capture.py --device right --out results/touch-right-fixture.json
```

The fixture is synthetic, and each hand is replayed into a **separate planar Lab 14 simulation**, not a dual-arm robot. This is not a timing-faithful ROS bag replay: recorded intervals determine velocity, but each simulation decision occupies the existing 20 Hz control period. Neither native hardware nor force output is used.

### Read-only ROS 2 device capture

Use the vendor driver on a supported host. Determine the actual topic names and frame IDs rather than assuming a driver-specific namespace. Source your installed ROS 2 environment and the Academy package in a compatible Python environment, then inspect:

```bash
ros2 topic list -t
ros2 topic info -v /YOUR_LEFT_POSE_TOPIC
ros2 topic info -v /YOUR_RIGHT_POSE_TOPIC
python integrations/ros2/capture_poses.py --left /YOUR_LEFT_POSE_TOPIC --right /YOUR_RIGHT_POSE_TOPIC --seconds 10 --out results/device-capture.json
```

Replace the example topic names. Both topics must publish `geometry_msgs/msg/PoseStamped` with source timestamps, a stable frame ID, position in metres and normalised XYZW quaternion. The recorder never publishes commands and forces all deadman/clutch flags inactive. Missing source timestamps, changing frame IDs, non-monotonic timestamps and invalid quaternions must be fixed at the source; do not fabricate timestamps or silently convert unknown units. A positive sample count is evidence of data receipt only.

Capture original device coordinates; calibrate and explicitly transform them into right/up/back tracking coordinates before any active offline retargeting. The planar example maps X and negative Z only, not orientation. Live hardware controls remain disconnected. For inspection of a captured file, do not manually enable its inactive flags and mistake it for a recorded trigger event.

### Data contract

Each row has schema `academy.dual_pose.v1`, device `left|right`, frame_id, source time_s, position_xyz_m (3), orientation_xyzw (4), deadman and clutch booleans. The source time base is preserved independently per hand; cross-device clock synchronisation is not inferred. Mapped speed is bounded to 0.18 m/s for the planar **simulation**. Input gaps, inactive flags and re-engagement suppress the next command; these are teaching checks, not a certified physical safety system.

## Next steps: dual-arm simulation and mock transport

1. Use the official UR dual-robot-cell example as the basis for two UR16e descriptions. Give each robot a unique joint prefix, namespace and base TF. Begin with ros2_control mock hardware, then URSim and an independently verified dual-arm MuJoCo scene. Mock hardware mirrors commands and is not contact physics.
2. Configure measured base-to-world transforms, tool TCPs and payloads. Add collision meshes for grippers, table, fixtures and shared workspace. For suction simulation, explicitly distinguish an approximate contact/attachment model from measured vacuum behaviour.
3. Use the same device-neutral pose and command contracts for joystick, Touch and OpenXR sources. Add independent hardware-enable and safety supervision, input ownership, watchdog, timestamps and calibrated mappings. Validate two-arm collisions and loss of either device in simulation.
4. Implement tool-specific commands and feedback, replayable recordings and a simulation-only force-feedback/stereo-view pathway before physical trials. No generic IO or force values are assumed.

## Physical commissioning (owner only)

Before enabling real motion, confirm the robot controller/software versions, driver versions, network addresses, two serial/device identities, gripper make/model and actual IO maps, Pimax model/runtime/controllers, tool mass/centre of gravity/TCP, calibrated bases and safe workspaces. Commission one arm at a time under the facility risk assessment, approved reduced-speed settings, independent E-stop and protective-stop arrangements, then tools, then dual-arm shared workspace. Verify stale/disconnected inputs, clutch/deadman, tracking loss and stop behaviour before enabling any force feedback or autonomous mode. The included recorder cannot actuate robots or haptic devices; live motion/force adapters are still to be implemented and independently validated.

## Official references and candidate drivers

- [UR ROS 2 driver Jazzy startup](https://docs.universal-robots.com/Universal_Robots_ROS2_Documentation/jazzy/doc/ur_robot_driver/ur_robot_driver/doc/usage/startup.html)
- [UR driver simulation](https://docs.universal-robots.com/Universal_Robots_ROS2_Documentation/doc/ur_robot_driver/ur_robot_driver/doc/usage/simulation.html)
- [UR dual-cell example](https://docs.universal-robots.com/Universal_Robots_ROS2_Documentation/rolling/doc/ur_tutorials/my_dual_robot_cell/doc/start_ur_driver.html) (Rolling reference, check Jazzy compatibility)
- [3D Systems OpenHaptics](https://www.3dsystems.com/haptics-devices/openhaptics)
- [Geomagic Touch ROS 2 community driver](https://github.com/tstoyanov/Geomagic_Touch_ROS2) (verify specific device and distribution; not a verified dual-device integration)
- [Pimax Crystal OpenXR guidance](https://support.pimax.com/en/support/solutions/articles/60000907379-how-to-run-openxr-on-the-pimax-crystal) (model-specific example, not a compatibility claim for the owner's unspecified headset)
- [OpenXR specification](https://registry.khronos.org/OpenXR/)

Simulation release acceptance and physical commissioning must be reported separately. This patch does not satisfy the dual-arm, haptic force or live VR acceptance gates.

## Verification record — 20 December 2026

The exact GitHub blobs for `physical_ai_lab/hardware_capture.py` (`2684b5202bef8b1dc67b41193405f04b29fc0d12`) and `tests/test_hardware_capture.py` (`7e90313067d29a772648a6874f5edd1745e06e18`) were copied to an isolated local Python runtime and checked with `git hash-object`. `python -m pytest -q tests/test_hardware_capture.py`: **5 passed in 0.12 s**. This verifies the pure Python capture and mapping contract only. MuJoCo, ROS 2/rclpy and Docker were not installed; native simulation, ROS transport, hardware, browser and force-feedback tests were not executed. The next step is simulation and mock-transport verification, not physical actuation.


## Simulation / physical commissioning matrix

| Pathway | Simulation evidence | Owner commissioning |
|---|---|---|
| Two Touch-compatible pose streams | Independent timestamp/validation tests and separate 40-sample planar replays | Identify device drivers, frames and exact button mapping; no force output |
| ROS 2 capture | Schema/validation tests, read-only capture implementation | Actual Jazzy driver and topics not executed |
| Dual UR16e cell, suction and two-finger tool | Not yet implemented or tested as simultaneous dual-arm physics; existing planar and gripper tasks are separate | Measured base/TCP transforms, limits, gripper/vacuum interface, E-stop, supervised commissioning |
| Pimax / OpenXR | Synthetic 6D pose to planar replay in Lab 15; no native headset/stereo | Identify exact headset/runtime, calibrated frame/session, trigger and clutch mapping |

Physical command and force publishing stay disabled. The 15-lab CPU course does not require these extensions. A captured timestamp is not evidence of bounded live latency or collision-safe physical operation.
