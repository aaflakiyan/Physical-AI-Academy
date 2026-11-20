# The 90-minute Physical AI orientation

![A real robot illustrates how sensing, reasoning, planning, feedback and action fit together](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

This is a **guided first encounter**, not a promise to finish all 15 labs or master robotics in 90 minutes. Allow extra time for dependency installation. The aim is to understand one full loop: **sense → decide → validate → act → measure**.

## Before starting

Install the Academy from the repository root (Python 3.11 or 3.13):

```bash
python -m pip install -e ".[dev]"
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Keep the server running and open `http://localhost:8000/learn`. The [illustrated roadmap](../physical_ai_lab/web/academy-roadmap.svg) gives the big picture. If a MuJoCo command cannot run on your platform, read the lesson and concept checks but **do not report the physics experiment as completed**.

## A realistic 90-minute route

| Time | Do | One thing to understand |
| --- | --- | --- |
| 0–10 min | Look at [the concepts cheat sheet](CHEAT_SHEET.md) and the [15-lab image](../physical_ai_lab/web/academy-roadmap.svg) | Robot *state* ≠ what a sensor observes; a requested action ≠ achieved motion |
| 10–30 min | Run [Lab 01](LESSON_01.md): `physical-ai-lab --steps 1200 --out results/lab01.json` | How feedback reduces position error; metres versus radians |
| 30–45 min | Explore [Lab 03's planning diagram](../assets/lab03-planning-preview.png) and [lesson](LESSON_03.md) | A collision-free end-effector path can still miss robot-link collisions |
| 45–60 min | Study [Lab 08](LESSON_08.md) and its [action-contract image](../physical_ai_lab/web/action-contract.svg) | A model proposal needs unit, timestamp, frame and limit checks |
| 60–75 min | Open [Lab 13](LESSON_13.md) and its [planner–critic–safety diagram](../physical_ai_lab/web/agentic-architecture.svg) | Multi-agent reasoning does not remove the need for physical verification |
| 75–90 min | Examine [teleoperation](LESSON_14.md), [XR retargeting](LESSON_15.md) and answer questions at `/practice` | Why deadman, clutch, coordinate frames and latency matter |

In a short orientation, **reading a later lesson is not the same as executing its benchmark**. Run the detailed experiments when ready.

## Continue with one chosen pathway

- **Robot learning:** Labs 04–07, then 09–10.
- **Planning and reasoning:** Labs 03, 08, 11–13.
- **Human-in-the-loop robots:** Labs 08, 10, 14–15 and the [shared-autonomy capstone](SHARED_AUTONOMY_CAPSTONE.md).
- **Pretrained models:** [Cosmos 3 and modern models](COSMOS_AND_MODERN_MODELS.md) after learning the action/embodiment compatibility rules; heavyweight weights and native XR devices are optional external dependencies.

## A useful five-question self-test

Explain, without copying the lesson: What was observed? What was the controller allowed to command? What frame and units were used? Which measurement proved success? Which negative control would have exposed a false success?

If one of these is unclear, that is the next concept worth studying. Use the [fast-track route](FAST_TRACK.md) for complete experiments and [completion criteria](COMPLETION_CRITERIA.md) for the current implementation boundary.
