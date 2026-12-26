# Lab 04 — Learn from robot demonstrations

[← Lab 03](LESSON_03.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 05 →](LESSON_05.md)

> **Fast path:** Learn from demonstrations. Run `physical-ai-imitation --out results/lab04.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Student versus teacher errors on independent rollouts. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Status:** implemented offline behaviour-cloning baseline, reproducible dataset creation, held-out evaluation, MuJoCo policy-rollout command, and a browser experiment.

**Prerequisites:** Lab 01 feedback controller, NumPy arrays. **Time:** 40–65 minutes.

## The question

Can a student imitate a teacher's actions without copying the teacher code into its own policy? We first create (observation, action) pairs from the **damped least-squares (DLS) teacher** introduced in Lab 01. Then a lightweight *weighted k-nearest-neighbour regression with a zero-error bias correction* policy learns to predict the two joint velocities, using only demonstrations at inference time. This is imitation learning, specifically behaviour cloning. It is not RL, a neural network, a VLA, or autonomous task discovery.

### Explicit data contract

| Signal | Shape | Units / meaning |
| --- | --- | --- |
| Teacher input `q` | `(2,)` | measured shoulder and elbow angles, rad |
| Teacher input `target` | `(2,)` | goal in fixed XY world frame, m |
| Student observation | `(8,)` | joint sine/cosine, normalised Cartesian error and goal |
| Teacher action `dq` | `(2,)` | commanded joint velocities, rad/s |
| Training examples | `(N, 8), (N, 2)` | teacher-generated labelled state-action pairs |

To eliminate the non-zero command that neighbour averaging can produce exactly at the goal, the student subtracts **its own predicted action at zero task error**. No teacher action is evaluated during inference. The action is never included in the observation. The train/test split uses disjoint indices and a fixed random seed, with 80% training and 20% held out. The held-out action MAE is the mean Euclidean joint-velocity error; it is compared with a zero-action baseline. **Offline accuracy is not evidence of closed-loop success.**

## Run the interactive lesson

```bash
python -m pip install -e '.[dev]'
python -m uvicorn physical_ai_lab.app:app --port 8000
# open http://127.0.0.1:8000/lab04
```

Choose a training-set size, train, and use the sliders/fields to query one unseen state. Read [`imitation.py`](../physical_ai_lab/imitation.py) while inspecting the teacher and student joint-velocity commands.

## Evaluate on MuJoCo, not just offline data

The new browser comparison requests three independent physics rollouts: analytical teacher, trained student and zero-action negative control. Train first, choose a reachable X/Y target and number of physics steps, then run the trials. Scrub the replay slider to inspect measured joint positions, tip positions, simulation time and errors. The replay is a schematic derived from MuJoCo state, not an RGB rendering. Every rollout resets to `[-0.65, 1.35]` rad; the offline query angles do not alter this reset. The action is a bounded joint velocity in rad/s, converted to a position reference every five physics steps (`5 × timestep` seconds), clipped to ±3.12 rad. Success is final TCP error below 0.025 m. The zero-action baseline commands no velocity; it is not a guarantee of perfectly stationary physics. The new browser integration is under development pending native and browser validation.

```bash
physical-ai-imitation --samples 5000 --steps 2000 --out results/lab04.json
```

This benchmark tests the **teacher and student with separate MuJoCo rollouts** in the same simulator model and reports their final errors. It does not silently fall back to teacher control for the student. In some states the student may fail even when its offline action error looks small; that failure is useful evidence.

## Exercises

1. Run identical `seed=42` experiments twice. Confirm the reported metrics match exactly.
2. Train with 100, 500, 1,800 and 5,000 examples. Compare held-out action errors, without changing the held-out sample split rules.
3. Introduce a new target or joint configuration outside the training distribution. Explain why the nearest-neighbour policy could perform badly.
4. Compare the final position error of teacher and student in MuJoCo. Did the policy with the lower action error necessarily reach more accurately?
5. Replace nearest neighbours with a small MLP, but retain the same observations, actions, seeds, splits and benchmarks for a fair comparison.

## Why this matters for later VLA lessons

This lab creates a minimal version of the data-to-policy interface used in more complex robot learning. It forces you to specify **what the robot observes, what action units mean, how demonstrations are obtained, and how a policy is evaluated**. Later lessons can add cameras, grippers and language-conditioned policies without hiding those contracts.
