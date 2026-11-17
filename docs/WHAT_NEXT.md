# Curriculum delivery status and next engineering milestones

## Available runnable lessons

- **Lab 01 — Reaching:** a planar MuJoCo robot and damped least-squares feedback controller, interactive UI and benchmark.
- **Lab 02 — Perception:** synthetic RGB camera pixels (not MuJoCo optical rendering), segmentation, calibration/occlusion perturbations, interactive UI and benchmark.
- **Lab 03 — Planning:** real MuJoCo obstacle geometry, analytical link-distance collision checks, two-branch IK, deterministic joint-space A*, unsafe direct-path comparator, browser UI and headless benchmark.
- **Lab 04 — Imitation:** seeded DLS-teacher demonstration generation, weighted nearest-neighbour policy, held-out action evaluation, browser inference comparison and physics rollout benchmark.

Each entry is a teaching baseline, not evidence of robustness or real-robot safety. See [validation](VALIDATION.md) for the executed tests and any skipped physics checks.

## Next complete implementation: Lab 05 — physical grasping and pick-and-place

Extend the planar reacher to an actuated parallel-jaw gripper with a **free, collidable object** and force/contact measurement in MuJoCo. The object must be grasped and lifted by *physics*, not by teleporting or fixing it to a site. Acceptance gates: persistent stable grasp, measured object elevation above the table, no grasp when the gripper misses, repeatable grasp success statistics, and a separately saved camera render. A real industrial manipulator model can follow once the teaching baseline is reproducible.

## Subsequent roadmap

1. **Lab 06:** dataset collection/replay, timestamp/frame conventions, camera-to-action synchronisation, behaviour-cloning trajectories.
2. **Lab 07:** reinforcement learning, comparing trained policy success against classical/BC baselines with held-out random seeds; no pre-claimed performance.
3. **Lab 08:** robot foundation-model and VLA adapters, with explicit model APIs, licences, action bounds, compatible robot embodiments and reproducible inference.
4. **Lab 09:** world models and model-predictive planning, evaluated against single-step feedback and teacher controllers.
5. **Lab 10:** ROS 2 bridge, simulator-independent task interface and robot-specific adapters; validated per platform before exposing hardware commands.

No claim of universal MuJoCo, Isaac Sim, ROS 2 or VLA integration should be made until the actual adapter and a real working test are merged.
