# Connecting actual VLA models: a realistic integration pathway

**Lab 08 is an action-contract teaching baseline.** A real VLA inference session must be created separately and matched to a robot's embodiment and observation/action conventions. The Academy deliberately does **not** claim one-click inference of SmolVLA, OpenVLA, π, or GR00T on the included 1-DOF rail model.

## Before writing adapters, record these facts

| Field | What must be verified |
|---|---|
| Model and version | Exact checkpoint and code release; licence and hardware needs |
| Embodiment | Robot type and joint/gripper ordering used during training |
| Observation | Which RGB cameras, resolutions, timestamps, proprioception and language prompt are expected |
| Action semantics | Joint/Cartesian coordinates; units; relative/absolute; gripper representation |
| Normalisation | Dataset-specific mean/std, quantile normalisers or action bins; unnormalise before robot-level checks |
| Clock | Inference frequency, horizon, interpolation, resampling and latency |
| Safety | Joint/workspace limits, contact constraints, timeouts, emergency stop, simulation trials |
| Evidence | Test seeds, outcome thresholds, versioned metrics, failure cases, model identifiers |

## Adapter boundary: the only required JSON response

Lab 08's client POSTs a [documented observation](LESSON_08.md) to `http://127.0.0.1:8765/predict`, and expects an [action chunk](LESSON_08.md) back. The sample server is in [`examples/lab08_policy_server.py`](../examples/lab08_policy_server.py). An externally generated action is admitted **only** if it truly means an action on this one-axis carriage. There is no generic conversion from multi-joint VLA actions into that command.

### Workflow for a real pretrained model

1. Install the model framework **using its official instructions in a separate environment** and run a known supported evaluation task first. Confirm the checkpoint can load and produce outputs on a supported embodiment.
2. Inspect the checkpoint's **input and output schemas**. Record camera names, state ordering, task prompt format, action rates and normalisation. Do not guess missing metadata.
3. Add a **robot-specific observation encoder**. For example, a camera-trained policy needs actual image arrays, not the Lab 08 rail's privileged position scalar.
4. Add a **robot-specific action decoder**. Explicitly undo normalisation and perform verified frame transforms, check gripper conventions and reject unsupported commands.
5. Have the adapter return Lab 08's schema **only if the resulting action genuinely matches the rail's allowed command space**. Otherwise build a new actuator schema and tests for the intended robot.
6. Run offline action-shape/rate/units checks, then scripted simulator tests, then held-out model benchmarks. Keep real hardware disconnected until a separate hardware approval/test process.

## Which external project to begin with?

| Model ecosystem | Authoritative guide | Integration note |
|---|---|---|
| **Hugging Face LeRobot / SmolVLA** | [SmolVLA docs](https://huggingface.co/docs/lerobot/main/smolvla), [LeRobot overview](https://huggingface.co/docs/lerobot/index) | Best first practical option for learners who want to inspect dataset, policy and action handling; check the supported robot and dataset |
| **OpenVLA** | [OpenVLA repository](https://github.com/openvla/openvla) | Follow its inference and action unnormalisation examples; do not assume the predicted action dimensions suit the rail |
| **Physical Intelligence π** | [OpenPI](https://github.com/Physical-Intelligence/openpi), [remote policy inference](https://github.com/Physical-Intelligence/openpi/blob/main/docs/remote_inference.md) | The upstream server has a separate API. Put a translation wrapper around it rather than treating its native output as this JSON schema |
| **NVIDIA GR00T** | [Isaac-GR00T](https://github.com/NVIDIA/Isaac-GR00T), [Policy API](https://github.com/NVIDIA/Isaac-GR00T/blob/main/getting_started/policy.md) | Requires embodiment-specific preprocessing/action metadata and substantial separate dependencies |

**Do not advertise a universal adapter until one concrete checkpoint + real simulator embodiment + held-out tests have passed.** The Academy is currently an instructional compatibility *contract*, not a catalogue of supported pretrained VLA checkpoints.
