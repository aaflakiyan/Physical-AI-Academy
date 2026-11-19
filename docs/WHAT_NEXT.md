# Physical AI Academy — start here

The first twelve labs establish the physical/numerical foundations. The final three active labs now concentrate on **intelligent orchestration and human control**, rather than repeating industrial conveyor tasks.

## Open any lesson directly

[01](LESSON_01.md) · [02](LESSON_02.md) · [03](LESSON_03.md) · [04](LESSON_04.md) · [05](LESSON_05.md) · [06](LESSON_06.md) · [07](LESSON_07.md) · [08](LESSON_08.md) · [09](LESSON_09.md) · [10](LESSON_10.md) · [11](LESSON_11.md) · [12](LESSON_12.md) · [13](LESSON_13.md) · [14](LESSON_14.md) · [15](LESSON_15.md)

## Core lab journey

| Labs | Learn | Status |
| --- | --- | --- |
| [01](LESSON_01.md)–[03](LESSON_03.md) | Feedback, image geometry and obstacle avoidance | Educational simulator implementations |
| [04](LESSON_04.md)–[06](LESSON_06.md) | Imitation, grasp contact, time-aligned data | Educational simulator implementations |
| [07](LESSON_07.md)–[10](LESSON_10.md) | Reinforcement learning, safe policy gateway and robot embodiment | Q-learning and actual MuJoCo, not pretrained VLA |
| [11](LESSON_11.md) | Numerical world model plus MPC | Real MuJoCo state-based benchmark; no video generation |
| [12](LESSON_12.md) | Symbolic task reasoning | Rule baseline with MuJoCo verification; no pretrained LLM |
| [13](LESSON_13.md) | Multi-agent LLM/VLM robotics | Deterministic four-role baseline; optional actual model endpoint |
| [14](LESSON_14.md) | Teleoperation and shared control foundations | Bounded human-control trace to MuJoCo; no physical haptics |
| [15](LESSON_15.md) | XR/VR pose retargeting | Recorded-pose adapter to MuJoCo; no native headset yet |

See [the 15-lab poster](../physical_ai_lab/web/academy-roadmap.svg) and [the Visual Atlas](../physical_ai_lab/web/visuals.html).

## Advanced model path

[Cosmos 3](COSMOS_AND_MODERN_MODELS.md) for recent physical reasoning/video-action pathways; [Qwen3-VL](https://github.com/QwenLM/Qwen3-VL) for visual grounding; [Qwen-VLA](https://github.com/QwenLM/Qwen-VLA), [LeRobot](https://github.com/huggingface/lerobot) and [Cosmos Policy](https://github.com/NVlabs/cosmos-policy) for actual robot policies and data. These are official external resources, **not in-Academy verified pretrained inference**.

## Optional archival topics

The original moving-target tracking, free-body conveyor contact transfer and renderer-dependent camera-guided pickup remain in [archived industry lessons](archive/LEGACY_LESSON_13.md), [contact transfer](archive/LEGACY_LESSON_14.md) and [actual RGB](archive/LEGACY_LESSON_15.md). They are **not required** for the new core sequence.

## Next milestones

1. Validate the new MuJoCo agentic/teleop/XR tests with actual successful CI.
2. Evaluate a real model through the Lab 13 endpoint, including VLM image grounding and adversarial/incorrect commands.
3. Connect an actual XR/OpenXR device and verify latency and command timing.
4. Build an integrated shared-autonomy capstone in which human override and agent autonomy are both measured.
5. Evaluate Cosmos 3 / Cosmos Policy or another actual world-action policy in its required compute/embodiment environment; log outcomes and compute costs.
