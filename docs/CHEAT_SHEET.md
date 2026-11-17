# Physical AI — essential concepts cheat sheet

Designed for quick recall while running the Academy's labs. Each equation has assumptions; do not apply its parameters uncritically to another robot.

| Concept | Useful form | What students must verify |
|---|---|---|
| Feedback | `u = controller(goal − measured_state)` | Are the observations accurate and the control rate known? |
| Forward kinematics | `x = f(q)` | Joint convention, units, robot model and base frame |
| Differential kinematics | `ẋ = J(q)q̇` | Jacobian rank, limits, numerical stability |
| Damped least-squares | `q̇ = Jᵀ(JJᵀ + λ²I)⁻¹ ẋ*` | Appropriate damping and actuator bounds |
| Camera projection | `u = f_x X/Z + c_x`, `v = f_y Y/Z + c_y` | Pinhole assumption; intrinsics, depth and coordinate frame |
| Planning | `path = collision_free(q₀ … qₙ)` | Interpolated links and geometry, not only endpoints |
| Frictional pinch (simplified static case) | `μ(N_L + N_R) ≥ mg` | Contact normal directions, motion, accelerations, object geometry |
| Behaviour cloning | `min_θ Σ ||π_θ(o_i) − a_i||²` | Distribution shift, dataset leakage, action frame and normalisation |
| Reinforcement learning | `Q ← Q + α[r + γ max Q(s′,·) − Q]` | Reward validity, exploration, termination and held-out success |
| VLA interface | `instruction + observations → predicted action chunk` | Embodiment, modality layout, units, time stamps, action bounds |
| Reproducibility | `model + config + seed + data + metrics` | Does a new machine produce the same measurable claim? |

**State / observation:** simulator state may contain exact positions and forces, but real policies receive estimated camera, proprioceptive, tactile or other sensor readings. Lab 08 uses **privileged 1-DOF state and text**, not a VLA image encoder.

**Action vocabulary:** do not conflate `torque_Nm`, `joint_velocity_rad_s`, `joint_position_rad`, `base_twist_m_s`, `delta_pose` or `relative_position_m`. All are different command types. Lab 08 accepts only **relative rail-position setpoint changes** of −0.045, 0 or +0.045 metres at exactly the MuJoCo decision period.

**Control hierarchy:** text or goal → planner/policy → safety validator → lower-level controller → physics/hardware → observation. A foundation model should not bypass lower-level safety and timing checks.

**Metrics that mean something:** held-out success rate; final position error in metres; contact count; grasp lift in millimetres; replay discrepancy; unsafe-action rejection rate; action latency; control-rate mismatch. Always report samples, seeds and the robot/task configuration.

**A practical review question:** *Which component would detect a policy returning 45 as a metre-valued relative action?* The action contract, before physics. The neural network's confidence is irrelevant to this check.
