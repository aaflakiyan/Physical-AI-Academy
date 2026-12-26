# Lab 10 — Camera observations, a 2-joint MuJoCo robot and checkpoint compatibility

[← Lab 09](LESSON_09.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 11 →](LESSON_11.md)

> **Fast path:** Robot embodiment and checkpoint preflight. Run `physical-ai-embodiment --out results/lab10.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Joint-position limits and an explicit feature-shape mismatch. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Goal:** progress beyond the 1-axis action gateway without claiming an untested pretrained VLA can control any arbitrary robot. This lab implements a real two-joint MuJoCo fixture, a named camera, explicit robot observations and a guarded joint-position action contract. A classic damped least-squares controller is the reference. Real SmolVLA inference is a *separate opt-in exercise* requiring matched features and action semantics.

## Learning outcomes (about 75–110 minutes)

1. Explain why a model's action dimension, normalisation, position/velocity semantics and robot joint order must match the deployment robot.
2. Distinguish a real rendered camera frame from a synthetic image and a schematic.
3. Move a two-joint robot using validated **absolute joint-position commands in radians**.
4. Inspect a SmolVLA checkpoint without treating merely compatible tensor shapes as sufficient evidence of a valid robot policy.
5. Collect a baseline run and explain what would constitute evidence for a pretrained model transfer.

## 1. Run the real physics fixture

```bash
pip install -e '.[dev]'
python -m pytest -q tests/test_embodiment.py tests/test_embodiment_mujoco.py
physical-ai-embodiment --out results/lab10.json
```

The fixture is `physical_ai_lab/models/planar_arm.xml`: two revolute joints (`shoulder`, `elbow`), two position actuators, a named `top` camera and a target marker. The reference policy runs damped least squares with a bounded maximum joint-position update of 0.075 rad per 0.05 s control interval. The success criterion is end-effector distance under **25 mm**. The target marker is *not* a graspable object.

## 2. Capture a real MuJoCo RGB image

The default Academy dependency is `mujoco-core`, sufficient for headless physics. Rendering additionally needs the full MuJoCo Python package, graphics support, and a working GL context. Use its compatible full version rather than mixing mismatched bindings:

```bash
python -m pip install '.[render]'
# Linux headless: export MUJOCO_GL=egl  # only with an available EGL driver
physical-ai-embodiment --image results/lab10-camera.png --out results/lab10.json
```

This runs `mujoco.Renderer(...).update_scene(...,camera='top')` and saves a **real rendered camera image**, without silently substituting a synthetic frame. If rendering is unsupported, the command fails clearly. A browser illustration is not proof of camera observation support.

## 3. Inspect the action path

`CameraReaching.observe()` exposes joint positions in radians, velocities in rad/s, target and tip coordinates in metres, simulation timestamp and task text. `reference_controller()` produces an absolute joint-position action with robot identifier, frame and timestamp. `validate_joint_action()` rejects:

- missing/extra fields, invalid finite values or the wrong robot ID;
- degrees instead of radians, wrong coordinate frame or mismatched command type;
- stale predictions, wrong action dimensions, joint limits or excessive per-decision joint movement.

A rejected action leaves the MuJoCo simulation unchanged. **This is a teaching command gateway, not a complete real-robot safety controller**; it does not prove collision safety or protect against all unsafe trajectories.

## 4. Check a real SmolVLA checkpoint before connecting it

Official references: [LeRobot](https://github.com/huggingface/lerobot), [SmolVLA example](https://github.com/huggingface/lerobot/blob/main/examples/tutorial/smolvla/using_smolvla_example.py), [SmolVLA checkpoint](https://huggingface.co/lerobot/smolvla_base).

The optional `physical_ai_lab/smolvla_contract.py` loads a user-selected model via the official `SmolVLAPolicy.from_pretrained(checkpoint_id)` API **only when explicitly invoked**. It has no automatic model downloads during Academy installation or CI. It can inspect feature shapes and identify mismatches; it intentionally returns `executable=False` even if tensor dimensions happen to match. The base checkpoint was not fine-tuned for this Academy arm and **has not been demonstrated controlling it**.

Before an actual model-control trial, produce a compatible LeRobot dataset for *this* embodiment, document joint order and action semantics, train or fine-tune an appropriate model, capture actual camera frames, use the official image/state/language preprocessing, and explicitly convert predicted actions to checked joint targets. Validate on independent targets with the reference controller and hold-position baseline, record successes/failures, and report the checkpoint revision and inference latency. Do not silently remap a 7D policy to two joints.

## 5. Exercises and evidence to submit

1. Run the reference controller, inspect `results/lab10.json` and note final error and number of actions.
2. Change one entry in the action packet to `unit='degrees'`; verify rejection before any physics step.
3. Try an oversized joint change and a stale `based_on_time_s` value; explain the risks separately.
4. Render an RGB frame on a machine with a working GL backend, including capture settings, and compare it with the Lab 02 synthetic vision exercise.
5. Inspect a checkpoint feature schema and write a compatibility report: input image names and sizes, state dimensions, joint ordering, output horizon, action type, control frequency, training embodiment and normalisation statistics. List any unknowns explicitly.

**Passing this lab means the validated two-joint simulation pathway works. It does not mean pretrained VLA inference or robot manipulation has been validated.**

## Interactive paired comparison

Start `uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000` and open `/lab10`. Choose a reachable target (radius 0.105–0.69 m) and 1–300 decisions. Both controllers reset to the same joint state. The reference uses damped least squares; hold uses the initial joint position as its target. Compare final error and success (<25 mm), scrub measured joint observations and export the report. The wrong-unit action is rejected on its own fresh simulation and the full observation must remain unchanged. The arm drawing is a schematic of measured joint state, not RGB. Run the separate camera exercise above for actual frames.

Prediction: shorten the decision budget to one, then increase it to 120. Why can a valid command still fail the task? Inspect `comparisons.reference.trace` for `observation` and `action`, each with its simulation timestamp; the first action is null (reset). The period is 0.05 s (20 Hz), two radian joint targets bounded by 3.12 rad and 0.075 rad per decision. Targets are in the robot base XY plane in metres. All runs stop at success or the requested budget. No pretrained model is loaded.
