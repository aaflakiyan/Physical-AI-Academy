# Physical AI Academy

**See it → Play with it → Understand it → Change it → Prove it.**

A free, project-based introduction to Physical AI. Each lesson connects a visual concept to the corresponding code, a simulated robot and a repeatable experiment. Start with Python + MuJoCo, then progress towards perception, planning, imitation learning, reinforcement learning, VLA models and deployment.

![Physical AI: from goal to real-world action — conceptual course overview](assets/physical-ai-course-overview.png)

> **Status · Labs 01–02:** Lab 01 is a functioning introductory **two-joint planar reacher** with real MuJoCo physics, a browser interface, tests and benchmarks. The cup is an **illustrated target marker**, not a grasped physical object. The diagram above is a **conceptual course illustration**; it is not a screenshot of the implemented simulator. Lab 02 adds a **synthetic pinhole RGB camera**, pixel-based colour detection, calibration and occlusion experiments, backed by the same MuJoCo physics. It is **not** a MuJoCo-rendered camera feed. Gripper physics, ROS 2, Isaac Sim and VLA policy inference remain future work.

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

Open **http://127.0.0.1:8000** for Lab 01 or **http://127.0.0.1:8000/lab02** for vision. Try changing the target position, control gain, image occlusion and calibration bias. The browser draws a **schematic** from measurements produced by MuJoCo running on the Python server. This is not a pure static website and requires the backend.

To run a repeatable headless benchmark:

```bash
physical-ai-lab --steps 1200 --out results/benchmark.json
physical-ai-vision --steps 1000 --out results/lab02.json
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

[Open the Lab 02 tutorial](docs/LESSON_02.md) and launch the new `/lab02` page. It compares pixel-derived target estimates against simulated ground truth; students can introduce image jitter, occlusion or a principal-point calibration error. The detector is a simple threshold and centroid, not an object-recognition model. [Lab 03 planning specification](docs/LESSON_03_PLAN.md) is a **design only**, not a finished lesson.

## What is actually included?

```text
Physical-AI-Academy/
├── assets/                     teaching diagrams and course overview
├── docs/                       lesson, platform guide, architecture, validation, roadmap
├── physical_ai_lab/
│   ├── app.py                   FastAPI server (single-user)
│   ├── engine.py                MuJoCo dynamics and feedback loop
│   ├── vision.py                synthetic RGB camera, projection, pixel detector
│   ├── vision_engine.py         MuJoCo reaching with camera-derived target
│   ├── vision_cli.py            repeatable perception benchmark
│   ├── kinematics.py            forward kinematics + DLS Jacobian
│   ├── models/planar_arm.xml    real physics model
│   └── web/                     interactive Lab 01 and Lab 02 pages
├── tests/                      numerical + API + real MuJoCo physics tests
├── .devcontainer/              optional GitHub Codespaces setup
├── .github/workflows/          Windows + Linux + macOS test matrix
└── pyproject.toml              package installation and CLI
```

## Explore the Academy

- [Lab 02 — How does a robot see?](docs/LESSON_02.md) — pixel detection, calibration and occlusion experiments.
- [Full first lesson](docs/LESSON_01.md) — concepts, tasks and code.
- [System architecture and APIs](docs/ARCHITECTURE.md) — what runs in the browser, what runs in MuJoCo, frames and units.
- [Cross-platform installation](docs/PLATFORMS.md) — Windows, Linux, macOS and Codespaces.
- [Validation evidence](docs/VALIDATION.md) — what has actually passed and what has not.
- [Curriculum blueprint](docs/CURRICULUM_BLUEPRINT.md) — long-term learning paths.
- [Roadmap for the next lab](docs/WHAT_NEXT.md) — camera perception and Code X-ray.
- [Release checklist](docs/RELEASE_CHECKLIST.md) — reproducibility requirements for future labs.
- [GitHub setup](docs/REPOSITORY_SETUP.md) — how to publish this as a new repository.

## Accuracy and privacy

- **Physics:** genuine MuJoCo dynamics; viewer: a simplified top-down 2D projection.
- **Perception:** Lab 01 simulates sensing noise; Lab 02 uses synthetic RGB pixels generated from MuJoCo target positions, **not** MuJoCo offscreen camera rendering or an RGB-D sensor.
- **Learning:** no trained policy yet; the controller is classical feedback control.
- **Compute:** CPU-based MuJoCo; Isaac Sim support is future work.
- **Deployment:** the FastAPI server shares one session and is for local/Codespaces single-user education, **not** a multiuser public hosted service.

MIT-licensed course code. External models, pictures, and linked resources retain their own licensing; check them before reuse.
