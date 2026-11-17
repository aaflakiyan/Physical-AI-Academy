# Lab 03 — Original acceptance specification (historical)

**Status: implemented as a teaching baseline.** The executable lesson is [LESSON_03.md](LESSON_03.md). This original specification is retained to track acceptance criteria. Lab 02 teaches how to estimate a target; Lab 03 distinguishes choosing a path from following it.

## Original learning objectives

1. Compare straight-line reaching, waypoint planning and collision-aware planning.
2. Define geometry, obstacle clearance, joint limits and task-space versus joint-space trajectories.
3. Demonstrate that a collision-free end-effector path can still have a colliding elbow.
4. Evaluate path length, clearance, time and failure rate, not just reaching success.

## Engineering acceptance criteria

- Same two-joint MuJoCo model, with explicitly collidable obstacles.
- Baseline direct controller, a fixed safe waypoint baseline, and one tested planner (e.g. sampled joint-space search).
- Tests for collision detection, joint limits, infeasible targets, reproducibility and successful paths.
- UI displays candidate path, swept link geometry, collision state and path metrics.
- A fixed benchmark with at least one solvable and one unsolvable configuration.
- Explicit statement that there is no grasping or real-robot collision-safety guarantee.

Lab 04 now implements an introductory imitation-learning baseline. Grasping/contact, RL and model-conditioned policies remain future work. Each needs a separately runnable and verified implementation.
