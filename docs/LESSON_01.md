# Lab 01 — Control a UR10e with feedback

[First-run guide](START_HERE.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 02 →](LESSON_02.md)

> **Fast path:** `python -m pip install -e ".[dev]"`, then `python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000`. Open **http://localhost:8000/** to control the UR10e model in a 3D view. Run a repeatable headless experiment with `python -m physical_ai_lab.ur10e_lab --steps 1500 --out results/lab01-ur10e.json`.
>
> **Evidence to inspect:** real MuJoCo end-effector (TCP) error in metres, joint angles, simulation time, controller gain versus zero gain, and the experiment log. The 3D *standard viewer* projects the simulator's true link positions into a schematic model; optional native MuJoCo camera images require a graphics backend.

**Prerequisites:** Python variables, basic vectors and a local Python 3.11+ environment. No physical robot, ROS 2, NVIDIA GPU or paid service is needed.

**Learning objective:** understand the feedback loop that moves a *six-joint* robot arm towards a target: sense position, calculate error, convert 3D motion into joint commands, let MuJoCo simulate dynamics, then measure again.

## 1. See the mechanism

Open the [interactive Lab 01 simulator](http://localhost:8000/). The lesson appears beside the robot: **Goal → Control → Test → Verify**. The main view can orbit, zoom and switch between top and front perspectives. A green marker shows the tool centre point (TCP); an orange marker shows the target. The dashed line is their **measured 3D position error**. The goal is within **0.03 metres (3 cm)**.

This is the Universal Robots **UR10e's six-axis kinematic layout**, adapted from the [official MuJoCo Menagerie UR10e model](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e) (BSD-3-Clause). The educational scene uses simplified meshes and no gripper; its visual shapes and contacts must not be confused with a validated industrial robot or accurate collision model. It is not connected to any physical hardware. The older two-link simulator is preserved separately for Labs 02–12 and archived exercises.

## 2. Understand the one idea

A feedback controller repeatedly does the following:

```text
TARGET (known world XYZ, metres) ───┐
                                    ▼
JOINT SENSORS → TCP POSITION → TARGET ERROR → 3×6 JACOBIAN → JOINT COMMANDS
     ▲                                                        │
     └────────────── MuJoCo joint dynamics and feedback ───────┘
```

- **Sense:** MuJoCo provides the six joint angles (`q`, radians) and current TCP position (`x`, metres).
- **Compare:** `error = target − observed_tcp`, with both vectors in the fixed *world frame* in metres. For this first lab the target is supplied, not detected by a camera.
- **Control:** a **3×6 positional Jacobian** `J` approximately converts joint velocities into TCP velocity: `x_dot = J @ q_dot`. A damped least-squares (DLS) controller computes a joint command:

  \[\dot q = J^T(JJ^T+\lambda^2 I)^{-1}k(x^*-x)\]

  Here `k` is gain, and `λ = 0.08` provides damping near singular configurations. This controls **position only**: tool orientation is not part of Lab 01's objective.
- **Act:** clip joint speed to ±0.7 rad/s, clip desired joint positions to their software limits, then let MuJoCo advance actual simulated dynamics.
- **Repeat:** MuJoCo steps at **0.004 s**; the feedback controller updates every five steps (**50 Hz**).

This is **classical control**, not imitation learning, a VLA model, or a trained policy.

## 3. Read the essential *working* code

The following excerpts are taken from [`physical_ai_lab/ur10e_lab.py`](../physical_ai_lab/ur10e_lab.py), not an invented demonstration API.

```python
observed_tcp = self.data.site("tcp").xpos.copy()
observed_tcp += self.rng.normal(0, self.noise, size=3)
error = self.target - observed_tcp               # metres, world frame

jac_pos = np.zeros((3, self.model.nv))
jac_rot = np.zeros((3, self.model.nv))
self.mujoco.mj_jacSite(self.model, self.data, jac_pos, jac_rot, self.site_id)
J = jac_pos[:, self.dof_ids]                       # metres/radian, 3×6

dq = J.T @ np.linalg.solve(J @ J.T + DAMPING**2 * np.eye(3), self.gain * error)
dq = np.clip(dq, -MAX_JOINT_SPEED_RAD_S, MAX_JOINT_SPEED_RAD_S)
proposed = q + CONTROL_PERIOD_STEPS * dt * dq
self.data.ctrl[self.ctrl_ids] = np.clip(proposed, lower, upper)
self.mujoco.mj_step(self.model, self.data)
```

`J` is recomputed from the measured simulated robot configuration. The final command is a **joint-position setpoint**, not a Cartesian force or real URScript command. Open the complete implementation and its configuration validation in [`ur10e_lab.py`](../physical_ai_lab/ur10e_lab.py). The model lives in [`models/ur10e/scene.xml`](../physical_ai_lab/models/ur10e/scene.xml) with its [BSD licence](../physical_ai_lab/models/ur10e/LICENSE). The original [two-link controller](../physical_ai_lab/engine.py) is retained unchanged.

## 4. Run and measure

From the repository root:

```bash
python -m pip install -e ".[dev]"
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://localhost:8000/**. Click **Start simulation**, watch the error curve and reset before changing a parameter. These target controls are **offsets relative to the TCP's initial position** in world X/Y/Z: by default `(0.10, -0.08, 0.06)` metres. They are not absolute robot base coordinates. The target is a visual sphere, **not a graspable cup**.

To generate a comparison report without a browser:

```bash
python -m physical_ai_lab.ur10e_lab --steps 1500 --out results/lab01-ur10e.json
python -m pytest -q tests/test_ur10e_lab.py
```

The report records initial and final error and success for **feedback gain 1.8** and **zero gain**. Inspect the numerical values; do not assume a passing command means 100% success. The report uses seed 42, and no noisy observations by default.

| Experiment | Change only | Prediction / metric |
| --- | --- | --- |
| A · Gain | Try 0, 1.0 and 3.0, reset each time | Compare TCP error at the same simulated time; gain 0 should not purposefully approach the target |
| B · Noise | 0 then 10 mm standard deviation | Compare final error and visible jitter; real reported TCP error uses the *true* simulated position |
| C · 3D target | Try ΔZ = +0.12 m | Watch movement from the side and compare tool-height change |
| D · Safety | Try offset values near their allowed limits | Are all target positions reachable? Bound checks are not full reachability or collision checks |

**Success criterion:** a measured TCP error below 3 cm. **Negative control:** with gain set to zero, the position controller retains its current joint setpoints, rather than attempting to correct Cartesian error. Contact, payload, self-collision and obstacle avoidance are **not evaluated** in this lesson.

## 5. Understand a failure

If error stops improving, the target may be outside the local workspace, the arm may be near a Jacobian singularity, or servo dynamics may not settle within your chosen simulated time. DLS damping and joint speed limits improve behaviour but **do not prove global reachability or stability**. Changing several variables simultaneously makes the result difficult to interpret.

If the page does not open, check that the terminal shows the server running on **port 8000** and use **http://localhost:8000/**, not port 3000. If the Python import fails, install the project's dependencies in that environment. The standard orbitable 3D viewer does **not** require native MuJoCo OpenGL rendering. “Native camera” is optional; for supported systems install `python -m pip install -e ".[render]"` and configure a working OpenGL/EGL/OSMesa renderer. In a headless Docker environment the native camera may be unavailable while the core physics and 3D teaching view still work.

## 6. Check your understanding

1. Why must the target and TCP be in the *same coordinate frame* before subtraction?
2. Why does the **positional Jacobian** have three rows and six columns?
3. What does increasing gain change, and why is a very large gain not always better?
4. What is the difference between the MuJoCo physics engine, the controller and the simple browser 3D projection?
5. Which additional systems would be needed to find, grasp and move a real cup safely?

<details><summary>Answers</summary>

1. Position subtraction only makes sense when both values refer to the same origin and axes.
2. We control three translational coordinates using six revolute joint velocities.
3. Higher gain requests faster corrections; actuator dynamics, velocity clipping and sampling can limit or destabilise that response.
4. MuJoCo simulates the robot state; the controller computes commands; the default view simply projects the measured 3D state on screen.
5. A suitable gripper, calibrated object perception, full-pose control, collision checking, contact-aware grasping and safety verification.
</details>

## Read more (optional)

- [MuJoCo Menagerie — UR10e model and licence](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
- [MuJoCo API — Jacobians and kinematics](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html)
- [MuJoCo official Python documentation](https://mujoco.readthedocs.io/en/stable/python.html)
- [Universal Robots official documentation](https://www.universal-robots.com/manuals/)

**Next:** [Lab 02 — Perception](LESSON_02.md), which currently uses its original *two-joint* MuJoCo teaching fixture. Lab 01's new UR10e component is a reusable starting point for migrating later labs, not a claim that all 15 labs already share this robot.
