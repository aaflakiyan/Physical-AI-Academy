# Curriculum delivery status and next engineering milestones

## Available runnable lessons

- **Lab 01 — Reaching:** a planar MuJoCo robot and damped least-squares feedback controller, interactive UI and benchmark.
- **Lab 02 — Perception:** synthetic RGB camera pixels (not MuJoCo optical rendering), segmentation, calibration/occlusion perturbations, interactive UI and benchmark.
- **Lab 03 — Planning:** real MuJoCo obstacle geometry, analytical link-distance collision checks, two-branch IK, deterministic joint-space A*, unsafe direct-path comparator, browser UI and headless benchmark.
- **Lab 05 — Contact grasping:** a vertical MuJoCo fixture closes two actuated jaws around a free 85 g block; checks both contact forces and measured elevation, with missed-grasp, open-jaw and no-lift controls.
- **Lab 06 — Data collection and replay:** timestamped world-frame observations and actuator commands with schema validation; command-level replay uses an independently initialised MuJoCo instance.
- **Lab 04 — Imitation:** seeded DLS-teacher demonstration generation, weighted nearest-neighbour policy, held-out action evaluation, browser inference comparison and physics rollout benchmark.

Each entry is a teaching baseline, not evidence of robustness or real-robot safety. See [validation](VALIDATION.md) for the executed tests and any skipped physics checks.

## Next complete implementation: Lab 07 — reinforcement learning

Train a small policy (for a clearly defined observation/action interface) and compare it with a classical scripted baseline on **held-out seeds**. Include experiment configuration, training curves, fixed-step evaluation and failure-rate summaries; no results should be announced before actually running these experiments. A physics-backed grasp policy must not be passed off as an adapter for every industrial gripper.

## Follow-up for Labs 05–06

Extend the negative controls with repeated initial conditions, contact stability over time, and actual RGB/depth image capture and timestamping. Lab 06 currently logs privileged simulator state rather than pixels or RGB-D data. An optional native MuJoCo render must be checked on a host with an OpenGL context.

## Subsequent roadmap

1. **Lab 07:** reinforcement learning and held-out-seed comparisons (not implemented).
2. **Lab 07 extension:** richer contact and trajectory generalisation experiments.
3. **Lab 08 (implemented as contract/gateway):** strict action schema, failure rejection and opt-in local policy server. **No actual pretrained VLA checkpoint is integrated**: see [the adapter pathway](MODEL_INTEGRATIONS.md).
2. **Lab 09:** world models and model-predictive planning, evaluated against single-step feedback and teacher controllers.
3. **Lab 10:** ROS 2 bridge, simulator-independent task interface and robot-specific adapters; validated per platform before exposing hardware commands.

No claim of universal MuJoCo, Isaac Sim, ROS 2 or pretrained-VLA integration should be made until a concrete model + target simulator + benchmark is verified. Next engineering focus: Lab 09 world-model comparison, then Lab 10 ROS 2 bridge; continue improving Lab 08 with a verified checkpoint/embodiment pair.


## Lab 09 — learned policy gateway (implemented)

A Lab 07-trained policy is served via loopback HTTP and executed through the Lab 08 contract in MuJoCo. [Lesson](LESSON_09.md). Pretrained VLA models require a matching robot and observation/action conversion, and remain **unverified**. [Pretrained VLA integration gates](PRETRAINED_VLA_ROADMAP.md).

## Lab 10 — Camera and two-joint embodiment (implemented, pending independent physics CI)

A planar two-joint MuJoCo robot now provides explicit joint state, task text, a named camera, timestamped absolute joint-position commands, and a conservative motion-bound validator. Camera PNG capture uses the full MuJoCo renderer when graphics are available; it is not part of the headless CI gate. [Lesson 10](LESSON_10.md) explains why SmolVLA feature shapes alone do not establish an executable pretrained controller. **Next gate:** a checkpoint fine-tuned on the exact embodiment and observation/action semantics, followed by independently seeded MuJoCo evaluation.
