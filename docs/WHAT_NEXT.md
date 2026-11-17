# Physical AI Academy — current scope and next engineering steps

**Current scope: Labs 01–10 implemented as educational examples.** Each module has code, a written lesson and tests, but success is task-specific. See [validation evidence](VALIDATION.md) and [GitHub Actions](https://github.com/aaflakiyan/Physical-AI-Academy/actions) for exact tested commits.

| Lab | Implemented educational baseline | Limitation |
| --- | --- | --- |
| [01 — Reaching](LESSON_01.md) | MuJoCo two-joint reaching with feedback control | Not full manipulation |
| [02 — Perception](LESSON_02.md) | Synthetic RGB detection and calibration | Not a MuJoCo camera feed |
| [03 — Planning](LESSON_03.md) | Collision-checked A* and obstacle dynamics | Planar robot, restricted configurations |
| [04 — Imitation](LESSON_04.md) | Teacher demonstrations and nearest-neighbour student | Not a neural foundation model |
| [05 — Grasping](LESSON_05.md) | Free-block contact grasp and negative controls | Simplified gripper fixture |
| [06 — Recording](LESSON_06.md) | Timestamped simulator-state/action replay | No RGB-D time alignment yet |
| [07 — Reinforcement learning](LESSON_07.md) | MuJoCo tabular Q-learning on a rail | No contact manipulation learning |
| [08 — Action gateway](LESSON_08.md) | Frame, unit, freshness and bounds checks | Scripted reference, not pretrained VLA |
| [09 — Learned policy gateway](LESSON_09.md) | Trained Q-policy through local HTTP and MuJoCo | Privileged rail-state observations |
| [10 — Embodiment and camera](LESSON_10.md) | Two-joint actuator contract and optional real MuJoCo RGB capture | Not a compatible pretrained VLA controller |

## Engineering order

1. **Repair and verify CI:** Lab 10's first release was blocked by a Lab 09 CLI mismatch: the workflow used `--transport http`, which the CLI did not accept. The corrected CLI now supports `http` and `direct`; verify all six OS/Python jobs and run Lab 10's actual physics benchmark. Optional OpenGL rendering requires a separate graphics-enabled check.
2. **Select a compatible pretrained model and embodiment:** establish checkpoint ID/revision, supported robot, images, state and language preprocessing, normalisation, action meanings, frequency and licence. See [pretrained VLA gates](PRETRAINED_VLA_ROADMAP.md).
3. **Deliver an evaluated pretrained-model experiment:** fine-tune or obtain compatible weights, execute actions in MuJoCo, compare held-out task success with a classical controller, and report failures and inference latency. This has not been demonstrated.
4. **Broaden learning algorithms:** ACT/diffusion, richer grasping, domain randomisation, world models and predictive control on comparable tasks.
5. **Extend interoperability:** validated ROS 2, Isaac Sim and robot-specific adapters, timestamp alignment and opt-in hardware pathways after safety review.
6. **Improve teaching and release quality:** browser end-to-end testing, genuine camera rendering in CI, progress tracking, accessible visual materials and reproducible experiments.

Do not advertise universal robot compatibility, hardware safety or pretrained VLA task performance without corresponding evidence.
