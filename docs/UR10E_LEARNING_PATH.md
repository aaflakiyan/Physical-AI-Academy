# UR10e learning path — real MuJoCo robot beside every beginner lesson

**Current scope: Labs 01–03 are implemented with the real six-revolute-joint
Universal Robots UR10e description from DeepMind's MuJoCo Menagerie.**
The other 12 labs remain accessible in their original, working simulations.
They are **not** yet validated on UR10e. We will move them one at a time,
keeping their physics and learning objectives intact.

## 1. Start locally on Windows (Python 3.14 inside Docker)

Because Windows 11 Smart App Control may block MuJoCo's `sdf_plugin.dll`,
the supported local option is **Docker Desktop with Linux containers**.
Docker Desktop must be started and WSL2-based Linux engine operational;
`docker version` should show Client **and Server**.

In PowerShell:

```powershell
cd D:\Physical-AI-Academy
git fetch origin
git switch main
git pull --ff-only
docker compose down
docker compose up --build
```

Open **http://localhost:8000**. The UR10e is now the default Lab 01.

The built-in 3D view shows measured MuJoCo robot positions as schematic links. Optional: install the `studio` extra and click **Open higher-detail MuJoCo Studio** to inspect official meshes.
The lesson and measured controls are on the right; the real six-joint
model is on the left. If your browser prevents embedding a cross-origin
WebAssembly application, choose **Open 3D in separate tab**.
The 3D browser requires WebGL2, but the simulator server requires no
dedicated NVIDIA GPU. Both ports are bound to localhost only.

**First build:** the Academy attempts to fetch 20 verified Menagerie visual
meshes (Git commit pinned to `370c43965323c0944b433b202aac5058b5f907a9`).
If they cannot be downloaded, **the model still contains the official UR10e
kinematics, inertia, collision geoms and actuators**, displayed as simplified
capsules. The page explicitly labels which visual variant is running.
It never replaces MuJoCo physics with scripted animation. The original
model and its `LICENSE` are in `physical_ai_lab/models/ur10e/`.

Codespaces and WSL2 remain supported; see [Windows, Docker and Codespaces](RUN_WITH_3D.md).
On other OSs with working MuJoCo native libraries:

```bash
python -m pip install -e ".[dev,studio]"
python -m physical_ai_lab.ur10e_assets --install
python -m physical_ai_lab.ur10e_smoke --steps 1200
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

The download is one-time; valid files are cached with per-file Git blob checksums.
The simulation can then run offline.

## 2. What makes the model a UR10e?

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
**not** a gripper, force sensor or grasped object. The orange
`academy_target` site is a visual goal marker, not a physical cup.

The real physics engine integrates the robot's position actuators.
Students can inspect six joint angles, world-frame TCP position, true target,
actual error, elapsed simulation time and relevant contact events.

### Lab 01 — 3D feedback reaching

**Objective:** reach a small world-frame Cartesian target using the
UR10e's six revolute joints.

Prerequisite: understand degrees of freedom, radians and vectors. We
start at the published Menagerie `home` joint configuration.

MuJoCo computes the translational site Jacobian
`J ∈ R^(3×6)`. At each control update the controller applies:

\[
\dot q = J^T(JJ^T+\lambda^2I)^{-1}\,k\,(p_{target}-p_{TCP})
\]

The commanded joint speed is limited to **0.38 rad/s** per joint and
converted into a position reference for MuJoCo's actuators.
This is a **demonstration** controller, not a manufacturer's certified
motion controller. The control interval is ten physics steps and is
reported in the output JSON, not assumed to be a universal 125/500 Hz.

**Try:** with gain 2.5, run successive sets of 100 physics steps.
Record the initial/final error in metres. Change target X by 0.05 m and
observe the six joint angles. Set gain 0 as the **negative control**:
the arm should not converge by command.

**Success:** true TCP error below **0.035 m**. An unreachable goal or bad
joint configuration may not converge; a failed goal is not relabelled
successful.

### Lab 02 — perception errors, same UR10e

**Objective:** distinguish true simulator state from uncertain target
observations.

The teaching fixture adds Gaussian 3D position noise with standard
deviation `σ` (metres), and optional missed observations. The robot
uses the noisy estimate, while the evaluator measures error against
MuJoCo truth.

**Important:** this is **synthetic Cartesian observation noise**, not
a detector operating on MuJoCo camera frames. The Academy's older
2D image-vision exercise is preserved at `/legacy/lab02`. Rendering
a physical camera and comparing detections is a separate, testable
upgrade.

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

## 3. Simulator vs tutorial, together

The new browser page is split into:

- **Left:** a built-in orbitable schematic of the same measured MuJoCo state, with optional official MuJoCo Studio showing the authoritative
  UR10e model and physics data that the selected lesson steps. Metrics, pause,
  reset, control and contact status are also shown.
- **Right:** self-contained objective, concise theory/equation, prediction,
  editable parameters, expected success, failure control, knowledge check
  and optional Read more links.

The browser interface cannot fully guarantee an embedded Studio view on
every platform due to WebAssembly cross-origin isolation and Codespaces
port/authentication constraints. The **separate tab** always remains available.
A failed embed is not substituted with a fake robot animation.

## 4. Progression to Labs 04–15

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

## 5. Troubleshooting

**Docker fails before the website opens:** read the first exception shown
by `docker compose up --build`. The Dockerfile now runs a real UR10e
smoke test and the API health check during build, catching problems before
publishing a broken webpage.

**Studio shows a blank iframe:** choose **Open 3D in separate tab**.
Ensure port 8080 is reachable and kept private. A modern browser with
WebGL2 and a secure context (localhost or HTTPS) is required.

**The robot looks like cylinders rather than UR10e:** official visual
mesh downloads were missing or failed verification. You still have the
actual Menagerie mechanical model, but not its real visual meshes.
Inside Docker run:

```powershell
docker compose exec academy python -m physical_ai_lab.ur10e_assets --install
docker compose restart academy
```

The new model must be loaded after assets are available.

**Windows blocks a native MuJoCo DLL:** Docker Linux containers, WSL2 or
private Codespaces avoid loading that Windows binary; do not turn off
Smart App Control.

## Read more (optional)

- [Original UR10e in MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
- [MuJoCo modelling and Jacobians](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [Official MuJoCo Studio browser view](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html)
- [Universal Robots manuals](https://www.universal-robots.com/manuals/)
