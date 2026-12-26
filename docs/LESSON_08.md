# Lab 08 — A safe action contract between a robot policy and MuJoCo

[← Lab 07](LESSON_07.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 09 →](LESSON_09.md)

> **Fast path:** Safe action contracts. Run `physical-ai-vla --mode compare --out results/lab08.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Rejected invalid/stale actions and a real MuJoCo reference rollout. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Level:** intermediate | **Time:** 45–75 minutes | **Prerequisites:** Labs 01, 06 and 07.

## What you are building — and not building

You will run a **model-neutral action adapter** and a **real MuJoCo control loop** for the Lab 07 one-dimensional robot carriage. Each proposed action must declare its frame, units, control period, robot identity and the observation time it was generated from. A model may also propose an **action chunk** of up to four commands. The adapter rejects violations before any physics step.

The bundled policy is a transparent *scripted reference*, plus an equally transparent *hold* baseline. These are **not pretrained VLAs** and do not use images. Lab 08 teaches the integration boundary and lets students substitute an external policy later. It neither implements native LeRobot/GR00T inference nor general manipulation with a 6-DOF robot.

![Model-to-robot validation flow](../physical_ai_lab/web/lab08-flow.svg)

![Action contract: observations, model predictions and robot validation](../physical_ai_lab/web/action-contract.svg)

## 1. Fast start

```bash
python -m pip install -e '.[dev]'
physical-ai-vla --mode compare --episodes 8 --seed 42 --out results/lab08.json
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open **http://localhost:8000/lab08**. In the first experiment, choose wrong units, a stale timestamp, a camera frame, a large displacement or a mismatched control period. Read the rejection reason. In the second, use **Run MuJoCo experiment** to compare scripted movement against holding position. Open the JSON trace for its measured positions.

## 2. Architecture in one minute

`Instruction + robot observation` → `policy proposes action chunk` → `strict validator` → `low-level servo in MuJoCo` → `state/error/success measurement`.

A genuine VLA often encodes **language + images + robot states** and produces a sequence of actions. Those actions may be expressed in joint space or end-effector space, normalised, absolute or relative. This lab uses an explicitly documented **1-DOF proprioceptive observation**, so the example remains small and CPU-compatible. You must not claim that the reference policy understands images.

## 3. Understand the exact observation

```json
{
  "schema": "physical-ai-academy.action.v1",
  "robot": "mujoco_rail_v1",
  "frame": "rail_base",
  "instruction": "Move the carriage to the target",
  "time_s": 0.0,
  "position_m": -0.2,
  "velocity_m_s": 0.0,
  "target_m": 0.2,
  "control_period_s": 0.07
}
```

The `0.07` s period is *illustrative*; the real runtime derives the period from `MuJoCo timestep × 14 physics steps`. The position and target are in **metres** along the rail in the `rail_base` frame, and timestamp is **simulation time** rather than wall-clock or Unix time. The target is privileged ground truth here.

## 4. The exact action contract

```json
{
  "schema": "physical-ai-academy.action.v1",
  "robot": "mujoco_rail_v1",
  "frame": "rail_base",
  "action_kind": "relative_position",
  "unit": "m",
  "based_on_time_s": 0.0,
  "control_period_s": 0.07,
  "provider": "your_policy_name",
  "actions": [0.045]
}
```

Every action is a **relative *position-servo setpoint adjustment*** in metres. Allowed values are **−0.045**, **0** and **+0.045**. No torque, velocity, millimetre or camera-frame commands are accepted. The validator accepts at most four future steps, each at the exact simulator decision period. The server runs an already existing low-level MuJoCo position servo; the model does not directly command torques.

The validator **rejects rather than clips** unsupported values. Clipping can change the intended behaviour silently and hide a broken unit conversion. It rejects NaN, infinity, booleans, missing/extra fields, stale observation times, wrong robot identifiers, coordinate-frame mismatches and control-rate mismatches. A purported model confidence number does not override these checks.

## 5. The controlled experiment

The command:

```bash
physical-ai-vla --mode compare --episodes 8 --seed 42 --out results/lab08.json
```

runs identical start/goal seeds in MuJoCo for both policies. The reference follows the target error; the hold baseline never moves the carriage. Save the measured success rate and final error of each controller. The **performance regression gate** compares the reference against a minimum success threshold; this does not validate a real VLA checkpoint.

Try an explicit start/target pair in the browser: start at −0.20 m, goal at +0.20 m. Only the simulator measurement determines the final error and success.

## 6. Connect an external policy service in a separate terminal

The repository includes a **working toy JSON server** in `examples/lab08_policy_server.py`:

```bash
# Terminal A — toy scripted policy, not a trained model
python examples/lab08_policy_server.py

# Terminal B — fetch, validate and run that server's commands in MuJoCo
physical-ai-vla --mode local-http --endpoint http://127.0.0.1:8765/predict \
  --out results/lab08-http.json
```

The CLI restricts inference requests to a **loopback HTTP `/predict` endpoint**. No external URL can be selected from the browser. It rejects redirects and oversized responses, and validates every model response before any physics action. There is no hardware driver.

For a genuine VLA, replace the *server-side scripted decision* with its inference call, but **you must implement its exact observation encoder and action decoder**. Map its outputs to this schema only if they genuinely represent the specified 1-DOF displacement; do not relabel joint angles, Cartesian poses or torques as metres. See [MODEL_INTEGRATIONS.md](MODEL_INTEGRATIONS.md).

## 7. Predict → break → explain

1. **Change `unit` to `mm`** and submit `[45]`: will the validator silently divide by 1,000? It should reject.
2. **Change `frame` to `camera`**: explain why a camera-relative delta is not a rail-base-relative delta.
3. **Add 70 ms to `based_on_time_s`** without new observations: should a policy still be allowed to move? No; this lab requires an exact match.
4. **Propose five actions**: why does the validator reject a long open-loop action horizon, even when individual values look valid?
5. **Compare modes**: measure held-out success for scripted reference and hold; do not describe either as a learned VLA.
6. **Read `vla_bridge.py` and `tests/test_vla_bridge.py`**: write one extra adversarial test (wrong robot, stale state, nonfinite value) and prove it is rejected before stepping.

## 8. How to interpret a successful result

A passing benchmark demonstrates **format validation and controlled 1-DOF execution in MuJoCo**. It does **not** demonstrate visual understanding, zero-shot robot transfer, reliable contact-rich manipulation or safe deployment on hardware. The model gateway is an integration interface, not a substitute for embodiment calibration, perception checks, low-level safety controls or off-distribution testing.

**Deepen the learning:** [Curated official resources](CURATED_RESOURCES.md), [Action vocabulary](CHEAT_SHEET.md), [Real-model adapter pathway](MODEL_INTEGRATIONS.md), [Practice questions](PRACTICE_AND_CHECKPOINTS.md).


## 9. Action horizon workshop (draft implementation)

In Experiment C on /lab08, choose start and goal in metres and a chunk length from 1 to 4. Each controller receives a fresh reset and at most 20 decisions. The feedback baseline asks the scripted policy every decision; the chunked controller repeats its latest proposal up to the chosen horizon; hold is the negative control.

Predict the number of policy calls and final error before running. A chunk of length H has nominal duration H × control_period_s, but termination or the decision budget can shorten it. Inspect prediction_time_s versus time_s in the measured trace: the former is the observation timestamp, the latter the post-action physics timestamp. Their difference is simulated command age, not network latency. Compare final error (m), success, calls, decisions and simulated duration (s). Horizon 1 should reproduce feedback; longer chunks may overshoot. No outcome is assumed.

Source: [chunk experiment](../physical_ai_lab/vla_bridge.py), [API](../physical_ai_lab/app.py), [browser](../physical_ai_lab/web/lab08.js). If MuJoCo cannot initialise, the endpoint reports an error; there is no synthetic replacement. Run `python -m pytest -q tests/test_vla_bridge.py` to validate the contract and physics tests. Native execution and browser validation remain pending.
