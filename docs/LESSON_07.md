# Lab 07 — Reinforcement learning on a MuJoCo robot

[← Lab 06](LESSON_06.md) · **[All 15 labs](WHAT_NEXT.md)** · [Lab 08 →](LESSON_08.md)

> **Fast path:** Reinforcement learning. Run `physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json` from the repository root after `python -m pip install -e ".[dev]"`.
>
> **Evidence to inspect:** Trained policy success versus an untrained random baseline. The command creates a local experiment report; a successful command is not evidence of pretrained model or real-hardware performance.


**Level:** intermediate | **Time:** 60–90 minutes plus experiments | **Prerequisites:** Labs 01, 04 and 06.

## What you will build

A **tabular Q-learning** controller for a 1-DOF carriage moving along a rail. The target is sampled at the start of each episode, and the only observation given to the learning policy is **target X − carriage X**, in metres. The carriage and its position actuator obey real MuJoCo dynamics. Each policy decision is one of **move left, hold, move right**; a low-level position servo translates that choice to 14 physics steps. The learner receives **no expert demonstrations**. This is a controlled introduction to RL, **not** a trained grasping policy, a neural network, an industrial robot, or a VLA model.

![Official MuJoCo project graphic](https://raw.githubusercontent.com/google-deepmind/mujoco/main/banner.png)

*Image credit: Google DeepMind/MuJoCo. This is not a photograph of the 1-DOF teaching robot. The Lab 07 browser displays its own schematic and evaluates actual physics server-side.*

## Run the complete experiment

```bash
python -m pip install -e '.[dev]'
physical-ai-rl --episodes 800 --eval-episodes 24 --seed 42 --out results/lab07.json --checkpoint results/lab07-policy.json
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open **http://localhost:8000/lab07**. Choose a training count and random seed; click **Train + evaluate**. The page calls a bounded synchronous endpoint to run real simulator episodes and plots the measured last-100 success rate. Download the learned Q-table as JSON. Click **Evaluate new seeds** to check the same trained policy on another held-out sample.

## What is an RL transition?

At decision time `t`, the system returns a state `s_t` (the target-position error); the learner chooses a discrete action `a_t`; **MuJoCo advances the simulated carriage 14 integration steps**; the environment returns the next error, the scalar reward and a terminal flag. Training uses the off-policy Bellman update

\[
Q(s_t,a_t)\gets Q(s_t,a_t)+\alpha\left[r_t+\gamma(1-d_t)\max_a Q(s_{t+1},a)-Q(s_t,a_t)\right].
\]

Here `alpha = 0.30`, `gamma = 0.96`; the action space is `{-1, 0, +1}` and the continuous error is quantised into 46 bins. Epsilon-greedy exploration falls linearly from 0.90 towards 0.06. Greedy action selection breaks equal-value ties in favour of holding the carriage. Change these four parameters directly in the browser before training. The Q-table displays each value alongside its visit count; green indicates the greedy action, with ties favouring hold.

### Reward

Each decision returns

\[
r_t=-0.03-|x^*-x_t|-0.01\mathbb{1}[a_t\ne 0]+5\mathbb{1}[\text{success}].
\]

A successful episode requires `|x* − x| ≤ 0.032 m` and `|velocity| ≤ 0.16 m/s` for **two successive policy decisions**. Episodes end after success or 36 decisions. The action moves the low-level position setpoint by 0.045 m, *not* the object instantaneously. The reward is deliberately shaped to enable small-CPU tabular training. Its scale and success tolerance are **part of the task definition**, not evidence of real-world precision.

### Training versus held-out tests

Training randomises starts and goals, but it reuses a small family of observation bins. Evaluation samples fresh, **disjoint seeds**, and all three controllers see the *same evaluation seeds* (paired comparison). We report success fractions, average final position errors, cumulative reward and episode lengths for the trained policy, an **untrained random policy**, and a **hand-coded proportional-direction controller**. Never choose the final policy after inspecting the held-out test episodes; use a separate validation set when tuning.

The exported checkpoint is a versioned JSON Q-table with action ordering, bin edges, action scale and observation semantics; no pickle or undocumented unit conversion. Replaying a trained policy on the same physics model is separate from generalising to different motors, friction, observation noise or contact conditions.

## Experiments

1. Train 50, 200 and 800 episodes. Measure **held-out** success rates and compare the learning curves, not only the final training score.
2. In the browser, reduce the success bonus and remove the distance penalty before retraining. Does the policy stop exploring or become slower?
3. Set epsilon to zero **during learning**. Explain why Q-values remain poorly explored when all actions initially appear equally good.
4. Change the target threshold from 32 mm to 10 mm. Would finer error bins and shorter move increments become necessary?
5. Compare the trained policy with the hand-coded controller. A simple classical controller may remain superior on a task this constrained. Explain when larger state/action spaces could make learned policies more useful.
6. Introduce randomised friction/damping and noisy position readings **in a new training experiment**, then test generalisation separately. Do not infer robustness from this baseline.

## Regression checks in continuous integration

The default GitHub Actions benchmark performs 800 MuJoCo training episodes and compares 24 held-out tasks. It now **fails** if trained-policy success falls below 75%, or if its success-rate advantage over the untrained random controller falls below 20 percentage points. These thresholds are regression gates for this simplified seed-specific benchmark, **not** statistical confidence bounds or evidence of real-robot performance. Revisit the acceptance thresholds if the test set, environment or difficulty changes.

## Failure modes and limitations

- This is a privileged-sensor, single-axis MuJoCo teaching fixture, not an image-based policy or a 6-DOF grasping task.
- The Q-table only sees error, not velocity. If inertia or actuator response changes, the observation may no longer be approximately Markovian.
- Shaped reward can encourage the wrong behaviour if the task is changed. Reward hacking and stability must be checked before using reward as a proxy for safety.
- No collision avoidance, object manipulation, adaptive action clock, real-hardware access, GPU training or neural RL libraries are included.
- Do not infer success from the learning curve alone. The **real MuJoCo CI benchmark** must be checked before claiming any measured result on the physics fixture.

## Technical reading

Read the implementation in [`reinforcement.py`](../physical_ai_lab/reinforcement.py), the MuJoCo fixture [`rl_slider.xml`](../physical_ai_lab/models/rl_slider.xml), the CLI [`reinforcement_cli.py`](../physical_ai_lab/reinforcement_cli.py), and the numerical versus physics tests in `tests/test_reinforcement*.py`. For the next lab, see [Lab 08's planned scope](WHAT_NEXT.md): a robot foundation-model/VLA adapter that validates coordinate frames, action magnitudes and timestamps before any simulator execution.

## Interactive policy comparison

After training, select a start and goal within ±0.25 m and run the four-controller comparison. Each controller resets the same MuJoCo rail scene independently. The hold controller is the negative control for a separated start and goal. The trajectory plot is measured position versus simulated time, not rendered RGB. Select a controller and scrub the decision index to inspect the previous state, applied action, resulting state, reward and cumulative return. The action on row i produced the state on row i; row zero is the reset state with no action or reward.

The policy observation is a scalar signed world-X error in metres; the Q-table has 46 × 3 entries. Each decision advances 14 physics steps; the response reports the actual timestep and decision period in seconds. The actuator target is clipped to ±0.35 m. Reset clears velocity, episode counter and success streak. The episode ends on success or 36 decisions. Compare success, final absolute error and cumulative reward; do not infer generalisation from a single rollout.

**Predict:** with epsilon zero and an initially zero Q-table, will the learner visit all actions? Inspect visit counts rather than assuming zero exploration means no learning: negative updates can change greedy choices. **Quiz:** why can the classical controller outperform Q-learning? It already encodes the direction of the target error. Why are held-out seeds necessary? Training success alone does not measure performance on fresh starts and goals.

Run `python -m pytest -q -rs tests/test_reinforcement.py tests/test_lab07_workshop.py`. Native tests require MuJoCo; a 503 response indicates simulator unavailability. Browser and native validation of this workshop remain pending; reward shaping is implemented but unvalidated; native RGB replay is implemented but unvalidated.

### Reward shaping experiment

The browser accepts distance weight 0–5 and success bonus 0–20. The default equation above uses weights 1 and 5. Predict the effect of setting both to zero: only the step and movement costs remain. Compare held-out physical success, not returns across different reward definitions. Training, evaluation and paired rollouts share the selected weights. For a fixed policy and seed, changing reward alone must not change the physics trajectory; the regression test checks this independently of learning.

### Native decision view

Select a controller and decision, then render its frame. The server resets the rail and reapplies the recorded action prefix before rendering the overview camera. The orange sphere is a visual goal annotation, not a physical obstacle. No recorded pose is injected. Rendering is optional; the measured traces work without OpenGL. Run the workshop tests with `MUJOCO_GL=osmesa ACADEMY_REAL_RENDER_TESTS=1` to require the native frame check. Browser and renderer execution remain pending.
