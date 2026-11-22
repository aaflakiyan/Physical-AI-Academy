# Physical AI Academy

![Physical AI Academy — 15 illustrated hands-on labs](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Start with Lab 01.** Run a six-joint Universal Robots UR10e in MuJoCo, follow the explanation beside its 3D state view, change one controller parameter and measure the result. There is **one supported course version: `main`**.

## 1. Install the prerequisites

- **Git:** to download and update the source.
- **Docker and Docker Compose:** on Windows or macOS, install and start Docker Desktop. On Linux, install Docker Engine and the Docker Compose plugin (or Docker Desktop). **Windows users must use Linux containers**, with the WSL 2 engine enabled.
- **Repository access:** this GitHub repository is currently private. Sign in to a GitHub account authorised to clone it (using your usual HTTPS/SSH Git credentials).

You do **not** need to install Python, MuJoCo, ROS, NVIDIA drivers or paid AI services on the host computer for the Docker learning route.

## 2. Clone the Academy

Open **PowerShell** (Windows) or a **terminal** (macOS/Linux) in any folder where you want to keep the project, then run:

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
```

The clone checks out the default **`main`** branch. No personal file paths, development branches or downloaded ZIP archives are required.

If you **already cloned** the Academy, open a terminal inside that existing repository instead. Check `git status --short` and save any local edits before updating:

```bash
git switch main
git pull --ff-only
```

Only run `git clone` for a first-time installation.

## 3. Start MuJoCo with Docker

From the **Physical-AI-Academy** directory created above:

```bash
docker info
docker compose version
docker compose up --build
```

`docker info` must include a **Server** section. The first build installs dependencies, attempts to fetch verified UR10e mesh assets and runs **actual MuJoCo UR10e physics and Lab 01 API tests**. If required tests fail, the Docker build stops rather than opening a misleading working page. Verified mesh downloads are optional; the simulator falls back to clearly labelled collision geometry.

Keep the terminal running and open **[http://localhost:8000/](http://localhost:8000/)** in a browser on the **same computer**. `localhost` is a standard local web address, not a hard-coded directory or someone else's computer.

You should see **Lab 01 — UR10e feedback control**: the 3D robot-state view on the left and the guided lesson on the right. The built-in viewer displays **measured MuJoCo body positions** with schematic links, so it does not depend on opening MuJoCo Studio. The optional higher-detail **MuJoCo Studio** renderer may use port `8080`.

### Confirm that the robot really simulates

Open a **second terminal** in the same repository directory while the Academy is running:

```bash
docker compose exec academy python -m physical_ai_lab.ur10e_smoke --steps 400
```

The command loads UR10e lessons 01–03, advances actual MuJoCo physics and prints a JSON report. Check for **six joints**, finite error, and **positive simulated time** for Labs 01–02. The smoke test checks simulation, not guaranteed task success or real-robot behaviour.

### Try Lab 01 — give the robot a command

1. Rotate the 3D view to see the six-joint robot, the **orange simulated target marker**, and the green tool-centre point (TCP).
2. Click **Follow moving target**. This is a real user command sent to the Lab 01 API: the orange marker follows a bounded deterministic path, and the UR10e's feedback controller continually commands the six MuJoCo joint actuators. **Play starts automatically.**
3. Watch the simulated time advance, the target move, the robot change its joint angles, and the **TCP tracking error** update on the graph.
4. While following, change an XYZ offset slider and release it. This moves the centre of the target path **without resetting physics**. Click **Hold target** to freeze the marker and let the robot reach it.
5. Compare **gain 2.5** with **gain 0** over the same simulated duration. With zero gain, the controller stops applying feedback correction. Click **Reset** between experiments.
6. Follow [Lab 01](docs/LESSON_01.md) for the real controller code, theory, measurable experiments and knowledge check.

**What “follow the object” means here:** the orange shape is a **simulated target site**, not a graspable rigid-body object or a target detected by a camera. This introductory task teaches 3D Cartesian tracking with measured MuJoCo feedback. RGB-D object detection and actual object motion belong in a later perception/physical-interaction extension.

All other lesson links are in the **15-lab table below**. You should not need to search through installation guides between labs.

### Stop or update

Press **Ctrl+C** in the Docker terminal, then run `docker compose down` to stop the containers. The `results/` folder stays in your checkout. To update later, use `git pull --ff-only` on `main`, followed by `docker compose up --build`.

### Troubleshooting — identify the failing layer

Use the first matching symptom below. **Docker daemon errors happen before Python or MuJoCo starts**, so do not reinstall MuJoCo to fix them.

| Symptom | Check or solution |
| --- | --- |
| Windows: `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine` | **Docker Desktop's Linux engine isn't running or reachable.** Start Docker Desktop, wait for the engine, select Linux containers, and run `docker version`. It must show both **Client** and **Server**. |
| `docker info` says it cannot connect to the daemon | Run `docker context ls`. If the `desktop-linux` context exists but is not selected, run `docker context use desktop-linux`. Confirm Docker Desktop is running; a context change cannot start a stopped engine. |
| Windows Docker Desktop remains stuck, with WSL errors | Close Docker Desktop, inspect `wsl --status` and `wsl --list --verbose`. If WSL is stuck, run `wsl --shutdown`, reopen Docker Desktop, then recheck `docker version`. Do **not** disable Windows security or delete WSL distributions. |
| `git clone` fails with access denied or repository not found | The repository is currently private. Sign in using an authorised GitHub account or suitable Git credentials. |
| `docker compose up --build` fails installing dependencies or testing MuJoCo | Read the **first failing build step**. A required physics/test failure intentionally stops the image. Copy that traceback before changing packages. A failed **optional Studio** installation is warned about but does not block core MuJoCo. |
| Port **8000** already in use or `localhost:8000` refuses connection | Stop previous Uvicorn/Docker server processes, then run `docker compose ps` and `docker compose logs --tail=80 academy`. Check for a healthy container. |
| Robot scene loads but does not move | In Lab 01 click **Follow moving target** (starts Play) or **Run 100 physics steps**. Verify simulated time increases, joint angles change, and gain is above zero. Run the smoke test above if it remains still. |
| Target does not follow the sliders | Use **Lab 01**. When following, release the XYZ slider to send the new target centre. The orange site is an explicit simulated marker, **not camera-detected object tracking**. |
| Studio shows a blank frame or `POST /api/studio/start` returns `503` | Studio is optional. Continue with the built-in orbitable 3D view. Only troubleshoot port **8080** if you need original 3D mesh rendering. |

#### Windows Docker engine recovery (for the named-pipe error)

Run these in PowerShell **after opening Docker Desktop**:

```powershell
docker version
docker context ls
wsl --status
wsl --list --verbose
```

If `docker version` does not have a **Server** section, Docker is not ready. Check Linux-container mode and the selected Docker context. For a stuck WSL engine, **close Docker Desktop first**, run `wsl --shutdown`, reopen Docker Desktop, then retry `docker version` and `docker compose up --build`.

#### Check that the robot receives commands

Once the app is running, the simulation must be observable through its own API:

```bash
docker compose exec academy python -m pytest -q tests/test_ur10e_tracking.py
docker compose exec academy python -m physical_ai_lab.ur10e_smoke --steps 400
```

The first command exercises the Follow/Hold API plus real robot tracking tests; the second verifies the three introductory MuJoCo scenes. A passing smoke test shows that the core simulator is stepping, **not** that a physical UR10e or pretrained object detector works.

**Alternative for Python developers:** on Linux/macOS, after cloning, use Python 3.11–3.14 and `python -m pip install -e ".[dev]"`, then run the same `python -m physical_ai_lab.ur10e_smoke --steps 400` and `python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000`. Docker remains the recommended reproducible route, particularly on Windows.

## 4. Follow the 15 labs

**Choose a lab in the table.** Its title links to the corresponding learning instructions, code, experiments, expected results and limitations. Labs 01–03 share the UR10e; **Labs 04–15 retain their existing specialised simulations** until a genuine UR10e integration is evaluated.

| Lab / lesson | Main question | Run and measure |
| --- | --- | --- |
| [01 · Feedback control](docs/LESSON_01.md) | How does a UR10e reach a 3D target? | 6-joint MuJoCo arm; TCP error, Jacobian controller, gain and zero-gain control |
| [02 · Perception uncertainty](docs/UR10E_LEARNING_PATH.md#lab-02--perception-errors-same-ur10e) | What happens when observations are noisy or missing? | Same UR10e; **synthetic** Cartesian observations, true error and missing samples |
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

## 5. Understand the Physical AI loop

![Physical AI — sensing, reasoning, planning, action and feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

In Lab 01, the target and current tool-centre point (TCP) are expressed in **metres in the same world frame**. The controller calculates their difference, maps Cartesian error to six joint commands with a damped Jacobian, and MuJoCo advances physical dynamics. A new TCP measurement closes the feedback loop. Later lessons add uncertain perception, planning, learned policies and human control.

**Scope and validation:** The UR10e simulation is not a certified Universal Robots controller, a grasping system or a physical-hardware test. Studio is optional and the built-in 3D geometry is schematic. Synthetic inputs, fixture-driven agents and actual pretrained policies are identified in their lessons; no real-world performance is implied. The hosted GitHub Actions checks currently cannot establish a passing release, so local Docker smoke-test evidence matters.
