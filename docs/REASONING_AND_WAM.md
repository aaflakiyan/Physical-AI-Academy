# Reasoning VLAs and world-action foundation models — practical roadmap

**Status (19 November 2026):** The Academy now has a small fitted numerical world model in Lab 11, but **implements an auditable rule-based task planner in Lab 12 but does not run actual pretrained robot reasoning models or generative video/action world-action models**. This distinction matters.

## Actual models and official resources

| Type | Real model and source | First exercise | Status in this Academy |
| --- | --- | --- | --- |
| World-action | [DreamZero official code](https://github.com/dreamzero0/dreamzero), [DreamZero-DROID checkpoint](https://huggingface.co/GEAR-Dreams/DreamZero-DROID), [paper](https://arxiv.org/abs/2602.15922) | Document its image/video history, actions and inference setup | Linked, no inference |
| World-action / world model | [Cosmos Policy](https://github.com/NVlabs/cosmos-policy), [Cosmos Framework](https://github.com/NVIDIA/cosmos-framework) | Compare policy outputs and predicted visual future | Linked, no inference |
| Reasoning VLA | [G0.5 actual checkpoint](https://huggingface.co/OpenGalaxea/G05), [LeRobot guide](https://github.com/huggingface/lerobot/blob/main/docs/source/policy_g05_README.md), [paper](https://arxiv.org/abs/2608.11739) | Inspect reasoning/subtask tokens, action semantics and supported embodiment | Linked, no inference |
| Efficient reasoning | [Fast-ThinkAct project](https://jasper0314-huang.github.io/fast-thinkact/), [CVPR 2026 paper](https://openaccess.thecvf.com/content/CVPR2026/html/Huang_Fast-ThinkAct_Efficient_Vision-Language-Action_Reasoning_via_Verbalizable_Latent_Planning_CVPR_2026_paper.html) | Compare reasoning latency with action generation | Research link; model execution unverified |
| Robot policy foundation | [OpenPI](https://github.com/Physical-Intelligence/openpi) | Inspect policy server contract and actions | Linked, no inference |

## Concepts to understand in minimum time

1. **Reasoning:** identify the goal, ground objects, split it into subtasks, check preconditions and decide whether to act. Structured explanations are not proof that an LLM internally reasoned correctly.
2. **World modelling:** predict consequences conditional on the current state and action. Evaluate future prediction errors on held-out trajectories.
3. **World-action modelling:** jointly generate visual future content and actions, then assess action validity and task success in a compatible environment.
4. **Planning/control:** evaluate alternative future action sequences and execute only commands that pass the robot's validated action interface.

## What's next in the Academy

- **Lab 12 implemented:** [rule-based, inspectable goal/subtask planning](LESSON_12.md) with explicit preconditions and MuJoCo-verified postconditions; this is not a pretrained reasoning model.
- **Later pretrained reasoning model:** pick a checkpoint and robot matching real imagery/state/actions; run actual inference and benchmark task completion.
- **Later video-action model:** evaluate DreamZero/Cosmos Policy with matching observation modalities, model weights and simulator; report future-frame quality, action latency, task success and failures.

Do not label the course finished until these advanced integrations and the reproducible full-project learner journey are complete.
