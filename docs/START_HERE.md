# First run: Physical AI Academy

**Installation is maintained in one place: the [README](../README.md).** For Windows, use Docker Desktop in Linux-container mode. The Docker build checks the UR10e MuJoCo simulator before starting the website. Do not mix Windows-host Uvicorn with the Docker instance on port 8000.

After setup, open **http://127.0.0.1:8000/**. The default lesson is **Lab 01 — UR10e feedback control**.

## What to do in your first session

1. Find the orange simulated target marker, green tool-centre point (TCP) and six-joint robot in the built-in 3D view. Drag to rotate.
2. Press **Follow moving target**. This is an actual user command to the MuJoCo controller; it starts Play automatically and moves the simulated target marker along a known path.
3. Watch the orange target path versus the teal measured TCP path, six joint angles, simulation time and position-error graph.
4. Change an XYZ offset while following to steer the marker's path; press **Hold target** to freeze it. Reset and compare gain 2.5 with gain 0.
5. Open [Lab 01](LESSON_01.md) for the theory, actual Python code, measurement criteria and knowledge check.

The built-in view is a schematic projection of measured MuJoCo transforms. Optional Studio provides higher-detail original visual meshes but is **not required** for learning or simulation. The target is a simulated site marker following a known trajectory, not an object detected by a camera or a grasped object; this is not a certified industrial UR10e controller.

The README's **15-lab table** is the only recommended course navigation. Labs 01–03 share this six-joint UR10e environment. Labs 04–15 retain their existing specialised simulations pending actual porting and evaluation.
