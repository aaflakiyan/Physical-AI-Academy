# Lab 05 — Grasping: contact forces, friction and gravity

[← Lab 04](LESSON_04.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 06 →](LESSON_06.md)

> **Fast path:** Contact-based grasping. Run `physical-ai-grasp --out results/lab05.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Both jaw contacts, lift evidence and a missed-grasp baseline. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Level:** introductory manipulation, after planning and imitation. **Time:** 45–75 minutes. **Learning goal:** distinguish *commanding* a gripper from actually lifting a free physical object.

## The setup

This is a transparent, reproducible teaching fixture, **not a 6-axis robot**. A 3-DOF gripper consists of one vertical slide and two independently actuated parallel jaws. The orange block has an unconstrained MuJoCo `<freejoint>` and a mass of **0.085 kg**. Gravity is 9.81 m/s². The pads, block and table collide. The servo commands are target **positions in metres**, not a fabricated grasp event.

- The model is [`parallel_gripper.xml`](../physical_ai_lab/models/parallel_gripper.xml).
- Physics implementation: [`grasping.py`](../physical_ai_lab/grasping.py).
- Interactive side-view schematic: `http://127.0.0.1:8000/lab05`.
- Headless benchmark: `physical-ai-grasp --out results/lab05.json`.

The **side view is a labelled projection** of real simulation measurements. To save an image from MuJoCo's own camera, follow [the screenshot guide](SCREENSHOTS.md); OpenGL setup is optional.

## 1. Predict before you execute

At rest the object is at approximately z = 0.029 m. The jaws close around the block, then the lifting slider moves upward. The evaluation needs *simultaneous* contact from **both** jaws, actual object elevation of at least **0.05 m** relative to its initial position and measured gripper rise of at least **0.08 m**.

Ask: why would a success check based only on the gripper's commanded lift be invalid? Why does the block have a `freejoint`, rather than being rigidly attached to a grasp frame?

## 2. Run the four experiments

```bash
python -m pip install -e '.[dev]'
physical-ai-grasp --out results/lab05.json
```

The script runs: **nominal grasp**, **miss** (block shifted to x = 0.18 m), **open jaws** and **no lift**. Every scenario uses the same physics model, controller timings and contact measurements. Negative controls must fail, *not* report a false grasp. Inspect `jaw_normal_forces_N`, `object_elevation_m`, `object_xyz_m`, `gripper_lift_m` and `jaw_contacts` in the JSON.

The four stages are **settle** (100 physics steps), **close** (300), **lift** (650), and **hold** (200), with 0.002 s per step. A single final frame cannot establish long-term stability: compare the lift and hold stages and look for contact loss.

## 3. Why friction matters

In a simplified symmetric pinch grasp, the available vertical Coulomb frictional force is approximately

\[ F_{\mathrm{friction,max}} \approx \mu(N_L+N_R). \]

A necessary static condition for resisting gravity is \(\mu(N_L+N_R) \ge mg\). It is **not** sufficient for stable grasping under acceleration, torque, object rotation or imperfect contact geometry. MuJoCo calculates contacts and dynamics; the lab reports contact normal forces, not a substituted force calculation.

## 4. Interactive comparison (development preview)

Start the server with `python -m uvicorn physical_ai_lab.app:app --port 8000` and open `http://127.0.0.1:8000/lab05`. Choose an initial block position, sliding friction (dimensionless, 0–3) and symmetric jaw closure target (0–0.057 m). Run the three independent trials. The nominal trial retains MJCF defaults; the selected trial changes sliding friction on both pads and block; the open-jaw control uses zero closure. Each action is a three-element position target in metres (lift, left jaw, right jaw), held for the stage duration. Observations include world-frame object XYZ in metres, jaw contact booleans, normal forces in newtons and simulation timestamps in seconds. Each trial resets the free object and actuator state. The hold window contains 200 samples at the physics timestep. Compare minimum elevation, fraction of samples with both contacts, and whether every sample meets the original success criterion. Predict the effect of lowering friction before running; a failed nominal grasp is evidence, not a reason to change the criterion. If the server reports MuJoCo unavailable, check the installation before interpreting results. Browser and native execution of this new comparison are pending validation.

**Quiz:** Why can a high final elevation still be insufficient evidence of a stable grasp? Why is friction dimensionless while normal force is measured in newtons?

## 5. Exercises

1. Change the object's initial x position from 0 to 0.18 m; measure when the grasp stops succeeding.
2. Change the `block` mass in the MJCF, then rerun the benchmark. Report the failure boundary instead of relaxing the test.
3. Reduce the pad friction coefficients, rerun, and explain whether the block slips during lifting or holding.
4. Experiment with the jaw command `.052` and lift target `.13`, retaining the explicit actuator limits. Record the contact force, object elevation and test outcome.
5. Review why the *same* grasp metric can be fooled by briefly touching an object and then dropping it. Propose a time-window success criterion and add a test for it.

## 6. Validity boundaries

This is an idealised fixed-gripper pick-up, with no pose estimation, collision-free approach trajectory, force controller, compliant fingertips or learned grasp selection. A successful default simulation does **not** prove that a real robot could reproduce the task, or that other object masses, shapes and friction values will be successful.

Move on to [Lab 06](LESSON_06.md) to save state/action trajectories, explicitly declare their units and frames and replay commands in an independently initialised MuJoCo environment.
