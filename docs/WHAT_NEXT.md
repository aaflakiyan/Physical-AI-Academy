# Physical AI Academy — your 15-lab lesson index

**Start with [the first-run guide](START_HERE.md)**. The [course poster](../physical_ai_lab/web/academy-roadmap.svg) gives the complete visual route, and [FAST_TRACK](FAST_TRACK.md) shows the experiments and evidence expected at each stage.

## Step 1 — Physics and observation (Labs 01–03)

| Lesson | What you will make | Key prerequisite |
| --- | --- | --- |
| [01 — Feedback control](LESSON_01.md) | A two-joint MuJoCo arm that reaches a target | Python and coordinates |
| [02 — Visual localisation](LESSON_02.md) | A **synthetic** RGB detector and calibrated pixel estimate | Lab 01 |
| [03 — Collision-aware planning](LESSON_03.md) | A* waypoints and measured obstacle avoidance | Labs 01–02 |

## Step 2 — Learning from interaction (Labs 04–07)

| Lesson | What you will make | Key prerequisite |
| --- | --- | --- |
| [04 — Imitation](LESSON_04.md) | Teacher demonstrations and a student policy | Lab 01; datasets |
| [05 — Contact and grasp](LESSON_05.md) | A free MuJoCo block grasped by a teaching gripper | Lab 01; contacts |
| [06 — Robot experience](LESSON_06.md) | Time-stamped state/action data and replay | Lab 01 |
| [07 — Reinforcement learning](LESSON_07.md) | A tabular Q-policy on a 1D rail, compared with random control | Lab 01; reward |

## Step 3 — Connecting models to robots (Labs 08–10)

| Lesson | What you will make | Key prerequisite |
| --- | --- | --- |
| [08 — Action validation](LESSON_08.md) | A policy gateway that rejects invalid robot commands | Labs 01 and 06 |
| [09 — Learned policy over HTTP](LESSON_09.md) | A trained Q-policy served through that gateway | Labs 07 and 08 |
| [10 — Robot embodiment](LESSON_10.md) | Two-joint action contracts and model-feature compatibility checks | Labs 01 and 08 |

## Step 4 — Prediction and decision-making (Labs 11–13)

| Lesson | What you will make | Key prerequisite |
| --- | --- | --- |
| [11 — Numerical world model](LESSON_11.md) | A learned state-transition model used by MPC | Labs 01 and 07 |
| [12 — Task reasoning](LESSON_12.md) | Inspect-before-sort rules, with measured postconditions | Labs 01 and 08 |
| [13 — Multi-agent LLM/VLM robotics](LESSON_13.md) | Planner → critic → safety gate → MuJoCo; optional real LLM/VLM endpoint | Labs 08, 10 and 12 |

The Lab 11 model predicts numerical states, **not Cosmos-generated future video**. The default Lab 13 planner is deterministic; actual pretrained LLM/VLM inference is optional and requires its own evidence.

## Step 5 — Human control and XR (Labs 14–15)

| Lesson | What you will make | Key prerequisite |
| --- | --- | --- |
| [14 — Teleoperation](LESSON_14.md) | Bounded Cartesian commands with deadman and clutch | Labs 01, 08 and 10 |
| [15 — XR/VR retargeting](LESSON_15.md) | A checked 6D controller-pose recording mapped to MuJoCo | Lab 14 |

These are **simulator demonstrations**. A native OpenXR headset, stereo feedback and force-reflecting haptics are not connected by the default lessons.

## Final challenge

**[Shared autonomy: agent approval → human takeover → autonomous recovery](SHARED_AUTONOMY_CAPSTONE.md)**. Keep one continuous simulated robot state across all three phases, log the control authority at each step, and explain any failed recovery.

## Beyond the core

**[Cosmos 3 and modern models](COSMOS_AND_MODERN_MODELS.md)** · **[Model explorer and official sources](MODELS_HANDS_ON.md)** · **[Visual Atlas](../physical_ai_lab/web/visuals.html)** · **[Knowledge checks](PRACTICE_AND_CHECKPOINTS.md)**

Earlier conveyor-oriented labs remain in [archived Lab 13](archive/LEGACY_LESSON_13.md), [archived Lab 14](archive/LEGACY_LESSON_14.md), and [archived Lab 15](archive/LEGACY_LESSON_15.md). They are optional industry exercises, **not** the active end of this course.

## Evidence and accuracy

For every experiment: record its inputs, units, checkpoint/model (if any), seed or scenario, actual measured state, success criterion and one failure case. [Current verification status](COMPLETION_CRITERIA.md) clearly distinguishes implemented teaching code from pretrained models or hardware that still need genuine evaluation.
