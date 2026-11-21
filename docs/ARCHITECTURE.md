# Architecture and integration contract

```text
Browser (HTML/CSS/JS, top-down visualisation + controls)
  |  GET /api/state; POST /api/config, /api/reset, /api/step
  v
FastAPI (single-user API)
  |  state -> plan -> command -> mj_step -> new state
  v
Physical AI Lab / MuJoCo 4 core (CPU physics)
  |  MJCF model: 2 hinge joints + 2 position servos
  v
Report: joint state, target, tip position, error, success
```

**Coordinate convention:** world XY plane, origin at the shoulder; metres for positions, radians for joint angles, seconds for time. Both joints rotate around world Z. Positive rotation follows the right-hand rule. The two links are 0.4 m and 0.3 m. Initial joint state is `[-0.65, 1.35]` radians.

**Control frequency:** MuJoCo physics timestep = 0.005 s (200 Hz); a new Cartesian command every five physics steps (40 Hz). The browser typically advances ten physics steps per update; it is not a hard real-time client.

**Control mode:** DLS produces joint velocities [rad/s]. We integrate a short interval into joint-position setpoints [rad] for MuJoCo's built-in position actuators. We clamp the command to `[-3.12,3.12]` radians. The model does not guarantee collision avoidance or actuator saturation handling appropriate for real hardware.

**Sensing noise:** perturbs the measured Cartesian tip position for the controller (Gaussian standard deviation in metres). It does not change the actual physical target, nor does it simulate a camera. The app reports the true MuJoCo tip position so learners can compare actual tracking error.

**Safety:** pure simulation. There is no ROS 2 or hardware command bridge. Never directly feed these commands to industrial robots.

## API contract

| Method | Endpoint | Function |
|---|---|---|
| GET | `/api/health` | Server status (does not initialise MuJoCo) |
| GET | `/api/state` | Current physics state |
| POST | `/api/config` | Target, controller gain, observation noise |
| POST | `/api/step` | Advance 1–100 physics steps |
| POST | `/api/reset` | Reset robot and deterministic noise RNG |

Example: `curl -X POST http://127.0.0.1:8000/api/step -H 'Content-Type: application/json' -d '{"steps":10}'`

## Extension points

- **Lab 02:** camera observations and calibration; avoid hard-coded target coordinates.
- **Lab 03:** Cartesian trajectories, collision checking, joint limits and obstacle avoidance.
- **Lab 04:** contact forces, a simulated gripper and a physically graspable cup.
- **Later:** a real Franka/UR model from the MuJoCo Menagerie, ROS 2 bridge, imitation/RL policies and independent Isaac Lab tasks.

ROS 2, Isaac Sim, VLA models and physical robot deployment are **not implemented** in Lab 01. They are deliberately separated to keep the entry point lightweight.


## Lab 02 additions

- `/lab02` is a second teaching page; `/api/lab02/{state,config,reset,step,frame}` uses a separate single-user `VisionReachingLab` instance.
- `vision.py` projects MuJoCo site world XY through a **synthetic** top-down pinhole camera to a 256×256 RGB image, then detects orange pixels and inverts the projection on a known-height plane. No MuJoCo camera renderer is used.
- `vision_engine.py` overrides only `_target_observation` so both labs share the same DLS and physics loop. If vision loses the marker, the last position setpoint is held; it is **not** a hardware safety stop.
- Ground-truth tip/target error and camera-estimate error are separate values. The oracle toggle explicitly bypasses image sensing for a baseline.
- `/api/lab02/frame` returns the most recent synthetic RGB image as a PNG and is marked `no-store`. No persistent data is collected; the same single-user warning as Lab 01 applies.


## Labs 03–04 (new)

Lab 03 uses `models/planar_obstacle_arm.xml`, `planning.py` (planar IK, link clearance, sampled A*) and `planning_engine.py` (MuJoCo waypoint tracking and contact measurements). Browser `/lab03` uses a **schematic canvas**, not an offscreen renderer. `physical-ai-planning` compares planned and deliberately unsafe direct commands.

Lab 04 uses `imitation.py` to generate deterministic DLS state-action demonstrations and fit a weighted k-nearest-neighbour student with a strictly disjoint held-out split. The browser `/lab04` trains and compares **offline predicted joint velocities**. The `physical-ai-imitation` CLI runs teacher and student independently through real MuJoCo physics; offline accuracy alone is not called closed-loop validation.

Optional `scripts/render_mujoco.py` uses the actual native `mujoco.Renderer` to capture a camera image when the full MuJoCo rendering distribution and a GL backend are available. This is distinct from the repository's conceptual illustration and the Python-rendered planning diagram.


## Lab 01 UR10e transition (November 2026)

The root web page and `/api/state`, `/api/config`, `/api/reset`, `/api/step` now use `UR10eReachingLab` in `physical_ai_lab/ur10e_lab.py` and the bundled six-axis MuJoCo scene in `models/ur10e/scene.xml`. Target controls are **world-frame offsets from the reset TCP** (`x`, `y`, `z` in metres); observations are 3D TCP positions and six joint angles. The standard browser viewer projects actual MuJoCo 3D body positions. The optional `/api/lab01/frame` uses a native MuJoCo renderer and can return HTTP 503 if unavailable. The stateful web app remains **single user**.

All prior numerical modules and Labs 02–12 still reference `physical_ai_lab/engine.py` and the original two-joint MJCF. No implicit change in their joint dimensions, test results or benchmarks is claimed. The isolated UR10e lab provides a controlled starting point for migration, not a universal adapter or physical robot interface.
