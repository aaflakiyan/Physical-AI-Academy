# Physical AI Academy — historical launch and curriculum blueprint

> **Historical proposal, not the active learner sequence.** This document sketches an earlier idea for 16 separate teaching repositories. The Academy currently uses **15 active labs in one repository**. Follow [the current lessons](WHAT_NEXT.md), [the course development plan](COURSE_DEVELOPMENT_PLAN.md) and [validated status](COMPLETION_CRITERIA.md) for implementation.

**Working title**, not a checked trademark. Prepared 16 November 2026.

## Promise

Learn Physical AI by building, training, evaluating and (optionally) deploying real robotics workflows. Every project has an executable simulation task, a measurable target, a reproducible baseline, a lesson, a short experiment, a failure case and a graded extension.

**Differentiator:** evidence-based robot learning: examples are explained at the level of actions, units, reference frames, control rates, data, actual physics, and physical task metrics. Avoid claiming a VLA or an agent is safer or more capable unless repeated evaluations justify the claim.

## Earlier proposal: 16 teaching repositories (not implemented as listed)

| Repo | Title | Key concepts | Working student project | Simulator | Output / benchmark |
|---|---|---|---|---|---|
| 01 | Your first robot | MJCF, robot states, units, joints, servo control, FK, Jacobians, DLS | 2-DOF arm reaches targets | MuJoCo | Position error and 20 seeded episodes |
| 02 | A real manipulator | URDF/MJCF, DoF, frame transforms, IK, task-space control, joint limits | Franka or UR5e target reaching | MuJoCo; Isaac parallel | Workspace coverage, safety-limit violations |
| 03 | See, then act | Cameras, pinhole model, calibration, RGB/depth, OpenCV, segmentation, IBVS/PBVS | Camera-guided grasp-point alignment | MuJoCo; Isaac sensor extension | Pixel/pose error and occlusion robustness |
| 04 | Force and contact | Contact physics, friction, force/torque, impedance/admittance, hybrid control, tactile | Peg alignment and insertion | MuJoCo; Isaac optional | Success, peak force and collision count |
| 05 | Teleoperate and record | Coordinate frames, 6D commands, rate limits, latency, demonstration capture, LeRobot schemas | Record 50+ demonstrations | MuJoCo | Valid dataset with synchronised timestamps |
| 06 | Imitation learning | BC, ACT, diffusion policy, chunking, DAgger, dataset bias, train/test split | Train demonstrator-following arm | MuJoCo | Success on held-out target/scene seeds |
| 07 | Reinforcement learning | MDP, rewards, PPO/SAC, vectorisation, curriculum, domain randomisation | Learn reaching or pushing from scratch | MuJoCo / MuJoCo Playground | Training curves and held-out evaluation |
| 08 | Perception-to-action | Multimodal policies, temporal fusion, visual encoder, proprioception, action spaces | Visual manipulation policy | MuJoCo; Isaac later | Generalisation under lighting/object changes |
| 09 | Language-conditioned robots | VLM vs VLA, action tokenisation, ACT/flow/diffusion heads, SmolVLA and openpi concepts | Instruction-conditioned pick/place | MuJoCo + LeRobot integrations | New instruction/task success |
| 10 | World models | Predictive latent dynamics, video/action prediction, planning with model error, uncertainty | Learn predictive dynamics and MPC | MuJoCo | Prediction error versus horizon + actual task success |
| 11 | Agentic robot skills | Planning, tool use, skill primitives, state machines, verification, VLM grounding | Language → validated robot skills | MuJoCo | Verified actions, unsupported claims flagged |
| 12 | Sim-to-real | Dynamics ID, delay, sensor mismatch, randomisation, calibration, system ID | Transfer to test variants; optional physical robot | MuJoCo → Isaac / hardware | Robustness versus unseen dynamics |
| 13 | ROS 2 integration | Nodes, QoS, joint states, TF2, MoveIt, controllers, synchronisation | ROS 2 robot task orchestration | MuJoCo / Isaac ROS bridge | Message rates, latency, task success |
| 14 | Mobile and legged AI | Locomotion, MPC/RL, state estimation, planning, whole-body control | Quadruped navigation or mobile manipulation | MuJoCo / Isaac Lab | Travel/task success and energy proxy |
| 15 | Dexterous and safe robotics | Hands, tactile/force, contact-rich manipulation, shielded policies, OOD tests | Grasp and reorient object with failure reporting | MuJoCo / Isaac advanced | Grasp success, peak forces, failure taxonomy |
| 16 | Frontier Physical AI capstone | VLA post-training, world-action models, embodied reasoning, agent evaluation, simulation-to-robot | Multi-step autonomous manipulation system | MuJoCo core, Isaac optional | Independent seeded benchmark + evidence report |

Publish repos in batches, not 16 at once. Only ship the next lesson once the previous one is fully tested and documented.

## Current research concepts tracked by a *living* syllabus

### Foundation, control and planning
- Rigid-body dynamics, system identification, MPC, differential IK, impedance/admittance, visual servoing, contact modelling and constraints
- Task-and-motion planning, skill libraries, whole-body controllers, multi-arm coordination

### Learning and data
- Behaviour cloning, DAgger, inverse reinforcement learning, off-policy/on-policy RL, constrained RL
- Data engines, teleoperation, robot demonstration quality, cross-embodiment dataset formatting, action chunking and real-time inference
- Sim-to-real, test-time adaptation, curriculum learning, synthetic data, differentiable/parallel simulation

### Foundation and world models
- Multimodal robot transformers, vision-language-action policies, flow matching, diffusion action policies, autoregressive action tokens
- Vision-language understanding versus low-level actuation, hierarchical policies, open-world and long-horizon generalisation
- Latent and video world models, predictive uncertainty, world-action models, model-based control and closed-loop evaluation
- Embodied reasoning, spatial representations, 3D occupancy/point clouds, memory and physical grounding

### Systems, safety and evaluation
- Latency, safety envelopes, joint limits, contact forces, collision checks and out-of-distribution tests
- CPU/GPU simulation, simulators and hybrid physics backends, sensor and actuation timing, batch testing
- Robotics model cards, reproducibility, ablations, held-out tasks, uncertainty, reporting failure honestly

All topical modules should list a tested reference implementation and compatible version numbers. Treat new models as optional research extensions until their public code, weights, licensing, compute budgets and test tasks have been verified.

## Repo-wide standard

Every public repo must include:

1. A short human-first lesson: what problem, what concepts and where the method fails.
2. A one-command install where practical plus a strict compatibility matrix for OS, Python and simulator.
3. A runnable **non-AI baseline**, trained/better baseline when relevant, and honest comparisons.
4. An exact task specification: state/observation/action/reward units, reference frames, frequency, done criteria.
5. A reproducible evaluation: seeds, held-out tests, success metric, negative cases and JSON/CSV export.
6. At least one screenshot/GIF of an **actual executed** run; no generated image presented as experiment evidence.
7. Tests: unit, simulation smoke, regression and optional hardware safety checks.
8. Hardware/compute guide: free CPU, gaming GPU, cloud/high-end options.
9. Troubleshooting, version notes, grading rubric, solutions in a separate instructor branch or private course material.
10. Asset, code, model and dataset licences plus attribution and limitations.

## Simulation architecture

Maintain a simple teaching-facing contract:

- `TaskSpec`: target geometry, observation schema, action specification, units and success criterion.
- `Policy`: function mapping observation + optional goal to action.
- `EnvironmentAdapter`: `reset(seed)`, `step(action)`, `observe()`, `render()` and `close()`.
- `Evaluator`: fixed seeds, episode budget, metrics, logging, reproducibility report.

A task may have `mujoco` and `isaac` implementations, but **validate them independently**. Frame conversion, action timing, contact physics and photometric differences require specialised tests; identical observations do not imply identical dynamics. Promote projects as `MuJoCo-tested`, `Isaac-tested`, `both-tested`, or `experimental` — never assume compatibility.

Recommended version matrix baseline on 16 November 2026:

- MuJoCo 4.0.1 (released 11 November 2026) — default track.
- Isaac Sim 6.2.0 (released October 2026) — advanced optional track; supported workstation with NVIDIA RTX GPU and 16 GB VRAM minimum, 32 GB system RAM.
- LeRobot 0.7.0 (released 5 November 2026), as a separate environment to avoid dependency collisions.
- Pin and test the exact Isaac Lab version verified with Isaac Sim 6.2.0; do **not** reuse a guessed compatibility pairing.

## Student experience

For each lesson, the student sees: 90-second project preview; 15-minute concept explanation; install and one command; visual simulation; guided baseline; controlled experiment; small challenge; passing tests; rubric; shareable output; next-course link.

For the website: 'Start learning' → select prerequisites/hardware → launch matching lab → embedded GIF and README → optional explanatory video → run code locally/Colab/hosted as supported → submit benchmark output → progress and certificate (completion, not an accredited qualification).

## Selling it: proposal to test, not established market prices

**Audience:** MSc/PhD robotics/AI students; software/ML developers moving into Physical AI; university teaching groups; company teams needing simulation+VLA foundations.

**Free (trust/discovery):** labs 01–03, code, short lessons, 2–3 practical YouTube walkthroughs, newsletter and reproducible benchmark examples.

**Self-paced (£99–£199 pilot):** 8–12 core labs, instructional videos, quizzes, curated solutions, setup help articles, progress tracking and updates for an explicitly stated term.

**Cohort (£349–£699 pilot):** limited 4–6-week guided experience, weekly live build/debug sessions, office hours, capstone feedback, moderated community and project review.

**University/company workshop (quote individually):** 1–2 day workshop, controlled environment setup, customised manipulation exercises, team support; agree on licensing, IP and support levels.

Prices above are **starting hypotheses**. Validate with presales and interviews before significant production investment.

### Suggested 12-week release schedule

- Weeks 1–2: validate target audience; build landing page, waiting list, course trailer and fully working lab 01.
- Weeks 3–4: finish labs 02–03; publish three teaching videos; gather 10–15 learner conversations and technical friction reports.
- Weeks 5–6: launch 2-hour free workshop; measure how many registrants install and complete lab 01; start pre-orders for limited cohort only when content outline and delivery dates are concrete.
- Weeks 7–8: labs 04–05; stabilise tested install matrix; recruit and onboard pilot learners.
- Weeks 9–10: publish labs 06–07; run small pilot and collect issue reports, completion evidence and feedback.
- Weeks 11–12: refine onboarding, testimonials with consent, pricing and course; decide whether to scale.

### Quality gates before a paid launch

- Fresh-machine install tests on at least one Windows and one Ubuntu setup (when claiming Windows support).
- CI tests green across documented Python versions; instructor follows all commands from zero.
- At least 80% of pilot students who attempt setup can run a first task with documented support.
- Course results clearly distinguish simulation, trained model inference, real hardware and aspirational plans.
- Payments, refund rules, privacy notice, support expectations, tax/VAT obligations, accessibility and licences reviewed.

### Channel strategy

1. GitHub: teach through useful repos, not artificial star-chasing. Each README links to the next lab and one home page.
2. YouTube: teach one visible failure and its fix in 8–15 minutes; short clips demonstrate before/after with metrics.
3. LinkedIn: weekly short posts with actual simulation clips and reproducible performance numbers.
4. Live workshop: 'Train your first robot in simulation' as an audience-conversion event.
5. Email list: release one reproducible mini-project or research reading/update each fortnight; invite to pilot only after value delivery.

Be careful about university employment agreements, project IP, access to lab video, industrial partner data, logos, and students'/colleagues' work; write original curriculum code and use permissively licensed third-party models with attribution.

## Primary official resources

- https://mujoco.readthedocs.io/en/latest/changelog.html
- https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/download.html
- https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html
- https://github.com/google-deepmind/mujoco_menagerie
- https://github.com/google-deepmind/mujoco_playground
- https://developer.nvidia.com/isaac/lab
- https://huggingface.co/docs/lerobot/index
- https://github.com/huggingface/lerobot/releases
- https://github.com/Physical-Intelligence/openpi
- https://github.com/isaac-sim/IsaacLab-Arena
