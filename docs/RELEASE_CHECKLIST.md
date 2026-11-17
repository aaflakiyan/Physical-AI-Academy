# Physical AI Academy — per-project publishing checklist

## Required before the GitHub repository is called 'tested'

- [ ] License, authorship, attribution and source assets audited
- [ ] Exact simulator and Python versions stated; fresh environment installation succeeded
- [ ] CPU-only runnable baseline or clearly labeled GPU/hardware requirement
- [ ] One-command minimal demo starts and stops correctly
- [ ] Units, world/task/robot frames, action bounds, timestamps and observation shapes documented
- [ ] Simulation engine smoke test passed (not mocked)
- [ ] Repeatable benchmark with seeds and machine-readable results
- [ ] Expected failure mode / negative test documented
- [ ] Authentic MuJoCo camera screenshot captured using `scripts/render_mujoco.py` and renderer version recorded (only after working headless GL is verified)
- [ ] GitHub Actions CI green on documented platforms
- [ ] Student grading task and optional solutions available
- [ ] No misleading real-world safety or capability claims
- [ ] Pull request template, issue bug report template and troubleshooting FAQ

## Cross-simulator certification

- [ ] Matching robot link lengths, masses, inertia tensors, joints and actuator definitions
- [ ] Reference frames and quaternion conventions agreed
- [ ] Same physical target, action interpretation and sensor observation contracts
- [ ] Sensor noise, physics timestep, controller timestep and rendering timestamps documented
- [ ] Contact parameters calibrated where applicable; differences reported
- [ ] Baseline tasks evaluated independently in MuJoCo and Isaac, with metrics compared
- [ ] CI/runner capable of actually running each engine

## Publication ethics

Distinguish: conceptual code, statically checked code, pure-unit-tested code, MuJoCo-tested code, Isaac-tested code and real-hardware-tested code. No green badge until the respective evidence exists.
