# Physical AI Academy

![Physical AI Academy — original 15-lab illustrated learning roadmap](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Learn robotics by making a real UR10e *model* move in MuJoCo.** Start with feedback control, then build towards perception, planning, robot learning and Physical AI. All 15 lessons are accessible from the table below. **Use the `main` branch.**

## Start from zero — one installation

**Requirements:** [Git](https://git-scm.com/downloads) and [Docker](https://docs.docker.com/get-docker/) with Docker Compose. On Windows, install **Docker Desktop**, start it and select **Linux containers** (WSL 2 backend). On macOS use Docker Desktop; on Linux use Docker Engine with the Compose plugin. You do not need host Python, a GPU, ROS or a physical robot.

This repository is **private** at present: GitHub authentication and repository permission are required.

Open PowerShell (Windows) or Terminal (macOS/Linux) wherever you want the files. On a **first installation**:

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
docker compose up --build
```

The Docker build installs the required Python/MuJoCo packages, loads the UR10e and runs physics and page checks. Keep the terminal open. In your browser on the same computer, open:

**[http://localhost:8000/](http://localhost:8000/)**

You will see **Lab 01 beside an interactive 3D robot**. Click **Follow moving target**, observe real MuJoCo TCP error, change the controller gain, then press **Hold target**. All experiment instructions, maths, code and the knowledge check are on that page.

**There is no need to open port 8080.** The default robot view on **8000** uses MuJoCo's measured joint/body state and renders it locally in browser WebGL2 (with a Canvas fallback). Its geometry is schematic, not the official CAD mesh. MuJoCo Studio on port 8080 is an *optional advanced viewer*, not a prerequisite.

Already cloned the repo? In its existing directory, save any local edits first, then update and rebuild:

```bash
git switch main
git pull --ff-only
docker compose up --build
```

### Check that MuJoCo really works

In a second terminal opened in the cloned repository:

```bash
docker compose exec academy python -m physical_ai_lab.ur10e_smoke --steps 400
```

This checks real six-joint MuJoCo stepping in Labs 01–03. An increasing simulation-time value and finite measured errors are evidence of running physics; they do not guarantee that every target is reached.

**Stop:** press Ctrl+C in the Docker terminal, then `docker compose down`. Your results remain in the `results/` directory.

## The 15 labs — choose a lesson

Each lab link leads to its own explanation and experiment. **Labs 01–03 use UR10e**; Labs 04–15 retain their original specialised MuJoCo simulations until each new robot integration is genuinely tested.

| Lab / lesson | Main question | What you run or measure |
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

## What Lab 01 teaches you

![Goal → sensing → reasoning → planning → control → action → feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

The first lab teaches a simple Physical AI loop: **choose a 3D goal → measure the robot's tool position → calculate error → command the six joints → let MuJoCo simulate physics → measure again**.

The real-world analogy is inspecting an item moving past a factory workstation. In Lab 01 the target is a **synthetic moving site**, not a camera-detected part. The measured tool path, controller limits, metres/radians, Jacobian maths, positive and negative controls, and error chart are all explained directly beside the simulator.

## When something goes wrong

<details>
<summary>Open troubleshooting (Docker, Windows WSL, page, simulator and Studio)</summary>

| Problem | Action |
| --- | --- |
| `dockerDesktopLinuxEngine` / `npipe:////./pipe/dockerDesktopLinuxEngine` missing | **Docker's Linux engine is not running.** Start Docker Desktop and choose Linux containers. Check `docker version`: both Client **and Server** must appear before retrying Compose. |
| Docker daemon unreachable | Run `docker context ls`. If `desktop-linux` exists, you may select it using `docker context use desktop-linux`. A context switch **does not start** Docker Desktop. |
| Windows WSL backend stuck | Close Docker Desktop, run `wsl --status` and `wsl --list --verbose`. If WSL is stuck, run `wsl --shutdown`, then reopen Docker Desktop. Do not delete WSL distributions or disable security controls. |
| Git clone denied / repository not found | Confirm an authorised GitHub account and Git authentication: this repository is private. |
| Docker build fails | Find the **first failing build command**. MuJoCo physics/API tests intentionally block an invalid image; optional Studio failure is not required for the built-in viewer. |
| `localhost:8000` refuses the connection | From the repository run `docker compose ps` and `docker compose logs --tail=80 academy`. Stop any older process already using port 8000. |
| Robot does not move | Click **Follow moving target** or Play. Check simulation time advances, joint angles change and gain is above zero. Run the smoke command above. |
| 3D view is blank | Check the engine status and reload the page. If WebGL2 is not supported, the Canvas schematic should show the same MuJoCo positions. A different browser may help. |
| Advanced Studio `503` or port 8080 is unreachable | Studio is optional and separate from physics. Use the built-in 3D view on port 8000; the beginner lesson does not require Studio. |

</details>

<details>
<summary>Alternative: direct Python installation for developers</summary>

After cloning on Linux or macOS, create and activate a Python 3.11–3.14 virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m physical_ai_lab.ur10e_smoke --steps 400
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Docker is the supported reproducible starting route, particularly for Windows.

</details>

**Scope:** physics and feedback use the Menagerie UR10e mechanical model, but the teaching controller and simplified 3D browser geometry are not a manufacturer's safety-tested robot controller or CAD viewer. Later labs clearly distinguish synthetic observations, recorded trajectories, trained models and real-world results. A successful complete Docker/CI test is still required before claiming cross-platform validation.
