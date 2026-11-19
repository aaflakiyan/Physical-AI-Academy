# Physical AI Academy — completion and release requirements

**Current verdict: NOT FINISHED.** Fifteen labs and guides exist, including the optional, not-yet-verified actual RGB camera path in Lab 15. Labs 01–14 contain teaching implementations; availability of a lesson is not proof of successful end-to-end execution. The course is a working foundation, not a proven end-to-end general-purpose Physical AI platform. The lesson links, CI and validation evidence are publicly inspectable to repository collaborators.

## Existing verified foundations

- [x] Basic control, vision approximation, planning, demonstrations, contact, recording/replay, RL and action-contract labs.
- [x] Q-learning policy trained on genuine MuJoCo dynamics and evaluated separately from random/classical baselines.
- [x] Learned numerical dynamics + held-out model predictive control on the MuJoCo rail (Lab 11).
- [x] Transparent rule-based task decomposition and actual measured subtask verification (Lab 12).
- [x] Fast-track routes, real-model links, a correctly-labelled, illustrated 15-lab roadmap, a Visual Atlas and experiment-guided learning tools.
- [x] Lab 14 MuJoCo physical contact grasp, free-body transfer and placement, with negative controls; a force-driven infeed and simple carriage gripper are used, not a mechanised conveyor or six-axis arm.
- [x] Replay Studio for measured MuJoCo state timelines, plus educational Robot Skill Passport (submitted JSON consistency checks, not certification).
- [x] Lab 15 optional camera integration path: actual rendered RGB pixel detector, calibration and an image-derived pickup estimator are implemented, **but graphics-dependent end-to-end validation is outstanding**.
- [x] Educational moving-target industry examples (manufacturing, recycling, healthcare logistics) with measured MuJoCo tracking results, **not** physical conveyor grasping or actual sector deployment.

## Outstanding before calling the complete advanced course finished

- [ ] An **actual pretrained VLA checkpoint** controlling its supported simulated manipulation robot, with pinned model revision, reproducible task success/failure records and an appropriate baseline. The SmolVLA–LIBERO runner is prepared but weights have not been evaluated within the Academy.
- [ ] An **actual pretrained robot reasoning checkpoint** (e.g. G0.5) with grounded subtask/action outputs, validated embedding/action conventions, and real simulation outcomes. Lab 12 is symbolic rules only.
- [ ] An **actual pretrained world-action model** (e.g. DreamZero or Cosmos Policy) generating future images/video alongside actions, with a compatible robot/simulator, measured forward-prediction quality and task metrics. Lab 11 predicts numerical state only.
- [ ] A fully connected camera-to-action-to-grasping end-to-end task using a robot embodiment compatible with the selected model; independent holdout evaluation with failure cases.
- [ ] Native MuJoCo image/video capture and an end-to-end browser click-through test with reproducible screenshots/recordings.
- [ ] Evaluated model comparison across ACT/diffusion and classical baselines; recorded seeds, dataset splits, latency and resource requirements.
- [ ] Reproducible examples for ROS 2 or other simulator interfaces, scoped to actually tested adapters (not universal platform claims).
- [ ] Distinct application-specific end-to-end tasks for manufacturing, recycling and healthcare logistics; optional food/agriculture and construction simulations, each with meaningful sensor and task metrics.
- [ ] Documentation, test-matrix and links reviewed at release; all required CI jobs successful with version-pinned dependencies.

## Evidence threshold

A tick means there is a **specific executable repository artifact**, test command, actual run link and reported limitations. A paper link, model card, simulated output mock-up or successful script exit is not sufficient proof of real pretrained policy performance.

## Suggested learning sequence

Complete `/roadmap`, `/learn`, `/practice`, Labs 01–14, then verify the optional Lab 15 graphics path, then the external SmolVLA–LIBERO experiment and authentic reasoning/world-action model evaluations. The course will be labelled finished only after the remaining evidence gates have genuinely been met.
