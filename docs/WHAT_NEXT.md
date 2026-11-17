# Next lessons and delivery status

## Implemented

- **Lab 01:** 2-DoF MuJoCo reaching, DLS controller, interactive controls, baseline tests and CLI.
- **Lab 02:** synthetic top-down RGB camera derived from the real MuJoCo target site; colour segmentation, pixel-to-world transform, image jitter, occlusion, principal-point calibration bias, a separate browser lesson, tests and headless benchmark. This is **not** a MuJoCo camera-rendered image or a real RGB-D stack.

## Next — Lab 03: planning and collision avoidance

See [Lab 03 design specification](LESSON_03_PLAN.md). Implement collidable obstacles, a direct-reaching baseline, collision-aware joint-space planning, and a reproducible benchmark with infeasible cases. **No Lab 03 planner is implemented yet.**

## Planned subsequent modules

1. Contact-rich grasping and pick-and-place with a physical cup/object and gripper.
2. Demonstration collection, replay, action-space/frame contracts, then imitation learning.
3. Reinforcement learning on the same measurable task, compared with classical baselines.
4. VLA model adapters for compatible robots/tasks, with explicit capability and safety contracts; no universal model compatibility claims.
5. World models and planning, ROS 2 bridges, robot hardware and sim-to-real validation, each subject to independent evidence.

The existing repository is deliberately simple enough to teach beginners. Every new integration must specify the simulator version, frames/units, licensing, performance metrics, limitations and a real executable example before being marked complete.
