# Validation evidence — Lab 01

## What has been verified

The original Academy feature-branch GitHub Actions workflow installed the **real MuJoCo 4.0.1 CPU bindings**, ran unit + API + physics integration tests and completed a four-target benchmark on Ubuntu, Windows and macOS, with CPython 3.11 and 3.13.

- Original tested commit: `1dff6cdf3dd2d3d4c4f5fd3bde5e3faa70091750`.
- GitHub Actions run: https://github.com/aaflakiyan/CausalForge/actions/runs/43980128288
- Matrix: 6/6 jobs successful (Ubuntu, Windows, macOS × Python 3.11, 3.13).
- Benchmark: 4/4 target reaches succeeded on an Ubuntu Python 3.13 job (threshold = 0.025 m; 1200 steps, 0.005 s/step).
- Recorded final errors for the four targets: 0.016296 m, 0.019453 m, 0.008721 m, 0.015253 m.

This validation occurred before conversion into this standalone repository. Run the new repository CI to independently confirm the standalone packaging. These observations apply to the *simplified two-joint reaching model* under the benchmark conditions. They do **not** demonstrate object grasping, camera-based perception, safe operation on hardware, domain transfer, or robust manipulation.

## Reproduce

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
physical-ai-lab --steps 1200 --out results/benchmark.json
```

The generated JSON records the chosen targets, final errors and success fraction. The browser UI additionally visualises error history; a full browser interaction test across multiple browsers is not yet part of CI.

## Release gates for Lab 02

1. All numerical and physical simulation tests pass on supported environments.
2. Label simulated versus real sensor observations clearly.
3. Publish evaluation settings, seeds, units and known failure cases.
4. Verify UI controls on a representative browser before public deployment.
5. Make any hardware command interface explicitly opt-in and safety reviewed.


## Lab 02 local validation (17 November 2026)

- Executed `python -m pytest -q` in the offline authoring environment: **21 passed, 2 skipped**. Pure NumPy camera projection, inverse transform, image segmentation, occlusion, jitter reproducibility, calibration bias, HTML assets and FastAPI request-boundary validation passed.
- The two skipped tests require MuJoCo. The authoring environment cannot download `mujoco-core==4.0.1` because outbound package-index access was unavailable; **the physics integration and CLI benchmark have not been run locally for Lab 02**. GitHub Actions is configured to install the actual simulator and run both lab benchmarks; check the workflow results before treating them as validated.
- No claim is made that Lab 02's synthetic RGB frames are physically realistic or that a grasping/VLA model is implemented.


## Labs 03–04 authoring validation (17 November 2026)

- The local offline authoring environment ran `python -m pytest -q`: **38 passed, 4 skipped**, along with code compilation. All four skipped tests require MuJoCo installation; locally no MuJoCo wheel is available. In particular, the new Lab 03 obstacle/contact simulation and Lab 04 closed-loop policy rollouts are **not locally physics-verified**.
- A* geometry checks include both links, sampled path edges, reachable and unreachable targets, deterministic search and collision counterexamples. Lab 04 checks deterministic demonstrations, finite-input contracts, exact training-example lookup, held-out separation and improvement over a zero-action prediction baseline.
- The updated GitHub Actions workflow installs MuJoCo on Ubuntu, Windows and macOS, runs real physics tests and benchmarks for Labs 01–04. Results must be inspected after this update is pushed; do not infer green physics status from locally skipped tests.
- The repository links to official MuJoCo imagery. `assets/lab03-planning-preview.png` is generated from the actual planner's **kinematic output**, not by a MuJoCo OpenGL camera. An authentic screenshot can be generated with the optional full rendering installation; this feature is not locally validated.
- The Lab 04 student is a nearest-neighbour imitating classical teacher actions, not a neural VLA or an RL system. The project does **not** yet physically grasp a cup or communicate with any real robot.


### GitHub Actions evidence, original Labs 03–04 release

- Commit `230dc12de146248f079001fc5fac449330303dd6`, workflow run `44122817484`: Ubuntu 3.11/3.13 and Windows 3.11/3.13 completed successfully with the real MuJoCo simulator. macOS runners were not yet confirmed at that point.
- Ubuntu 3.11's A* rollout reached a final **0.000607 m** end-effector error, **zero physical contacts**, **zero clearance-buffer violations**, and 0.00254 m minimum modelled clearance; direct baseline ended at **0.310109 m** and physically contacted the obstacle.
- The initial Lab 04 student imitated offline actions but missed its 0.025 m closed-loop success threshold (initial student final error **0.054608 m** versus teacher **0.007464 m**). This exposed a real issue: nearest-neighbour action averaging can create an offset near zero task error. A subsequent update adds student-only zero-error debiasing and a stricter MuJoCo rollout test; its new CI results must be inspected before declaring the issue resolved.


### Follow-up after the initial release

- Commit `2a91ecd` added a strict student rollout success test. Ubuntu 3.11/3.13 reported **one failed test**: the zero-bias-corrected student trained on 1,800 demonstrations still reached only **0.032499 m** at 2,000 simulation steps. The code intentionally did not hide this by relaxing the 0.025 m threshold.
- Subsequent benchmark configuration increases the training demonstrations to 5,000 while keeping the independent teacher/student MuJoCo rollout and 0.025 m criterion. The new CI run determines whether this addresses the failure; see the exact GitHub Actions result before stating it is fixed.


### Verified follow-up: complete Labs 01–04 with independent student execution (17 November 2026)

- **Commit:** [`7c4fdf0`](https://github.com/aaflakiyan/Physical-AI-Academy/commit/7c4fdf0c71a09e3e79e9b123fcd6017ea9f6b1c3); [GitHub Actions run 44124285583](https://github.com/aaflakiyan/Physical-AI-Academy/actions/runs/44124285583).
- **Confirmed as of 17 November 2026:** Ubuntu and Windows with Python 3.11 and 3.13 each passed their full CI jobs, including installed MuJoCo physics tests and all four CLI benchmarks. Both macOS jobs were still queued at the time of verification, so do not infer macOS success.
- Ubuntu Python 3.11 reported **43 passed**, with one harmless FastAPI TestClient deprecation warning.
- **Lab 03:** A* reached within 0.000607 m of the target and recorded zero MuJoCo contacts; the unsafe straight-line benchmark contacted the obstacle and missed the target (0.310109 m final error).
- **Lab 04:** With **5,000** seeded demonstrations and an independently run student policy, MuJoCo produced **0.002074 m** teacher final error and **0.007250 m** student final error after 2,000 physics steps, both below the fixed **0.025 m** threshold. Held-out mean Euclidean action error was **0.287060 rad/s** against the zero-action baseline of **1.510631 rad/s**. This supports a successful default scene only; test other targets and distribution shifts before discussing generalisation.
- The interactive web UI has route/API tests, but no automated click-through browser test with screenshots yet. An optional authentic MuJoCo image-render command is provided but not part of this passed matrix because it requires an OpenGL context.

## Labs 05–06 authoring evidence (17 November 2026)

- Added a free-body MuJoCo contact-grasp experiment, four comparative scenarios (nominal, miss, open jaws, no lift), measured normal-force and elevation outputs, JSON episode recorder, strict units/timestamp checks and independent action replay.
- Offline authoring tests: **53 passed, 5 skipped**. The 5 skips require the MuJoCo binary, which is unavailable in this offline container. This **does not validate** the physics grasp; a GitHub-hosted test must succeed before the positive grasp is described as verified.
- Before release, inspect the GitHub Actions run for the new tests and `physical-ai-grasp`/`physical-ai-dataset` benchmarks. A positive scenario must lift the free object and maintain both contacts, while the three negative controls must fail. The JSON replay must remain within the stated 2 mm tolerance.
- The Lab 05 browser uses MuJoCo snapshots in a side-view schematic; it does not draw native camera pixels. The repository's optional OpenGL renderer is separate from this core test matrix.


## Lab 07 validation protocol (17 November 2026)

- Local numerical Q-update, versioned checkpoint, deterministic-seed and FastAPI validation tests run without physics. A deterministic **test double** is explicitly distinct from the real simulator and is not valid physics evidence.
- Real MuJoCo tests check actuator direction, commanded displacement, and training/evaluation outputs. CI additionally trains for 800 episodes and evaluates 24 held-out seeds against paired random and hand-coded P-direction baselines. Artifacts include `lab07.json` and `lab07-policy.json`.
- The authoring container could not install MuJoCo (external package index unavailable), so an actual physics success rate must be obtained from the linked GitHub Actions run after pushing. Do not substitute the test-double score for a measured MuJoCo result.
- Lab 07 policy uses privileged target-minus-robot error, a discrete action set and a position servo. It does not use Lab 05's gripper or learn contact manipulation.

- **Verified preliminary physics evidence:** commit `b3a09983c7b70b20d436f5ddf47ad8db171fc6c2`, GitHub Actions run `44168415410`, Ubuntu Python 3.11: trained Q-learning **24/24 successes (100%)**, random **7/24 (29.17%)**, classical proportional-direction controller **24/24 (100%)** over a fixed held-out seed set. No superiority to classical control is claimed. The remaining OS matrix may still be pending.
- **New explicit CI regression gate:** Lab 07 benchmark fails if held-out trained-policy success is below 75%, or its advantage over the paired random baseline is less than 20 percentage points. These are acceptance thresholds, not inferential statistics.


## Lab 08 action-contract release gates (17 November 2026)

- Locally validated: explicit metre units; `rail_base` frame; `mujoco_rail_v1` robot ID; simulation timestamp and control period; up to four actions selected from −0.045/0/+0.045 m. Invalid values are **rejected** and cannot silently clip or change an actuator.
- The browser action validator is **offline syntax/semantic validation only**; its result explicitly states `simulation_executed: false`. Only `/api/lab08/demo`, the CLI or the CI benchmark actually invoke MuJoCo.
- The bundled server is a **hand-written baseline**, not SmolVLA/OpenVLA/OpenPI/GR00T or a genuine image-conditioned foundation model. No external checkpoint or model licence is bundled.
- Local authoring environment ran the full pytest suite: **86 passed, 7 skipped**. All skips are physics-dependent tests because MuJoCo wheels were unavailable offline; they must be checked in GitHub Actions.
- The CI suite now runs `physical-ai-vla --mode compare --episodes 8 --min-reference-success 0.75`. Before asserting physics success, inspect the current run and the `lab08.json` artifact.
- No real hardware, native 3D browser renderer or production action-safety certification is claimed.


## Labs 11–12: measured MuJoCo results (19 November 2026)

- Latest checked CI job: [Ubuntu Python 3.11, run 44426656883](https://github.com/aaflakiyan/Physical-AI-Academy/actions/runs/44426656883), commit 177a557b984e9cb8d373fa7edc596e3e2b8057ea. The Ubuntu 3.11 job passed **172 tests** and all the available Lab 01–12 benchmarks. The six-job matrix was still ongoing when the first results were recorded; check the workflow page for final status.
- **Lab 11:** fit a linear state dynamics model on genuine MuJoCo transitions. Held-out one-step position RMSE 0.0005685 m on 72 transitions. On 12 held-out episodes: learned MPC **12/12**, proportional controller **12/12**, hold-position **0/12**. Average final errors: MPC **0.00987 m**, proportional **0.01047 m**, hold **0.31492 m**. This simple task does not establish superiority over proportional control in general.
- **Lab 12:** rule-based inspect-then-sort (rail station visits, not object manipulation) completed **5/5** tested episodes. No pretrained robot reasoning model was evaluated.
- **Out of scope:** Lab 11 is not video prediction, DreamZero or world-action diffusion; Lab 12 is not an LLM or pretrained reasoning VLA. Real pretrained SmolVLA LIBERO, G0.5 and DreamZero task-success evidence remains unverified by this Academy.
