# Lab 03 — Planning around an obstacle (design specification)

**Status: proposed, not yet implemented.** Lab 02 teaches how to estimate a target. Lab 03 will distinguish choosing a path from following it.

## Proposed learning objectives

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

Later labs can progress to grasping/contact, demonstration collection, imitation learning, RL, and model-conditioned policies. Each needs a separately runnable and verified implementation.
