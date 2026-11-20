# Physical AI Academy

![Physical AI Academy — exact 15-lab illustrated poster supplied for the course](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

**Learn robotics by seeing the system, running the experiment, breaking an assumption and checking what really happened.**

Physical AI Academy is a free, Python-first course with **15 guided laboratories**, a visual learning portal and a shared-autonomy capstone. It starts with robot control and builds towards learned policies, world models, multi-agent decision-making, teleoperation and XR/VR pose retargeting.

**[Start here: install and move an arm](docs/START_HERE.md)** · **[Run official 3D MuJoCo on Windows/Linux/macOS](docs/RUN_WITH_3D.md)** · **[MuJoCo scene progression](docs/SCENE_PROGRESSION.md)** · **[Course development plan](docs/COURSE_DEVELOPMENT_PLAN.md)** · **[15-lab visual roadmap](physical_ai_lab/web/academy-roadmap.svg)** · **[Fast-track study plan](docs/FAST_TRACK.md)** · **[Visual Atlas](physical_ai_lab/web/visuals.html)** · **[Honest completion status](docs/COMPLETION_CRITERIA.md)**

> **Current status:** Teaching implementations and runnable MuJoCo examples are available, but the revised Labs 13–15 and integrated capstone still require a fully successful current CI run. The default multi-agent planner and human/XR inputs are deterministic or synthetic. **No pretrained Cosmos inference, live headset, haptic interface, or hardware deployment is claimed.**

## How Physical AI works — from goal to action

![Physical AI loop — goal, sensing, reasoning, planning, control, action, feedback and learning, with a real robot](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

This diagram explains how a goal becomes measured robot behaviour. **See the complete loop before choosing a lab:** the robot observes the world, interprets the task, plans, checks motion and acts. Feedback corrects errors during execution; accumulated experience can improve future policies. It also shows the inputs, outputs and robotics platforms learners will encounter.

**[Open the first lesson](docs/LESSON_01.md)** · **[Conceptual foundations](docs/START_HERE.md)**

## Start in five steps — one working MuJoCo arm

**Begin with the [complete Start Here guide](docs/START_HERE.md).** Install Git, Python 3.11–3.14 and authenticate with GitHub to access this **private repository**. On macOS/Linux:

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,studio]"
physical-ai-doctor --json
physical-ai-demo --scene reach --steps 1200 --out results/first-arm.json
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/learn**. Leave the server terminal running. The doctor loads the actual MuJoCo model and advances physics; if it does not report `course_ready: true`, follow [troubleshooting](docs/START_HERE.md#troubleshooting). **Windows uses different venv activation commands** in the Start Here guide. On Windows 11 with **Smart App Control**, a blocked native MuJoCo DLL requires a supported [Codespaces/WSL2 route](docs/WINDOWS_SMART_APP_CONTROL.md), not an unsafe security-policy workaround.

**Real 3D is now available for Labs 01–03:** click **Start live 3D → Open 3D MuJoCo viewer** in the lesson. This starts the **official MuJoCo Studio WebViewer** on port 8080, which displays the **same physics model and state** controlled by that lab's sliders and buttons. The lesson's labelled 2D schematic is still available for explanation. The WebViewer opens in a separate browser tab because WebAssembly requires appropriate browser security headers; it is **not a disconnected demo**. Studio is optional for CPU-only physics labs. See [setup, privacy and platform choices](docs/RUN_WITH_3D.md).

**Windows users:** for the most reproducible local setup on Windows with Smart App Control, use the included **Docker Compose Linux container with Python 3.14** (requires Docker Desktop / WSL2 virtualisation). From an authorised checkout run `docker compose up --build`, then open **http://localhost:8000**. No Windows MuJoCo DLL is loaded. **WSL2** is an equally valid local route without Docker Desktop, and **Codespaces** is the cloud option with possible quotas or charges. Native Windows remains supported when policy permits its library loading.

A separate desktop visualisation is still available via `python -m pip install -e ".[render]"` and `physical-ai-demo --scene reach --viewer`, but that **CLI demo is not connected to the website's sliders**.

**Build on one robot:** Lab 01 moves the two-joint arm, Lab 02 adds synthetic RGB target observations to the same arm, and Lab 03 adds an obstacle and collision-checked motion planning. Grasping and reinforcement learning introduce different gripper/rail embodiments when the physics task requires them. The [scene-by-scene map](docs/SCENE_PROGRESSION.md) identifies the actual models and limitations for all 15 lessons.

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
| [01 · Robot control](docs/LESSON_01.md) | How does a robot reach a target using feedback? | MuJoCo two-joint arm, controller gain and measured reach error |
| [02 · Vision basics](docs/LESSON_02.md) | How are pixels turned into target estimates? | **Synthetic** RGB target detection and calibration error |
| [03 · Motion planning](docs/LESSON_03.md) | How do we avoid collisions? | Collision-checked A*, waypoints and MuJoCo link clearance |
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
