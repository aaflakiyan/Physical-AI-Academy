# Lab 06 — Robot data: observations, actions, timestamps and replay

[← Lab 05](LESSON_05.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 07 →](LESSON_07.md)

> **Fast path:** Robot data and replay. Run `physical-ai-dataset --out results/lab06.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Time alignment, replay discrepancy and invalid-schema rejection. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Level:** basic dataset engineering. **Time:** 45–60 minutes. **Goal:** generate a small, auditable robot trajectory dataset and prove it is not a set of invented positions.

## Why this follows grasping

The same motions used to train an imitation policy can be logged poorly: an action may be assigned to the wrong frame, metres may be mistaken for millimetres, or a camera timestamp may not match the robot state. This lesson starts with state/action alignment **inside one MuJoCo process**. It does not claim to implement hardware synchronisation or visual sensor calibration.

The recorder [`dataset.py`](../physical_ai_lab/dataset.py) advances the simulator and captures timestamped measurements every N integration steps. The object remains free throughout the episode.

## Record and replay

```bash
python -m pip install -e '.[dev]'
physical-ai-dataset --stride 10 --out results/lab06.json
```

Start the Academy with `docker compose up -d --build` or `python -m uvicorn physical_ai_lab.app:app --port 8000`, then open `http://127.0.0.1:8000/lab06`. The new workshop supports collection, import/export, timestamp inspection, replay overlays and deliberate data corruption. The native frame button recomputes the selected row in a fresh simulator and renders the MJCF `overview` camera (640 × 360 RGB, software OpenGL). This is a replay rendering, not a stored sensor observation. If rendering fails, the measured plots and JSON remain accessible. Native rendering and browser acceptance are pending validation.

The file contains:

| Field | Meaning |
| --- | --- |
| `schema_version` | Explicit format version (`1.0`) |
| `coordinate_frame` | World-frame x, y, z; z points upwards |
| `physics_timestep_s` | MuJoCo integration period, default 0.002 s |
| `t_s` | Simulation time at the **end** of a recorded chunk |
| `simulation_steps` | Number of actual physics steps since the preceding sample |
| `observation` | Object world XYZ, gripper height, jaw closure, contact flags and measured normal forces |
| `action` | Applied lift and jaw position-servo targets in metres |
| `success` | Contact + elevation criterion evaluated on the sampled state |

The dataset validator rejects unsupported versions, missing units, nonmonotonic or misaligned timestamps, NaN values, invalid actuator commands, incorrect vector lengths and inconsistent outcomes. It declares the frame explicitly; it does not infer or convert between camera and robot frames.

## Guided browser experiment

**Prerequisites:** Lab 05 and basic Python arrays; CPU only. The robot is the three-slide parallel-gripper fixture, not a UR10e. Each row contains a two-element action (lift and shared jaw position targets) in metres, a three-element world XYZ observation, two jaw positions, two contact flags and two normal forces in N. Lift targets are bounded to 0–0.18 m and jaw targets to 0–0.057 m. Each episode resets the free object at its specified X position and uses a fresh MuJoCo model.

1. Record the nominal episode with stride 10. Inspect the quality panel: sample count, duration, min/max interval, mean sample rate, maximum sampled elevation and bilateral contact sample fraction.
2. Predict the effect of changing stride to 50. Record again and compare the counts and final success. Sampling intervals can vary at a stage boundary. The contact fraction counts rows, not continuous contact time.
3. Replay the original. Scrub the sample selector to compare recorded and recomputed state at the same timestamp. Click **Render selected row** for a native scene snapshot. Download the JSON and import it again to repeat the experiment.
4. Click **Corrupt timestamp** and **Change metres to mm**. Both should be rejected by the validator. The original episode is unchanged.
5. Click **Replay with jaws open**. This deliberately changes commands in a copy while retaining the original observations as a reference. It is a valid counterfactual, not a new measured dataset. Compare the orange curve, first divergence and outcome. If the original episode already failed, the outcome flags may still agree.

The sampling equation is `t_i - t_(i-1) = n_i × Δt`, where `n_i` is the number of physics steps in the preceding command chunk and `Δt` is the model timestep. The average recorded sampling rate is the number of rows divided by the simulated duration.

The replay metric is the largest absolute difference over the three XYZ coordinates and all recorded rows, **not** Euclidean error or trajectory RMSE. The replay endpoint rejects a mismatched physics timestep and limits replay to 12,500 physics steps.

### Implementation

```python
state = _apply_row(lab, row)  # apply recorded targets, then step physics
error = max(abs(x-y) for x, y in zip(
    state['object_xyz_m'], row['observation']['object_xyz_m']))
```

See [the full implementation](../physical_ai_lab/dataset.py) for recording, schema checks, negative controls, replay and frame rendering. The API exposes `POST /api/lab06/inspect`, `/collect`, `/replay?trace=true`, `/control?kind=timestamp|units|open_jaws` and `/frame.jpg?index=0` (all under `/api/lab06`). The original replay response remains available without the trace query.

## Prove the recorded episode is replayable

[`replay_episode`](../physical_ai_lab/dataset.py) starts a **new MuJoCo instance**, re-applies each recorded command for the recorded number of simulation steps, then compares the fresh object positions to the saved observations. It never overwrites the replayed object's pose with recorded values.

The default max XYZ-coordinate tolerance is **0.002 m**. Report both the maximum discrepancy and the match between recorded and replayed outcomes. If a different MuJoCo build yields numerical divergence, investigate it rather than broadening the tolerance silently.

## Exercises

1. Collect with stride 5, 10 and 50. Compare sample counts and final outcomes. Explain how a low sampling frequency can miss a brief contact.
2. Edit one sample's timestamp to equal the previous timestamp. Confirm that validation rejects it.
3. Change `units.length` to `mm` without converting the values. Confirm that the schema rejects it.
4. Collect a missed-grasp sequence with object x = 0.18. Contrast the trajectory with the nominal sequence.
5. Change one recorded jaw target before replay. Explain the first point of divergence between recorded and replayed object poses.

## What is *not* implemented yet

The dataset uses privileged simulator state for the block position rather than camera-derived estimates. It does not store RGB-D frames, robot joint torques, multi-rate sensor streams, transforms between robot frames or an RL training replay buffer. These are deliberate later milestones. For use with external VLA models, define and validate action frame, units, gripper semantics, control frequency and robot embodiment before adapting this schema.

## Troubleshooting and acceptance

- A 422 response means an incompatible schema, input or replay contract. Inspect the returned reason; do not edit recorded units without conversion.
- A 503 response means the simulator or renderer is unavailable. For rendering, use the Docker CPU OSMesa environment; plots do not require OpenGL.
- A successful schema check is not a successful grasp or a matching replay. Keep the original file and inspect the first divergent row.
- Run `python -m pytest -q -rs tests/test_lab06_data_workshop.py`. The fixture tests check contracts, while the native tests require actual MuJoCo.
- In Docker run `docker compose exec -e ACADEMY_REAL_RENDER_TESTS=1 academy python -m pytest -q -rs tests/test_lab06_data_workshop.py` to require the native RGB test instead of skipping it.

**Knowledge check:** Why can a valid file replay differently? Because correct shape, units and timestamps do not prove its commands match the recorded physics. Why can sparse data hide a dropped grasp? Contact between samples is unobserved. Why is the recorded image not a sensor modality here? The view is rendered later from recomputed physics.

**Status:** workshop implementation in development; actual native physics, browser and camera acceptance must be demonstrated before release.
