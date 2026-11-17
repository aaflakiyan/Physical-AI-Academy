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

- The local offline authoring environment ran `python -m pytest -q`: **38 passed, 4 skipped**, along with code compilation. The three skips require MuJoCo installation; locally no MuJoCo wheel is available. In particular, the new Lab 03 obstacle/contact simulation and Lab 04 closed-loop policy rollouts are **not locally physics-verified**.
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
