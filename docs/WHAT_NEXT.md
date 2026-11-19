# Physical AI Academy — current scope and next engineering steps

**Current scope: Labs 01–13 implemented as educational examples.** All include code, a lesson and tests; they are *not* equivalent to production robot systems. Consult [validation](VALIDATION.md), [completion criteria](COMPLETION_CRITERIA.md) and the exact [GitHub Actions runs](https://github.com/aaflakiyan/Physical-AI-Academy/actions) before citing measured results.

## Lesson index

[Lab 01](LESSON_01.md) · [Lab 02](LESSON_02.md) · [Lab 03](LESSON_03.md) · [Lab 04](LESSON_04.md) · [Lab 05](LESSON_05.md) · [Lab 06](LESSON_06.md) · [Lab 07](LESSON_07.md) · [Lab 08](LESSON_08.md) · [Lab 09](LESSON_09.md) · [Lab 10](LESSON_10.md) · [Lab 11](LESSON_11.md) · [Lab 12](LESSON_12.md) · [Lab 13](LESSON_13.md)

## Working educational foundations

| Labs | Implemented | Important boundary |
| --- | --- | --- |
| 01–03 | Two-joint feedback control, synthetic target perception, collision-aware planning | Simplified 2D arm, not industrial robot manipulation |
| 04–06 | Imitation learning, contact-grasp teaching fixture, trajectory recording/replay | Not a 6-DOF policy or camera-synchronised manipulator |
| 07–09 | MuJoCo tabular RL, strict action gateway, trained Q-policy over local HTTP | Not pretrained VLA |
| 10 | Two-joint camera-compatible MuJoCo fixture and action validation | Real RGB rendering optional; not pretrained VLA embodiment |
| [11](LESSON_11.md) | Learned numerical state dynamics and receding-horizon MPC | Not image/video-generating world-action model |
| [12](LESSON_12.md) | Rule-based task decomposition with measured MuJoCo stages | Not an LLM or trained reasoning VLA |
| [13](LESSON_13.md) | Moving-target tracking with predictive/reactive controllers and three sector presets | Kinematic target, no physical conveyor, grasping or deployed industrial integration |

See [five industry pathways](INDUSTRY_PATHWAYS.md) for manufacturing, recycling, healthcare logistics, agriculture and construction. The first three share a small working MuJoCo tracking example. Agriculture and construction are proposed future exercises.

## Next experimental milestone

**Lab 15 (graphics-opt-in, unverified):** [actual rendered camera and pixel-derived pickup](LESSON_15.md) is now implemented as a selectable experiment. Validate real camera and full contact results with EGL/graphics support before claiming that RGB-guided manipulation works. The basic colour segmentation and calibration are testable without the renderer.

## Engineering priorities

1. Run a real pretrained SmolVLA checkpoint in a genuinely compatible LIBERO simulation with its original observations, action modes and normalisation; save task-level results and failures.
2. Run an actual reasoning VLA (e.g. G0.5) against its supported robot and compare task outcomes with a non-reasoning baseline.
3. Run an actual world-action model (DreamZero or Cosmos Policy) to generate future images/video and actions; measure both prediction quality and downstream task performance.
4. Build a fully connected vision-to-contact pick-and-place benchmark on moving physical objects, with calibrated RGB-D, force/contact, failures and timing. Lab 13 alone is not this benchmark.
5. Test ROS 2 or Isaac Sim adapters in their real platforms; make clear which operating systems, simulators and robots were tested.
6. Expand food/agriculture, construction, industrial disassembly and mobile healthcare logistics exercises on distinct real task dynamics rather than changing a label on one robot.
7. Improve browser end-to-end regression, capture genuine simulator video/screenshot artifacts and audit release versions, model links, licences, compute requirements and learning checkpoints.

Never advertise universal interoperability, clinically safe autonomous operation or pretrained-model performance without corresponding experiments.
