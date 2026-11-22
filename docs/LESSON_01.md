# Lab 01 — Move a six-joint UR10e using feedback

**Learning objective:** explain and run a closed-loop position controller, identify its inputs and outputs, and measure whether the robot's tool-centre point (TCP) reaches a 3D target.

**Prerequisites:** basic Python, vectors and radians. Complete the single setup in the [repository README](../README.md) before this lesson. No physical robot is required.

## 1. Understand the scene

Open the Academy at **http://127.0.0.1:8000/**. The left side shows the six-axis UR10e, an orange target marker and the current TCP; the right side explains the controller, with parameters and live values. The built-in orbitable 3D view draws **actual MuJoCo body positions** as schematic links; it is not a video or a photorealistic model. The high-detail MuJoCo Studio viewer is optional.

The model has six revolute joints: shoulder pan, shoulder lift, elbow, and three wrist joints. Joint angles and commands use **radians**. All TCP/target coordinates use **metres in the MuJoCo world frame**. The site `attachment_site` marks the tool attachment, not a real gripper. The orange target is a site marker, not a graspable cup.

### See the feedback loop

```mermaid
flowchart LR
    A["Target XYZ (m)"] --> C["Error e = target - TCP (m)"]
    B["Measured TCP XYZ (m)"] --> C
    C --> D["Damped Jacobian control\nJ: 3 x 6"]
    D --> E["Six bounded joint commands (rad)"]
    E --> F["MuJoCo dynamics"]
    F --> B
```

**Key idea:** the controller chooses a command; **MuJoCo integrates physics** and provides a new observation. The browser plots that actual state. The control loop repeats after ten physics steps.

## 2. Run one measured experiment

1. Press **Reset**. Record the initial **TCP error (cm)** and the initial joint angles.
2. Keep **gain = 2.5** and the default target offsets. Press **Run 100 physics steps** several times (or **Play**) until the measured error settles.
3. Check whether `Simulation time` increases and the green TCP marker approaches the orange target. Record the final error, time and whether `Outcome` says the target was reached.
4. Change **target X offset** by `+0.05 m`, reset and run again. Explain why six joint angles may change even though the task specifies only 3D TCP position.
5. Reset and set **gain = 0**. Run the same number of steps. This is the **negative control**: feedback should not drive the arm toward the target. There may still be small actuator-settling motion, so compare measured errors rather than assuming all motion is zero.

The lesson marks success only when true TCP position error is below **0.035 m (3.5 cm)**. This threshold is an *educational* tolerance, not an industrial UR10e accuracy claim. Some target changes may not converge; report that honestly.

### New experiment — command the UR10e to follow a moving target

A stationary reach does not demonstrate following a moving target. The browser's **Give the robot a command** panel now has two controls:

- **Follow moving target:** sends `POST /api/ur10e/01/follow` with `{"enabled": true}`, then starts Play. The orange marker follows a bounded deterministic world-frame trajectory. The real MuJoCo TCP state drives six joint-position actuators through feedback control.
- **Hold target:** sends `{"enabled": false}`, freezing the orange marker at its current location. The controller can continue moving towards the stationary goal. **Reset** disables following and resets the robot.

While Follow is active, releasing an **XYZ target offset** slider moves the centre of the marker's path without resetting joint state or simulation time. The 3D view and error graph display measured MuJoCo state after every physics-step request.

**Experiment:** Reset, set gain 2.5, press **Follow moving target**, and observe at least five simulated seconds. Check that the target, TCP and joint angles change, and record the tracking-error range. Press **Hold target**, then observe whether error decreases. Reset and repeat with gain 0 over the same simulated time as the negative control. A moving orange marker alone is not evidence that the robot is tracking it.

The marker moves along a small deterministic curved path based on **MuJoCo simulation time**, with angular frequency 0.9 rad/s, no more than 4 cm horizontal and 2 cm vertical displacement, clipped to the teaching workspace. It is a **synthetic moving target site**, not a MuJoCo rigid object, camera measurement, trained detector, natural-language robot instruction, or actual physical UR10e.

Success is evidence of **measured TCP movement towards a changing goal**, not guaranteed tracking within 3.5 cm at every instant. Record lag and periods of large error. The displayed 3.5 cm line remains a positional tolerance for instantaneous goal error, not continuous-tracking certification.

## 3. The controller, explained

The position error is

\[
\mathbf e=\mathbf p_{target}-\mathbf p_{TCP},\qquad \mathbf e\in\mathbb R^3.
\]

MuJoCo supplies a translational Jacobian \(J\in\mathbb R^{3\times6}\), mapping the six joint velocities (rad/s) to TCP linear velocity (m/s). The controller computes

\[
\dot{\mathbf q}=J^T(JJ^T+\lambda^2 I)^{-1}\,k\,\mathbf e.
\]

Here \(k\) is the gain (1/s) and \(\lambda\) damps the inverse near poorly conditioned Jacobians. **It does not guarantee collision avoidance or accurate orientation.**

This excerpt is from the actual [controller source](../physical_ai_lab/ur10e_engine.py), not invented pseudocode:

```python
def _dls(self, error: np.ndarray, data=None, gain=None) -> np.ndarray:
    jac = self._jacobian(data)
    damping = 0.08
    velocity = jac.T @ np.linalg.solve(
        jac @ jac.T + damping**2 * np.eye(3),
        float(self.gain if gain is None else gain) * error,
    )
    return np.clip(velocity, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S)
```

The method `_jacobian()` calls MuJoCo's `mj_jacSite`. Joint rates are bounded to **±0.38 rad/s per joint** before being integrated into position references. The six position actuators then produce motion under MuJoCo physics.

The key line advancing simulated time is inside `UR10eLab.step()`:

```python
self.mujoco.mj_step(self.model, self.data)
```

**Find the complete implementation:** [UR10e controller and experiment](../physical_ai_lab/ur10e_engine.py), [UR10e scene](../physical_ai_lab/models/ur10e/academy_reach.xml), [API that drives the page](../physical_ai_lab/app.py) and [browser lesson](../physical_ai_lab/web/ur10e.js). Source model and licensing are described in [UR10e model source](../physical_ai_lab/models/ur10e/SOURCE.md).

## 4. Compare and record

| Test | Change only | What to record | Expected interpretation |
| --- | --- | --- | --- |
| Baseline | Gain 2.5 | Initial/final error, simulated time | A reachable goal should generally reduce error |
| No feedback | Gain 0 | Same metrics and time budget | No commanded convergence; servo settling is possible |
| Different target | X offset +0.05 m | Final error and six joint angles | The controller adapts the joint configuration |
| Higher gain | Gain 4.0 | Error trajectory, oscillation or overshoot | More aggressive response; no guarantee of improved convergence |

Use the same starting pose and number of physics steps for a fair comparison. Do not infer policy training, camera perception or physical robot success from this experiment.

### Troubleshooting and failure cases

- **Simulator time stays at zero:** click Run or Play; check the browser's error message. In Docker, run `docker compose exec academy python -m physical_ai_lab.ur10e_smoke --steps 400`.
- **The optional Studio viewer shows a 503:** it is a separate renderer. The built-in schematic still reads MuJoCo physics. Follow the Docker troubleshooting instructions in the README.
- **Error does not decrease:** verify the gain is above zero, inspect the offset and joint values, reset the robot, and try a smaller target offset. Local DLS can fail near joint limits or unreachable poses.
- **Robot appears as rods/capsules:** these are the explicitly labelled primitive/collision visuals; the original high-detail Menagerie meshes may not be installed. The mechanics are still simulated, but the image is not a full CAD rendering.

## 5. Check your understanding

1. Why must the target and TCP be expressed in the same coordinate frame? **Answer:** subtracting coordinates in different frames gives a meaningless position error.
2. What does a `3 × 6` Jacobian represent here? **Answer:** it relates six joint rates to three Cartesian TCP velocity components, not full 6D pose.
3. Does a zero-gain experiment prove the robot's joints cannot move? **Answer:** no; it removes the *feedback correction*, but the servo and physics can still settle.
4. Why is MuJoCo needed after computing a joint command? **Answer:** to simulate the actuated mechanical response and generate a new measured state.

## Read more (optional)

- [MuJoCo Python API and Jacobians](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [Original MuJoCo Menagerie UR10e](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)

The older two-joint beginner exercise remains available at `/legacy/planar` and in [its archived lesson](archive/LEGACY_LESSON_01_PLANAR.md); it is **not** the default UR10e lab.
