# How the robot and MuJoCo scenes develop through the course

**The course is progressive, but it does not pretend one two-joint arm can perform every task.** The first three experiments reuse the same planar arm geometry, adding perception and then an obstacle/planner. Subsequent labs reuse compatible action and evaluation ideas while changing embodiments when justified by physics.

| Lab | Actual MuJoCo embodiment / scene | What the learner adds |
| --- | --- | --- |
| 01 Feedback control | `planar_arm.xml`, two-joint planar arm | Jacobian/DLS control of a visible target marker; physics-derived tip error |
| 02 Perception | **Same** `planar_arm.xml` | Synthetic RGB target estimation; the underlying physics is the Lab 01 arm |
| 03 Planning | `planar_obstacle_arm.xml` (**same arm geometry plus obstacle**) | Collision-checked joint-space plan, waypoint tracking and clearance |
| 04 Imitation | `planar_arm.xml` | Teacher demonstrations, learned student, MuJoCo rollout |
| 05 Grasping | **Different gripper**: `parallel_gripper.xml` | Physical contacts, friction and lifting an independently moving free block |
| 06 Dataset and replay | **Same gripper** as Lab 05 | Time-stamped action recording and independent MuJoCo replay |
| 07 Reinforcement learning | **Different rail**: `rl_slider.xml` | Tabular actions, rewards and held-out MuJoCo evaluation |
| 08 Robot action contracts | Rail experiment | Action validity, units, frames and timing |
| 09 Learned gateway | Rail experiment with HTTP | Trained policy, validated requests and real simulated evaluation |
| 10 Embodiment | `planar_arm.xml` | Embodiment and camera/action compatibility |
| 11 Numerical world model | Rail experiment | Fit state transitions and compare MPC; not generative video |
| 12 Task reasoning | Rail experiment | Handwritten inspect/sort preconditions and postconditions |
| 13 Multi-agent robotics | Two-joint reaching embodiment | Planner, critic and safety gate; fixture by default, optional external endpoint |
| 14 Teleoperation | Two-joint reaching embodiment | Recorded/synthetic Cartesian commands, clutch and deadman |
| 15 XR/VR retargeting | Two-joint reaching embodiment | Recorded/synthetic 6D poses, frame mapping and bounded actuation |

The [shared-autonomy capstone](SHARED_AUTONOMY_CAPSTONE.md) connects the final modes using **one persistent MuJoCo state**. The archived conveyor scenes are optional and are not Labs 13–15.

## Live 3D viewer attached to Labs 01–03

The web exercises now offer an optional **official MuJoCo Studio WebViewer**. Click **Start live 3D** in Lab 01, 02 or 03, then open its link on port 8080. The Studio window receives the **same MuJoCo model and data** used by that lesson's Python controls; it is **not** a second independently running robot. Site positions are republished when the target changes. The legacy SVG/canvas diagram remains a teaching schematic.

This integration is for **these three live lab instances**, not all 15 offline experiments. The Studio HTTP/WebSocket port has no built-in authentication and must not be published. For supported Windows Smart App Control, Docker Desktop, WSL2 and Codespaces options, see [real 3D setup](RUN_WITH_3D.md). Browser WebGL rendering still requires separate user verification.

## Try the first three scenes on your own machine

Follow [Start Here](START_HERE.md) to clone, create the Python environment, install MuJoCo and run the diagnostic:

```bash
physical-ai-doctor --json
physical-ai-demo --list
physical-ai-demo --scene reach --steps 1200
physical-ai-demo --scene vision --steps 1200
physical-ai-demo --scene plan --steps 1800
```

The demos use the actual Academy lab classes, not separate fake motions. Each advances real MuJoCo physics and writes a report; they do **not** replace each lab's complete evaluation. The viewer is optional: install `python -m pip install -e ".[render]"` and run `physical-ai-demo --scene reach --viewer` on a graphics-capable desktop (macOS: `mjpython -m physical_ai_lab.demo --scene reach --viewer`). The browser's 2D illustration is a **different simulation session**, not a live feed from that 3D viewer.

## What is still to be unified

The long-term goal is a common `reset / observe / act / measure` contract with explicit units, frames, timestamps, actuator limits, seeds and result metrics across all scenes. **The Academy does not yet have one universal simulator interface or arbitrary-robot VLA support.** Existing validated specialist labs should be retained while these interfaces are improved.

### Read more (optional)

- [MuJoCo MJCF modelling](https://mujoco.readthedocs.io/en/4.0.1/XMLreference.html)
- [MuJoCo Python API](https://mujoco.readthedocs.io/en/4.0.1/python.html)
