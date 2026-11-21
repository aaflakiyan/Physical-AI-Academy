# Physical AI Academy

![Physical AI Academy — exact 15-lab illustrated poster supplied for the course](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Learn robotics by seeing the system, running the experiment, breaking an assumption and checking what really happened.**

Physical AI Academy is a free, Python-first course with **15 guided laboratories**, a visual learning portal and a shared-autonomy capstone. It starts with robot control and builds towards learned policies, world models, multi-agent decision-making, teleoperation and XR/VR pose retargeting.

**[Start here: run the UR10e robot in 3D](docs/START_HERE.md)** · **[UR10e tutorials (Labs 01–03)](docs/UR10E_LEARNING_PATH.md)** · **[Run official 3D MuJoCo on Windows/Linux/macOS](docs/RUN_WITH_3D.md)** · **[MuJoCo scene progression](docs/SCENE_PROGRESSION.md)** · **[Course development plan](docs/COURSE_DEVELOPMENT_PLAN.md)** · **[15-lab visual roadmap](physical_ai_lab/web/academy-roadmap.svg)** · **[Fast-track study plan](docs/FAST_TRACK.md)** · **[Visual Atlas](physical_ai_lab/web/visuals.html)** · **[Honest completion status](docs/COMPLETION_CRITERIA.md)**

> **Current status:** Teaching implementations and runnable MuJoCo examples are available, but the revised Labs 13–15 and integrated capstone still require a fully successful current CI run. The default multi-agent planner and human/XR inputs are deterministic or synthetic. **No pretrained Cosmos inference, live headset, haptic interface, or hardware deployment is claimed.**

## How Physical AI works — from goal to action

![Physical AI loop — goal, sensing, reasoning, planning, control, action, feedback and learning, with a real robot](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

This diagram explains how a goal becomes measured robot behaviour. **See the complete loop before choosing a lab:** the robot observes the world, interprets the task, plans, checks motion and acts. Feedback corrects errors during execution; accumulated experience can improve future policies. It also shows the inputs, outputs and robotics platforms learners will encounter.

**[Open the first UR10e lesson](docs/UR10E_LEARNING_PATH.md#lab-01--3d-feedback-reaching)** · **[Conceptual foundations](docs/START_HERE.md)**

## One checkout, one supported course version

**Use the `main` branch for learning.** Development branches are temporary reviews, not separate course editions. From your existing checkout, first run `git status --short`; if you have local changes, back them up before switching branches. Then use:

```powershell
git switch main
git pull --ff-only
python -m pip install -e ".[dev]"
python -m physical_ai_lab.ur10e_smoke --steps 400
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/**. The **built-in orbitable 3D view** uses actual UR10e positions calculated by MuJoCo and needs no graphics packages or GPU. Its link drawings are schematic. To get the **higher-detail official MuJoCo Studio viewer** as well, install `python -m pip install -e ".[dev,studio]"` in the same Python environment, restart Uvicorn and choose **Open higher-detail MuJoCo Studio**. If Studio fails, the teaching simulator and measurements still work. Check the full error under the page's viewer message; a `503` from `/api/studio/start` is a viewer launch failure, not automatically a physics failure. For Windows security policy restrictions, use Docker Desktop with Linux containers.

## Start with a real UR10e in MuJoCo (six joints, true 3D)

The Academy's **default Labs 01–03 now use Google DeepMind MuJoCo Menagerie's real UR10e model**, with six revolute joints, physics, position actuation, collision geometry and optionally verified original 3D meshes. The tutorial sits **beside an orbitable 3D projection of measured MuJoCo link positions**. Optional official MuJoCo Studio shows the original robot meshes when installed.

<details><summary>Windows (recommended): Docker Desktop with Linux containers</summary>

With **Docker Desktop running in Linux container mode**, inside your authorised checkout on the UR10e development branch:

```powershell
cd D:\Physical-AI-Academy
git fetch origin
git switch main
git pull --ff-only
docker compose down
docker compose up --build
```

Open **http://localhost:8000**. The built-in 3D simulation starts with the lesson. Optionally select **Open higher-detail MuJoCo Studio** after installing the Studio extra. Docker runs Python 3.14 inside Linux, avoiding Windows Smart App Control blocking MuJoCo's DLLs. If the browser cannot embed the Studio viewer, open its 3D link in a second tab. The model assets are checksum-verified when downloaded during setup; a clearly labelled UR10e collision-geometry fallback remains available if offline.

</details>

<details><summary>Linux / macOS / WSL2: use Python and MuJoCo directly</summary>

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
git switch main
git pull --ff-only
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,studio]"
python -m physical_ai_lab.ur10e_assets --install
python -m physical_ai_lab.ur10e_smoke --steps 1000
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://localhost:8000**. For Windows PowerShell and an alternative Codespaces route, follow [Start Here](docs/START_HERE.md) and [Windows 3D setup](docs/RUN_WITH_3D.md). A physical UR10e or NVIDIA GPU is **not** required.

</details>

| Lesson | Same real UR10e model with a new concept | What to measure |
| --- | --- | --- |
| **01 Feedback** | MuJoCo 6-axis arm, Jacobian DLS controller | TCP error (m), joint angles (rad), gain |
| **02 Perception** | Same arm with **synthetic** noisy/missing target observations | True vs observed target error, dropped observations |
| **03 Motion planning** | Same arm with a real MuJoCo collision obstacle and bounded waypoint search | Planned path, contact events, TCP error |

See [the self-contained UR10e learning path](docs/UR10E_LEARNING_PATH.md), [exact simulator choice](docs/RUN_WITH_3D.md), and [model source and licence](physical_ai_lab/models/ur10e/SOURCE.md). The original 2-joint course experiment remains at **`/legacy/planar`**, with its older Lab 02 and 03 pages at **`/legacy/lab02`** and **`/legacy/lab03`**.

**Scope:** Advanced Labs 04–15 still use their established specialist simulations. They have *not* been silently re-labelled as UR10e policies, grippers or robot-hardware demonstrations. Their UR10e adapters will be added only with real measured evaluation.

## Learn the most in the least time

Each lesson follows the same short loop: **look at the mechanism (5 min) → predict (5 min) → run and vary one thing (20–30 min) → compare real evidence (10 min) → explain a failure (5 min)**. Times are guidance, not a guarantee of mastery.

| Your starting point | Best route |
| --- | --- |
| New to robotics | [90-minute orientation](docs/LEARN_IN_90_MINUTES.md), then Labs 01–03 and the visual diagrams |
| Comfortable with Python and linear algebra | [Practical builder route](docs/FAST_TRACK.md): Labs 01–10 in order |
| Interested in intelligent robots | Foundations 01, 08, 10–12 → [agentic robotics](docs/LESSON_13.md) → [teleoperation](docs/LESSON_14.md) → [XR/VR](docs/LESSON_15.md) |
| Building an advanced project | Complete the [shared-autonomy capstone](docs/SHARED_AUTONOMY_CAPSTONE.md), then investigate actual pretrained models with the [Cosmos studio](docs/COSMOS_AND_MODERN_MODELS.md) |

## The 15-lab curriculum

| Lab | Practical question | What you run or measure |
| --- | --- | --- |
| [01 · Robot control](docs/UR10E_LEARNING_PATH.md#lab-01--3d-feedback-reaching) | How does a UR10e reach a target? | Six-joint UR10e, 3D DLS control and measured TCP error |
| [02 · Perception](docs/UR10E_LEARNING_PATH.md#lab-02--perception-errors-same-ur10e) | How does observation uncertainty affect a UR10e? | Six-joint UR10e, **synthetic** noisy/missing 3D target measurements |
| [03 · Motion planning](docs/UR10E_LEARNING_PATH.md#lab-03--obstacle-and-bounded-waypoint-planning) | Can the UR10e avoid an obstacle? | Six-joint UR10e, bounded collision-checked waypoints and MuJoCo contacts |
| [04 · Imitation learning](docs/LESSON_04.md) | Can a student learn a teacher's actions? | Demonstration dataset, imitation policy and held-out rollout |
| [05 · Physical grasping](docs/LESSON_05.md) | Did the object really lift? | MuJoCo free block, contact/friction and missed-grasp control |
| [06 · Robot datasets](docs/LESSON_06.md) | What makes robot experience reusable? | Time-stamped state/action recording and replay |
| [07 · Reinforcement learning](docs/LESSON_07.md) | Does learned behaviour beat a baseline? | Tabular Q-learning on a one-axis MuJoCo rail |
| [08 · Robot action contract](docs/LESSON_08.md) | Can a model action safely reach a robot? | Unit, frame, timing and limit checks through a policy gateway |
| [09 · Learned policy gateway](docs/LESSON_09.md) | Can a trained controller work over HTTP? | Trained Q-policy, validated HTTP actions and held-out MuJoCo runs |
| [10 · Robot embodiment](docs/LESSON_10.md) | Does a model's action space match this robot? | Two-joint robot, action validation and checkpoint-feature preflight |
| [11 · Numerical world model](docs/LESSON_11.md) | Can learned dynamics improve a controller? | Fitted state transitions, candidate futures and MPC evaluation |
| [12 · Task reasoning](docs/LESSON_12.md) | Can a robot verify an ordered plan? | Rule-based inspect-before-sort with measured postconditions |
| [13 · Multi-agent LLM/VLM robotics](docs/LESSON_13.md) | Who checks an AI planner before the robot acts? | Planner → critic → safety gate → MuJoCo; optional real-model endpoint |
| [14 · Teleoperation](docs/LESSON_14.md) | How does a person retain control of robot motion? | Cartesian commands, Jacobian mapping, deadman and clutch |
| [15 · XR/VR retargeting](docs/LESSON_15.md) | How do tracked controller poses become robot actions? | Timed 6D pose recording, frame mapping and bounded MuJoCo commands |

**[Open the numbered lesson index](docs/WHAT_NEXT.md)** for prerequisites, source links and direct access to all 15 lessons. A lesson's *claimed scope* is intentionally narrower than a complete industrial robot application.

## Final integrated experiment: human + agent + robot

In the **[shared-autonomy capstone](docs/SHARED_AUTONOMY_CAPSTONE.md)**, a grounded task passes the planner and safety gate, the operator temporarily takes control, and autonomous control resumes from the **same measured MuJoCo robot state**.

```bash
physical-ai-agentic --source fixture --out results/agentic_lab13.json
physical-ai-teleop --out results/teleop_lab14.json
physical-ai-xr --out results/xr_lab15.json
physical-ai-shared-autonomy --out results/shared_autonomy.json
```

Open **/capstone** to inspect the time-varying control mode and actual recorded target error. These default commands do not call an external model or connect a headset.

## Actual models and external ecosystems

The **[model explorer](docs/MODELS_HANDS_ON.md)** and [modern Cosmos integration guide](docs/COSMOS_AND_MODERN_MODELS.md) link to the original repositories, checkpoints and frameworks for **Cosmos 3, Cosmos Reason2, Cosmos Policy, Qwen3-VL, Qwen-VLA and LeRobot**.

Lab 13 can send a *proposal* to a separately running compatible LLM/VLM server. Its output must pass the critic and robot-action safety checks. A model link, compatible tensor shape, or HTTP response is **not** evidence of a successfully evaluated pretrained robot policy.

For hardware and data-collection research, start with the official **[Open-TeleVision](https://github.com/OpenTeleVision/TeleVision)**, **[XRoboToolkit](https://xr-robotics.github.io/)** and **[LeRobot](https://github.com/huggingface/lerobot)** resources. Actual headset tracking, stereo video, force feedback and robot-specific calibration are separate tasks.

## Check your understanding and evidence

**[30 concept checks](docs/PRACTICE_AND_CHECKPOINTS.md)** · **[Visual Atlas](physical_ai_lab/web/visuals.html)** · **[Skills and evidence checks](docs/SKILL_PASSPORT.md)** · **[Latest release limitations](docs/COMPLETION_CRITERIA.md)**

The Robot Skill Passport still evaluates **earlier industry benchmark formats**. It is retained for reproducibility and must not be mistaken for assessment of the revised agentic/teleop/XR labs.

## Optional industry experiments (archived, not discarded)

The previous [moving-target tracking](docs/archive/LEGACY_LESSON_13.md), [conveyor contact transfer](docs/archive/LEGACY_LESSON_14.md) and [renderer-dependent camera-guided pickup](docs/archive/LEGACY_LESSON_15.md) remain as optional exercises. Their commands, validation requirements and results are documented there; they are **not** the active Labs 13–15.

## Validation and contributions

See **[validation evidence](docs/VALIDATION.md)** and **[what is still missing](docs/COMPLETION_CRITERIA.md)**. The original physics experiments have historical successful CI runs, but **the current refocused release is not yet fully validated**. Do not assume tests passed solely because source and diagrams were committed.

Contributions should include an executable example, original model/dataset sources, a clearly defined action/observation contract, a real measured success criterion, a negative control, and tests. Keep synthetic examples, real simulator evidence and physical robot performance clearly labelled.

**Start with [installation and your first moving robot](docs/START_HERE.md), then follow [Lab 01](docs/LESSON_01.md).**
