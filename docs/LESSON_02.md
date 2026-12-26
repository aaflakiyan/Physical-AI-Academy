# Lab 02 — Can a robot trust what it observes?

[← Lab 01](LESSON_01.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 03 →](LESSON_03.md)

> **Fast path:** Open `/lab02` after Lab 01; capture and detect the target, then change uncertainty.
>
> **Evidence to inspect:** Compare true TCP error, observation RMSE and lost samples.

**Learning goal:** control the same six-joint UR10e in MuJoCo while telling apart the *true target*, a *noisy observation* and the *measured robot tool position*. Evaluate the effect of lost observations without assuming that a simulated marker is a camera detector.

**Prerequisites:** complete [Lab 01](LESSON_01.md), understand metres, radians and feedback. Start Docker Desktop, then in your Academy repository run:

```bash
git switch main
git pull --ff-only
docker compose up -d --build
```

Open [http://localhost:8000/lab02](http://localhost:8000/lab02). See the [README](../README.md) for the first-time installation. The core experiment runs entirely on CPU without a physical UR10e, NVIDIA GPU, model download or paid service.

The earlier pixel-based Lab 02 is **preserved below**, with its original material and standalone interface at [http://localhost:8000/legacy/lab02](http://localhost:8000/legacy/lab02).

## 1. Identify what the robot actually sees

The Lab 02 viewer reuses the **same actual MuJoCo CPU camera (640 × 360)** and six real simulated UR10e actuators as Lab 01. No separate renderer needs to be installed.

| Colour / signal | Meaning | Source |
|---|---|---|
| Orange box | True object centre, `p_true` | Kinematic body inside MuJoCo |
| Green sphere | Most recently *received* synthetic XYZ observation, `p_observed` | Seeded Gaussian noise applied to simulator truth |
| UR10e tool-centre point | Actual robot `p_TCP` | MuJoCo robot kinematics |
| TCP tracking error | `||p_true - p_TCP||` | Evaluated against **truth**, not corrupted sensor input |
| Green sphere disappears | No observation was received during the latest attempt | Explicit missing-sample event |

The orange box is not grasped and has no collision forces. The green sphere is an **observation visualisation in real MuJoCo geometry**, not an image detection. Rendering the scene does not make the controller vision-based. A realistic camera detection pipeline is a separate exercise.

## 2. Try the guided experiment first

In the browser, follow **See → Add noise → Lose data → Compare**:

1. Select **Clean · 0 cm**. Press **Follow with uncertain observations**. The target moves on a bounded known path. Zero noise makes each accepted XYZ observation agree with ground truth.
2. Select **Noise · 1 cm**, then press **Follow**. The preset resets the robot and random seed. Watch the green marker deviate from the orange box and inspect the measured observation RMSE and TCP error.
3. Select **Noise · 3 cm** and repeat at the **same simulated time**. More noise raises expected observation error, but does not guarantee a worse final TCP outcome in every individual trial.
4. Select **Missing · 100%**. The orange target continues moving, the green marker disappears, and the observation counter records missed samples. No new inverse-kinematics correction is made.
5. In **Compare**, record one clean and one changed experiment. The notebook warns if time, goal offset, gain or moving/held mode differs. It reads only measurements reported by MuJoCo; it does not assign an invented score.

Use the XYZ jogging controls to change the true target, and the noise `σ` and loss sliders to change what the robot *receives*. Press **Reset** before controlled comparisons. A preset resets the experiment at seed 42; press **Follow** or **Play** afterwards.

## 3. Build your first real MuJoCo RGB camera

This is a **second, genuinely image-based** exercise inside Lab 02. Unlike the synthetic XYZ noise experiment above, it operates on actual pixels produced by the MuJoCo RGB renderer. It is not a pretrained network or a camera-based robot controller; it **detects and localises** the visible orange box, then compares the estimate with MuJoCo truth for evaluation only.

### A. Add a fixed camera in MJCF

Open [`physical_ai_lab/models/ur10e/academy_vision.xml`](../physical_ai_lab/models/ur10e/academy_vision.xml). Under `<worldbody>` the real scene now contains:

```xml
<camera name="academy_rgb_camera"
        pos="0.00 0.65 2.00"
        xyaxes="1 0 0 0 1 0"
        fovy="65"/>
```

- **Position** is in the MuJoCo world frame, in metres. The camera is above the robot workspace.
- **Orientation:** `xyaxes` makes camera local +X point right and +Y point up; a MuJoCo camera looks along local **−Z**, down towards the scene in this example.
- **Field of view:** `fovy="65"` is the *vertical* field of view in degrees. Changing it changes the pixel-to-ray calibration.
- **Sensor vs viewer:** `academy_rgb_camera` is a *fixed model camera*. The orbiting 3D view on the main panel is a separate free camera. They show the same MuJoCo state from different viewpoints.
- **Fallback:** the Academy creates the same named camera in its collision-geometry-only XML, so the exercise does not require optional robot mesh downloads.

See the official [MuJoCo camera modelling reference](https://mujoco.readthedocs.io/en/stable/modeling.html) and [MJCF camera attributes](https://mujoco.readthedocs.io/en/stable/XMLreference.html).

### B. Capture actual pixels, not a schematic

The [camera rendering module](../physical_ai_lab/ur10e_camera.py) uses the **same existing** CPU-only MuJoCo Renderer and the dedicated single-thread OpenGL worker as Lab 01. It selects the named fixed camera:

```python
renderer.update_scene(lab.data, camera="academy_rgb_camera")
rgb = renderer.render().copy()
```

Here `rgb` is a genuine `360 × 640 × 3` unsigned-byte array. Capturing the image does not advance physics or create a second OpenGL context. The [image-perception module](../physical_ai_lab/rgb_perception.py) processes this array. Its full working source is also available directly at **http://localhost:8000/api/ur10e/02/rgb-perception.py**.

**Try it:** open **http://localhost:8000/lab02**, find **Make MuJoCo take a picture** below the perception inspector, and press **Capture & detect**. The two panels show (1) the real fixed-camera RGB image, and (2) its orange segmentation mask with a detected bounding box and pixel centroid. The numbers below come from that captured image and include its simulation timestamp.

The capture is a **snapshot**, not a video stream. Press again after jogging the target or stepping the robot. If the camera cannot see the target, the result is explicitly **No detection**, not invented coordinates.

### C. Detect a coloured object using its pixels

The first detector is deliberately classical and inspectable:

```python
r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
mask = (r > 112) & (r > g * 1.28) & (g > b * 1.20) & (g > 34)
ys, xs = np.nonzero(mask)
if xs.size < 8:
    return None, mask
u, v = float(xs.mean()), float(ys.mean())
```

This uses **the image, not the target's simulated pose**. The centroid `(u,v)` is in pixels: `u` increases rightwards, `v` increases downwards. The segmentation mask reveals exactly which pixels the colour threshold selected. A similarly coloured distractor, shadows, occlusion or an object leaving the field of view can make this threshold fail; this is **not** a general object detector.

### D. From an image point to a world-frame ray

A **single RGB pixel cannot determine arbitrary 3D position**; it gives a ray. To make the first example reproducible, we intersect that ray with a *known target-height plane*. At the reset pose, the assumed height is the initial home TCP height plus the target's nominal 0.06 m Z offset. It is fixed for the subsequent image captures and **is not changed to match the object's actual position**.

For image height \(H=360\) pixels and vertical field of view \(\theta\), the simple pinhole focal length is

\[
f_x=f_y=\frac{H/2}{\tan(\theta/2)},\qquad
\mathbf r_c=\begin{bmatrix}
(u-c_x)/f_x\\
-(v-c_y)/f_y\\
-1
\end{bmatrix}.
\]

With the camera's world position \(\mathbf C\) and camera-to-world rotation \(R_{wc}\), the world ray is \(\mathbf r_w=R_{wc}\mathbf r_c\). At the assumed height \(z_0\),

\[
t=\frac{z_0-C_z}{r_{w,z}},\qquad
\hat{\mathbf p}_{w}=\mathbf C+t\mathbf r_w.
\]

The rotation and camera pose come from MuJoCo's camera frame; they are **calibration inputs**, not target detection labels. We reject a ray parallel to the plane, or a plane behind the camera.

The interface reports the pixel centroid, segmented pixel count, estimated world XYZ, assumed plane height and localisation error against simulator truth. **Truth is read only after detection to score the result.** Students can inspect this in [`backproject_to_plane()`](../physical_ai_lab/rgb_perception.py).

### E. Reproducible experiments

| Experiment | Change | Prediction and measurement |
|---|---|---|
| Baseline RGB detection | Reset Lab 02, hold target, press Capture | Orange pixels should appear; record centroid, bbox and estimated XYZ |
| Target motion in X/Y | Jog X or Y by 1 cm, capture again | Pixel centroid should move; record pixel and estimated metre differences |
| Depth ambiguity | Jog target Z up by 5 cm, capture | The fixed-height assumption is now wrong; compare estimated XYZ with true XYZ |
| Partial occlusion | Move the UR10e or target so the object is obscured in the fixed camera | Pixel count/detection can change or fail; do not invent a location |
| Sensitivity to colour | Change the orange RGB material in the XML or detector thresholds in a separate copy | Detection may fail or include background; compare mask and localisation |

**Success criteria:** a real non-empty MuJoCo RGB image, correctly labelled detected orange pixels, an inspectable image centroid, an estimated 3D point under the stated plane assumption, and an honest no-detection result if the pixels disappear. The detection should not read `lab.target` or control the robot by itself.

**Run verification inside Docker:**

```bash
docker compose exec -e ACADEMY_REAL_RENDER_TESTS=1 academy python -m pytest -q -rs tests/test_lab02_rgb_camera.py
docker compose exec academy python -m physical_ai_lab.second_lab_check
```

The first command requires native rendering rather than silently skipping it. It also removes colour from the captured image (no detection expected) and places the assumed plane above the camera (pixel detection remains, but no valid 3D estimate). The existing 0.40 m error bound is a coarse smoke-test limit, not a precision claim. The opt-in Actual RGB validation workflow runs the same tests; local software EGL validation passed on 26 December 2026. The fixed camera was moved to (0, 0.65, 2.0) m to include the initial target in its vertical field of view. A 640×360 actual frame gave 242 segmented pixels and 0.93 mm localisation error for the calibrated home plane. This single scene is not a detector generalisation result. OSMesa/Docker CI remains separate.

This requires only the already installed CPU MuJoCo/OSMesa environment. The second command also checks the original synthetic-perception exercises.

### F. What students need next in robot perception

Once this works, the natural next methods are **intrinsic/extrinsic calibration**, depth from stereo or RGB-D, RGB segmentation, object detection, pose estimation, timestamp alignment, visual servoing and perception uncertainty. A wrist-mounted camera changes its extrinsics as the robot moves, whereas this lesson's camera stays fixed in the world. The optional archived [pixel-projection exercise](#archived-alternative--pixel-based-camera-projection-and-segmentation) covers camera calibration and image centroid mathematics in isolation.

A VLM can describe a scene and a learned detector can recognise more complex objects, but neither is trained or loaded by this colour-threshold baseline. The next useful upgrade would connect verified image-derived coordinates to a bounded controller **with calibration and missing-detection handling**, evaluated against the existing MuJoCo oracle. Do not describe such a future upgrade as already working.

---

## 4. Understand the three equations

The synthetic observation model is defined in **world-frame metres**:

\[
\hat{\mathbf p}_k=\mathbf p_k+\boldsymbol\varepsilon_k,\qquad
\boldsymbol\varepsilon_k\sim\mathcal N(\mathbf0,\sigma^2 I_3).
\]

The noise standard deviation `σ` applies to **each of X, Y and Z**. A 1 cm standard deviation does not mean every 3D observation lies exactly 1 cm away; under the independent Gaussian model, the theoretical RMS 3D magnitude is \(\sqrt 3\sigma\).

With dropout probability \(d\), an observation is missing and the controller receives no target update. There is no secret fallback to simulator truth.

When a valid observation arrives, the six-joint controller uses:

\[
\mathbf e_{\mathrm{obs}}=\hat{\mathbf p}-\mathbf p_{\mathrm{TCP}},\qquad
\dot{\mathbf q}=J^\mathsf T(JJ^\mathsf T+\lambda^2I)^{-1}k_p\mathbf e_{\mathrm{obs}}.
\]

Here `J` is MuJoCo's **3 × 6 translational Jacobian**, `λ = 0.08` is DLS damping, and the controller clips each joint rate to **±0.38 rad/s**. Position servo references are updated every **10 MuJoCo physics steps**; the physics engine advances the actual six-joint arm.

Evaluation is deliberately independent of the observation:

\[
e_{\mathrm{true}}=\|\mathbf p_{\mathrm{true}}-\mathbf p_{\mathrm{TCP}}\|.
\]

A robot that reaches the wrong observed position has not necessarily reached the true object.

## 5. The working Python: important lines

[Open the complete, runnable UR10e controller](../physical_ai_lab/ur10e_engine.py). The live lesson also opens the exact controller source on port 8000.

**Sample three Cartesian errors (metres):**

```python
observed = self.target.copy()
if self.lesson == "02" and self.noise_m:
    observed += self.rng.normal(0, self.noise_m, 3)
```

**Control using the observation, not truth:**

```python
self._command(
    self._dls(observed - self._tcp()), 10 * dt
)
```

**On dropout, keep the previous position-servo reference:**

```python
self.last_observation = None
self.data.ctrl[self.actuator_ids] = self.command_q
```

The code additionally updates a visible MuJoCo marker for received samples, hides it below the floor on loss, and accumulates true TCP error and observation RMSE. Look at `reset()`, `configure()`, `set_target_tracking()`, `step()`, `_dls()` and `snapshot()`.

## 6. Measure the result

| Output | Meaning | Expected behaviour |
|---|---|---|
| `observation_error_m` | Distance between last accepted estimate and true target | Null if the latest observation is missing |
| `observation_rmse_m` | RMS **3D magnitude** of all received observation errors | Exactly zero for accepted samples at σ = 0; null if none received |
| `tracking_mean_error_m` | Mean true TCP position error, sampled regularly from MuJoCo | Compare only at matched target settings and simulated duration |
| `observations_received` | Accepted samples | No new samples at 100% loss |
| `missed_observations` | Dropped samples | Equal to attempts at 100% loss |
| `observation_count` | Total attempted samples | Received + missed |
| `error_m` | True instantaneous TCP error | Not the same as mean or observation RMSE |

The goal is to demonstrate **measured sensitivity** to sensor uncertainty, not to force a predetermined tracking outcome. A single noisy run may occasionally have lower TCP error than a clean run, even when its observation RMSE is higher.

For each comparison, keep **the same starting pose, target offsets, gain, tracking mode and simulated duration**, and change one sensor variable. Record a clean baseline and then noise 1 cm, noise 3 cm and missing 100%.

**Success criteria:** clean accepted observations have zero observation error; nonzero σ produces finite observation error on accepted samples; 100% dropout produces zero received observations and **no new IK command**; true tracking error remains finite and is evaluated against simulator truth. There is no guaranteed noisy target-reaching threshold.

## 7. Failure cases and troubleshooting

- **Green sphere disappears:** at 100% observation loss this is correct. It indicates no fresh measurement, not a rendering failure.
- **Green sphere hidden within the orange box:** at σ = 0 they coincide. Use 1 cm noise to see them separate.
- **Robot appears stationary after preset:** a preset resets to a known state; press Follow/Play to begin stepping.
- **No actual MuJoCo image:** check `docker compose ps` and `docker compose logs --tail=100 academy`, then press **Retry real camera**. A fallback sketch is labelled explicitly.
- **Runs appear inconsistent:** compare the same seeded initial state, target offsets, trajectory and simulated time. Look at observation error and true TCP error separately.
- **Performance is slow:** the real image comes from CPU OpenGL/OSMesa. The lesson does not require a GPU.

Run the single-command real MuJoCo diagnostic and the Lab 02 regression tests after updating:

```bash
docker compose exec academy python -m physical_ai_lab.second_lab_check
docker compose exec academy python -m pytest -q tests/test_lab02_perception_mujoco.py
```

You can check Lab 01 separately with `docker compose exec academy python -m physical_ai_lab.first_lab_check`.

## 8. Knowledge check

1. **Is a rendered orange box a camera detection?** No. The target coordinates come directly from MuJoCo.
2. **Does σ = 0.01 m mean every observed 3D position is exactly 1 cm wrong?** No. It is the standard deviation of each coordinate, and the combined 3D magnitude varies.
3. **Should true TCP error be scored against the green marker?** No. Score against orange MuJoCo truth.
4. **What happens when all observations are lost?** No new estimate or IK correction; the prior servo reference is maintained.
5. **What is the limitation of this experiment?** It teaches noisy/missing Cartesian input, not camera image detection or a pretrained VLM.

**Extension:** repeat the same experiment with several fixed seeds and report the mean and spread of true tracking error, not only one final time point.

## Read more (optional)

- [MuJoCo 4.0.1 Python API](https://mujoco.readthedocs.io/en/4.0.1/python.html) — world-frame positions, Jacobians and stepping.
- [NumPy Generator.normal](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.normal.html) — Gaussian perturbations with a seeded generator.
- [Modern Robotics — Velocity Kinematics](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-1-1-space-jacobian/) — the Jacobian of a robot manipulator.
- [ROS 2 Quality of Service settings](https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Quality-of-Service-Settings.html) — genuine message delivery guarantees, *not implemented here*.

---

## Archived alternative — pixel-based camera projection and segmentation

The original image-based exercise below is kept intact. It uses synthetic 256 × 256 RGB images, pinhole projection, colour segmentation and back-projection in the **separate** `/legacy/lab02` interface. It is an optional complementary lesson, not a claim that the default 3D-noise controller uses an RGB detector.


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

Open **http://127.0.0.1:8000/legacy/lab02** for this archived pixel-level exercise. Run the robot with vision enabled and compare the orange *true* target marker with the blue dashed *camera estimate*. The estimate is computed from pixels, while the true position is exposed only to the visualisation and evaluator. You can return to Lab 01 at the root URL.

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
