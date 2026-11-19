# Physical AI Academy — pathways across industries

**What is already implemented:** a simplified common MuJoCo arm tracking a moving location for manufacturing, recycling inspection and hospital logistics training. The physical machine, sensors, workflow and constraints are NOT the same across these industries. These are teaching presets, not verified field implementations.

## 1. Manufacturing: conveyor interception and inspection

- **Real learner experiment:** Lab 13 `/lab13`, preset `manufacturing`. Increase simulated target speed, compare reactive and predictive tip tracking, save final and tail errors.
- **Next engineering system:** belt encoder + real RGB camera, robot-to-conveyor calibration, object detection and tracking, collision-free predictive interception, force-verified grasp, release and per-hour throughput.
- **Official tooling:** [ROS-Industrial](https://rosindustrial.org/), [MoveIt 2](https://github.com/moveit/moveit2), [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/latest/).

## 2. Circular economy: electronics, battery and component recovery

- **Real learner experiment:** Lab 13 `recycling` tracking, then Lab 03 collision-aware planning, Lab 05 contact grasp and Lab 06 time-aligned action replay.
- **Next engineering system:** image/CAD-based component detection, BoM and reuse decisions, uncertainty and traceable market evidence, tool selection, dynamic grasp/cutting path checks, teleoperation fallback.
- **Evaluation:** damage, recovery yield, contact-force limits, hazardous components correctly excluded, human interventions and cost per component.
- **Resources:** [ROS-Industrial](https://github.com/ros-industrial), [MuJoCo](https://mujoco.readthedocs.io/en/stable/overview.html), [LeRobot](https://github.com/huggingface/lerobot).

## 3. Healthcare: logistics and assisted clinical workflows

- **Real learner experiment:** Lab 13 `healthcare_logistics` alignment is purely a robotic tracking illustration. It does NOT deliver clinical equipment, monitor patients or operate around people.
- **Next engineering system:** mobile robot fleet assignment, corridor and doorway navigation, doors/lifts, task provenance, human oversight and safety analysis.
- **Official tooling:** [Open-RMF](https://www.open-rmf.org/) for robot fleet interoperability, [Open-RMF docs](https://openrmf.readthedocs.io/en/latest/), [ROS 2](https://docs.ros.org/en/rolling/index.html).
- **Evaluation:** delivery success, wait time, congestion, manual overrides and independent clinical / operational safety assessment. Any patient-monitoring function requires separate medical evidence and regulatory work.

## 4. Agriculture and food handling — planned

- **Proposed new lab:** camera-based produce detection and sorting with deformable or delicate object handling, label error and grasp force constraints.
- **Next benchmark:** held-out RGB-D localisation error, bruise/contact damage and sorting accuracy across varied lighting.
- **Resources:** [LeRobot](https://huggingface.co/docs/lerobot/index), [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/latest/).

## 5. Construction and field robotics — planned

- **Proposed new lab:** mobile manipulation and placement around moving workers and clutter, with dynamic obstacle replanning and measured placement tolerance.
- **Next benchmark:** placement error, contact/collision, path duration and effects of uncertain perception.
- **Resources:** [ROS-Industrial](https://rosindustrial.org/), [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/latest/).

## A transferable engineering workflow

1. Define the real task, robot embodiment, sensors, coordinate frames, control rate, workspace and safety constraints.
2. Pick an existing Academy skill. The baseline must complete a measured simulator experiment before you add a learned policy.
3. Replace privileged simulator values with sensor-derived observations; measure sensor latency, drift and misdetections.
4. Add a suitable model only when its inputs, outputs, training data and action meaning are compatible.
5. Compare against a classical method on identical held-out tasks and record failures.
6. Validate the target industry's additional requirements; passing a simple MuJoCo test never constitutes deployed-system certification.

## Fast mini-project

Run `physical-ai-industry --industry manufacturing --out results/lab13.json`, then repeat with `--industry recycling`. Inspect how target velocity, baseline performance and assumed sensor information differ. List three sources of uncertainty that a real robot would need to handle.
