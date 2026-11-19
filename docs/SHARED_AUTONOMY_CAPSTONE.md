# Shared-autonomy capstone — LLM/VLM task planning, human takeover and measured robot recovery

**Status:** a deterministic, hard-gated multi-agent task planner controls an actual MuJoCo 2-DOF arm. The same arm then passes into a bounded **human teleoperation** interval (including clutch and deadman) and returns to autonomous DLS control. This is an integrated measured simulator experiment, **not** a pretrained LLM/VLM or live XR headset session.

## Why this is an interesting final exercise

The key Physical AI challenge is not simply getting a language model to produce instructions. It is making **control authority explicit**, logging why control changes, measuring whether the robot truly reaches its target after intervention, and preventing unchecked model or XR commands from bypassing safety checks.

## Run the combined experiment

```bash
python -m pip install -e ".[dev]"
physical-ai-shared-autonomy --out results/shared_autonomy.json
python -m pytest -q tests/test_shared_autonomy.py tests/test_shared_autonomy_mujoco.py
```

Read the JSON. Each control step has its **mode** (`agent_autonomy`, `human_override` or `agent_recovery`), actual joint state, tip position, target error and operator permission state. The same `CameraReaching` instance remains active throughout: no resetting or copying prerecorded robot position between modes.

The fixture uses **synthetic teleop input** by default. To supply your own XR poses from Lab 15 use `--xr-input recording.json`. The typed pose schema, frame mapping, clutch reanchoring and speed limits must pass validation first.

## Investigate control authority

- In the first phase, the deterministic agent proposes a grounded target, a critic checks it, and a separate safety gate authorises bounded robot actions.
- During handover, operator Cartesian motion is applied only when deadman is active and clutch is released. This does not stop physics; it commands hold.
- During autonomous recovery, the controller works from **the actual post-teleoperation state**, not a simulated reset or invented target completion.
- Record errors immediately before handover, at handover end and after recovery. Experiment with different operator movements and check whether recovery still reaches the tolerance.

## Extension to real modern models

Run a real local **Qwen3-VL** or **Cosmos 3 Reasoner** through Lab 13's optional explicit provider endpoint; make it propose a goal only, not an unrestricted action. Connect actual XR controller data through [XRoboToolkit](https://xr-robotics.github.io/) or [Open-TeleVision](https://github.com/OpenTeleVision/TeleVision). For future-video action reasoning, follow [NVIDIA Cosmos 3](https://github.com/NVIDIA/cosmos) on suitable GPU hardware and compare predictions with held-out simulator recordings.

**The complete pretrained-model + native headset integration remains unverified.** The capstone establishes the physically meaningful authority handover and measurable evidence to build it honestly.
