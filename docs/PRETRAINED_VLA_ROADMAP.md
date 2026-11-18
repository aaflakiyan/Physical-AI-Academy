# Pretrained VLA integration — compatibility gates

The Academy **does not yet run a pretrained VLA checkpoint**. Lab 09 proves that a real *trained* policy can pass through an independent HTTP inference service and strict MuJoCo action validation.

## Choose the model-compatible embodiment first

Do not route multi-axis SmolVLA, OpenVLA, π-model or GR00T outputs into the Academy's one-axis rail. Its observation space, camera availability and actuator meanings do not match typical pretrained checkpoints. Instead, select a robot and simulator supported by the checkpoint and dataset.

## Evidence needed to mark a model integration as complete

1. Exact pretrained checkpoint ID, revision, licence and hardware requirements.
2. Matching robot links and joint order, limit and gripper semantics.
3. Matching image keys, number of cameras, state vector and instruction encoding.
4. Correct dataset-specific normalisation and inverse action mapping.
5. Explicit action frames, units, limits, chunk duration and control rate.
6. Verified inference on unseen observations, with latency and failure handling.
7. Real simulator task results, task success definitions, seeds and a baseline.

Read the official [LeRobot / SmolVLA documentation](https://huggingface.co/docs/lerobot/smolvla), [OpenVLA repository](https://github.com/openvla/openvla) and [Physical Intelligence openpi](https://github.com/Physical-Intelligence/openpi). Model APIs and inference formats change; use their current version-specific guides.

No pretrained weights or inference results are bundled or claimed.
## Selected first real checkpoint target

The first candidate is **`lerobot/smolvla_libero` with the LeRobot LIBERO simulation benchmark**, rather than reshaping its 7D actions into the Academy's two-joint arm. See [the selection, compatibility audit and evaluation protocol](PRETRAINED_VLA_SELECTION.md). Checkpoint metadata inspection is implemented; the Academy has **not** downloaded weights or run pretrained inference.
