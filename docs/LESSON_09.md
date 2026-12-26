# Lab 09 — Use a real learned policy through the robot-action gateway

[← Lab 08](LESSON_08.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 10 →](LESSON_10.md)

> **Fast path:** Trained policy over HTTP. Run `physical-ai-learned --transport http --out results/lab09.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Learnt-policy success and recorded action-contract evidence. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**What you will build:** MuJoCo training (Lab 07) → JSON checkpoint → local HTTP inference → Lab 08 action validation → MuJoCo evaluation.

The policy is genuinely **learnt**, but it is a small state-to-action Q-table, **not** a pretrained vision-language-action model. It learns from state errors and rewards, not cameras or text instructions. The current MuJoCo rail has only one translational joint.

## Run the experiment

```bash
python -m pip install -e '.[dev]'
physical-ai-learned --train-episodes 800 --episodes 8 --transport http --out results/lab09.json
physical-ai-rl --episodes 800 --checkpoint results/lab07-policy.json
physical-ai-learned --checkpoint results/lab07-policy.json --episodes 8 --transport direct --out results/replayed.json
```

The `--transport http` mode serves the trained policy on a local HTTP endpoint and is the default. The `--transport direct` mode uses the same trained policy in-process; compare them with matching checkpoint and seed to isolate transport behaviour. Both routes still validate actions before simulation.

The gateway checks the robot name, units (metres), base frame, observation timestamp, action type, control period, and allowed setpoint changes **before** calling MuJoCo. The action ±0.045 m is a request for a *relative position setpoint change*, not an instantaneous displacement.

Inspect JSON for held-out seed IDs, final errors, successes and the policy description. Try a run with only 20 training episodes and report the measured result. Alter the manifest action dimension to 7 or frame to camera coordinates: it must be rejected rather than silently reshaped.

## What counts as a genuinely pretrained VLA integration?

You must use a checkpoint with a supported robot embodiment, matching camera views and state, checkpoint-specific action normalisation and joint/gripper semantics, and an evaluation environment that provides the required observations. The present 1-DOF rail cannot satisfy the observation or action contracts of standard arm-oriented checkpoints. Do not reshape model outputs without validating every coordinate, unit and control-rate conversion.

Read the official references: [SmolVLA](https://huggingface.co/docs/lerobot/smolvla), [OpenVLA](https://github.com/openvla/openvla) and [openpi](https://github.com/Physical-Intelligence/openpi).

**Checkpoint exercise:** explain why a valid HTTP JSON response is not evidence that a pretrained VLA controls a physical manipulator. Show one rejected wrong-unit command and an actual MuJoCo held-out evaluation report.


## Paired transport workshop

Allow 20–40 minutes after Labs 07–08; CPU only, no external service.
Run one training job and compare four modes on the same held-out seeds:

```bash
physical-ai-learned --transport paired --train-episodes 200 --episodes 4 --out results/lab09-paired.json
pytest -q tests/test_learned_adapter.py
```

Predict whether HTTP changes the action sequence, and whether a zero-action
policy can reach the target. Inspect `comparisons` for success rate, final
absolute error in metres, mean and 95th percentile policy-call latency in ms,
and per-decision observations and actions. The reference is a hand-written
controller; hold is the negative control. Each run resets a fresh MuJoCo
carriage. Direct and HTTP use the same checkpoint. Trace equality is the
transport correctness criterion; latency is wall-clock time around the policy
call, not simulated time or full robot-loop latency. No performance result is
assumed before running. If HTTP fails, check local loopback access; do not
substitute direct execution and label it HTTP.

Quiz: Why does equal action output not imply equal latency? Why must a
seven-dimensional arm checkpoint be rejected by this one-dimensional gateway?

Implementation source: [learned adapter](../physical_ai_lab/learned_adapter.py),
[CLI](../physical_ai_lab/learned_cli.py). Paired mode has passed the local native physics and browser checks below.

## Browser experiment

Start the local Academy server with `uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000` and open http://127.0.0.1:8000/lab09. Choose 1–200 training episodes, 1–4 held-out episodes and a seed. Run the comparison, select an episode, inspect measured rail position versus simulation time and download the full JSON report. The trajectory plot is schematic, not rendered RGB. Compare the hold control with the learned and analytical controllers. The browser never downloads model weights or accepts arbitrary inference URLs. A second simultaneous request is rejected. Run `pytest -q tests/test_lab09_web.py` for endpoint checks. Local browser and native physics acceptance passed on 26 December 2026; combined-candidate CI remains pending.


## Local simulation acceptance — 26 December 2026

Tested the source at `35d37d2` with Python 3.12.16, MuJoCo core 4.0.1, FastAPI 0.141.1 on Linux CPU. `python -m pytest -q tests/test_learned_adapter.py tests/test_lab09_page.py tests/test_lab09_web.py tests/test_vla_bridge.py tests/test_vla_mujoco.py`: **38 passed, no skips**. The paired CLI with 200 training episodes, seed 42, four independent test seeds 14200126–14200129 produced:

| Mode | Success | Mean final error (mm) | Mean policy call (ms) | P95 (ms) |
|---|---:|---:|---:|---:|
| Direct | 4/4 | 8.397 | 0.028 | 0.043 |
| HTTP | 4/4 | 8.397 | 3.376 | 9.658 |
| Reference | 4/4 | 8.397 | 0.0024 | 0.0035 |
| Hold | 0/4 | 279.741 | 0.0009 | 0.0017 |

Direct/HTTP action-state traces matched in all four episodes; wall-clock latency is machine-specific. Real Chromium 158 browser execution (Playwright, localhost Uvicorn) successfully ran the comparison, displayed four metric rows and four plot traces, selected another episode, and downloaded JSON with 4/4 parity, with no page errors. The separate optional smoke script is `python scripts/check_lab09_browser.py --base-url http://127.0.0.1:8000` (requires Playwright and installed Chromium; use `--chromium` for a custom binary). This validates the CPU educational gateway only: no pretrained VLA, physical hardware or combined-candidate CI was tested.
