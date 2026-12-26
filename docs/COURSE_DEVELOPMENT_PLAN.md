# Physical AI Academy — development plan and coverage audit

**Reviewed 20 November 2026 against the repository snapshot at `a88b812` and current official ecosystem documentation.** This page is a work plan, not proof of completed experiments. Current verification is tracked separately in [VALIDATION](VALIDATION.md) and [COMPLETION_CRITERIA](COMPLETION_CRITERIA.md).

## Current UR10e migration status (review branch)

The current primary browser teaching path now opens Labs **01–03 on the six-joint UR10e** using the pinned Google DeepMind MuJoCo Menagerie model, with optional official visual meshes, actual MuJoCo position actuators, the live Studio 3D viewport and a lesson alongside. Old planar versions are preserved under `/legacy/*`. Lab 02's new sensor source is explicitly synthetic 3D noise/missing observations, **not a rendered 3D-camera detector**. Lab 03 is a bounded waypoint search with discrete contact checks, **not a certified planner**. The remaining 12 labs still use their original physical models. Full UR10e migration depends on adapting and verifying each specific physical task; it is not complete.

The UR10e change is in a separate draft PR and requires actual Docker/CI physics and WebGL checks before merging.

## Core design decision

Keep the **15 active labs** and teach them in their existing order. Build a complete, CPU-accessible MuJoCo learning route first. Add external model integrations as **optional advanced studios**, not as mandatory requirements for beginners. Preserve the optional archived conveyor/industry experiments for applied practice.

| Stage | Current lab coverage | What is genuinely available | What needs improvement |
| --- | --- | --- | --- |
| Fundamentals | 01 control, 02 vision, 03 planning | MuJoCo planar reaching, synthetic image detection, A* and link-clearance checks | Stronger actual camera pipeline and reusable visualisation; distinguish schematic, synthetic and rendered views |
| Interaction and learning | 04 imitation, 05 grasping, 06 datasets, 07 RL | Small teacher–student policy, MuJoCo contact task, state/action replay, tabular Q-learning | A consistent task, dataset and evaluation format; test on varied objects and held-out tasks |
| Embodied policies | 08 action contract, 09 learned gateway, 10 embodiment | Explicit safety checks, small learned-policy server, robot-specific action contract | One genuinely pretrained policy evaluated on a compatible MuJoCo task; no generic drop-in claims |
| Predict and reason | 11 numerical world model, 12 task logic, 13 multi-agent orchestration | State-transition model and MPC; rule-based task execution; fixture planner with optional external endpoint | End-to-end grounded visual input, measured LLM/VLM performance, tool failures and strict safety gates |
| Human control | 14 teleoperation, 15 XR retargeting and capstone | Recorded/synthetic commands, clutch/deadman, 6D retargeting and shared MuJoCo state | Live devices, latency and recovery measurements; real hardware remains separately gated |

## Priority order (one demonstrable result at a time)

1. **First-run reliability:** a one-command environment diagnosis, working headless MuJoCo Lab 01, documented install paths and honest errors. Pass on Linux, Windows and macOS with supported Python versions.
2. **Teaching consistency:** make all 15 lessons follow the same fast, self-contained format; remove contradictions between lesson number, web page, screenshots, CLI and tests. Add short quizzes and meaningful 'change one thing' activities.
3. **Common experiment interface:** standardise run metadata, robot/scene ID, observations, actions (units/frame/frequency), reset, seeds, success/collision/latency metrics and a replay format. Ensure fixtures are never labelled as physics evidence.
4. **One tangible task across the course:** use the existing planar/rail tasks to explain fundamentals, then introduce a reachable camera-to-grasp MuJoCo task with real image frames and independent contact success checks; use it consistently for IL/RL and policy comparisons where suitable.
5. **First real learned model integration:** train/evaluate a lightweight policy on a compatible simulator. Then add a **genuine pretrained** VLA pathway with pinned weights, preprocessing, action decoder, supported embodiment and held-out evaluation. Do not imply a generic VLA can control an arbitrary robot.
6. **Physical reasoning and agents:** add an actual local/remote VLM with ground-truth comparisons; combine perception, planner, critic, safety gate and MuJoCo execution. Benchmark hallucinations, action rejection and complete task outcomes.
7. **Advanced studios and portability:** document and independently test an Isaac Lab route, LeRobot dataset/policy interoperability, Cosmos world-generation/evaluation, openpi/GR00T/Qwen-VLA adapters, ROS 2 transport and eventually hardware-in-the-loop.

## Optional integrations: what to add first

| Integration | Educational value | Core dependency? | Honest first deliverable |
| --- | --- | --- | --- |
| [MuJoCo 4.0](https://mujoco.readthedocs.io/en/4.0.1/) and [MuJoCo Studio](https://mujoco.readthedocs.io/en/latest/studio/) | Reproducible rigid-body/contact physics and optional interactive viewing | **Yes** for core physics; Studio **no** | A model-loading and physics-step smoke test, plus a runnable scene |
| [LeRobot](https://huggingface.co/docs/lerobot/index) | Standard datasets, ACT/SmolVLA, simulation and training routes | No | Export one Academy demonstration with documented schema and replay checks |
| [Isaac Lab](https://docs.nvidia.com/isaaclab/isaac-lab) / [Isaac Sim](https://developer.nvidia.com/isaac/sim) | Scalable training, scene diversity and high-fidelity sensors | No | A separately installed equivalent task with matched action contract and comparative metrics |
| [Physical Intelligence openpi](https://github.com/Physical-Intelligence/openpi) | Real π-policy inference/training patterns | No | Supported-checkpoint inference with a verified observation/action adapter |
| [NVIDIA Isaac GR00T](https://github.com/NVIDIA/Isaac-GR00T) and [Qwen-VLA](https://github.com/QwenLM/Qwen-VLA) | Embodied VLAs and multi-robot policy research | No | One independently evaluated supported embodiment and explicit resource limits |
| [NVIDIA Cosmos](https://github.com/NVIDIA/cosmos) / [Cosmos Framework](https://github.com/NVIDIA/cosmos-framework) | Visual physical reasoning and world generation | No | Native example with checkpoint identity, actual generated output and measured comparison to held-out observations |
| [ROS 2](https://docs.ros.org/en/rolling/) | Real-robot messaging, control and integration | No | Simulator-only bridge first, with safe timeout and frame/unit validation |

Avoid presenting external official model repositories as already operational inside the Academy. Model weight licences, GPU requirements and supported robot configurations must be checked per model and release.

## Definition of done for every lesson

A learner can follow its own instructions on a supported machine and: **(1)** explain the mechanism, **(2)** run the code, **(3)** inspect actual output, **(4)** change a parameter, **(5)** reproduce a failure, **(6)** answer a concept check and **(7)** follow a verified official Read more link. Actual simulator execution has a separate test gate from mocked API/logic tests. Claims are only as strong as their latest measured validation.

## Current browser 3D integration (review branch, pending end-to-end CI)

The Academy has a new official MuJoCo Studio WebViewer bridge for Labs 01–03, using their actual model and data. A 3D view opens on port 8080 while the learner controls physics via the portal. Docker Compose uses Linux Python 3.14 with localhost-only ports; Codespaces has private forwarded ports. This is not yet a validated multistudent platform or native Windows Smart App Control fix. Studio thread and MuJoCo stepping checks are configured in CI; browser WebGL rendering needs an actual browser check.

## First review evidence

From the uploaded `a88b812` snapshot, `python -m pytest -q` completed with **205 passed and 19 skipped** in an environment without MuJoCo. The skips include 18 physics-dependent cases and one opt-in graphics-rendering test. `pip install -e '.[dev]'` could not reach the package index in that review environment; the missing simulator is **not evidence that the pinned dependency is invalid**. MuJoCo 4.0.1 is an official release dated 11 November 2026. Treat the earlier GitHub Actions evidence in VALIDATION as historical until the newest full run is checked.

## 26 December 2026 — local advanced-route acceptance

Lab 09's paired-gateway draft passed 38 native/contract/API tests and an actual Chromium session including report export. Labs 10–15 and the capstone have now been exercised in local Chromium 158.0.8127.0 against the real Uvicorn/MuJoCo 4.0.1 backend; the advanced-route suite passed **62 tests without skips**. Lab 10 now includes a paired reference/hold experiment and wrong-unit negative control (57 decisions, 24.936 mm reference final error versus 410.646 mm hold; wrong-unit rejection leaves state unchanged). The EGL camera CLI produced a real 256×256 RGB frame. Lab 11 prediction and Lab 12 task/rejection were exercised. Labs 13–15 now expose browser failure controls, reject substituted goals and stale recording gaps, reanchor on trigger re-enable, and stop reusing exhausted override samples. Capstone recovery reached 0.776 mm final error (40/120/90 decisions in the three phases). These tests cover the CPU educational pathway; optional pretrained weights, physical UR16e/haptic/headset commissioning, release CI and complete earlier-lab reconciliation are still separate gates. Repeat browser checks with `scripts/check_lab09_browser.py` and `scripts/check_advanced_browser.py` against a locally running server.


The subsequent combined candidate reconciles PRs #19–27 (including all Labs 02–09 and the optional read-only hardware capture). Full regression under native software EGL passed 376 tests without skips, and all 15 browser workshops and capstone passed. See [combined validation](SIMULATION_CANDIDATE_VALIDATION.md). Pending: cross-platform CI/Docker, optional authenticated local Studio browser/visual meshes, pretrained checkpoint executions and native hardware studio.
