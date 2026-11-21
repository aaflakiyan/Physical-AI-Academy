## Current default Lab 01 — six-joint UR10e (MuJoCo)

The Academy's current **default** Lab 01 uses the authentic six-axis UR10e model, with real MuJoCo physics, the official live Studio 3D viewer and a tutorial beside it. Open `http://localhost:8000` after [Start Here](START_HERE.md), and follow the [complete current UR10e Lab 01 lesson](UR10E_LEARNING_PATH.md#lab-01--3d-feedback-reaching).

**The original material below is preserved as the earlier two-link fundamentals exercise.** Its live page is now `/legacy/planar`, and its independent CLI still runs the original planar MuJoCo model. Do not confuse the planar robot with the UR10e. The method carries over, but the action space and kinematics differ.

---

# Lab 01 — Your first intelligent robot

[First-run guide](START_HERE.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 02 →](LESSON_02.md)

> **Fast path:** Robot feedback control. Run `physical-ai-lab --steps 1200 --out results/lab01.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Actual target error and what happens when the controller gain changes. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Prerequisites:** basic Python variables and vectors. No ROS 2, GPU or physical robot required.

**Outcome:** explain why a robot needs task goals, sensed state, a controller and a feedback loop. Inspect live MuJoCo state and change the controller gain, sensor noise and target position.

## Before you begin: the system in one minute

1. **Goal:** move the end-effector towards a stationary cup target.
2. **Sense:** read the two joint angles from MuJoCo. In this introductory lab, the target position is provided directly; no camera-based detection yet.
3. **Understand:** compute `e = target - tip_position` in the same world frame, in metres.
4. **Plan:** choose a joint velocity using a damped least-squares Jacobian inverse.
5. **Control:** turn that command into small joint-position setpoints for MuJoCo actuators.
6. **Act:** the physics engine integrates the robot's joint dynamics. Read the new state and repeat.

The robot model has two rotational joints in a horizontal plane, *not* a full Franka or UR robot. The cup is only a visual target marker, not an object the robot can physically grasp. Grasping, RGB-D perception, collision avoidance and robot-specific models are later labs.

## Try it — use the shared first-run sequence

**First time?** Complete [Start Here](START_HERE.md) to clone the repository, create and activate a virtual environment, install MuJoCo and check real physics. All commands below run from the repository root, in that same environment:

```bash
physical-ai-doctor --json
physical-ai-demo --scene reach --steps 1200 --out results/first-arm.json
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. First click **Start live 3D → Open 3D MuJoCo viewer** (requires `python -m pip install -e ".[dev,studio]"`). Keep the real official 3D view in a second tab while pressing **Run physics** and changing the target/gain in the lesson tab. A reach is successful when error is below 0.025 m. The 2D browser drawing is an explanatory schematic; **the official Studio WebViewer renders the same live MuJoCo model and state**, including target-marker changes.

To watch the **moving model in an optional 3D MuJoCo desktop viewer**, install `python -m pip install -e ".[render]"`, then run `physical-ai-demo --scene reach --viewer` (macOS: `mjpython -m physical_ai_lab.demo --scene reach --viewer`). The browser and 3D demo are **separate sessions**, not two windows into one process.

[Windows, WSL2, Docker and Codespaces instructions](RUN_WITH_3D.md) explain which environment to use and how to keep Studio port 8080 private.\n\nNext: [Lab 02](LESSON_02.md) inherits this arm's MuJoCo physics and adds **synthetic RGB observations**; [Lab 03](LESSON_03.md) extends the same arm geometry with an obstacle and planner. See the [scene progression](SCENE_PROGRESSION.md).

**Exercise A — gain:** reset, then run with gain 0.4 and with gain 4.0. Predict the difference before measuring it. Faster is not always more stable.

**Exercise B — noise:** reset, keep the target fixed and compare noise 0 m with 0.04 m. Why does a controller need trustworthy sensing?

**Exercise C — reachability:** try a difficult but reachable target, e.g. x=0.20 and y=-0.40. The interface rejects targets outside the workspace.

**Exercise D — code:** open [`kinematics.py`](../physical_ai_lab/kinematics.py), identify the two link lengths, and explain what `jacobian()` computes. Then locate the `mj_step()` call in [`engine.py`](../physical_ai_lab/engine.py).

## The four key lines

```python
error = target - forward(q)       # metres: desired minus observed tip
J = jacobian(q)                    # metres / radian
dq = J.T @ solve(J@J.T + damping**2*I, gain*error)
q_command = q + delta_t * dq       # radians: joint setpoint
```

This is an *explanatory sketch*, not copy-paste executable code. In the real code, `dq` is clipped, targets are checked for reachability, the robot's joint servo tracks the setpoint and physics advances in discrete steps.

## What to measure

The app measures position error over time. To run a repeatable headless benchmark:

```bash
physical-ai-lab --steps 1200 --out results/benchmark.json
```

Compare final error and success rate across the four preselected targets. This baseline is not a claim of general robot intelligence: it is one planar reaching task, with known target coordinates.

## Check your understanding

1. Why must target and measured end-effector position use the same coordinate frame?
2. What does changing the gain change? How could it create instability?
3. Why is a Jacobian needed? What do its rows and columns represent?
4. What role does MuJoCo play that is different from the controller's role?
5. Which modules are missing before this robot can identify and pick up a real cup?

**Expected answers, briefly:** (1) otherwise subtracting positions is meaningless; (2) error-to-command sensitivity, with a speed/stability trade-off; (3) conversion between joint velocity and Cartesian tip velocity; (4) simulated dynamics vs decision-making; (5) camera sensing/calibration, object state estimation, grasp planning, gripper and contact-aware control, safety.
