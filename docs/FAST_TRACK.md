# Physical AI Academy — fast, complete learning route

**Purpose:** Learn the *useful essentials* of building, testing and understanding robot-learning systems without getting stuck in theory or copying unverified demos. Faster learning comes from **deliberate practice and feedback**, not from skipping safety, units, experiments or fundamentals. This syllabus is a guide, not a promise of expertise after a fixed number of hours.

> **Method for every lab:** 5 minutes **see** the system diagram → 10 minutes **understand** the core ideas → 20–30 minutes **run and change** a real experiment → 10 minutes **measure** against a baseline → 5 minutes **explain** a failure without looking at the answer. When you cannot explain the failure, repeat the experiment before moving on.

For your first run, use [Start Here](START_HERE.md). For a genuinely short conceptual pass, use the [90-minute orientation](LEARN_IN_90_MINUTES.md). For instant recall feedback, open `/practice` in the running Academy.

## Which route should you take?

| Route | Appropriate background | What to complete | Suggested study time |
|---|---|---|---|
| **Fast orientation** | Curious reader or technical manager | Read the [mental model](CHEAT_SHEET.md), explore Labs 01, 03, 05, 07, 08; try the [concept checks](PRACTICE_AND_CHECKPOINTS.md) | 2–3 focused hours; conceptual overview only |
| **Practical builder** | Python and basic linear algebra | Do Labs **01–10** in sequence, run each CLI, change one variable and pass the checkpoint | 2–4 study days plus installations/experiments |
| **Research / engineering path** | Robotics, ML, systems engineering | Complete the builder route and Labs 11–15; run the shared-autonomy capstone, then evaluate a compatible real model | Several weeks depending on background |

No route makes a learner proficient in hardware deployment without supervised hardware practice. The Academy uses mostly small teaching fixtures, not 6-DOF production tasks.

## The 15-lab map

| Lab | Key idea in one sentence | Must-do experiment | Evidence to save |
|---|---|---|---|
| [01 — Control](LESSON_01.md) | A feedback loop turns pose error into robot commands | Change gain and compare stable vs unstable-looking motion | Error-vs-time and final tolerance |
| [02 — Perception](LESSON_02.md) | Pixels need a camera model before they become spatial targets | Add occlusion and calibration bias | Detection error and task failure |
| [03 — Planning](LESSON_03.md) | A safe tip trajectory does not imply safe robot-link motion | Compare direct and collision-checked paths | Contact count and target error |
| [04 — Imitation](LESSON_04.md) | Demonstration learning approximates a teacher's mapping | Compare teacher, student, and zero-action baseline | Held-out action and rollout error |
| [05 — Grasping](LESSON_05.md) | Contact and gravity decide whether an object can be lifted | Try successful grasp and missed-object controls | Lift height and left/right contact |
| [06 — Data](LESSON_06.md) | Time-aligned records make actions traceable and replayable | Replay and deliberately corrupt an episode | Replay discrepancy and schema rejection |
| [07 — RL](LESSON_07.md) | Reward can train actions but does not guarantee robust control | Compare trained, random, scripted on held-out seeds | Evaluation success by controller |
| [08 — VLA gateway](LESSON_08.md) | A model prediction is unsafe until units, frame, time and limits are verified | Reject a stale or wrong-unit action, then run MuJoCo | Contract verdict and real-physics trace |
| [09 — Learned policy gateway](LESSON_09.md) | Evaluate a genuine trained policy through validated HTTP actions | Train then evaluate on held-out MuJoCo episodes | Success, errors, seeds and contract evidence |
| [10 — Embodiment and camera](LESSON_10.md) | Robot action semantics must match the model and checkpoint | Inspect incompatible feature shapes and execute bounded joint commands | Real MuJoCo error and feature-audit rejection |
| [11 — Numerical world model](LESSON_11.md) | Learn future-state dynamics and test MPC | Fit held-out MuJoCo transitions and compare controllers | Prediction RMSE and actual task success |
| [12 — Task reasoning](LESSON_12.md) | Precondition checks prevent unjustified task completion | Inspect before sorting, with measured outcomes | Verified predicates and rejected invalid goals |
| [13 — Multi-agent LLM/VLM robotics](LESSON_13.md) | A model proposal needs critic and hard safety approval | Test approved and rejected targets in MuJoCo; optionally serve real models | Grounding, rejected proposals and measured robot outcomes |
| [14 — Teleoperation](LESSON_14.md) | Clutch and deadman preserve operator control authority | Replay Cartesian commands into a bounded robot controller | Held commands, joint state and actual tip motion |
| [15 — XR/VR retargeting](LESSON_15.md) | Frames, timestamps and clutch reanchoring prevent jumps | Replay XR pose recordings and verify safe robot motion | Orientation validation, frame mapping and speed limits |

**Integrated final challenge:** [agent-approved autonomy → human takeover → recovery](SHARED_AUTONOMY_CAPSTONE.md). Use a single persistent MuJoCo state. For actual language/video-world models, follow the separate [Cosmos 3 studio](COSMOS_AND_MODERN_MODELS.md). External pretrained inference and native XR headset operation are not yet verified.

## Four concepts that recur in all labs

1. **State vs observation:** the simulator's complete state is not what a real camera or learned policy sees. Identify exactly what is privileged.
2. **Frame, unit and clock:** a point in a camera frame is not a command in a robot base frame; `mm ≠ m`; a prediction from a previous frame is stale.
3. **Metrics vs visuals:** a smooth animation is not proof of tracking accuracy, collision freedom, stable grasp or generalisation.
4. **Baselines and held-out tests:** compare with a simple controller, retain unseen seeds and include deliberate negative cases.

## A focused study session

In each 50-minute block: (a) draw the input/action/output loop on paper; (b) run the reference command unchanged; (c) predict an outcome before changing one parameter; (d) run the test and inspect raw JSON; (e) write two sentences explaining why prediction and measurement differ. Use a separate notebook for assumptions and failure cases.

## What *not* to skip before using a real model

- Know the robot **actuator meaning** (position setpoint, velocity or torque), limits and operating rate.
- Know how the camera image, state vector, task text and optional history are preprocessed for the checkpoint.
- Know the model **action normalisation**, embodiment, coordinate frame, gripper convention and how action chunks are applied.
- Run strict simulator tests with stale data, wrong units, out-of-range commands, timeout and unexpected termination.
- Keep real hardware disconnected until its separate safety plan and testing are approved.

## Start and verify

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
physical-ai-lab --out results/lab01.json --steps 1200
physical-ai-grasp --out results/lab05.json
physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json
physical-ai-vla --mode compare --episodes 8 --out results/lab08.json
physical-ai-learned --transport http --episodes 8 --out results/lab09.json
physical-ai-embodiment --out results/lab10.json
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Visit `http://localhost:8000/lab08`. Run the new gateway's invalid-command cases. For tutorial links and further study, use [official reading](CURATED_RESOURCES.md). For a one-page review, use [CHEAT_SHEET.md](CHEAT_SHEET.md), then attempt [PRACTICE_AND_CHECKPOINTS.md](PRACTICE_AND_CHECKPOINTS.md) without looking at the solutions.
