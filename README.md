# Physical AI Academy

![Physical AI Academy — 15 illustrated hands-on labs](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Start with Lab 01.** Run a six-joint Universal Robots UR10e in MuJoCo, follow the explanation beside its 3D state view, change one controller parameter and measure the result. There is **one supported course version: `main`**.

## 1. Install and open the Academy

### Windows — Docker Desktop (recommended)

Install Docker Desktop, start it and select **Linux containers**. In PowerShell, from your existing repository:

```powershell
cd D:\Physical-AI-Academy
git status --short
git switch main
git pull --ff-only
docker info
docker compose up --build
```

If `git status --short` lists local edits, save them before switching branches; do not discard your work. `docker info` must show a **Server** section. If it does not, start Docker Desktop and its Linux engine. If port **8000** is in use, stop the older Uvicorn process with `Ctrl+C` first. Leave the Docker terminal running.

**Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/)**. You should see **Lab 01 · UR10e**, the orbitable 3D robot-state view on the left and the lesson on the right. No Windows Python, NVIDIA GPU, physical robot or paid service is required. The 3D drawing uses actual MuJoCo body positions and schematic links; **higher-detail MuJoCo Studio** is optional.

Check the real simulation in a **second** PowerShell window:

```powershell
docker compose exec academy python -m physical_ai_lab.ur10e_smoke --steps 400
```

The smoke test constructs all three introductory UR10e scenes, advances MuJoCo and reports initial/final TCP error, simulated time and joint count. It should report six joints and positive simulation time for Labs 01–02; its JSON does **not** guarantee a successful reach on every goal. The Docker image runs this smoke test during build too: a failing physics check stops the build instead of opening an apparently working site.

### Linux / macOS — Python alternative

```bash
git switch main
git pull --ff-only
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m physical_ai_lab.ur10e_smoke --steps 400
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/**. For a higher-detail Studio viewer, install `python -m pip install -e ".[dev,studio]"`, restart the server, then select **Open higher-detail MuJoCo Studio**. Windows users should prefer the Docker route rather than mixing host Python packages and Docker.

### If the viewer or server does not open

- **Academy unavailable (port 8000):** run `docker compose ps` and `docker compose logs --tail=80 academy`; check that Docker is running and nothing else is using port 8000.
- **3D Studio returns `503`:** the optional Studio renderer could not start. The built-in 3D view and MuJoCo physics are separate. Read the error shown under the viewer; the Python response distinguishes missing Studio, blocked native libraries and a port 8080 conflict. Do not assume a `503` means physics failed.
- **Simulation not moving:** press **Run 100 physics steps** or **Play**. Confirm `Simulation time` increases and run the smoke test above. If `gain = 0`, the feedback controller deliberately holds rather than drives to the target.
- **Want a fresh run:** `docker compose down`, then `docker compose up --build`. This stops containers but does not delete your repository or `results/` directory.

## 2. Follow the 15 labs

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

## 3. Understand the Physical AI loop

![Physical AI — sensing, reasoning, planning, action and feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

In Lab 01, the target and current tool-centre point (TCP) are expressed in **metres in the same world frame**. The controller calculates their difference, maps Cartesian error to six joint commands with a damped Jacobian, and MuJoCo advances physical dynamics. A new TCP measurement closes the feedback loop. Later lessons add uncertain perception, planning, learned policies and human control.

**Scope and validation:** The UR10e simulation is not a certified Universal Robots controller, a grasping system or a physical-hardware test. Studio is optional and the built-in 3D geometry is schematic. Synthetic inputs, fixture-driven agents and actual pretrained policies are identified in their lessons; no real-world performance is implied. The hosted GitHub Actions checks currently cannot establish a passing release, so local Docker smoke-test evidence matters.
