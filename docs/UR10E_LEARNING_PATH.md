# UR10e learning path — real MuJoCo robot beside every beginner lesson

**Current scope: Labs 01–03 are implemented with the real six-revolute-joint
Universal Robots UR10e description from DeepMind's MuJoCo Menagerie.**
The other 12 labs remain accessible in their original, working simulations.
They are **not** yet validated on UR10e. We will move them one at a time,
keeping their physics and learning objectives intact.

## Use the same simulator for Labs 01–03

All installation, Docker commands, first-run checks and Windows troubleshooting belong in the [repository README](../README.md). Start the Academy there, then select Lab 01, 02 or 03 in the browser.

The built-in overview requests native MuJoCo RGB frames for Labs 01–03, with an explicitly labelled schematic fallback using live transforms; optional MuJoCo Studio provides original mesh visuals. Lab 03 native rendering is experimental pending validation. When the official meshes are not available the simulator uses a labelled collision-geometry fallback, not scripted robot motion. These are simulation results, not physical UR10e evaluations.

## UR10e model, frames and actions

The Academy uses the actual Menagerie UR10e **joint chain and position actuators**:

| Joint | Meaning | Unit |
| --- | --- | --- |
| `shoulder_pan_joint` | Base rotation | rad |
| `shoulder_lift_joint` | Shoulder elevation | rad |
| `elbow_joint` | Elbow flexion | rad |
| `wrist_1_joint` | First wrist axis | rad |
| `wrist_2_joint` | Second wrist axis | rad |
| `wrist_3_joint` | Final wrist axis | rad |

The site `attachment_site` is the model's tool attachment/TCP reference,
**not** a gripper, force sensor or grasped object. Lab 01 now has a
kinematically positioned MuJoCo box named `academy_object`, with its
`academy_target` site at the centre. Learners jog the visible object in
real MuJoCo camera frames. It is not a dynamically graspable part.
Lab 02 now shows a visible MuJoCo orange ground-truth object and a separate green synthetic-observation marker; it retains the world-frame target site as truth for the controller and evaluator. Lab 03 continues using its original synthetic target-site coordinates.

The real physics engine integrates the robot's position actuators.
Students can inspect six joint angles, world-frame TCP position, true target,
actual error, elapsed simulation time and relevant contact events.

### Lab 01 — 3D feedback reaching

The full step-by-step controller tutorial, code snippets, experiments, metrics and knowledge check are now in [Lab 01](LESSON_01.md). The remaining sections here describe how Labs 02–03 build on that same UR10e and physics engine.

### Lab 02 — perception errors, same UR10e

**Objective:** distinguish true simulator state from uncertain target
observations.

The teaching fixture adds Gaussian 3D position noise with standard
deviation `σ` (metres), and optional missed observations. The robot
uses the noisy estimate, while the evaluator measures error against
MuJoCo truth.

**Two deliberately separate perception exercises:** the main UR10e
feedback loop uses **synthetic Cartesian observation noise**. Lab 02 now
also offers a real **MuJoCo fixed RGB camera** at
`academy_rgb_camera`: click **Capture & detect** to render real pixels,
threshold the orange object's colour, measure a pixel centroid and
intersect the camera ray with an explicitly assumed target-height plane.
The RGB result is evaluated against simulator truth but **does not yet
replace the controller's noisy XYZ input**. This avoids confusing a
successful colour detector with a validated image-driven policy.
The original synthetic image projection/segmentation exercise is
preserved at `/legacy/lab02`.

**Try:** compare noise `σ=0`, `0.01` and `0.03` m at the same target
and seed. With 100% missing observations the controller must hold
rather than secretly use true target coordinates.

**Measure:** TCP error, observations processed, missing observations and
success under the same time budget.

### Lab 03 — obstacle and bounded waypoint planning

**Objective:** inspect robot motion and contact risk with a physical
MuJoCo box obstacle.

Choose a target, click **Create safe path** and then **Run**.
The demonstration computes a local six-joint inverse-kinematics solution
using the MuJoCo Jacobian, checks discrete joint-space interpolation
against the **actual MuJoCo obstacle contacts**, and searches a small
set of intermediate joint configurations if needed.

**Important limitation:** this is a deliberately small,
collision-checked waypoint search. It is *not* general-purpose A*,
RRT*, continuous-time collision verification or safety certification.
The robot stops if an actual obstacle contact is recorded, but hardware
deployment would require a separate safety case.

**Negative control:** try running the planner lab before creating a path;
the API must reject it. A planner without a verified route must refuse
to execute rather than invent a successful path.

## Simulator and lesson together

The new browser page is split into:

- **Left:** a native MuJoCo camera overview (or a labelled orbitable schematic if rendering is unavailable), with optional official MuJoCo Studio showing the authoritative
  UR10e model and physics data that the selected lesson steps. Metrics, pause,
  reset, control and contact status are also shown.
- **Right:** self-contained objective, concise theory/equation, prediction,
  editable parameters, expected success, failure control, knowledge check
  and optional Read more links.

The browser interface cannot fully guarantee an embedded Studio view on
every platform due to WebAssembly cross-origin isolation and Codespaces
port/authentication constraints. The **separate tab** always remains available.
A failed embed is not substituted with a fake robot animation.

## Later labs and honest integration scope

Existing laboratories are deliberately preserved:

| Course area | Current real implementation | UR10e migration condition |
| --- | --- | --- |
| 04 Imitation learning | Two-link teacher–student | Record actual UR10e observations/actions; train and evaluate held-out rollouts |
| 05 Grasping | Separate physical gripper | Attach a licensed, calibrated gripper, define object contact and grasp success |
| 06 Datasets | Gripper action replay | Timestamp six-joint state/action trajectories and replay using same model |
| 07–09 RL/policies | Rail policy tasks | Standardise six-axis action limits, held-out rewards and safe policy decoding |
| 10–12 embodiment/world/task | Existing specialist models | Match observation/action/frame/frequency contracts to UR10e |
| 13–15 agents/teleop/XR | Existing simplified or recorded sources | Validate 6D world-to-robot mapping, timeouts, contacts and human safety gates |

Do not change all 15 labs into a decorative UR10e scene without changing
their corresponding physical tasks and policy contracts. The Academy should
remain scientifically honest.

## Troubleshooting

Use the Docker diagnostics and Studio/physics distinction in the [README](../README.md). If changing targets produces no improvement, check gain, reset the robot and confirm the simulation time advances. Lab 02 uses **synthetic noisy/missing observations**, not a trained camera detector; Lab 03 checks sampled joint paths and does not certify continuous collision safety.

## Read more (optional)

- [Original UR10e in MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
- [MuJoCo modelling and Jacobians](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [Official MuJoCo Studio browser view](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html)
- [Universal Robots manuals](https://www.universal-robots.com/manuals/)
