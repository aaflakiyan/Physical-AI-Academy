# Physical AI Academy

![Physical AI Academy — original 15-lab illustrated learning roadmap](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

A simulation-first learning project for students, researchers and developers who want to understand how robots perceive, plan, act and learn. The 15-lab curriculum progresses from classical feedback control to robot learning, embodied foundation models and human intervention.

**Early access — simulation release candidate.** All 15 lab workshops are implemented in the candidate; release-wide CI and optional advanced integrations remain separate gates.

[Quick start](#quick-start) · [Curriculum](#the-15-lab-curriculum) · [Development roadmap](#development-roadmap) · [Validation](#validation-and-reproducibility)

## Quick start

Install [Git](https://git-scm.com/downloads) and [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/macOS), or Docker Engine with Compose (Linux). Start Docker first; on Windows use Linux containers with WSL 2. Check that `docker version` shows both Client and Server.

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
docker compose up -d --build
docker compose ps
```

The core Docker route is designed for CPU-only use: No local Python, dedicated GPU, physical robot or paid service is required. The first build downloads dependencies and may download optional visual meshes. Wait for the academy container to become healthy.

| Open locally after startup | Purpose |
| --- | --- |
| [Course dashboard](http://localhost:8000/course) | Browse all 15 lessons and their experiments |
| [Lab 01](http://localhost:8000/) | Interactive UR10e feedback control |
| [Lab 02](http://localhost:8000/lab02) | Perception uncertainty and RGB inspection |
| [Lab 03](http://localhost:8000/lab03) | Bounded waypoint planning |

Already cloned? Save local edits, then run `git switch main`, `git pull --ff-only` and `docker compose up -d --build`. Stop with `docker compose down`. Port 8080 is optional; the core interface uses port 8000.

## Learn by experimenting

![Goal → sensing → reasoning → planning → control → action → feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

Follow [Start here](docs/START_HERE.md) or the [90-minute learning route](docs/LEARN_IN_90_MINUTES.md). Start with Lab 01. Jog the orange target in XYZ, press **Follow moving target**, and compare the measured TCP tracking error at gain 2.5 and gain 0 at matching simulated times. Follow **Observe → Predict → Explain → Compare**. Inspect the equations, live measurements and [actual controller source](physical_ai_lab/ur10e_engine.py).

The six-joint UR10e runs in MuJoCo. Its 640 × 360 camera uses CPU offscreen rendering (OSMesa); verified visual meshes are optional. The orange target is a kinematic body, not a camera-detected part or grasped object. If rendering fails, the interface explicitly labels the schematic fallback.

### Capture a genuine simulator image

```bash
docker compose exec academy python -m physical_ai_lab.first_lab_check
```

When rendering succeeds, this saves `results/lab01-real-mujoco.jpg`. Lab 02 also provides a fixed-camera RGB capture and segmentation mask through **Capture & detect**. These are useful reproducible sources for future screenshots and recordings. The illustrated artwork above is a teaching diagram, not a simulator screenshot.

## The 15-lab curriculum

Labs 01–03 use the UR10e; later labs retain their existing specialised embodiments and educational baselines while unified integrations are developed.

| Lab / lesson | Main question | What you run or measure | Release status |
| --- | --- | --- | --- |
| [01 · Feedback control](docs/LESSON_01.md) | How does a UR10e reach a 3D target? | 6-joint MuJoCo arm; TCP error, Jacobian controller, gain and zero-gain control | Local simulation verified |
| [02 · Perception uncertainty](docs/LESSON_02.md) | Can the UR10e trust what it observes? | Real MuJoCo UR10e plus fixed RGB camera: image capture, orange-pixel segmentation, XYZ ray/plane calibration; separate synthetic noise/dropout and measured error | Local simulation verified |
| [03 · Motion planning](docs/LESSON_03.md) | Can the UR10e plan around a box? | Same UR10e; bounded waypoint search and MuJoCo contact checks | Local simulation verified |
| [04 · Imitation learning](docs/LESSON_04.md) | Can a student copy demonstrations? | Separate two-link simulation; train and assess held-out rollouts | Local simulation verified |
| [05 · Physical grasping](docs/LESSON_05.md) | Did the object actually lift? | Separate MuJoCo gripper; contacts, friction and failed grasps | Local simulation verified |
| [06 · Robot datasets](docs/LESSON_06.md) | What makes experience reusable? | Timestamped data workshop, replay, corruption controls and native replay frame | Local simulation verified |
| [07 · Reinforcement learning](docs/LESSON_07.md) | Does a policy beat a baseline? | Tabular Q-learning on a MuJoCo rail | Local simulation verified |
| [08 · Robot action contracts](docs/LESSON_08.md) | Can a policy command this robot safely? | Check frames, units, frequency and action limits | Local simulation verified |
| [09 · Learned policy gateway](docs/LESSON_09.md) | Can a trained policy run through an API? | Trained Q-policy, validated HTTP actions and evaluation | Local simulation verified |
| [10 · Embodiment interfaces](docs/LESSON_10.md) | Does a model match the robot's action space? | Robot adapter and checkpoint preflight | Local simulation verified |
| [11 · World models](docs/LESSON_11.md) | Can learnt dynamics help control? | Fitted transition model and MPC comparison | Local simulation verified |
| [12 · Task reasoning](docs/LESSON_12.md) | Can a plan verify its own steps? | Ordered inspect-before-sort with checked outcomes | Local simulation verified |
| [13 · Multi-agent robotics](docs/LESSON_13.md) | Who checks the AI planner before execution? | Planner, critic and safety gate; default fixture is **not** a pretrained VLM | Local simulation verified |
| [14 · Teleoperation](docs/LESSON_14.md) | How does an operator retain control? | Simulated Cartesian inputs, clutch and deadman | Local simulation verified |
| [15 · XR/VR retargeting](docs/LESSON_15.md) | How do tracked poses become robot commands? | Recorded/synthetic 6D poses, frame mapping and bounded actions | Local simulation verified |

The original illustrated roadmap places kinematics at Lab 03; the current syllabus teaches kinematic foundations through motion planning. Lab 06 remains robot datasets. Earlier exercises are preserved in the repository.

## Development roadmap

| Area | Available foundation | Planned extension |
| --- | --- | --- |
| Robot learning | Teacher–student imitation, contact grasping, dataset replay and tabular RL | Interactive demonstrations, ACT, diffusion policies, LeRobot interoperability and comparative rollouts |
| Embodied policies | Action contracts, trained-policy gateway and adapter preflight | Evaluated pretrained VLA policies on compatible embodiments |
| Predict and reason | Numerical dynamics, MPC, rule-based tasks and planner/critic fixtures | Actual pretrained LLM/VLM reasoning, world-action models and hybrid control |
| Human intervention | Simulated teleoperation and recorded/synthetic XR poses | Live devices, calibrated retargeting, recovery and measured latency |
| Simulation portability | CPU MuJoCo core | Optional Isaac Sim / Isaac Lab experiments and ROS 2 interfaces |

### MuJoCo and NVIDIA Isaac Sim

[MuJoCo](https://mujoco.readthedocs.io/) is the primary simulator. [Isaac Sim](https://developer.nvidia.com/isaac/sim) and [Isaac Lab](https://docs.nvidia.com/isaaclab/isaac-lab) are planned optional pathways for higher-fidelity sensors, scene variation and scalable training. They are not required for the CPU course. The intended first milestone is a matched task with documented observation/action contracts and comparable metrics in both simulators. No verified Academy Isaac Sim screenshot or execution result is claimed here.

See the [development plan](docs/COURSE_DEVELOPMENT_PLAN.md), [Cosmos 3 and modern models](docs/COSMOS_AND_MODERN_MODELS.md), and [human + agent + robot capstone](docs/SHARED_AUTONOMY_CAPSTONE.md).

## Validation and reproducibility

```bash
docker compose exec academy python -m physical_ai_lab.first_lab_check
docker compose exec academy python -m pytest -q tests/test_lab01_tracking_quality.py tests/test_lab01_actual_mujoco_scene.py
```

The diagnostic checks the model, stationary reaching, target jogging, moving-target tracking against zero gain and native RGB rendering. A failed or skipped test is not a pass. The combined Linux candidate passed 376 tests without skips (native EGL rendering enabled), plus actual Chromium browser experiments for all 15 labs and the capstone. Cross-platform CI remains pending. See [completion criteria](docs/COMPLETION_CRITERIA.md), [validation notes](docs/VALIDATION.md) and [development tracker #18](https://github.com/aaflakiyan/Physical-AI-Academy/issues/18).

The Academy distinguishes analytical controllers, synthetic inputs, trained policies, pretrained models, simulated physics and physical hardware. It is an educational research project, not a safety-certified robot controller.

## When something goes wrong

<details>
<summary>Docker, build, Windows WSL, simulation and 3D — troubleshooting</summary>

| Problem | What to do |
| --- | --- |
| `dockerDesktopLinuxEngine` / `npipe:////./pipe/dockerDesktopLinuxEngine` missing | **Docker Desktop's Linux engine is stopped.** Open Docker Desktop and wait for it to start, choose Linux containers, and check `docker version` for a **Server** section. |
| Docker has no Server section despite Desktop being open | Check `docker context ls`; select `desktop-linux` with `docker context use desktop-linux` only if it exists. A context switch does not start the daemon. |
| Windows WSL fails to start | Close Docker Desktop. Check `wsl --status` and `wsl --list --verbose`. If stuck, run `wsl --shutdown`, then reopen Docker Desktop. Do not delete distributions or disable security. |
| `failed to solve: process ... exit code: 1` | The Dockerfile now installs packages without running a long tracking benchmark. Run `docker compose --progress plain build academy` and copy the **first actual ERROR above the last line**. It may now indicate an unavailable system/Python package rather than a simulation-test failure. |
| `git clone` fails | Check the URL, network connection and that your GitHub account has the appropriate repository access. |
| Image builds but Academy container stops / is unhealthy | Run `docker compose ps` and `docker compose logs --tail=100 academy`. Start it with `docker compose up -d` from the cloned repository, not by manually running the image. |
| Port **8000** is occupied / browser says connection refused | Check `docker compose ps`, inspect `docker compose logs --tail=100 academy`, and stop old Uvicorn or another container already using port 8000. |
| The robot is still | Click **Follow moving target** or Play. Ensure simulated time increases, gain is above zero, and joint positions change. Run the smoke command below. |
| MuJoCo camera is blank or shows **Schematic fallback** | The actual image renderer failed. Check the message beneath the scene, then run `docker compose exec academy python -m physical_ai_lab.first_lab_check` to see whether MuJoCo camera rendering works. Press **Retry real camera** after resolving the reported error. The fallback sketch is not the MuJoCo scene. |
| Optional Studio `503` or port 8080 unavailable | Ignore Studio for Lab 01; the core course requires only port 8000. Developers can explicitly build with `docker compose build --build-arg INSTALL_STUDIO=1 academy`, then `docker compose up -d`. |

**If Docker builds but the robot or scene fails:** `docker compose exec academy python -m physical_ai_lab.first_lab_check` distinguishes physics, controller, object and camera failures; keep the output. A build failure and a runtime simulation failure are separate problems.

</details>

<details>
<summary>Alternative: direct Python installation for developers</summary>

After cloning on Linux or macOS, create and activate a Python 3.11–3.14 virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,render]"
python -m physical_ai_lab.ur10e_smoke --steps 400
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

The direct Python route also needs a working host OpenGL/OSMesa context for MuJoCo camera images; Docker supplies it automatically. Docker is the supported reproducible starting route, particularly for Windows.

</details>

**Scope:** the default Lab 01 image is rendered by MuJoCo itself (verified Menagerie visual meshes when installed, otherwise MuJoCo collision shapes). The teaching controller, kinematically moved inspection object and optional schematic fallback are not a manufacturer's safety-tested physical robot controller, object detector or CAD model. Later labs clearly distinguish synthetic observations, recorded trajectories, trained models and real-world results. Cross-platform validation still requires Docker/CI evidence.


**Optional laboratory hardware studio (in development):** [dual UR16e, two Phantom Touch devices, Pimax VR and ROS 2](docs/HARDWARE_STUDIO.md). Read-only pose capture and offline planar replay are the first implementation; dual-arm physics, live XR and physical commissioning remain separate pending gates.

## Contributions and licence

Feedback, reproducible bug reports and focused contributions are welcome. See [contributor instructions](AGENTS.md) and the [development tracker](https://github.com/aaflakiyan/Physical-AI-Academy/issues/18). Include your platform, command, observed output and expected behaviour when reporting a problem.

The repository contains an [MIT licence](LICENSE). Third-party models, assets and optional dependencies may have separate licence terms.
