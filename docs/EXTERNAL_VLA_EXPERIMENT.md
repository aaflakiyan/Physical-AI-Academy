# Practical integration experiment — run a real SmolVLA checkpoint on LIBERO

**The Academy does not yet have measured pretrained-VLA task success.** This exercise provides a reproducible route to collecting it. The lightweight Academy never downloads weights or silently calls a robot. The optional runner invokes LeRobot's real evaluation CLI in a separate environment.

## 1. Understand the system (5 minutes)

The checkpoint \`lerobot/smolvla_libero\` expects two RGB cameras, an 8D state vector and a 7D action, with a declared chunk length of 50. The two-joint Academy arm does not use those action semantics. **Use LIBERO as the evaluation embodiment; do not slice the output into two joint values.**

Read the [published checkpoint config](https://huggingface.co/lerobot/smolvla_libero/blob/main/config.json) and the [official LeRobot LIBERO guide](https://huggingface.co/docs/lerobot/libero).

## 2. Prepare the external environment (prerequisite)

Use a Linux machine with a GPU, supported EGL graphics and enough storage to install LeRobot, LIBERO and model weights. Use **a separate virtual environment** for LeRobot rather than changing the Academy's dependencies. Follow the official repository's supported installation procedure; for the version documented in the LIBERO guide:

\`\`\`bash
git clone https://github.com/huggingface/lerobot.git
cd lerobot
python -m pip install -e ".[smolvla,libero]"
lerobot-eval --help
\`\`\`

Pin the LeRobot git commit and the model revision for an actual report. Download the selected checkpoint to a **local path** using Hugging Face's official CLI; inspect the checkpoint's config and its training metadata, including relative/absolute control mode. Loading model weights is an explicit action and will need network access.

## 3. Preview the run safely (no downloads; works on any Academy installation)

\`\`\`bash
python -m physical_ai_lab.external_vla_eval --suite libero_object --episodes 3
python -m physical_ai_lab.checkpoint_audit --profile libero
python -m physical_ai_lab.checkpoint_audit --profile academy
\`\`\`

The dry-run output is a proposed *argument list*, **not** evidence of inference. The Academy profile is expected to fail its shape audit.

## 4. Execute on the compatible evaluation host

Having selected a valid local directory containing \`config.json\` and compatible pretrained weights, and **verified the control mode from the dataset**:

\`\`\`bash
python -m physical_ai_lab.external_vla_eval \
  --checkpoint-dir /path/to/local/smolvla_libero \
  --suite libero_object \
  --episodes 3 \
  --seed 42 \
  --control-mode relative \
  --checkpoint-revision YOUR_PINNED_COMMIT \
  --out results/external_vla_smolvla \
  --execute
\`\`\`

**The command above uses \`relative\` only as a syntax example; do not run it without verifying that this is the checkpoint's actual control mode.** Use \`absolute\` if the source evidence requires it. Confirm all flags with the installed \`lerobot-eval --help\` first, because upstream CLIs evolve.

The Academy wrapper records:
- the precise argument list and local checkpoint path;
- declared revision, suite, seed, task episodes and control mode;
- local shape audit, process exit status and standard-output/error logs;
- an explicit \`task_success_measured=false\` until genuine evaluation artifacts have been inspected.

**A successful subprocess exit does not mean a manipulation task succeeded.** Collect LIBERO's per-task evaluation outputs, successful/failed episodes, videos and model inference latency separately.

## 5. Evaluate and explain rather than only running

For a quick smoke test use three episodes per task. For an interpretable comparison, repeat with at least 50 episodes per task and fixed held-out initial states. Include a reference controller or published baseline under the same suite and seeds when possible. Record failures instead of only successful videos.

**Knowledge checks**

1. Which of the seven predicted action elements corresponds to the gripper? Why can this not be inferred solely from tensor shape?
2. Why does the model's \`MEAN_STD\` normalisation require the checkpoint's processor?
3. What can a passing wrapper smoke test prove? What does it not prove?
4. What information would let another learner reproduce a 50-episode result?

## 6. Acceptance criteria

A genuine *verified pretrained VLA integration* requires all of: loaded actual checkpoint; correct real environment observations and preprocessing; recorded action semantics; nonempty simulator episode traces; task-level success measurements; independent held-out evaluation; benchmark report with checkpoint and code revisions. Until that happens the Academy correctly labels the feature **prepared, not validated**.
