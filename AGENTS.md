# Physical AI Academy — contributor and AI development instructions

## Product contract

Build a **self-contained, simulation-first Physical AI course** that teaches the most useful concepts with the fewest prerequisites. A learner with Python and an ordinary laptop must be able to complete the *core* route without a physical robot, NVIDIA GPU, cloud credentials, paid service or headset. MuJoCo is the default simulator. **The default introductory physical robot is the six-joint Universal Robots UR10e sourced from pinned MuJoCo Menagerie.** Its first three default scenes cover feedback control, synthetic perception uncertainty and sampled collision planning. Do not imply a learned policy or a real camera detector operates just because the 3D model renders. The rest of the course remains on its validated prior embodiments until each UR10e conversion is genuinely measured. Isaac Sim/Isaac Lab, ROS 2 and real robots are optional, separately installed extensions.

Preserve the current 15 active lessons, their numbering, the user's chosen cover artwork and the archived industry exercises. Do not silently rename, remove or replace them. Introduce an additional lab only when the skill cannot be taught coherently in an existing lab or optional advanced studio.

## Teaching and editorial rules

1. Follow the learner's journey: **visual intuition → prerequisite → runnable example → explanation of code → prediction → measured result → deliberate failure → short quiz → optional deeper reading**.
2. Every lesson must state exact prerequisites, time/compute requirements, command(s), expected output schema, success criterion and a negative control. The commands and self-contained explanation must suffice without reading external links.
3. Explain concepts accurately, with labelled units, coordinate frames, action definitions, observation modalities and timing. Define new terms when first used. Prefer a small reproducible example over an impressive but incomplete demo.
4. Link to original official docs, papers, repositories or model cards under a short **Read more** heading. Verify the exact link and version before adding it. External links supplement the lesson; they are not a substitute for it.
5. Preserve coherent navigation: `README.md` → `docs/START_HERE.md` → numbered lessons → hands-on capstone. Keep visual pages, CLI commands, docs and tests in sync.
6. Write clear, concise British English. Avoid hype, broad superiority claims and text that only describes possibilities without teaching how to reproduce them.

## Engineering contract

1. **Core works without GPU or hardware.** Use reproducible seeds, bounded CPU workloads, pinned versions where necessary and a headless MuJoCo validation path. Interactive views are a learning aid, not evidence of physics execution.
2. **Use the official MuJoCo Studio WebViewer for 3D** where appropriate. Distinguish a rendered Studio view of the same live MjModel/MjData from a kinematic SVG, a synthetic RGB camera, a recorded video or a separately run simulator. The core physics must still work without Studio, GPU, WebGL or a native desktop. Never expose Studio's unauthenticated port publicly.
3. **Maintain an explicit robot action contract**: observation fields, shapes and units; action space, limits, frames, timestamps, control frequency and command horizon; reset and timeout behaviour. Reject unsafe or incompatible actions before reaching a simulator or robot.
4. Keep simulators and policies behind narrow interfaces. Avoid making the core dependent on Isaac, ROS 2, LeRobot or a hosted model. An optional adapter must declare its installation, hardware, licence, checkpoint and expected outputs.
5. Tests must separate pure Python checks, actual MuJoCo integration, rendered-camera tests, pretrained-model evaluation and physical-hardware tests. Never convert a simulator failure into a mock success.
6. Keep honest provenance: **fixture / synthetic / analytical baseline / learned model / pretrained external model / real simulated physics / physical robot** must be separately labelled. Do not call a toy planner an LLM, a controller a VLA, a numerical dynamics model a video world model, or a schematic a rendered camera frame.
7. For every learning claim record a baseline, a held-out or seeded evaluation, an explicit measured metric and a failure case. When relevant, log task success, collisions/contact, latency, domain shift and generalisation limits.
8. Include actionable errors, clean reset paths and troubleshooting. Never require downloading model weights simply to start Lab 01.
9. No deployment to real robots without separate device-specific safety, calibration, rate limiting, emergency-stop, workspace and human-oversight validation.

## Workflow for each change

- Inspect the actual source, lesson, app route, tests and dependencies before editing.
- Write down the learning gap and the smallest executable improvement.
- Implement and test it. Report exact commands, counts, skipped tests and platform constraints; do not infer CI success.
- Update lesson, README/navigation, reference links and completion status if scope changed.
- Prefer a small reviewable pull request. Keep the main branch stable; do not silently merge unfinished features.
- Keep `docs/COURSE_DEVELOPMENT_PLAN.md` up to date with verified, partial, optional and missing capabilities.
