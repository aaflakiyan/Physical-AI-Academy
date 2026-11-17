# Physical AI mastery checks — predict, implement, verify

Attempt these after doing the corresponding lab. Each answer should include the **units, frame, observation assumptions and metric** that would prove it.

## Core learning questions

1. **Control (01):** What changes when you double the feedback gain? Which measured trace would show overshoot or oscillation?
2. **Vision (02):** The camera principal point is miscalibrated by 12 pixels. Why could tracking error remain even when the robot's controller is perfect?
3. **Planning (03):** The end-effector trajectory avoids the object. Why might the robot still collide?
4. **Imitation (04):** A student achieves low error on teacher actions from the training set. Why is that insufficient evidence of stable closed-loop execution?
5. **Grasp (05):** Closing two jaws around a free block produces contact. Which additional measurements establish a successful lift?
6. **Data (06):** Two datasets contain identical action numbers but one uses joint degrees rather than radians. What would reliable replay require?
7. **RL (07):** A trained policy succeeds on all 24 evaluation episodes but a scripted controller also succeeds on all 24. What can and cannot be concluded?
8. **VLA (08):** A model returns a 45 with unit `mm`. Why should a robot adapter reject it rather than assuming it means 0.045 m?
9. **Action horizons (08):** A VLA returns 100 future steps but the robot can safely execute only four open-loop decisions. What is a suitable response?
10. **Distribution shift:** A vision policy works under laboratory lighting but fails under new lighting. What data and evaluation are missing?
11. **Clock:** A model returns an action after its input observation is 0.4 seconds old. Which type of check should stop it?
12. **Scientific evaluation:** Why are paired, unseen starting configurations more informative than comparing two attractive animations?

## Hands-on checkpoints

| Checkpoint | Make an intentional change | Passing evidence |
|---|---|---|
| A | Set an impossible camera calibration in Lab 02 | Quantify localisation error and explain the sign/direction |
| B | Compare A* and direct planning in Lab 03 | Show contacts, path and final position error |
| C | Remove contact friction or miss the block in Lab 05 | Failed grasp recorded in MuJoCo contact/lift state |
| D | Corrupt unit/frame metadata in Lab 06 | Replay code rejects invalid episode |
| E | Alter epsilon in Lab 07 | Held-out measured learning difference, not only a training curve |
| F | Send a stale timestamp in Lab 08 | Validator rejects without advancing the simulator |
| G | Run the loopback server in Lab 08 | Client verifies each returned action before MuJoCo execution |

## Suggested answer key (read only after attempting)

1. Gain changes how aggressively error is corrected; latency, noise and actuator limits can make aggressive correction oscillate. Plot actual error and joint command over time.
2. An intrinsics bias shifts the mapped target, so the controller can perfectly reach the *wrong estimated goal*; compare true and inferred target coordinates.
3. Collision checking must include the **swept geometry of all links**, not just the tip.
4. The student may move into unseen states and compound small errors; measure closed-loop held-out rollout success and final error.
5. Confirm persistent useful contacts, positive object elevation under gravity and no object loss, compared with failed grasp controls.
6. Use explicit units, joint order, frame, timing and conversions; reject ambiguous data rather than guess.
7. Both solve the tested simplified task under those conditions; RL is not shown to be superior or broadly generalisable.
8. The model/adapter must name and intentionally convert supported units *before* submitting commands. Silent fixes can disguise a deeper mismatch.
9. Reject or use a deliberately verified bounded chunk with replanning; do not execute 100 steps blindly. Lab 08 rejects chunks longer than four.
10. Held-out lighting distributions and varied training/evaluation conditions, plus failure inspection.
11. A **staleness / timing** guard comparing observation and action timestamp, and a policy timeout.
12. Repeated independent paired trials expose failure rates, variability and specific task constraints that a video cannot.

**Self-assessment:** you are ready for the next module when you can change one experiment, explain why the output moved, reproduce the measurement on a new run and identify what evidence is still missing.
