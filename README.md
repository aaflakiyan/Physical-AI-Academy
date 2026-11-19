# Physical AI Academy

[![Illustrated 15-lab Physical AI Academy roadmap](physical_ai_lab/web/academy-roadmap.svg)](physical_ai_lab/web/academy-roadmap.svg)

**[View the accurate interactive roadmap](physical_ai_lab/web/roadmap.html)** (run the server and open `/roadmap`). Each illustrated card links to the real lesson. This aligned SVG uses the supplied poster as a design reference while correcting lab names and content to match the repository; it does not suggest that advanced model integrations are already verified.

**See it → Play with it → Understand it → Change it → Prove it.**

**Start with the [new AI/XR course sequence](docs/WHAT_NEXT.md), including [Lab 13 agentic LLM/VLM robotics](docs/LESSON_13.md), [Lab 14 teleoperation](docs/LESSON_14.md), [Lab 15 XR/VR](docs/LESSON_15.md), and the [Cosmos 3 advanced studio](docs/COSMOS_AND_MODERN_MODELS.md).** After starting the server, open `/lab11` or `/lab12` to run either experiment interactively. It fits a small model on genuine MuJoCo transitions and tests model-predictive control. For actual reasoning-VLA and world-action foundation-model links, see [G0.5, Fast-ThinkAct, DreamZero and Cosmos Policy](docs/REASONING_AND_WAM.md). These heavyweight pretrained models are **not** executed by the Academy.


A free, project-based introduction to Physical AI. Each lesson connects a visual concept to the corresponding code, a simulated robot and a repeatable experiment. Start with Python + MuJoCo, then progress towards perception, planning, imitation learning, reinforcement learning, VLA models and deployment.

![Physical AI: from goal to real-world action — conceptual course overview](assets/physical-ai-course-overview.png)

![Official MuJoCo simulation project banner — credit Google DeepMind](https://raw.githubusercontent.com/google-deepmind/mujoco/main/banner.png)

*Official MuJoCo project image: Google DeepMind, [`google-deepmind/mujoco`](https://github.com/google-deepmind/mujoco). This is not a screenshot of the Academy's robot.*

![Lab 03 motion planning: actual A* waypoints plotted as a 2D schematic](assets/lab03-planning-preview.png)

*This planning illustration is generated reproducibly from the Academy's own solved path. It is **not** a MuJoCo-rendered camera image. To generate an authentic screenshot from the included MuJoCo scene, follow [the renderer instructions](docs/SCREENSHOTS.md).*

> **Current scope · Labs 01–15:** active core now teaches grounded agentic planning, teleoperation and XR mapping. The earlier industry exercises are archived as optional extensions. Core educational foundations include: physics-driven 2-joint reaching; a **synthetic** RGB camera and pixel segmentation; a collision-checked A* planner tracked in real MuJoCo with a physical obstacle; and offline behaviour cloning from a classical teacher, with an optional MuJoCo teacher-versus-student rollout. Lab 05 performs a real MuJoCo contact grasp of a **free block** using a simple vertical gripper fixture; it is not a 6-DOF arm or a cup grasp. Lab 06 records and replays action/state trajectories. Lab 07 adds a real MuJoCo **one-axis tabular Q-learning** experiment with held-out baselines; it does not learn to grasp. The interfaces are teaching schematics, not native 3D viewers. Labs 11–12 add learned numerical state dynamics with MPC and explicit rule-based task reasoning; neither is a pretrained reasoning VLA or video/action world foundation model. Lab 08 adds a strict action contract and a loopback policy gateway, **not** a pretrained VLA. ROS 2, Isaac Sim, real hardware and production VLA models are planned but not implemented. Check [validation evidence](docs/VALIDATION.md) before relying on claims of full physics test coverage.

## New focus: LLM/VLM agents, teleoperation, XR and Cosmos

**[Lab 13: Agentic LLM/VLM robotics](docs/LESSON_13.md)** — planner, critic, safety gate and actual MuJoCo execution. The deterministic baseline runs without weights; an actual compatible chat-completions provider may be connected for optional pretrained reasoning.

**[Lab 14: Teleoperation](docs/LESSON_14.md)** — Cartesian commands, deadman/clutch and strict joint action validation in MuJoCo.

**[Lab 15: XR/VR retargeting](docs/LESSON_15.md)** — validated tracked-pose recordings, mapping and safe MuJoCo command execution. Native headsets are not claimed connected.

**[Cosmos 3 studio](docs/COSMOS_AND_MODERN_MODELS.md)** — official model/framework/weights and integration pathways, plus their actual resource and compatibility requirements.

**[Human + AI shared-autonomy capstone](docs/SHARED_AUTONOMY_CAPSTONE.md):** ground a robot task, hand control to a synthetic/recorded operator with deadman/clutch, then recover autonomously in one continuous MuJoCo episode. Run `physical-ai-shared-autonomy --out results/shared_autonomy.json` and inspect `/capstone` in the local web app.

The former industry labs remain under [archived extensions](docs/archive/LEGACY_LESSON_13.md) and browser paths `/legacy/lab13`, `/legacy/lab14` and `/legacy/lab15`.

## Archived exercise: real MuJoCo RGB camera and pixel-derived pickup

[Lab 15 illustrated tutorial](docs/LESSON_15.md) adds real-rendered overhead RGB localisation, a calibrated pixel-centroid estimator and optional image-driven pickup in the physical contact fixture. The renderer requires graphics support and `.[render]`; its actual camera-based success **is not yet verified** in CI. This is not a synthetic image fallback or a pretrained VLA. Open `/lab15` for the lesson.

## Replay Studio — inspect actual sampled MuJoCo trajectories

Open `/replay` after starting the server, or export exact physics state samples with `physical-ai-replay --scenario nominal --out results/lab14-replay.json`. Select nominal, no-grip, or no-transfer to run the real contact fixture; scrub the timeline through measured free-body position, gripper travel, height and jaw contacts. Download exact replay JSON, compare negative controls and read the [Replay Studio tutorial](docs/REPLAY_STUDIO.md). The view is a state-derived schematic, **not** a rendered video or fabricated physical trajectory.

## Robot Skill Passport — evidence-first challenges

Open `/passport` after starting the Academy, or run `physical-ai-passport --results-dir results --out results/skill_passport.json`. The [hands-on Passport tutorial](docs/SKILL_PASSPORT.md) checks five benchmark records and negative controls. This is educational evidence checking of self-supplied files, **not** an authenticated certification or proof of real-world deployment.

## Visual Atlas: illustrated concepts and runnable experiments

Open `/visuals` after starting the Academy server. Five detailed, accessible vector diagrams show [robot action validation](physical_ai_lab/web/action-contract.svg), [world-model planning](physical_ai_lab/web/world-model-loop.svg), [robot task reasoning](physical_ai_lab/web/reasoning-flow.svg), [contact pickup and transfer](physical_ai_lab/web/conveyor-stages.svg) and [real measurement gates](physical_ai_lab/web/conveyor-evidence.svg). Each diagram links to an actual executable lab; schematics are **not** presented as simulator screenshots.

## Lab 14 — Physics-based moving-object pickup and placement

**New [fully illustrated Lab 14 tutorial](docs/LESSON_14.md)** with [six-stage physical process diagram](physical_ai_lab/web/conveyor-stages.svg), [success and failure evidence map](physical_ai_lab/web/conveyor-evidence.svg), interactive `/lab14` and contact-based MuJoCo tests. Run `physical-ai-conveyor --out results/lab14.json` after installing `.[dev]`. This uses a force-driven free object and Cartesian teaching gripper; it does not include a genuine rotating belt, vision-based detection or a 6-DOF industrial arm.

## Industry integrations — manufacturing, recycling and healthcare logistics

The new [industry pathways](docs/INDUSTRY_PATHWAYS.md) connect Labs 01–12 to five different application areas, with real external ecosystem links and explicitly marked future integrations. **Lab 13** adds an actual MuJoCo moving-target tracking experiment (`physical-ai-industry --industry manufacturing --out results/lab13.json`). It is **not** a conveyor grasp or deployed industrial robot. Run the Academy server and open `/industries` or `/lab13` to compare reactive and predictive controllers.

## Learn faster — guided study routes

[Course completion checklist](docs/COMPLETION_CRITERIA.md) distinguishes tested educational foundations from the remaining pretrained-model and production-quality milestones.


**Robot reasoning (new):** `physical-ai-reasoning --task inspect_then_sort --episodes 5 --out results/lab12.json`. This verifies a symbolic goal decomposition in MuJoCo; it is not a pretrained reasoning-VLA. [Read Lab 12](docs/LESSON_12.md).


**Check your real experiment evidence:** after Labs 07, 09 and 10, run `physical-ai-assess --results-dir results --out results/learning_feedback.json`. It checks explicit reference thresholds and reports missing or invalid evidence. Passing these gates is not pretrained VLA success or safety certification. [See the practical model guide](docs/MODELS_HANDS_ON.md).


**New: real model explorer at `http://localhost:8000/models`** (available after starting the Academy server) and [hands-on guide with original model weights, datasets and repositories](docs/MODELS_HANDS_ON.md). These links are learning resources; real pretrained-model success has **not** been verified in this repository.


**New optional external model integration:** [actual SmolVLA–LIBERO evaluation walkthrough](docs/EXTERNAL_VLA_EXPERIMENT.md). The `physical-ai-external-vla` launcher checks local checkpoint metadata, previews `lerobot-eval` commands without downloads, and records execution logs. **Pretrained VLA task success has not been measured by this Academy.**


**Start with a [24-question browser knowledge check](http://127.0.0.1:8000/practice), then follow the [90-minute high-yield orientation](docs/LEARN_IN_90_MINUTES.md).** The check runs without a MuJoCo session, gives immediate evidence-based feedback, and proposes one hands-on experiment per lab. It is a diagnostic, not a certificate.


- **Interactive course portal** (`http://127.0.0.1:8000/learn` after starting the local server): ten labs linked by a 5-step learning loop, with the fastest useful starting routes.
- **[Fast Track](docs/FAST_TRACK.md):** accelerated learning routes, prerequisites, concrete experiments and evidence to collect.
- **[One-page cheat sheet](docs/CHEAT_SHEET.md):** essential maths, units, frames, action semantics and common failure modes.
- **[Practical checkpoints + answer key](docs/PRACTICE_AND_CHECKPOINTS.md):** exercises that test reasoning and experiments rather than memorisation.
- **[Curated original resources](docs/CURATED_RESOURCES.md):** official MuJoCo, LeRobot, SmolVLA, OpenVLA, OpenPI and GR00T reading, in a sensible order.

The aim is to be efficient without skipping measurements and failure cases. This is an instructional platform, not a substitute for real-robot training or a safety-verified production SDK.

## Start here: 5-minute quickstart

**Requirements:** Python 3.11–3.13 on Windows, Linux or macOS; internet access to install dependencies. A GPU is not required.

```bash
python -m venv .venv
# On Linux/macOS: source .venv/bin/activate
# On Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'
python -m pytest -q
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/learn** for the guided course, **/** for Lab 01, or **/lab02** through **/lab10** for the subsequent lessons. Try changing the target position, control gain, image occlusion and calibration bias. The browser draws a **schematic** from measurements produced by MuJoCo running on the Python server. This is not a pure static website and requires the backend.

To run a repeatable headless benchmark:

```bash
physical-ai-lab --steps 1200 --out results/benchmark.json
physical-ai-vision --steps 1000 --out results/lab02.json
physical-ai-planning --steps 1800 --out results/lab03.json
physical-ai-imitation --samples 5000 --steps 2000 --out results/lab04.json
physical-ai-grasp --out results/lab05.json
physical-ai-dataset --stride 10 --out results/lab06.json
physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json --checkpoint results/lab07-policy.json
physical-ai-vla --mode compare --episodes 8 --out results/lab08.json
physical-ai-learned --train-episodes 800 --episodes 8 --transport http --out results/lab09.json
physical-ai-embodiment --steps 250 --out results/lab10.json
```

Prefer a cloud setup? Use **Code → Codespaces → New with options** and choose the included **Physical AI Academy** devcontainer. The service forwards port 8000 privately; usage may count towards your GitHub quotas.

## Lab 01 — Reach the cup

| Phase | Student activity | Where |
| --- | --- | --- |
| 1. See | Understand the entire Physical AI loop | Image above + browser concept map |
| 2. Play | Make the arm move towards the cup | Browser controls |
| 3. Predict | Change gain, noise and cup location | What-if lab |
| 4. Explain | Understand feedback and damped least-squares | [Lesson 01](docs/LESSON_01.md) |
| 5. Modify | Change the real controller and run experiments | [`kinematics.py`](physical_ai_lab/kinematics.py) |
| 6. Prove | Run real physics tests and evaluate success | [`tests/`](tests/) + CLI |

## Lab 02 — Turn pixels into action

[Open the Lab 02 tutorial](docs/LESSON_02.md) and launch the new `/lab02` page. It compares pixel-derived target estimates against simulated ground truth; students can introduce image jitter, occlusion or a principal-point calibration error. The detector is a simple threshold and centroid, not an object-recognition model. [Lab 03](docs/LESSON_03.md) is implemented as the next interactive module.

## Lab 03 — Collision-aware planning

[Read Lesson 03](docs/LESSON_03.md) and try `/lab03`. A* searches two-joint configurations and checks the full swept arm against a collidable sphere. Compare it with an intentionally unsafe direct trajectory, including path length, minimum clearance and MuJoCo contacts.

## Lab 04 — Behaviour cloning

[Read Lesson 04](docs/LESSON_04.md) and try `/lab04`. Generate state-action demonstrations from a DLS teacher, train a small k-nearest-neighbour student, evaluate held-out action error and run **independent** teacher/student rollouts in MuJoCo.

## Lab 05 — Grasp a free block with real contact dynamics

[Read Lesson 05](docs/LESSON_05.md) and try `/lab05`. A small vertical fixture has two actuated jaws and a free 85 g block. The experiment measures contact, force and object elevation, with independent **miss**, **open-jaws** and **no-lift** controls. This is real contact in MuJoCo, not an animation that attaches the object. The browser graphic is an explanatory side-view schematic.

## Lab 06 — Record, validate and replay robot trajectories

[Read Lesson 06](docs/LESSON_06.md) and try `/lab06`. Collect actual MuJoCo states and actuator commands with timestamps, units, frame definitions and a versioned schema. Download JSON and replay recorded actions through fresh physics; compare the resulting motion instead of copying saved positions. Sensor synchronisation and learned vision policies are future work.

## Lab 07 — Learn from a reward

[Read Lesson 07](docs/LESSON_07.md) and open `/lab07`. Train Q-learning on a 1-DOF MuJoCo rail task using actual simulator transitions. Plot training success, download the learned policy and evaluate on held-out seeds against random and proportional-controller baselines. It is not the contact-grasping robot of Lab 05 and does not use a neural RL model.

## Lab 08 — Vision-language-action model interfaces

[Read the full Lab 08 tutorial](docs/LESSON_08.md) and open `/lab08`. Inspect and reject wrong-frame, wrong-unit, stale or oversized action predictions before any robot movement. Run a **real MuJoCo** reference-policy versus hold-baseline comparison. An optional **localhost policy-server demo** exercises the external inference protocol. This teaches a strict policy/robot boundary; **it is not a pretrained VLA, camera-conditioned model or general-purpose robot adapter**. See [how real VLA integration works](docs/MODEL_INTEGRATIONS.md).

## What is actually included?

```text
Physical-AI-Academy/
├── assets/                     official-link references, original teaching diagrams
├── docs/                       lesson, platform guide, architecture, validation, roadmap
├── physical_ai_lab/
│   ├── app.py                   FastAPI server (single-user)
│   ├── engine.py                MuJoCo dynamics and feedback loop
│   ├── vision.py                synthetic RGB camera, projection, pixel detector
│   ├── vision_engine.py         MuJoCo reaching with camera-derived target
│   ├── vision_cli.py            repeatable perception benchmark
│   ├── planning.py              IK, geometry checks and A* search
│   ├── planning_engine.py       MuJoCo obstacle and waypoint tracking
│   ├── planning_cli.py          benchmark: planned versus direct
│   ├── reinforcement.py         seeded tabular Q-learning, held-out comparison
│   ├── vla_bridge.py            validated model-action schema and MuJoCo harness
│   ├── vla_cli.py               tested local model-policy gateway
│   ├── imitation.py             teacher demonstrations and BC student
│   ├── imitation_cli.py         offline and MuJoCo rollouts
│   ├── grasping.py              free-block physical contact and gripper dynamics
│   ├── grasping_cli.py          positive and negative physics benchmarks
│   ├── dataset.py               timestamped data recording and action replay
│   ├── dataset_cli.py           data validation/replay benchmark
│   ├── kinematics.py            forward kinematics + DLS Jacobian
│   ├── models/*.xml             reaching and collidable-obstacle models
│   └── web/                     interactive Lab 01–10 pages
├── examples/                   localhost policy gateway demo
├── scripts/                    reproducible diagram + native render script
├── tests/                      numerical + API + real MuJoCo physics tests
├── .devcontainer/              optional GitHub Codespaces setup
├── .github/workflows/          Windows + Linux + macOS test matrix
└── pyproject.toml              package installation and CLI
```

## Explore the Academy

- [Lab 07 — Online Q-learning in MuJoCo](docs/LESSON_07.md) — rewards, Bellman updates, held-out comparisons.
- [Lab 05 — Contact grasping](docs/LESSON_05.md) — free-object physics, contact forces and negative controls.
- [Lab 06 — Replayable robot data](docs/LESSON_06.md) — sampling, units, alignment, action replay.
- [Lab 03 — Collision-aware motion planning](docs/LESSON_03.md)
- [Lab 04 — Learning from demonstrations](docs/LESSON_04.md)
- [MuJoCo screenshot generation](docs/SCREENSHOTS.md)
- [Lab 02 — How does a robot see?](docs/LESSON_02.md) — pixel detection, calibration and occlusion experiments.
- [Full first lesson](docs/LESSON_01.md) — concepts, tasks and code.
- [System architecture and APIs](docs/ARCHITECTURE.md) — what runs in the browser, what runs in MuJoCo, frames and units.
- [Cross-platform installation](docs/PLATFORMS.md) — Windows, Linux, macOS and Codespaces.
- [Validation evidence](docs/VALIDATION.md) — what has actually passed and what has not.
- [Curriculum blueprint](docs/CURRICULUM_BLUEPRINT.md) — long-term learning paths.
- [Next milestones](docs/WHAT_NEXT.md) — pretrained model validation, world models, ROS 2 and additional platforms.
- [Release checklist](docs/RELEASE_CHECKLIST.md) — reproducibility requirements for future labs.
- [GitHub setup](docs/REPOSITORY_SETUP.md) — how to publish this as a new repository.

## Accuracy and privacy

- **Physics:** genuine MuJoCo dynamics; viewer: a simplified top-down 2D projection. Lab 03 also checks obstacle contact through the simulator; Lab 05 uses an unconstrained dynamic object and measures jaw contact forces.
- **Perception:** Lab 01 simulates sensing noise; Lab 02 uses synthetic RGB pixels generated from MuJoCo target positions, **not** MuJoCo offscreen camera rendering or an RGB-D sensor.
- **Learning:** Lab 04 trains a small nearest-neighbour behaviour-cloning policy from classical controller demonstrations. Lab 05 follows a scripted pick-up; Lab 06 records it as time-aligned demonstrations. Lab 07 learns a tabular Q-policy through real MuJoCo interaction. No pretrained VLA inference or neural RL policy yet.
- **Compute:** CPU-based MuJoCo; Isaac Sim support is future work.
- **Deployment:** the FastAPI server shares one session and is for local/Codespaces single-user education, **not** a multiuser public hosted service.

MIT-licensed course code. External models, pictures, and linked resources retain their own licensing; check them before reuse.

## Lab 09 — Trained policy through the simulator gateway

[Lesson 09](docs/LESSON_09.md) runs a Q-learning model actually trained in Lab 07 through a short-lived local HTTP server, strict Lab 08 action validation and real MuJoCo episodes. It does **not** run a pretrained VLA checkpoint. The [pretrained-VLA compatibility roadmap](docs/PRETRAINED_VLA_ROADMAP.md) identifies what an actual compatible robot and model need.

```bash
physical-ai-learned --train-episodes 800 --episodes 8 --transport http --out results/lab09.json
```

## Lab 10 — Camera-backed two-joint embodiment and pretrained-model compatibility

[Read the complete Lab 10 tutorial](docs/LESSON_10.md) or open `/lab10`. A real MuJoCo two-joint model now accepts strict timestamped joint-position actions and can optionally render a camera frame using the full MuJoCo package. The default reference controller is **not a VLA**. The SmolVLA inspector can load an explicitly selected checkpoint for feature inspection, but a pretrained checkpoint has **not** been proven compatible with the two-joint Academy robot.

```bash
physical-ai-embodiment --out results/lab10.json
# Optional GL rendering with matching full MuJoCo installation:
python -m pip install '.[render]'
physical-ai-embodiment --image results/lab10-camera.png
```
