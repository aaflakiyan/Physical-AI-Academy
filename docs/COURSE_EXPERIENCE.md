# Course experience and teaching standard

The Academy has two complementary entry points:

- **[Course home](http://localhost:8000/course)**: a four-chapter map of the 15 existing labs, searchable by topic. Selecting a card opens the real exercise. A local manual **Reviewed** checklist is not a certificate, automated grade or assessment result.
- **[Live Lab 01](http://localhost:8000/)**: the same working MuJoCo UR10e used before this design update, now taught through a short four-stage guided experiment.

The course home is **not a second simulator**. Its robot-arm illustration is labelled as an explanatory schematic. Physics, camera frames, target commands and measured results still come from the original MuJoCo application. No GPU, robot hardware, model download or paid service is required to complete the core pathway.

## What this approach borrows — and what it does not

We studied these official teaching resources for their *instructional structure*, not their branding, assets or code:

1. [Hugging Face Robotics Course](https://huggingface.co/learn/robotics-course/en/unit0/1): begin with learning objectives, prerequisites, a progressive syllabus, practical code and exercises. Their self-paced course uses short units and unit assessments.
2. [NVIDIA Physical AI Learning — Robotics](https://docs.nvidia.com/learning/physical-ai/robotics.html): make the practical task, prerequisites, level and simulator/hardware demands explicit; show a workflow from simulation towards policy learning and deployment.
3. [Modern Robotics, Northwestern](https://hades.mech.northwestern.edu/index.php/Modern_Robotics): pair precise robotics mathematics with interactive examples, simulation and practice problems.

The Academy is an independent educational project; it is **not** an official Hugging Face, NVIDIA or Northwestern course.

## The standard every lab should meet

Each lesson should teach in this order:

1. **See the task.** One concrete robot behaviour and an accurate description of what is simulated, measured, synthetic, learned or fitted.
2. **Try before reading.** Provide a working default experiment with exact controls or commands.
3. **Make a prediction.** State one parameter change and what should happen.
4. **Observe a measurement.** State units, coordinate frames, time or control frequency and record *actual* output from the experiment.
5. **Explain the minimum theory.** Include essential equations, visualised data flow, why the method works and its limits.
6. **Read real source.** Annotate a few exact lines from runnable files; link to the entire file. Never claim pseudocode is executable.
7. **Run a negative control.** Compare to a meaningful baseline at equivalent duration or sample count.
8. **Check understanding.** A short question must distinguish the correct interpretation from a common mistake.
9. **Extend.** Offer one bounded exercise and explain what would count as success or failure.
10. **Read more (optional).** Link to verified official documentation. The core experiment must remain complete without external reading.

## Lab 01: minimum worked example

**Task:** Follow a kinematically moved orange MuJoCo target using a six-joint UR10e.

- **Inputs:** goal xyz and measured TCP xyz in the same world frame (metres), gain, six measured joint positions (radians).
- **Controller:** translational 3×6 Jacobian, damped least-squares inverse, bounded joint rates and position servo references.
- **Experiment:** compare gain 2.5 and gain 0 with the same target conditions and simulation time. The on-page notebook records actual `error_m`, `gain`, `time_s`, goal offsets and whether target tracking is active.
- **Success evidence:** reduction of real TCP error, not a status label or generated image. A fixed target uses the documented 3.5 cm teaching tolerance. Moving-target lag can persist.
- **Negative control:** gain 0; still allow servos to settle but expect no *target-error feedback correction*.
- **Limitations:** no camera perception, genuine conveyor, object grasp, real industrial certification or real hardware in this lab.

## Implementation boundaries

- Preserve the known-working `640×360` MuJoCo RGB renderer and robot dynamics. The new course experience must not create OpenGL contexts or mutate `MjModel` or `MjData`.
- Keep **all 15 existing active lab endpoints** and README navigation. The course hub links to existing routes, not placeholders or made-up demonstrations.
- Label **synthetic perception** (Lab 02), **a trained small student** (Lab 04), **tabular RL** (Lab 07), **model-adapter preflight** (Lab 10), **fitted dynamics** (Lab 11), **agent fixtures** (Lab 13), and **recorded/synthetic operator poses** (Labs 14–15) accurately.
- Keep Isaac Sim, Isaac Lab, Cosmos, ROS 2, LeRobot and pretrained VLA integrations **optional**. A model name on the syllabus is not proof that its checkpoint is downloaded, compatible, trained or evaluated.
- No claim of completion or skill mastery may be inferred from navigating a card. The **Reviewed** checklist is explicit and local.
- Ensure the syllabus remains navigable with keyboard input, usable on narrow screens and functional without external fonts or internet resources after installation.

## Verification before release

1. **Navigation:** `GET /course`, `GET /`, static assets and every lab link; keep all existing lab routes.
2. **Contracts:** no duplicate HTML IDs; every JavaScript DOM lookup corresponds to markup; selector and search work; local checklist state is correctly labelled.
3. **Static source checks:** browser JavaScript compiles; page does not import external fonts; the new course code cannot mutate the simulator.
4. **Native MuJoCo:** in Docker, run `python -m physical_ai_lab.first_lab_check`; inspect the real camera and tracking metrics. This environment-sensitive check must be observed, not claimed by static review.
5. **Regression:** `python -m pytest -q tests/test_academy_course_hub.py tests/test_lab01_one_page.py tests/test_lab01_tracking_quality.py tests/test_lab01_actual_mujoco_scene.py`. The suite includes real-camera checks when OSMesa/MuJoCo are available. Failures are reported, not hidden behind a successful installation.

## How to improve subsequent labs

Use the course homepage metadata as navigation, **not** as a substitute for the lesson. Update one lab at a time: preserve its original working simulation or learned-policy experiment; add a guided interaction and measured negative control; then test its exact actions and documentation. Do not apply Lab 01's controller or renderer assumptions to other robot embodiments.
