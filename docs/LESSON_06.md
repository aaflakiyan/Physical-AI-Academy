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

Then open `http://127.0.0.1:8000/lab06` to collect another dataset, plot height against time and download an episode JSON. The browser's replay button submits the **actual recorded episode**, not a synthetic reconstruction based on screen controls.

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
