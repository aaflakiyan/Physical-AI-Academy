> **Archived optional industry exercise.** The active Lab 15 now teaches agentic robotics, teleoperation or XR. This file preserves the previous curriculum for reference.

# Lab 15 — Real rendered RGB perception meets contact manipulation

**Goal:** use actual MuJoCo-rendered overhead-camera pixels to estimate the free block's x position, then optionally use that estimate for the approach and alignment in the contact pickup fixture. **Actual graphics-enabled execution has not yet been verified.**

![From real camera pixels to robot action and independent contact evidence](../physical_ai_lab/web/conveyor-perception.svg)

## Fast practical sequence

1. **Inspect (5 minutes):** open the `block_top` overhead camera in `physical_ai_lab/models/conveyor_transfer.xml` and identify its extrinsics and field of view.
2. **Detect (10 minutes):** threshold the actual RGB image for the orange block; compute a pixel centroid. The detection function receives only an RGB array.
3. **Calibrate (10 minutes):** estimate x position from the pixel centroid and the camera's nominal pinhole geometry. Predict what happens when the block tilts or moves vertically.
4. **Measure (10 minutes):** compare the inferred x position against the true MuJoCo x **only as an evaluation target**, not as a controller input.
5. **Act (10–20 minutes):** optionally feed the image-derived position into the physical pickup fixture. If the object is not detected, the attempt must fail rather than silently using privileged simulator state.
6. **Explain (5 minutes):** evaluate the difference between good localisation, successful contact grasping and successful placement.

## Run on a graphics-enabled machine

```bash
python -m pip install -e ".[dev,render]"
physical-ai-camera --mode probe --steps 25 --out results/lab15.json
physical-ai-camera --mode camera-guided-transfer --out results/lab15-transfer.json
```

On a supported headless Linux host with EGL drivers, `MUJOCO_GL=egl` may be required. Follow [MuJoCo's official Python rendering guide](https://mujoco.readthedocs.io/en/stable/programming/python.html) and configure your host appropriately.

The probe uses the real renderer. There is no synthetic-frame fallback. It records pixel localisation estimates and ground-truth evaluation errors. The optional controller accepts only estimates from actual camera images; final success remains an independently measured contact-and-placement result.

**Validation boundary:** numerical pixel detector tests can run without graphics; actual renderer and image-guided manipulation tests are separately opt-in and are not claimed successful until the right environment runs them.

## Real model follow-ons

Study [Grounding DINO](https://github.com/IDEA-Research/GroundingDINO), [SAM 2](https://github.com/facebookresearch/sam2) and [LeRobot](https://github.com/huggingface/lerobot). These links do not imply that their pretrained weights have been run in this lab. The current task still has a force-driven infeed and constrained gripper rather than a mechanical conveyor or a six-joint arm.

**Questions:** Why is a missing camera observation a stop condition? What error comes from assuming the block's nominal height? What do you need to measure before claiming camera-to-grasp success?

## Dedicated actual-RGB validation

The Academy includes an opt-in GitHub Actions workflow: [Actual RGB validation](../.github/workflows/physical-ai-camera-render.yml). It attempts software-rendered MuJoCo RGB, real pixel segmentation and a physically simulated camera-guided contact transfer; it saves measurement JSON artifacts. Because this workflow depends on renderer, driver, and host compatibility, a successful result must be verified from its **actual GitHub run and uploaded output**, not inferred from the presence of this file.

Use GitHub Actions → **Physical AI Academy · Actual RGB validation (opt-in)** → **Run workflow**. This is separate from the six-runner routine numerical/physics tests, which do not provide graphics support.
