> **Archived optional industry exercise.** The active Lab 13 now teaches agentic robotics, teleoperation or XR. This file preserves the previous curriculum for reference.

# Lab 13 — Moving-target robot tracking across industries

**Learning objective:** run an actual two-joint MuJoCo arm against a moving target marker, compare reactive and constant-velocity feed-forward tracking, inspect errors, and identify what extra components are required before industrial deployment.

**This is not pick-and-place.** The moving site is a kinematic target marker, not a simulated belt-driven free object. No grasping, camera detection, object sorting, medical monitoring, hospital delivery, ROS industrial controller or safety certification is implemented in this lab.

## Start in 30–50 minutes

1. **5 min — Predict.** The part is moving right. Should the arm aim at the last observed target position, or a short distance ahead? Under what latency could each strategy fail?
2. **10 min — Run.** Use the command below; it moves the arm using genuine MuJoCo actuators and compares the reactive and feed-forward controllers over the *same* target trajectory.
3. **10 min — Inspect.** Graph tip and target XY coordinates against time. Compare mean tail tracking error and final error, not only a visual impression.
4. **10 min — Change one thing.** Increase `--speed-scale` from 1 to 1.5, rerun, and explain how controller lag changes. Check whether a 0.35-second velocity lead helps or hurts.
5. **10 min — Transfer.** Choose one industry preset and list missing hardware/sensor evidence, safety boundaries, and a meaningful success criterion.

```bash
python -m pip install -e '.[dev]'
physical-ai-industry --industry manufacturing --steps 120 --speed-scale 1 --lead-s 0.35 --out results/lab13.json
physical-ai-industry --industry recycling --steps 120 --out results/lab13-recycling.json
physical-ai-industry --industry healthcare_logistics --steps 120 --out results/lab13-healthcare.json
python -m pytest -q tests/test_industry_tracking.py tests/test_industry_tracking_mujoco.py
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open `http://localhost:8000/industries` or the experiment itself at `/lab13`.

## How the demo actually works

- The MuJoCo fixture is the existing 2-DOF planar arm from Lab 10, controlled by position servos. The target marker moves by a **kinematic, known constant velocity**, rather than by force/contact with a physical conveyor.
- Target location is known from simulation ground truth; **no camera inference or detector** is connected.
- Reactive feedback uses the target's **current** location. Predictive feed-forward adds `velocity_m_s × lead_seconds` before passing the goal to the same damped-least-squares controller.
- Every command is an absolute joint-position setpoint in radians and goes through the Lab 10 action validator. The command update is limited to 0.065 radians per 50 ms.
- Each rollout saves the complete time-stamped tip/target trajectory, final error, and average error over its last segment. The two approaches have the same simulated target motion.

**Pass criterion for the exercise:** reproduce both methods, inspect genuine physics-derived errors, identify at least one failure mode and document the limitations. Predictive control need **not** always outperform reactive control; an incorrect speed or delay estimate can make it worse.

## Three industry-flavoured presets

| Application | What is actually simulated | What is not simulated | Next integration |
| --- | --- | --- | --- |
| Manufacturing conveyor | Moving part alignment and tracking | Belt physics, vision detection, grasp/release, cycle-time scheduling | Add encoder, calibrated camera, grasp/contact object and pick timing |
| Recycling and disassembly | Moving component inspection location | Component condition, cutting, safe disassembly, hazard handling | Add object classification, material/BoM evidence, intervention recommendation and contact-based tests |
| Healthcare logistics | Moving tray alignment | Mobile hospital navigation, medicines, patient monitoring, clinical safety | Add map-based transport with fleet scheduler, task verification and separate medical-device risk assessment |

## Real ecosystems and integration tutorials

- [ROS-Industrial](https://rosindustrial.org/) and [source repositories](https://github.com/ros-industrial): standard industrial ROS automation interfaces and relevant control packages. These are **references**, not installed Academy bridges.
- [NVIDIA Isaac Sim documentation](https://docs.isaacsim.omniverse.nvidia.com/latest/): advanced robot simulators, imported assets, sensors, warehouse scenes and ROS 2 integration, for progressing beyond a 2-DOF teaching fixture.
- [Open-RMF](https://www.open-rmf.org/): fleet interoperability, doors/lifts and multi-robot infrastructure. Particularly suitable as a *future* hospital and warehouse logistics extension.
- [MoveIt](https://moveit.picknik.ai/) and [MoveIt 2 source](https://github.com/moveit/moveit2): trajectory planning and kinematic integration.

## Research/engineering extensions

1. Replace perfect target coordinates with a rendered RGB image and detector. Evaluate how pixel error and camera latency affect interception.
2. Use actual conveyor or slider physics and a graspable body, then measure pickup and placement success independently of the tracking error.
3. Add task-level scheduling and robot fault/retry behaviour; compare idle time and throughput.
4. Run the same scenario in Isaac Sim after importing a robot with a verified 6-DOF embodiment and action contract.
5. Report collision clearance, real cycle time, missed targets, and limitations. Do not infer hardware or medical safety from a simulator success rate.
