# Physical AI Academy — robot and MuJoCo scene progression

The **default beginner Labs 01–03** now use the same six-joint UR10e model from [MuJoCo Menagerie](UR10E_LEARNING_PATH.md). Older planar variants remain on `/legacy/*` routes, and Labs 04–15 retain their specialist robots until proper UR10e adaptations are implemented and evaluated.

| Lab | Actual browser / simulator scene | What learners practise |
| --- | --- | --- |
| 01 Control | **UR10e** `ur10e/academy_reach.xml`; legacy `planar_arm.xml` | Six-axis reaching, real MuJoCo TCP Jacobian and position feedback |
| 02 Perception | **UR10e** `ur10e/academy_vision.xml`; legacy synthetic RGB | Same robot with synthetic noisy / missing 3D target measurements |
| 03 Planning | **UR10e** `ur10e/academy_plan.xml`; legacy planar A* | Sampled collision-checked waypoint search against real MuJoCo obstacle |
| 04 Imitation | Original `planar_arm.xml` | Teacher–student demonstrations; **not yet UR10e** |
| 05 Grasping | Original `parallel_gripper.xml` | Physical contact and lift; **not yet UR10e** |
| 06 Datasets | Original gripper | Time-aligned action replay; **not yet UR10e** |
| 07 Reinforcement | Original `rl_slider.xml` | Q-learning; **not yet UR10e** |
| 08 Action contract | Original rail | Valid commands and units; **not yet UR10e** |
| 09 Learned gateway | Original rail | Trained policy service; **not yet UR10e** |
| 10 Embodiment | Original planar arm | Robot/policy compatibility; **not yet UR10e** |
| 11 World model | Original rail | Numerical dynamics and MPC; **not yet UR10e** |
| 12 Task reasoning | Original rail | Guarded subtasks; **not yet UR10e** |
| 13 Multi-agent | Original two-link arm | Planner, critic and safety gate; **not yet UR10e** |
| 14 Teleoperation | Original two-link arm | Recorded Cartesian commands; **not yet UR10e** |
| 15 XR retargeting | Original two-link arm | Bounded 6D retargeting; **not yet UR10e** |

The archived conveyor scenes and [shared-autonomy capstone](SHARED_AUTONOMY_CAPSTONE.md) remain on their existing models. This preserves scientific continuity instead of presenting an untested universal UR10e conversion.

## The official 3D simulator and the tutorial

After [Start Here](START_HERE.md), open `http://localhost:8000`. The left panel shows the six-axis MuJoCo Studio WebViewer and real simulation measurements, while the right panel provides explanations, equations, adjustable controls, an experiment, a failure case and a knowledge check. Studio receives the same `MjModel`/`MjData` as the selected lab; it is not an animation independent of physics.

If a browser blocks the embedded cross-origin WebAssembly viewer, use **Open 3D in separate tab**. This is the same simulation, but in a separate window. The original 2D educational diagrams remain available through the legacy routes. Keep port 8080 private because Studio does not provide authentication.

## Verify the UR10e model and experiments

```bash
python -m physical_ai_lab.doctor --json
python -m physical_ai_lab.ur10e_assets --verify
python -m physical_ai_lab.ur10e_smoke --steps 1200
```

Verified visual assets are downloaded from the fixed Menagerie commit. If the download is unavailable, the Academy visibly labels a **collision-geometry** UR10e fallback while preserving its sourced joint chain, inertias and position actuators. A mesh fallback is not a trained model or a full-fidelity robot rendering.

## What remains

The common `reset / observe / act / measure` contract, with units, coordinate frames, control frequency, safety limits, timestamps and recorded experiments, must be extended and evaluated across the later specialist labs before calling the entire Academy UR10e-based. See [development plan](COURSE_DEVELOPMENT_PLAN.md) and [model provenance](../physical_ai_lab/models/ur10e/SOURCE.md).
