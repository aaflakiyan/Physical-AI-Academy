# Simulation release candidate — 26 December 2026

This candidate reconciles draft PRs #19–27 without merging into main. It preserves the original artwork, numbering, Lab 01 controller and all archived exercises. The optional hardware studio remains separate. **Local Linux CPU simulation and browser checks passed; release-wide CI/Docker and owner review remain pending.**

## Reproduce

Tested Linux, Python 3.12.16, pinned MuJoCo core 4.0.1 and Studio 4.0.1, FastAPI 0.141.1, Chromium 158.0.8127.0 (Playwright). No physical hardware, pretrained weights or paid service. The collision-geometry fallback was used for UR10e (official visual meshes were not installed). This environment lacked libOSMesa; software EGL was used for native rendering. No camera image substitutes were used.

```bash
python -m pip install -e '.[dev,render,studio]'
MUJOCO_GL=egl LIBGL_ALWAYS_SOFTWARE=1 ACADEMY_REAL_RENDER_TESTS=1 python -m pytest -q -rs
python -m physical_ai_lab.ur10e_smoke --steps 1000
python -m physical_ai_lab.studio_smoke
# Optional browser test dependency, not required to use the Academy:
python -m pip install playwright
python -m playwright install chromium
MUJOCO_GL=egl LIBGL_ALWAYS_SOFTWARE=1 python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
# In another terminal:
python scripts/check_foundation_browser.py
python scripts/check_lab09_browser.py
python scripts/check_advanced_browser.py
```

- Editable installation: succeeded. Full regression: **377 passed, 0 skipped, 0 failed**, 3 dependency deprecation warnings. All CLI commands from the core workflow's `test` job were executed locally and exited 0, including strict assessment/passport. The external VLA command was a preview only, not model inference.
- Actual Chromium browser acceptance: Labs 01–15 and capstone. Each smoke script asserts UI and API output and checks page errors. No mock responses. Studio headless startup and stepping passed, but its separate WebGL view was not checked in-browser.
- Strict native rendering included Lab 01 RGB, Lab 02 camera (actual RGB and greyscale/invalid-plane negative controls), Lab 03 view, Lab 06 replay frame, Lab 07 decision frame, and archived camera transfer. Lab 10 separately captured a real 256×256 PNG with EGL. The archived conveyor probe parked the gripper away from the observed infeed (20 detections/25 frames, 8.10 mm mean absolute x error).

| Lab | Local CPU evidence | Physical or pretrained check |
|---|---|---|
| 01 | UR10e tracking and real camera; 0.08 mm terminal smoke error | No physical robot |
| 02 | Actual 640×360 pixel detection, 242 pixels, 0.93 mm calibrated home-plane error; synthetic noise is separate | No real camera |
| 03 | Plan then step; 33.6 mm terminal error at 2 s, collision checks sampled | No physical collision certificate |
| 04 | Teacher/student/zero-action rollouts, held-out training, browser replay | No physical robot |
| 05 | Friction and closure, sustained contact/hold comparisons | No real gripper |
| 06 | Timestamp-aligned replay, corruption rejection, actual frame | No physical dataset |
| 07 | Training, held-out baselines, four rollouts and actual decision frame | No real robot |
| 08 | Wrong-unit rejection; paired action-horizon experiment | No pretrained model |
| 09 | Four paired seeds, learned direct/HTTP/reference 4/4, hold 0/4, matching traces; JSON export | No pretrained VLA |
| 10 | Reference succeeds in 57 decisions, 24.94 mm final error; hold 410.65 mm; wrong unit rejection before step | No pretrained checkpoint |
| 11 | Fitted numerical dynamics and MPC evaluation | No video/world-action foundation model |
| 12 | Verified inspect-before-sort; missing prerequisite rejected | No pretrained reasoning LLM |
| 13 | Grounded deterministic committee, wrong target denied with no steps | External endpoint supported, weights not evaluated |
| 14 | Synthetic teleop, deadman-off hold and stale gap rejected | No live Touch/UR16e or force output |
| 15 | Synthetic XR retargeting, malformed quaternion rejected | No native Pimax/OpenXR or stereo |
| Capstone | One persistent state, 40/120/90 decision phases, recovery final error 0.776 mm | No hardware or LLM claim |

The UR10e terminal errors are finite smoke results, not cross-task performance claims. The Lab 02 result is a calibrated scene-specific point, not a pretrained detector. Actual physical commissioning, simultaneous dual-UR16e simulation, live ROS 2/Touch/Pimax adapters, and pretrained VLA/reasoner/world-action checkpoint evaluation remain open; see [hardware studio](HARDWARE_STUDIO.md). No physical actuation or force publication is authorised by these tests.

## Cross-platform CI follow-up

The first combined CI run (51904929043) passed Linux full core and real RGB/browser workshops, plus Python 3.14 physics/Studio startup on Windows, macOS and Linux. The Windows full test matrix exposed newline normalisation and default-code-page assumptions in two tests: verify the exact served bytes and decode text as UTF-8. The Docker smoke attempted Studio without its optional dependency, so the smoke now builds with INSTALL_STUDIO=1 while the ordinary image remains Studio-free by default. The Docker image also includes workflow definitions required by the documented full test command. The corrective CI run is independent; a release-wide pass is not yet claimed.

## Cross-platform CI confirmation — 26 December 2026

[GitHub Actions run 51905179573](https://github.com/aaflakiyan/Physical-AI-Academy/actions/runs/51905179573) completed successfully on candidate commit `a0e641b1e5277a64bd111293e5d0d092be9af508`. All 14 jobs succeeded: nine core OS/Python combinations (Linux, macOS, Windows; Python 3.11, 3.13, 3.14), three Python 3.14 installation/physics jobs, Docker, and the Linux real-RGB/all-15-browser-workshops job. This evidence applies to that exact commit, not subsequent changes. Optional pretrained checkpoint evaluations, simultaneous dual-UR16e physics, live ROS 2/OpenXR and physical commissioning are not established by these results.
