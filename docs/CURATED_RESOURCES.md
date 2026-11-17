# Curated learning resources — verified source links (November 2026)

Prioritises original project documentation and teaching materials. Use the linked project version relevant to your installed environment; online APIs change. These are *external readings*, not features implemented in the Academy.

| Learn this | Best starting material | Why use it | Academy application |
|---|---|---|---|
| Robot simulation | [MuJoCo docs — Python](https://mujoco.readthedocs.io/en/stable/python.html) | Official Python simulator bindings | Labs 01, 03, 05, 07, 08 |
| Interactive physics modelling | [MuJoCo Python tutorial notebook](https://colab.research.google.com/github/google-deepmind/mujoco/blob/main/python/tutorial.ipynb) | Official runnable notebook; loads models and steps physics | Inspect MJCF and contact states |
| Complete ML-to-robot orientation | [Hugging Face Robotics Course](https://huggingface.co/learn/robotics-course/unit0/1) | Structured public robotics lessons | Read alongside all Academy labs |
| Robot learning essentials | [Hugging Face — Introduction to Robot Learning](https://huggingface.co/learn/robotics-course/unit1/1) | Dataset and policy learning foundations | Labs 04, 06, 07 |
| Practical robot-learning tooling | [LeRobot documentation](https://huggingface.co/docs/lerobot/index) | Official dataset, model and hardware workflows | Transition after Lab 06 |
| Lightweight actual VLA | [SmolVLA documentation](https://huggingface.co/docs/lerobot/main/smolvla) | Official model/preprocessing, training and inference documentation | Lab 08 external-model pathway |
| Datasets | [LeRobot dataset tools](https://huggingface.co/docs/lerobot/using_dataset_tools) | Inspect, evaluate and change datasets | Lab 06 extension |
| Open manipulation VLA | [OpenVLA project](https://github.com/openvla/openvla) | Official model code and fine-tuning examples | Lab 08 model comparison |
| π policies | [Physical Intelligence openpi](https://github.com/Physical-Intelligence/openpi) and [remote inference docs](https://github.com/Physical-Intelligence/openpi/blob/main/docs/remote_inference.md) | Official policy-server and client setup | Lab 08 optional provider |
| Foundation robots, multi-embodiment | [NVIDIA Isaac GR00T](https://github.com/NVIDIA/Isaac-GR00T) and [policy API](https://github.com/NVIDIA/Isaac-GR00T/blob/main/getting_started/policy.md) | Official policy and embodiment guidance | Advanced optional pathway |
| Hardware and data collection | [LeRobot real-world guide](https://huggingface.co/docs/lerobot/main/getting_started_real_world_robot) | Official capture and replay instructions | After simulator mastery; hardware safety first |

## Read in this order rather than opening everything

1. **Beginners:** MuJoCo Python notebook → Hugging Face course Units 0–1 → Academy Labs 01–03.
2. **Already know controls:** Academy Labs 04–07 → LeRobot datasets → SmolVLA model documentation.
3. **Working on VLA integrations:** Academy Lab 08 action-contract lesson → official model repository matching your chosen checkpoint → implement an embodiment-specific encoder/decoder → test in a representative simulator.

## Distinguish model capabilities

- **SmolVLA:** a real lightweight robot VLA via the LeRobot ecosystem, requiring compatible observations, policy files and robot action mapping.
- **OpenVLA:** a trained open-source robot action policy; checkpoint and action decoding must match the intended embodiment/task.
- **OpenPI / π:** official remotely served policy interfaces exist; their observation and output schemas are *not automatically identical* to the Academy schema.
- **Isaac GR00T:** a robot foundation model stack with embodiment/data requirements; it is not installed as part of `pip install -e .` in this repository.

These projects are not interchangeable by changing one model string. Check licence terms, dependencies, GPU memory, image formats, preprocessing/normalisation, robot type, frame conventions and action sampling rate. **This Academy does not ship or redistribute external model weights.**
