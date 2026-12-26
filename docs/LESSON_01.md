# Lab 01 — Make your first robot follow a goal

**[All 15 labs](WHAT_NEXT.md)** · [Lab 02 →](LESSON_02.md)

> **Fast path:** Open `/` after the README installation and run the moving-target experiment.
>
> **Evidence to inspect:** Compare tracking error with positive and zero gain.

**Goal:** command a six-joint UR10e to follow an inspection point in MuJoCo, then explain how feedback makes the motion possible and measure what happens when feedback is removed.

**Prerequisites:** basic Python, vectors and radians. **One-time installation is in the [README](../README.md).** Open **http://localhost:8000/course** for the Academy syllabus or **http://localhost:8000/** to launch this lab. The working MuJoCo robot, XYZ jogging and guided experiment all run on port 8000.

## 1. The real-world problem

Imagine a robot inspecting a product moving past a workstation. To stay aligned with an inspection point, the robot needs to know **where the goal is**, **where its tool is now**, and **how to correct the difference**.

Our first experiment isolates this essential skill. The UR10e is a **real six-joint robot model simulated by MuJoCo physics**, with position actuators, dynamics and joint limits. The orange inspection object is a **kinematically moved MuJoCo body** whose position is explicitly commanded by the learner or a known trajectory. Its centre site provides the controller's 3D goal. It is *not* detected by a camera, physically grasped or driven by a conveyor.

The **green/teal point** is the measured tool-centre point (**TCP**), where a tool would attach. The scene on port **8000** is an **actual MuJoCo RGB camera rendering** of the arm and orange inspection object, using CPU software OpenGL in Docker. The camera uses the **previously working 640 × 360 offscreen renderer** to keep CPU rendering reliable. The higher-resolution camera experiment is temporarily disabled following a regression; it did not change the robot's simulated physics. Verified Menagerie visual meshes appear when installed; otherwise MuJoCo renders its simpler collision geoms, which explains some of the basic-looking geometry. A clearly labelled schematic fallback appears only when rendering fails. Optional Studio on port 8080 is not needed.

## 2. Try it first — four steps

**Learn quickly:** You need only the goal position, TCP position, Jacobian, bounded actuator references and one feedback loop to understand the core of this lab. Start with the live experiment; return to the equations and source excerpts once you've seen the error change.

1. **Follow:** press **Follow moving target**. The target moves along a known bounded path; the six-joint arm uses feedback to follow it. Play starts automatically.
2. **Observe:** rotate the 3D scene and compare the **orange target path** with the **teal measured TCP path**. Watch simulation time, joint angles and TCP error (cm).
3. **Jog:** use the **XYZ sliders or ±1 cm buttons directly beside the 3D robot**. They adjust the goal in world-frame metres, without resetting the running robot. Press **Hold target** to freeze the goal.
4. **Test a failure:** press Reset, change gain from **2.5 to 0**, then follow again for the same simulated duration. Does the target move? Does the robot receive any correction?

**Record:** initial/final TCP error, the error plot over time, simulated time and whether the robot's joint angles change. Compare conditions at equal *simulated* durations. Increasing gain can increase responsiveness but may also worsen oscillation or lag.

### Learning path inside the live lab

Use the four-stage **Observe → Predict → Explain → Compare** guide beside the real MuJoCo scene. The guide updates its live value from `error_m`, `time_s` and `gain` returned by the controller.

For a controlled comparison:

1. **Reset** and use the same XYZ offsets. With gain 2.5, run a repeatable target and note the simulation time.
2. Press **Record current measurement** to store the measured TCP error and gain in the on-page notebook.
3. **Reset** and repeat the same target movement and elapsed *simulated* time with gain 0, then record again.
4. Read the reported difference. If target settings or motion state differ, or elapsed simulation times differ by more than 0.1 s, the notebook warns that the comparison is not directly valid.

For a moving target, even equal times and offsets do not guarantee identical experiment conditions if the target motion was interrupted, so compare the error trace and repeat the experiment. The notebook is **not** a training system, an assessment score or proof that the robot can track every possible target.

## 3. The essential Physical AI loop

```mermaid
flowchart LR
    A["Goal (XYZ, metres)"] --> C["Error = goal − TCP"]
    B["MuJoCo TCP measurement"] --> C
    C --> D["Jacobian feedback controller"]
    D --> E["Six joint position commands"]
    E --> F["MuJoCo physics step"]
    F --> B
```

The target and TCP must use the **same world frame**. If \(\mathbf p_g\) is the goal and \(\mathbf p\) is the measured tool position (both in metres), then

\[
\mathbf e = \mathbf p_g - \mathbf p,\qquad
\|\mathbf e\| < 0.035\ \mathrm{m}\ \text{is the teaching tolerance for a fixed target.}
\]

A **3 × 6 translational Jacobian** \(J\) relates six joint velocities (rad/s) to TCP linear velocity (m/s): \(\dot{\mathbf p}\approx J\dot{\mathbf q}\). The controller uses a damped inverse:

\[
\dot{\mathbf q}=J^\mathsf{T}(JJ^\mathsf{T}+\lambda^2 I)^{-1}k\mathbf e.
\]

Here \(k\) is the feedback gain and \(\lambda=0.08\) is the damping. Damping reduces large commands near poorly conditioned Jacobians; it does **not** guarantee reachability or collision avoidance. Joint rates are limited to **±0.38 rad/s**. MuJoCo simulates how the actuators respond and supplies the next measurement. The controller updates every **10 physics steps**.

## 4. The working code

The page highlights **only the important working Python lines**: the TCP error, damped Jacobian control and MuJoCo physics step. Each is explained in place. The [complete controller source](../physical_ai_lab/ur10e_engine.py) is one click away, rather than printed in full. The following is an exact excerpt from [`UR10eLab._dls`](../physical_ai_lab/ur10e_engine.py), not a fictional robot programme:

```python
jac = self._jacobian(data)                  # 3 x 6, from MuJoCo
damping = 0.08
velocity = jac.T @ np.linalg.solve(
    jac @ jac.T + damping**2 * np.eye(3),
    float(self.gain if gain is None else gain) * error,
)
return np.clip(velocity, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S)
```

The controller converts those velocities into **bounded, persistent joint-position references** (`self.command_q`) for six MuJoCo position actuators. It integrates the commanded velocity into the existing reference rather than rebuilding a new reference from a joint that may have sagged under gravity. The reference stays within joint limits; if a joint is already lagging by 0.14 rad, the controller blocks **additional commands that increase the lag**. It does not move the held reference towards a joint sagging under gravity. This is a teaching servo safeguard, not a hardware stability guarantee. Inside `UR10eLab.step()`, `self.mujoco.mj_step(self.model, self.data)` advances actual rigid-body dynamics.

**Compact full-loop pseudocode:**

```text
goal ← current user XYZ (or moving marker)
tcp, q ← MuJoCo measured tool position and six joint angles
error ← goal − tcp                               [metres]
J ← MuJoCo site translational Jacobian           [3 × 6]
dq ← clip(Jᵀ(JJᵀ + λ²I)⁻¹ k error, joint rates)  [rad/s]
q_ref ← bounded(q_ref + dq × control_dt)          [radians]
MuJoCo actuator controls ← q_ref
mj_step(model, data)                             [advance physics]
repeat and measure real TCP error
```

The browser contains the short pseudocode and a link to the [complete Python controller source](../physical_ai_lab/ur10e_engine.py). The moving target position is updated using **MuJoCo simulation time**, not a pre-rendered video.

**Try in the source:** find `_jacobian()`, `_command()`, `step()` and `set_target_tracking()`. What changes if gain is zero? Which calls are robot-control decisions and which call advances physics?

## 5. What counts as success?

| Experiment | Expectation | What would indicate a problem? |
| --- | --- | --- |
| Fixed target, gain 2.5 | TCP error generally falls; a reach is counted at **under 3.5 cm** | Time progresses but error stays high, or goal is unreachable |
| Moving target, gain 2.5 | TCP and joint positions change in response; measured path may lag the target | Marker moves but joints do not respond |
| Moving target, gain 0 | Marker still moves, but feedback correction is zero | A claim that following succeeded without measuring robot motion |
| Hold target | Goal freezes at its last position while physics can continue | Goal snaps to an unrelated point or continues moving |

These are *expected qualitative behaviours*, not measured success rates. The 3.5 cm threshold is for instantaneous position error; **continuous moving-target tracking is not guaranteed**. Lab 01 does not perform camera perception, object grasping, orientation control, real-world calibration or safety certification.

**If nothing moves:** check Play, gain, simulation time and the badge. From the cloned repository, follow the [README troubleshooting section](../README.md#when-something-goes-wrong) and run the UR10e smoke test. A Studio 503 error affects the optional renderer, not necessarily MuJoCo physics.

## 6. Knowledge check

1. Why must target and TCP coordinates use the same frame? **Because subtracting coordinates from different frames does not give a meaningful 3D error.**
2. Why is the Jacobian **3 × 6**? **The task controls three TCP position coordinates through six joint velocities; wrist orientation is not controlled here.**
3. What does gain zero change? **It removes the feedback correction; actuator settling may still create small physical motion.**
4. Is the orange marker detected by AI? **No. Its known synthetic coordinates are passed to the controller; sensing uncertainty is Lab 02.**

**Next:** [Lab 02 — Perception uncertainty](UR10E_LEARNING_PATH.md#lab-02--perception-errors-same-ur10e), where deliberately noisy or missing target observations change the controller's information.

### Read more (optional)

- [MuJoCo Python API](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [Official UR10e source model — MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
- [Modern Robotics — Jacobian and velocity kinematics (video)](https://modernrobotics.northwestern.edu/nu-gm-book-resource/velocity-kinematics-and-statics/)
- [Modern Robotics — numerical inverse kinematics (video)](https://modernrobotics.northwestern.edu/nu-gm-book-resource/6-2-numerical-inverse-kinematics-part-1-of-2/)
- [YouTube — numerical inverse kinematics, Kevin Lynch and Frank Park](https://www.youtube.com/watch?v=VhUA0jf7tI8)
