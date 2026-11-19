# Physical AI Academy — hands-on guide to actual robot AI models

**Goal:** Get the highest learning value per hour. Every model below links to its actual checkpoint or official implementation, installation guide and example data. This does not mean the Academy has run its pretrained weights.

![Why an actual VLA model must match observations and robot action semantics](../physical_ai_lab/web/action-contract.svg)

## First 30 minutes, without a GPU

1. Start the Academy: `python -m pip install -e ".[dev]"`, then `python -m uvicorn physical_ai_lab.app:app --port 8000`.
2. Open `/models` and select **SmolVLA LIBERO**. Open the real [checkpoint](https://huggingface.co/lerobot/smolvla_libero) and [LIBERO dataset](https://huggingface.co/datasets/lerobot/libero).
3. Run `python -m physical_ai_lab.checkpoint_audit --profile libero`. The structural check should succeed but `execution_verified` must remain false.
4. Run `physical-ai-embodiment --out results/lab10.json`. This is a **real MuJoCo 2-joint reference controller**, not pretrained VLA inference.
5. Run `physical-ai-external-vla --suite libero_object --episodes 3` to inspect the external evaluation dry-run without downloading weights.
6. Write down the two camera keys, 8D state, 7D action, action horizon and model normalisation. Explain why this model cannot issue the 2-joint Lab 10 action.

## First real SmolVLA inference on Linux with a compatible GPU

Official sources: [LeRobot](https://github.com/huggingface/lerobot), [LIBERO guide](https://huggingface.co/docs/lerobot/libero), [SmolVLA guide](https://huggingface.co/docs/lerobot/smolvla), [SmolVLA LIBERO weights](https://huggingface.co/lerobot/smolvla_libero).

Use a separate Python environment and pin the exact LeRobot git revision and checkpoint SHA. The current official LIBERO instructions use Linux and `MUJOCO_GL=egl` on headless systems:

```bash
git clone https://github.com/huggingface/lerobot.git
cd lerobot
python -m pip install -e ".[smolvla,libero]"
export MUJOCO_GL=egl
lerobot-eval --help
```

With a downloaded checkpoint, the official single-suite evaluation form is:

```bash
lerobot-eval --policy.path=/path/to/checkpoint --env.type=libero --env.task=libero_object --eval.batch_size=1 --eval.n_episodes=3
```

Confirm `--env.control_mode=relative` versus `absolute` against this checkpoint's training conventions **before execution**. Do not choose a mode by guessing. Check actual command options against the installed version's help. The Academy's optional wrapper is documented at [EXTERNAL_VLA_EXPERIMENT.md](EXTERNAL_VLA_EXPERIMENT.md).

**Evidence of completion:** actual checkpoint revision; task ID; episode seeds; per-task successes/failures; simulator/LeRobot versions; processor and normalisation; action control mode; camera mapping; latency; and raw task evaluation logs. A clean subprocess exit alone proves none of the task-success claims.

## Compare the main model families

| Model / implementation | Official source | Focused practical exercise |
| --- | --- | --- |
| [SmolVLA LIBERO checkpoint](https://huggingface.co/lerobot/smolvla_libero) | [LeRobot LIBERO](https://huggingface.co/docs/lerobot/libero) | Audit and then evaluate one compatible suite |
| [SmolVLA base](https://huggingface.co/lerobot/smolvla_base) | [Fine-tuning guide](https://huggingface.co/docs/lerobot/smolvla) | Inspect sample [SO100 dataset](https://huggingface.co/datasets/lerobot/svla_so100_pickplace) and map camera fields |
| [ACT](https://huggingface.co/docs/lerobot/act) | [LeRobot code](https://github.com/huggingface/lerobot) | Check chunked actions and held-out closed-loop success |
| [OpenVLA checkpoint](https://huggingface.co/openvla/openvla-7b) | [Official source](https://github.com/openvla/openvla) | Study action token decoding and normalisation |
| [OpenPI π policies](https://github.com/Physical-Intelligence/openpi) | [Remote inference](https://github.com/Physical-Intelligence/openpi/blob/main/docs/remote_inference.md) | Document policy-server observation/action schema |
| [NVIDIA GR00T](https://github.com/NVIDIA/Isaac-GR00T) | [Embodiment guide](https://github.com/NVIDIA/Isaac-GR00T/blob/main/getting_started/finetune_new_embodiment.md) | Examine state and action preprocessors |

## A reliable workflow for every model

**Read 5 min → inspect I/O 5 min → run baseline → modify one factor → collect held-out evidence → explain failures.** Separate the demonstrator, externally trained weights, and verified execution. If a checkpoint/model URL no longer exists, flag it rather than silently substituting one.

## Troubleshooting

- **Feature mismatch:** inspect actual image keys, tensor ordering, state/action dimensions and processor.
- **Wrong movements:** inspect absolute versus relative action mode, axis ordering, gripper convention, normalisation and control rate.
- **No render context:** inspect Linux EGL/graphics driver settings and full versus headless MuJoCo dependencies.
- **Good offline loss, poor task success:** compare closed-loop rollouts, held-out randomisation, observation distribution and delay.
- **Exit code zero, no performance:** read task-level artifacts and episode success, not shell status.

## Final assessment

Without notes: explain (1) the difference between a checkpoint and compatible policy; (2) why state, camera and action semantics matter; and (3) what reproducible evaluation must contain. Then answer the questions at `/practice`.