# Start here — Physical AI Academy

The fastest way to understand Physical AI is to follow the chain **observation → interpretation → decision → validated action → physical outcome → feedback**. Use this page to pick the smallest experiment that answers your question.

![Exact illustrated Physical AI Academy 15-lab curriculum](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/1522680a-7429-4d34-aff6-049f35f42349.png)

### The complete robot learning loop

![Physical AI from goal, sensing and reasoning to robot action and feedback](https://d2ol7oe51mr4n9.cloudfront.net/user_3LomayBJrf7Eok7Epyezae1osqJ/6778ab39-b4d4-45e5-ac49-ddd803bfff00.png)

## First successful run (10–20 minutes)

Install once from the repository root:

```bash
python -m pip install -e ".[dev]"
physical-ai-lab --steps 1200 --out results/lab01.json
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open `http://localhost:8000/learn`. In Lab 01, change one controller parameter, rerun and compare end-effector error. If your platform cannot import MuJoCo, resolve that before moving to world models, teleoperation or XR.

## Four routes — choose one, not all

| You want to… | Follow this sequence | Proof of understanding |
| --- | --- | --- |
| Learn Physical AI rapidly | [90-minute route](LEARN_IN_90_MINUTES.md) → 01, 03, 07 and 08 | Explain state, observation, action, units and failure |
| Build a robot-learning foundation | Labs 01–10 using the [fast-track table](FAST_TRACK.md) | Record a baseline, held-out metric and negative control |
| Build LLM/VLM-driven robots | 01 → 08 → 10 → 11 → 12 → [13 agentic](LESSON_13.md) | Reject an ungrounded planner proposal before motion |
| Build human-in-the-loop robots | 01 → 08 → 10 → [14 teleop](LESSON_14.md) → [15 XR](LESSON_15.md) → [capstone](SHARED_AUTONOMY_CAPSTONE.md) | Show actual clutch/deadman hold and robot recovery |

## How to use every lesson

1. **See:** inspect the labelled diagram and identify the robot, sensor, controller and evaluation data.
2. **Predict:** choose a parameter and state what you expect to change.
3. **Run:** execute the exact command in the lesson. Save its JSON.
4. **Break:** try the negative control. A passed motor command must not become a fabricated task success.
5. **Explain:** compare measured error and failures. Only then continue.

Each laboratory has an educational baseline, a stated measurement and limits. The advanced model and XR branches require hardware or separately installed weights **only when you choose to use them**.

## The ideas you must keep separate

| Concept | Academy example | Do not confuse it with |
| --- | --- | --- |
| Image input | Lab 02 synthetic RGB | A live calibrated RGB-D sensor |
| Numerical world model | Lab 11 fitted state-transition model | Cosmos video-world foundation-model inference |
| Agentic reasoning | Lab 13 deterministic planner/critic/gate | Verified pretrained LLM/VLM reasoning |
| Human teleoperation | Lab 14 recorded/synthetic Cartesian input | Live haptic leader, force reflection or real robot |
| XR retargeting | Lab 15 timestamped 6D pose recordings | A native OpenXR headset session or live stereo VR |
| Real model links | [Cosmos studio](COSMOS_AND_MODERN_MODELS.md) | Proof that checkpoints ran successfully |

## More detailed guides

**[All 15 lessons](WHAT_NEXT.md)** · **[Fast-track timetable](FAST_TRACK.md)** · **[Concept cheat sheet](CHEAT_SHEET.md)** · **[Cosmos and other real models](COSMOS_AND_MODERN_MODELS.md)** · **[Completion and validation](COMPLETION_CRITERIA.md)**

For an applied final exercise, use the [human + agent + robot shared-autonomy capstone](SHARED_AUTONOMY_CAPSTONE.md).
