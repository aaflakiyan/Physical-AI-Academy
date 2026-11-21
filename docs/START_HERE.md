# First run: Physical AI Academy

**Installation is maintained in one place: the [README](../README.md).** For Windows, use Docker Desktop in Linux-container mode. The Docker build checks the UR10e MuJoCo simulator before starting the website. Do not mix Windows-host Uvicorn with the Docker instance on port 8000.

After setup, open **http://127.0.0.1:8000/**. The default lesson is **Lab 01 — UR10e feedback control**.

## What to do in your first session

1. Find the orange target, green TCP and six-joint robot in the built-in 3D view. Drag to rotate.
2. Identify the target and TCP world-frame XYZ coordinates (metres). The live diagram shows the measured error.
3. Press **Run 100 physics steps** and observe simulation time and error.
4. Move the X offset by 0.05 m and repeat. Then set controller gain to zero and compare.
5. Open [Lab 01](LESSON_01.md) for the explanation, real Python code, measurements and knowledge check.

The built-in view is a schematic projection of measured MuJoCo transforms. Optional Studio provides higher-detail original visual meshes but is **not required** for learning or simulation. The target is a site marker, not a grasped object; this is not a certified industrial UR10e controller.

The README's **15-lab table** is the only recommended course navigation. Labs 01–03 share this six-joint UR10e environment. Labs 04–15 retain their existing specialised simulations pending actual porting and evaluation.
