# Physical AI Academy

![Physical AI Academy — original 15-lab illustrated learning roadmap](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Learn robotics by making a real UR10e *model* move in MuJoCo.** Start with feedback control, then build towards perception, planning, robot learning and Physical AI. All 15 lessons are accessible from the table below. **Use the `main` branch.**

**Explore the new interactive course:** after starting Docker, open **[http://localhost:8000/course](http://localhost:8000/course)** for a searchable, four-chapter map of all 15 existing labs, accurate experiment labels and an optional manual review checklist. **[http://localhost:8000/](http://localhost:8000/)** still opens the working MuJoCo Lab 01 directly. The syllabus never replaces or reimplements the simulator.

## Development status

Physical AI Academy is an open-ended hands-on learning project under active development. The goal is a coherent beginner-to-advanced course using interactive robot experiments, with a CPU-only MuJoCo core and separately labelled optional advanced integrations.

| Labs | Current scope | Development status |
| --- | --- | --- |
| 01 | Interactive UR10e feedback control, target jogging and measured tracking error | Most mature lab; current release validation pending |
| 02 | UR10e RGB perception, segmentation and calibrated localisation | Implemented; native rendering and accuracy validation pending |
| 03 | UR10e bounded waypoint planning and contact checks | Educational baseline; interactive refinement under development |
| 04–07 | Imitation learning, grasping, datasets and reinforcement learning | Existing educational experiments; unified UR10e integration under development |
| 08–10 | Action contracts, trained-policy API and embodiment adapters | Educational baselines; advanced policy integration under development |
| 11–13 | Numerical world models, rule-based reasoning and multi-agent planning | Educational baselines; actual pretrained VLA, reasoning and world-action models not yet verified |
| 14–15 | Simulated teleoperation and recorded/synthetic XR retargeting | Under development; live hardware integration not verified |

Planned optional extensions include ACT and diffusion policies, pretrained VLA models, LLM/VLM reasoning, world-action foundation models, ROS 2, live teleoperation and XR. These are development goals, not claims of completed integrations. The illustrated roadmap is aspirational; the lesson table below is the current syllabus (Lab 03 covers planning with kinematic foundations, and Lab 06 remains datasets).

Start with Lab 01. Later lessons can be explored as educational baselines, but do not yet all offer the same interactive experience. Current release-wide CI and end-to-end advanced-model validation remain outstanding. See [completion criteria](docs/COMPLETION_CRITERIA.md) and [development tracker #18](https://github.com/aaflakiyan/Physical-AI-Academy/issues/18).

## Start from zero — one installation

**You need:** [Git](https://git-scm.com/downloads) and [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/macOS), or Docker Engine with the Compose plugin (Linux). **No local Python, `pip install`, MuJoCo installation, GPU, paid service or physical robot is needed** for the Docker course.

### 1. Start Docker first (Windows / macOS)

Install and **open the Docker Desktop application**. Wait until its engine is running. On Windows, use **Linux containers** (WSL 2 backend); if the menu offers *Switch to Linux containers*, select it.

Open PowerShell (Windows) or Terminal (macOS/Linux) and check:

```bash
docker version
docker compose version
```

`docker version` must show **both Client and Server**. If there is no Server section, open/start Docker Desktop before continuing. Its Containers screen is just a monitor: **you do not need to click Run on a Docker image or create a container manually**. Compose creates and starts the Academy container for you.

### 2. Download the Academy

On first installation, open a terminal in **any directory** where you want the project, then:

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
```

### 3. Build **and start** the container automatically

In the directory containing `compose.yaml`:

```bash
docker compose up -d --build
docker compose ps
```

`-d` runs the application in the background. Docker installs Python, MuJoCo physics and the CPU scene renderer **inside the container**. It does **not** run potentially failing experiments as part of installation. The first build may download packages and verified optional visual meshes. **Do not separately run `pip install` in PowerShell.**

Docker Compose starts the **academy** container automatically. `docker compose ps` should show it as **Up**, eventually **healthy**. Docker Desktop should show the same running container; if it is stopped, use `docker compose up -d` in the repository rather than separately launching the image with different port settings.

### 4. Open the course and run Lab 01

Open **[http://localhost:8000/course](http://localhost:8000/course)** for the course learning path, then select **Lab 01** (or open **[http://localhost:8000/](http://localhost:8000/)** directly). Follow the four guided experiment stages: **Observe → Predict → Explain → Compare**. Press **Follow moving target**, jog the goal with XYZ controls beside the real MuJoCo scene, and record the measured TCP error twice (gain 2.5 and gain 0) at comparable simulation times. Each recorded value comes from the simulation API, not a mock score. The lesson also contains the three key equations, important real Python lines and a link to the complete controller.

**Lab 01 visuals:** The camera uses the **last working MuJoCo offscreen renderer (640 × 360)**. A later experimental resolution switch caused rendering problems and has been removed. The visual quality is intentionally conservative to keep CPU-only rendering reliable. If the arm looks like simple cylinders, verified visual meshes may be missing. The code lesson still highlights the important real lines and links to the [complete source](physical_ai_lab/ur10e_engine.py).

**Port 8080 is not needed.** The default Lab 01 view on port **8000** shows **actual MuJoCo RGB camera images** rendered in the Docker container using CPU software OpenGL (OSMesa). The orange inspection object is a *kinematic MuJoCo body* moved by the XYZ jog controls; the robot follows its position using measured feedback. Real visual meshes are shown when verified assets are available; otherwise MuJoCo draws its collision geometry. If the MuJoCo camera cannot run, the browser explicitly labels the older diagram a **schematic fallback**, not the MuJoCo scene. Studio remains optional.

**Already cloned the repository?** Open its directory, save any local edits, and update/rebuild without cloning again:

```bash
git switch main
git pull --ff-only
docker compose up -d --build
docker compose ps
```

### Check that Lab 01 really works

Once `docker compose ps` reports the Academy is running, open **http://localhost:8000/**. To diagnose any problem, run this **single command** in the cloned Academy directory:

```bash
docker compose exec academy python -m physical_ai_lab.first_lab_check
```

It reports five independent results: actual MuJoCo UR10e model; stationary target approach; object-jog position; moving-target tracking compared with zero gain; and a **real MuJoCo RGB image**. It saves an example camera frame to `results/lab01-real-mujoco.jpg` when rendering succeeds.

A **FAIL** or **ERROR** is an actual diagnostic result, not a failure to install Docker. Copy the output and the relevant `docker compose logs --tail=100 academy` if the first lab is still not working.

For the complete numerical regression tests:

```bash
docker compose exec academy python -m pytest -q tests/test_lab01_tracking_quality.py tests/test_lab01_actual_mujoco_scene.py
```

These may fail if control accuracy or rendering is genuinely broken; unlike the previous image build, they will **not prevent the Academy web application from starting**. Passing a package installation is not the same as passing the robot experiment.

**Stop:** run `docker compose down` in the Academy directory. **Restart later:** first start Docker Desktop if necessary, then run `docker compose up -d`. Your results remain in the `results/` directory.

## The 15 labs — choose a lesson

Each lab link leads to its own explanation and experiment. **Labs 01–03 use UR10e**; Labs 04–15 retain their original specialised MuJoCo simulations until each new robot integration is genuinely tested.

| Lab / lesson | Main question | What you run or measure |
| --- | --- | --- |
| [01 · Feedback control](docs/LESSON_01.md) | How does a UR10e reach a 3D target? | 6-joint MuJoCo arm; TCP error, Jacobian controller, gain and zero-gain control |
| [02 · Perception uncertainty](docs/LESSON_02.md) | Can the UR10e trust what it observes? | Real MuJoCo UR10e plus fixed RGB camera: image capture, orange-pixel segmentation, XYZ ray/plane calibration; separate synthetic noise/dropout and measured error |
| [03 · Motion planning](docs/UR10E_LEARNING_PATH.md#lab-03--obstacle-and-bounded-waypoint-planning) | Can the UR10e plan around a box? | Same UR10e; bounded waypoint search and MuJoCo contact checks |
| [04 · Imitation learning](docs/LESSON_04.md) | Can a student copy demonstrations? | Separate two-link simulation; train and assess held-out rollouts |
| [05 · Physical grasping](docs/LESSON_05.md) | Did the object actually lift? | Separate MuJoCo gripper; contacts, friction and failed grasps |
| [06 · Robot datasets](docs/LESSON_06.md) | What makes experience reusable? | Timestamped observations/actions and replay |
| [07 · Reinforcement learning](docs/LESSON_07.md) | Does a policy beat a baseline? | Tabular Q-learning on a MuJoCo rail |
| [08 · Robot action contracts](docs/LESSON_08.md) | Can a policy command this robot safely? | Check frames, units, frequency and action limits |
| [09 · Learned policy gateway](docs/LESSON_09.md) | Can a trained policy run through an API? | Trained Q-policy, validated HTTP actions and evaluation |
| [10 · Embodiment interfaces](docs/LESSON_10.md) | Does a model match the robot's action space? | Robot adapter and checkpoint preflight |
| [11 · World models](docs/LESSON_11.md) | Can learnt dynamics help control? | Fitted transition model and MPC comparison |
| [12 · Task reasoning](docs/LESSON_12.md) | Can a plan verify its own steps? | Ordered inspect-before-sort with checked outcomes |
| [13 · Multi-agent robotics](docs/LESSON_13.md) | Who checks the AI planner before execution? | Planner, critic and safety gate; default fixture is **not** a pretrained VLM |
| [14 · Teleoperation](docs/LESSON_14.md) | How does an operator retain control? | Simulated Cartesian inputs, clutch and deadman |
| [15 · XR/VR retargeting](docs/LESSON_15.md) | How do tracked poses become robot commands? | Recorded/synthetic 6D poses, frame mapping and bounded actions |

## What Lab 01 teaches you

![Goal → sensing → reasoning → planning → control → action → feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

The first lab teaches a simple Physical AI loop: **choose a 3D goal → measure the robot's tool position → calculate error → command the six joints → let MuJoCo simulate physics → measure again**.

The real-world analogy is inspecting an item moving past a factory workstation. In Lab 01 the target is an **orange kinematic MuJoCo object** moved by the learner or a known trajectory, not a camera-detected part. The measured tool path, controller limits, metres/radians, Jacobian maths, positive and negative controls, and error chart are all explained directly beside the simulator.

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

**Scope:** the default Lab 01 image is rendered by MuJoCo itself (verified Menagerie visual meshes when installed, otherwise MuJoCo collision shapes). The teaching controller, kinematically moved inspection object and optional schematic fallback are not a manufacturer's safety-tested physical robot controller, object detector or CAD model. Later labs clearly distinguish synthetic observations, recorded trajectories, trained models and real-world results. A successful complete Docker/CI test is still required before claiming cross-platform validation.
