# Physical AI Academy

**See it → Play with it → Understand it → Change it → Prove it.**

A free, project-based introduction to Physical AI. Each lesson connects a visual concept to the corresponding code, a simulated robot and a repeatable experiment. Start with Python + MuJoCo, then progress towards perception, planning, imitation learning, reinforcement learning, VLA models and deployment.

![Physical AI: from goal to real-world action — conceptual course overview](assets/physical-ai-course-overview.png)

![Official MuJoCo simulation project banner — credit Google DeepMind](https://raw.githubusercontent.com/google-deepmind/mujoco/main/banner.png)

*Official MuJoCo project image: Google DeepMind, [`google-deepmind/mujoco`](https://github.com/google-deepmind/mujoco). This is not a screenshot of the Academy's robot.*

![Lab 03 motion planning: actual A* waypoints plotted as a 2D schematic](assets/lab03-planning-preview.png)

*This planning illustration is generated reproducibly from the Academy's own solved path. It is **not** a MuJoCo-rendered camera image. To generate an authentic screenshot from the included MuJoCo scene, follow [the renderer instructions](docs/SCREENSHOTS.md).*

> **Current scope · Labs 01–04:** four teaching baselines: physics-driven 2-joint reaching; a **synthetic** RGB camera and pixel segmentation; a collision-checked A* planner tracked in real MuJoCo with a physical obstacle; and offline behaviour cloning from a classical teacher, with an optional MuJoCo teacher-versus-student rollout. The robot **does not grasp or lift a physical cup**. The interfaces are top-down schematics rather than native 3D viewers. ROS 2, Isaac Sim, real hardware and production VLA models are planned but not implemented. Check [validation evidence](docs/VALIDATION.md) before relying on claims of full physics test coverage.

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

Open **http://127.0.0.1:8000** for Lab 01, **/lab02** for vision, **/lab03** for planning, or **/lab04** for imitation learning. Try changing the target position, control gain, image occlusion and calibration bias. The browser draws a **schematic** from measurements produced by MuJoCo running on the Python server. This is not a pure static website and requires the backend.

To run a repeatable headless benchmark:

```bash
physical-ai-lab --steps 1200 --out results/benchmark.json
physical-ai-vision --steps 1000 --out results/lab02.json
physical-ai-planning --steps 1800 --out results/lab03.json
physical-ai-imitation --samples 5000 --steps 2000 --out results/lab04.json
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
│   ├── imitation.py             teacher demonstrations and BC student
│   ├── imitation_cli.py         offline and MuJoCo rollouts
│   ├── kinematics.py            forward kinematics + DLS Jacobian
│   ├── models/*.xml             reaching and collidable-obstacle models
│   └── web/                     interactive Lab 01–04 pages
├── scripts/                    reproducible diagram + native render script
├── tests/                      numerical + API + real MuJoCo physics tests
├── .devcontainer/              optional GitHub Codespaces setup
├── .github/workflows/          Windows + Linux + macOS test matrix
└── pyproject.toml              package installation and CLI
```

## Explore the Academy

- [Lab 03 — Collision-aware motion planning](docs/LESSON_03.md)
- [Lab 04 — Learning from demonstrations](docs/LESSON_04.md)
- [MuJoCo screenshot generation](docs/SCREENSHOTS.md)
- [Lab 02 — How does a robot see?](docs/LESSON_02.md) — pixel detection, calibration and occlusion experiments.
- [Full first lesson](docs/LESSON_01.md) — concepts, tasks and code.
- [System architecture and APIs](docs/ARCHITECTURE.md) — what runs in the browser, what runs in MuJoCo, frames and units.
- [Cross-platform installation](docs/PLATFORMS.md) — Windows, Linux, macOS and Codespaces.
- [Validation evidence](docs/VALIDATION.md) — what has actually passed and what has not.
- [Curriculum blueprint](docs/CURRICULUM_BLUEPRINT.md) — long-term learning paths.
- [Next milestones](docs/WHAT_NEXT.md) — physical grasping, data collection, RL, VLA adapters and ROS 2.
- [Release checklist](docs/RELEASE_CHECKLIST.md) — reproducibility requirements for future labs.
- [GitHub setup](docs/REPOSITORY_SETUP.md) — how to publish this as a new repository.

## Accuracy and privacy

- **Physics:** genuine MuJoCo dynamics; viewer: a simplified top-down 2D projection. Lab 03 also checks obstacle contact through the simulator.
- **Perception:** Lab 01 simulates sensing noise; Lab 02 uses synthetic RGB pixels generated from MuJoCo target positions, **not** MuJoCo offscreen camera rendering or an RGB-D sensor.
- **Learning:** Lab 04 trains a small nearest-neighbour behaviour-cloning policy from classical controller demonstrations. No VLA inference or RL training yet.
- **Compute:** CPU-based MuJoCo; Isaac Sim support is future work.
- **Deployment:** the FastAPI server shares one session and is for local/Codespaces single-user education, **not** a multiuser public hosted service.

MIT-licensed course code. External models, pictures, and linked resources retain their own licensing; check them before reuse.
