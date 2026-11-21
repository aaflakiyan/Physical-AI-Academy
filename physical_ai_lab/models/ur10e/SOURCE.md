# Source and limitations of the Academy UR10e
The six-joint UR10e model `ur10e.xml`, baseline `scene.xml`, and the original
`LICENSE` were taken **unchanged** from
[Google DeepMind MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/370c43965323c0944b433b202aac5058b5f907a9/universal_robots_ur10e),
commit `370c43965323c0944b433b202aac5058b5f907a9`, under **BSD-3-Clause**.

The Academy-created `academy_*.xml` files add an educational target site,
floor, camera and optional obstacle. The mesh downloader uses the *same pinned
revision* and checks every asset's Git blob SHA-1 before use. Original mesh
files are cached under `assets/` after initial installation; they are not
modified. Their licence is in `LICENSE`.

**Model limitations:** This is the Menagerie's simplified UR10e robot
description, not a manufacturer's digital twin. The Menagerie authors warn that
position gains, damping, armature and collision geometry were not comprehensively
tuned. Default Studio view uses authentic Menagerie visual meshes **when the
verified assets are installed**. With no internet or missing assets, the Academy
can generate a clearly marked fallback display using the *same source joint
geometry, inertias, actuators and collision primitives* with visual meshes
removed. This fallback is **not** a photographic UR10e model.

Motion demos are simulated and controlled with bounded position references.
No claims about force, payload, stopping distance, real-robot safe operation,
manufacturer validation, certified collision avoidance or ROS driver deployment.
