> **Archived optional industry exercise.** The active Lab 14 now teaches agentic robotics, teleoperation or XR. This file preserves the previous curriculum for reference.

# Lab 14 — Physical moving-object pick, transfer and place

**Build objective:** execute a complete *contact-verified* pick, move and release of a free MuJoCo block, then check its actual final location. This lab develops Lab 13's moving-target tracking towards physically handled objects.

![Six-stage annotated gripper demonstration](../physical_ai_lab/web/conveyor-stages.svg)

## Exactly what is simulated

- A **0.085 kg free-joint block** moves along a horizontal table under an applied horizontal force. MuJoCo integrates its motion and contacts; no object teleporting, weld-to-gripper, or scripted pose assignment occurs **after reset**.
- A fixed teaching gripper has four actuators: horizontal travel, vertical lift, and two independent closing jaws.
- An arrival **measurement** triggers jaw closing when the block reaches the pickup zone. Both contacts and positive elevation are inspected. The carriage then slides the object to the destination, lowers it and opens the jaws.
- A success result needs actual lift during pinch grasp AND a final block position within **55 mm of x = 0.22 m**, at near-table height.
- The infeed is an **external-force velocity approximation**. It is not a rotating conveyor-belt body, camera-derived detection, multi-axis articulated robot, force-sensitive industrial end effector or deployed solution.

![Measured evidence and failure checks](../physical_ai_lab/web/conveyor-evidence.svg)

## 35–60 minute fast track

1. **Predict (5 min):** Does a successful closing command imply pickup? What if one jaw fails to contact?
2. **Run (10 min):** `physical-ai-conveyor --out results/lab14.json`.
3. **Inspect (10 min):** Read `stages`, `jaw_contacts`, `object_ever_lifted`, `object_xyz_m`, `success`, and `failure`. Compare final positions and the first detected lift.
4. **Challenge (10 min):** Compare **nominal**, **no_grip** and **no_transfer**. Every negative control must fail the complete success gate, even when some individual commands are valid.
5. **Investigate (10–25 min):** Change `belt_speed` within the allowed range in `protocol`, verify how arrival and closing timing change, and inspect failures without disabling checks.

## Run it

```bash
python -m pip install -e ".[dev]"
physical-ai-conveyor --out results/lab14.json
python -m pytest -q tests/test_conveyor_transfer.py tests/test_conveyor_transfer_mujoco.py
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Then visit **/lab14** to compare measured outcomes visually. The browser displays the state from real MuJoCo rollouts, rather than fabricating 3D camera frames.

## What makes the physics meaningful?

The object has its own free joint; the simulator computes gravity, friction and jaw contacts. Infeed applies a bounded external force to the body's centre of mass (MuJoCo documents `mjData.xfrc_applied` for this purpose). During the gripper phases, this force is disabled. The released object is allowed to settle on the table. The robot's position servos are not a substitute for an actual achieved object pose.

The success check intentionally has distinct preconditions:
- **Grasp evidence:** the object rises at least 55 mm above its starting height while both jaws contact it.
- **Place evidence:** after release and settling, its x position lies within ±55 mm of the target and its centre is close to the tabletop.
- **Negative controls:** no closing jaw or no horizontal transfer must never be marked successful.

These checks are deliberately more stringent than checking gripper commands, although they remain simpler than production force/contact and safety verification.

## Try to break it

- Increase infeed velocity: does the moving object overshoot the gripper before jaws close?
- Make the surface less or more slippery: when do contact forces fail to hold the block?
- Reduce gripping force or lift speed: does pickup fail or does transport lose the object?
- Log the last 100 physical steps near release: does the object bounce, slide, or leave the tolerance area?
- Add a camera observation and online target detector, **without** allowing privileged object x position to leak into the controller.

## What to build next

**Lab 15** should connect camera-derived target detection with a true 6-DOF manipulator and moving-body contact, then measure held-out pick-and-place success, latency and failures. Lab 14 provides an auditable mechanical foundation, not a complete vision-guided conveyor cell.

Use the [industry pathways](INDUSTRY_PATHWAYS.md) and [official MuJoCo external-force documentation](https://mujoco.readthedocs.io/en/latest/computation/) for further study.
