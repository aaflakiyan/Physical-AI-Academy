# Physical AI Academy — accurate release status (19 November 2026)

**Verdict: local CPU simulation candidate verified; advanced integrations NOT FINISHED.** There are 15 active educational labs and optional archives. The last three active labs have been refocused on multi-agent LLM/VLM planning, teleoperation and XR retargeting. This is not yet a verified all-in-one Physical AI runtime.

## Educational labs implemented or authored

- [x] Labs 01–10: robot control, elementary synthetic vision, collision-aware planning, imitation, contact grasping, datasets, tabular Q-learning, action validation, learned HTTP policy and explicit embodiment contracts
- [x] Lab 11: learned numerical dynamics with MPC in a small MuJoCo task — **not** a video-generating world-action foundation model
- [x] Lab 12: rule-based goal decomposition with measured MuJoCo subtask outcomes — **not** a pretrained robot reasoning LLM
- [x] **Lab 13:** planner, critic, safety gate and MuJoCo execution with deterministic baseline; optional real LLM/VLM chat-completions endpoint and externally supplied image
- [x] **Lab 14:** bounded Cartesian-velocity teleoperation, deadman/clutch, joint validation and MuJoCo trace logging; the default operator trace is synthetic
- [x] **Lab 15:** validated 6D XR-style pose recordings, clutch reanchoring and MuJoCo retargeting; **no native headset or stereo stream has been verified**
- [x] [Cosmos 3 and modern models](COSMOS_AND_MODERN_MODELS.md): actual official source links, model roles, resource caveats and an optional external Reasoner connection path
- [x] Updated [illustrated 15-lab map](../physical_ai_lab/web/academy-roadmap.svg), [technical diagrams](../physical_ai_lab/web/visuals.html) and [30 concept-check questions](../physical_ai_lab/web/practice.html)

The old moving-target, conveyor contact and actual RGB-pickup examples remain as **archived optional industry extensions**, not core Labs 13–15. Their earlier MuJoCo evidence does not establish success of new AI/XR experiments.

## Outstanding before an advanced, end-to-end Physical AI claim

- [ ] Re-run all new Labs 13–15 in CI on supported platforms; inspect genuine outputs and fix any failures. Recent GitHub Actions jobs report failure **before recording steps**, so this status is unresolved.
- [ ] Run and record actual **pretrained LLM/VLM reasoning** (model name, weight revision, image input, runtime, latency and grounding accuracy), against strict rejection and task-success baselines.
- [ ] Run **actual Cosmos 3** reasoning and Cosmos-family video/world generation on suitable GPU hardware; distinguish model reasoning, generated futures and actual robot actions.
- [ ] Run a **pretrained VLA action policy** in its compatible robot simulator with measurable held-out task outcomes. Generic 2D action-contract compatibility is not enough.
- [ ] Connect an **actual OpenXR headset** with calibrated stereo views, controller/hand poses, measured end-to-end latency, clutch, deadman and reset behaviour.
- [ ] Connect a supported haptic or leader-follower device; evaluate force feedback, singularity handling, operator intervention and teleop-data quality.
- [ ] Add an integrated **LLM/VLM planner → verified motion → human XR override → recovery → measured outcome** capstone with independent failures and reproducible traces.
- [ ] Build/verify ROS 2 and wider robot adapters, failure recovery and real-world safety only on explicitly supported platforms.
- [ ] Independent rendering/video evidence, browser automation tests, updated model links/licences/dependencies and consistently successful release CI.

## Completion rule

A model page, a nice diagram, a mocked response or a synthetic controller input does not qualify as proof of actual model/headset/robot integration. Only recorded, reproducible execution with clearly specified software, hardware, checkpoints, task outcomes and negative controls can close those gates.


## 26 December 2026 — simulation release candidate

All 15 local CPU teaching workshops and the shared-autonomy capstone have been executed. See [combined validation](SIMULATION_CANDIDATE_VALIDATION.md) for commands and results. This is a candidate, not an approved release: cross-platform CI/Docker and the optional full-mesh Studio browser path remain unverified. The optional pretrained model and hardware milestones above are separate; they do not prevent the CPU simulation learning path from being assessed. No real device commissioning or pretrained checkpoint evaluation is claimed.
