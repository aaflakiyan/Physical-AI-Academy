# Lab 03 — collision-checked UR10e planning

[← Lab 02](LESSON_02.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 04 →](LESSON_04.md)

> **Fast path:** Open `/lab03`; attempt execution before planning, create a safe path and run it.
>
> **Evidence to inspect:** Compare direct-path acceptance, waypoints, contact count and final TCP error.

Open the current UR10e Lab 03 at `http://localhost:8000/lab03` or read the [UR10e planning lesson](UR10E_LEARNING_PATH.md#lab-03--obstacle-and-bounded-waypoint-planning). It uses the six-joint Menagerie UR10e with a physical obstacle and a **bounded sampled waypoint search**. It is **not** A* or certified continuous collision checking. The original two-link A* planner and full details below remain available at `/legacy/lab03`.

### Current UR10e experiment (experimental)

The browser now requests an actual 640 × 360 MuJoCo RGB overview from the same simulation used for planning, with front/side/top controls and a labelled schematic if rendering fails. Changing the target invalidates the plan; the moving-target Follow control remains exclusive to Labs 01–02. Try Play before planning (expect rejection), then **Create safe path** and Play. Record the direct-path flag, waypoint count, obstacle-contact steps and final TCP error. The camera is a visualisation, not a collision sensor or proof of safety.

Verify the new renderer in the Docker environment:

```bash
docker compose exec -e ACADEMY_REAL_RENDER_TESTS=1 academy python -m pytest -q -rs tests/test_lab01_actual_mujoco_scene.py -k lab03_native
```

The native test checks that the obstacle model exists, unplanned motion is rejected, the two rendered views differ and rendering does not advance simulation time or joint positions. Native rendering and browser validation remain pending.

The following material describes the **legacy two-link A* experiment**, not the current UR10e planner.

---

# Lab 03 — Plan around obstacles

[← Lab 02](LESSON_02.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 04 →](LESSON_04.md)

> **Fast path:** Collision-aware motion planning. Run `physical-ai-planning --out results/lab03.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Whether all robot links and waypoints clear obstacles. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Status:** implemented planner, API, browser visualisation and MuJoCo position-controlled execution. Read [validation](VALIDATION.md) for the latest evidence; a successful geometric path is not proof of hardware safety.

**Prerequisites:** Labs 01–02; basic two-link forward kinematics. **Time:** 45–75 minutes.

![Reproducible planning illustration derived from the real A* result (not a MuJoCo camera screenshot)](../assets/lab03-planning-preview.png)

## What the robot must solve

Lab 01 steers an end-effector towards a target. That is insufficient when an obstacle intersects the robot's links. Lab 03 adds a circular physical obstacle to an MJCF model, computes two possible elbow branches by inverse kinematics, searches for a collision-checked trajectory in 2D *joint configuration space* and then tracks those waypoints with MuJoCo position actuators.

**Coordinate convention:** fixed world XY plane, robot shoulder at (0,0), x/y/obstacle radii in metres, joints in radians. The links are 0.40 m and 0.30 m. A* grid spacing is 0.10 rad. We use a planning buffer of arm radius 0.03 m plus an additional safety margin (see `planning.py`), on top of the obstacle radius. Edges are checked at increments no greater than 0.035 rad in Euclidean joint space. This is discrete sampling, not continuous-time collision certification.

## Run it

```bash
python -m pip install -e '.[dev]'
python -m uvicorn physical_ai_lab.app:app --port 8000
# open http://127.0.0.1:8000/legacy/lab03
```

Select **Plan safely (A*)**, then play until it reaches the cup. Reset and select **Unsafe direct baseline**, observe the difference. The direct method deliberately skips swept collision checking; do not use it on hardware.

Compare fixed trial metrics:

```bash
physical-ai-planning --steps 1800 --out results/lab03.json
```

The CLI records final target error, a geometric clearance-buffer violation counter and MuJoCo contact observations. **Contact count** and **geometric clearance** are distinct: the former comes from physics and the latter includes an extra planning buffer. The direct baseline is for failure analysis, and can stall at the obstacle.

## What the code does

```python
solutions = inverse_kinematics(target)    # both elbow configurations
path = plan_joint_path(q, target)         # reject colliding nodes and edges
if path.success:
    # the position actuators track successive waypoints in MuJoCo
    lab.create_plan('astar')
    lab.step(100)
```

Trace [`planning.py`](../physical_ai_lab/planning.py), [`planning_engine.py`](../physical_ai_lab/planning_engine.py) and [`planar_obstacle_arm.xml`](../physical_ai_lab/models/planar_obstacle_arm.xml). The distance from the centre of the obstacle to **each link segment** is checked; tool-point-only avoidance would miss elbow collisions.

## Student exercises

1. Predict which elbow branch passes closer to the obstacle. Verify with `inverse_kinematics()` and `link_clearance()`.
2. Compare the direct path and A*. Record path length in joint-space radians and the minimum link clearance in metres. Explain why the planned route might be longer.
3. Increase `SAFETY_MARGIN`, run `pytest tests/test_planning.py` and measure whether a route still exists.
4. Set an unreachable goal and explain why no route is returned; compare it with a reachable goal that has no collision-free IK solution.
5. Change the resolution from 0.10 to 0.20 rad, measure search time and ask whether discretisation can miss narrow passages.

**Check your understanding:** A path is safe in the model only when its start, goal and *every sampled interpolated configuration* are clear; even this does not ensure dynamic safety under tracking error, uncertain geometry, actuator latency or model mismatch.

## Known limitations

The model is a planar two-DoF robot and one fixed circular sphere, not an industrial arm, dynamic obstacle field or gripper. There is no velocity/acceleration constrained trajectory optimisation, continuous swept-volume certificate, collision-aware feedback replanning, or hardware emergency-stop integration. Collision monitoring is for teaching and simulation only.
