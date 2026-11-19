# Advanced studio — NVIDIA Cosmos, physical reasoning and world-action models

This is an **advanced integration track**, not an Academy model inference success claim. Its purpose is to make the official Cosmos options understandable, with precise links and honest compute requirements.

## Which model for which physical AI job?

| Actual official family | Role in a robotic workflow | Integrate after |
| --- | --- | --- |
| [Cosmos 3](https://github.com/NVIDIA/cosmos) | Unified omnimodal reasoning, world simulation and action-related generation; follow its current Cookbook/Framework recipes | Labs 13 and 15 |
| [Cosmos 3 Framework](https://github.com/NVIDIA/cosmos-framework) | Run official training and inference; use approved documented checkpoints and the platform-specific dependencies | Cosmos prerequisites |
| [Cosmos Reason2](https://github.com/nvidia-cosmos/cosmos-reason2) | Video/image physical-scene reasoning and action proposals, not direct unguarded joint control | Lab 13 |
| [Cosmos Predict2.5](https://github.com/nvidia-cosmos/cosmos-predict2.5) | Future-frame world generation, not equivalent to the Academy's 1D numerical MPC | Lab 11 |
| [Cosmos Transfer2.5](https://github.com/nvidia-cosmos/cosmos-transfer2.5) | Spatially controlled video generation and domain variation | Labs 02, 10 and 15 |
| [Cosmos Policy](https://github.com/NVlabs/cosmos-policy) | Video-model post-training for action prediction and planning on compatible datasets/robots | Labs 06, 09 and 10 |

**Start with Cosmos 3 for new research** rather than treating Cosmos 2.5 as the latest model. Keep Reason2, Predict2.5 and Cosmos Policy as carefully distinguished research paths. Some variants require substantial GPU memory, access to model weights and a supported software stack; read the exact official model card and licence before attempting weights.

## A practical integration pattern

1. Run the **Lab 13 planner/critic/safety/MuJoCo demo** without weights.
2. Start an actual supported Cosmos Reasoner server by following the [official Cosmos 3 reasoner cookbook](https://github.com/NVIDIA/cosmos/blob/main/cookbooks/cosmos3/reasoner/README.md). Do not treat a prepared command as a running model.
3. For a provider exposing a compatible chat-completions endpoint, invoke Lab 13 with `--source external --endpoint <https://.../v1/chat/completions> --model <ACTUAL_MODEL_ID>`. Record actual model identity, checkpoint revision and endpoint version in your experiment notes. The Academy JSON reports the requested model identifier, but it cannot independently attest the server loaded those weights.
4. If the model can accept image parts, supply an actual image in Lab 13's `--image` option. Validate the proposed target and robot-action contract; external text/image reasoning does not automatically establish correct spatial grounding.
5. For **video world prediction**, use the native [Cosmos Framework inference instructions](https://github.com/NVIDIA/cosmos-framework/blob/main/docs/inference.md) and its official checkpoint. Save input/video/model revision/compute evidence. Compare predicted futures against real held-out video only after a real inference run.
6. For **Cosmos Policy**, use the actual [Cosmos Policy training/inference code](https://github.com/NVlabs/cosmos-policy) with the supported robot/dataset and record task success, failure, latency, checkpoint revision and baselines. Its published training configurations can require multi-GPU resources and are not suitable for pretending a CPU-only tutorial has executed them.

## What the Academy must still implement

A genuinely tested external Cosmos 3 model invocation, visual grounding metrics, future-video prediction and a matched policy-to-robot embodiment are **not yet verified**. CUDA-dependent jobs should run as separate optional workflows, not fake a lightweight CI pass. The Academy's numerical world model and its symbolic agents are educational stepping stones, not replacements for pretrained Cosmos weights.

## Other relevant new models

- [Qwen3-VL](https://github.com/QwenLM/Qwen3-VL): general vision-language spatial perception
- [Qwen-VLA](https://github.com/QwenLM/Qwen-VLA): robot VLA policy pathway
- [LeRobot](https://github.com/huggingface/lerobot): dataset, training and policy evaluation stack
- [Qwen-RobotNav](https://github.com/QwenLM/Qwen-RobotNav): newer navigation perception and planning research
- [Open-TeleVision](https://github.com/OpenTeleVision/TeleVision): XR human intervention and data collection

## Suggested capstone

A human issues a task through a grounded LLM/VLM planner. An agent committee checks tools and action limits. A human takes control through an XR/teleop interface whenever uncertainty is high. A world model predicts possible outcomes only after inference is supported. A verifier measures the final simulated state and records negative controls. This entire combination is a **target architecture**, not an Academy capability already proven end to end.
