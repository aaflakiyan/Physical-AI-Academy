## Current default Lab 02 — perception uncertainty with UR10e

The Academy's **default** Lab 02 now uses the same six-joint UR10e and real MuJoCo physics as Lab 01. Read the [UR10e perception lesson](UR10E_LEARNING_PATH.md#lab-02--perception-errors-same-ur10e) or open `http://localhost:8000/lab02`. The new example uses **synthetic noisy or missing 3D target observations**, not rendered RGB image detections. The earlier pixel-level synthetic-RGB lesson is preserved below and runs at `/legacy/lab02`.

---

# Lab 02 — How does a robot see?

[← Lab 01](LESSON_01.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 03 →](LESSON_03.md)

> **Fast path:** Pixels and target localisation. Run `physical-ai-vision --out results/lab02.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Synthetic image estimate and error under changed calibration. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Prerequisites:** complete [Lab 01](LESSON_01.md). You should know the difference between a world-space position (metres), joint position (radians) and an image point (pixels).

**Goal:** replace exact knowledge of a MuJoCo target's XY position with an estimate derived from an RGB image. Explain how projection, segmentation, camera calibration and occlusion affect reaching.

## Run the experiment

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/lab02**. Run the robot with vision enabled and compare the orange *true* target marker with the blue dashed *camera estimate*. The estimate is computed from pixels, while the true position is exposed only to the visualisation and evaluator. You can return to Lab 01 at the root URL.

## The real data path

```
MuJoCo target site (XY metres)
    -> simplified pinhole projection at known height
    -> synthetic 256×256 RGB frame
    -> orange-pixel segmentation and centroid (u,v pixels)
    -> back-projection to XY metres on a known plane
    -> DLS joint-velocity controller (from Lab 01)
    -> MuJoCo position actuators and dynamics
    -> ground-truth tip and target error, reported separately
```

**What is simulated here?** MuJoCo computes the robot physics and stores the actual target-site position. `vision.py` generates synthetic RGB pixels from that site using a pinhole model. The frame is **not rendered by MuJoCo's camera renderer**; no real camera, learned object detector, gripper, collision-aware planner or robot hardware is connected. This deliberately simplified sensor makes each mathematical step inspectable without a GPU or computer-vision library. A later lesson should add real off-screen rendering and RGB-D estimation, with separate tests.

## 1. From world metres to image pixels

For this top-down camera, the optical axis points downwards. World X points right; world Y points up; image u goes right and v goes down. With camera height `H = 1.50 m`, target plane `z = 0.05 m`, focal lengths `fx = fy = 230 px` and principal point `cx = cy = 128 px`:

```text
Z = H - z = 1.45 m
u = cx + fx * x / Z
v = cy - fy * y / Z
```

The signs matter: image v increases in the opposite direction to world Y. These simplified extrinsics are a known camera pose, not the output of a calibration algorithm. See [`Camera.project`](../physical_ai_lab/vision.py).

## 2. Detect a marker, not a world coordinate

The sensor paints an orange disc on an RGB grid. [`locate_orange_marker`](../physical_ai_lab/vision.py) finds orange-coloured pixels and averages their image coordinates. The detector uses *only the image array*. It does not read the target's world-space pose. When fewer than three matching pixels remain, it reports **no detection**.

This is a colour-segmentation baseline. It is *not* a pretrained VLM, object-recognition network or instance segmenter. Lighting changes, similarly coloured objects and complex backgrounds are deliberately outside its current scope.

## 3. Transform image pixels back to world metres

The known plane lets us invert the projection:

```text
x_est = (u - cx_assumed) * Z / fx
y_est = -(v - cy_assumed) * Z / fy
```

Setting **principal-point calibration bias = 12 px** shifts the principal point assumed by the inverse transform; the physical target does not move. The estimated target moves by approximately `12 * 1.45 / 230 = 0.0757 m` in each axis. Because the error affects both axes, the total position offset is about 0.107 m. The exact measured error also contains marker pixel-quantisation error. See [`Camera.backproject`](../physical_ai_lab/vision.py).

## 4. Act using the estimate, not the label

With **Use camera estimate for control** enabled, the Lab 01 controller accepts the back-projected position. With it disabled, the original exact-coordinate controller becomes an **oracle baseline**. This is useful for comparison but does not count as a vision-based success.

If the marker is fully covered, the detector returns `None`. The controller then **holds its last position-actuator command**. It does not secretly read the ground-truth target, and holding a command is not the same as an emergency stop or a safety-rated hold on a real robot.

## Experiments and report template

| Experiment | Set these values | Prediction to test | What to record |
| --- | --- | --- | --- |
| A. Clean image | Occlusion 0%; jitter 0 px; bias 0 px | Estimate nearly agrees with truth | Final robot error, localisation error, reach success |
| B. Calibration error | Bias 12 px; others 0 | Systematic estimate offset | Measured error versus 0.107 m prediction |
| C. Noisy frames | Jitter 4 px | Estimates fluctuate | Detection rate, robot error, sensitivity to gain |
| D. Occlusion | Cover 75%, then 100% | Partial-centroid bias, then missing detections | Detection rate, final tip error, command behaviour |
| E. Oracle baseline | Untick 'Use camera estimate' | Reaching ignores camera distortions | Final robot error versus vision mode |

For consistent comparisons, reset each trial, keep target `(0.45,0.35)` m, gain `2.5`, run for 1,000 physics steps, and record settings. The CLI runs all six predefined conditions with fixed seeds:

```bash
physical-ai-vision --steps 1000 --out results/lab02.json
```

The JSON reports final tip error, success, detection rate and last localisation error for each condition. It does **not** measure real hardware accuracy or generalisation to other object classes. A missing detection produces `null` for localisation error rather than an invented estimate.

## Code X-ray

The browser's Code X-ray buttons point to implemented functions, rather than claiming to execute code snippets in the browser:

- [`Camera.project`, `synthetic_rgb`](../physical_ai_lab/vision.py): make an image from a known world point.
- [`locate_orange_marker`, `Camera.backproject`](../physical_ai_lab/vision.py): retrieve metric coordinates from the image.
- [`VisionReachingLab._target_observation`](../physical_ai_lab/vision_engine.py): select the sensor-based observation.
- [`ReachingLab.step`](../physical_ai_lab/engine.py): compute bounded DLS commands and advance MuJoCo physics.

## Test yourself

1. Which quantities use pixels, and which use metres?
2. Why does image v have a minus sign in this camera setup?
3. What assumption makes single-view back-projection into XY possible here?
4. Why can partial occlusion bias a centroid even when detection succeeds?
5. Is the controller vision-based when 'Use camera estimate' is off?
6. What happens when the camera loses sight of the target?
7. Why is a low robot error alone insufficient evidence of accurate perception?
8. What extra steps are needed to move from this image generator to a real RGB-D camera?

**Answers:** (1) image centroid and focal length in pixels; target and robot positions in metres. (2) Pixel v grows downwards while world Y grows upwards. (3) Known target-plane depth and camera pose/intrinsics. (4) Surviving pixels are not symmetric about the true centre. (5) No, it is the exact-coordinate oracle. (6) Hold the last position-actuator command; no fallback to ground truth. (7) Tracking, dynamics and use of an oracle can influence the final error; report localisation error separately. (8) Real camera calibration and extrinsics, image acquisition, depth/plane estimation, object detection, frame transforms, timing and safety handling.

**Extension exercise:** change `Camera.fx_px`, then change the *assumed* focal length independently from the *true* focal length. Test how error varies across the workspace. For a full camera-and-robot extension, ensure camera/world frames and timestamps are explicit.
