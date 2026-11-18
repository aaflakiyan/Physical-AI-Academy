# Pretrained VLA milestone — selected model, embodiment and evaluation

**Selection:** `lerobot/smolvla_libero` on the LeRobot LIBERO simulated manipulation benchmark. This is the first **real checkpoint** candidate; it is not yet demonstrated by this Academy's CI. See the [official model](https://huggingface.co/lerobot/smolvla_libero), [checkpoint config](https://huggingface.co/lerobot/smolvla_libero/blob/main/config.json), [LIBERO guide](https://huggingface.co/docs/lerobot/libero) and [SmolVLA guide](https://huggingface.co/docs/lerobot/smolvla).

## Why this pairing

LIBERO offers an established camera-conditioned manipulation environment and a LeRobot-supported evaluation interface. The selected checkpoint declares **8-dimensional state**, **two camera tensors (3×256×256)**, **7-dimensional actions**, action chunk 50, and mean/std normalisation for states/actions. The task environment uses robot end-effector position/orientation and gripper state, not the Academy's shoulder/elbow setpoints. LIBERO requires **Linux**, graphics/EGL support and heavier model dependencies; do not run it in the existing six-platform CPU CI.

The Academy's Lab 10 (`academy_planar_2dof_v1`) has **2 joint states, one optional RGB camera and 2 absolute joint positions in radians**. Its actuator meaning is incompatible. **A successful tensor reshape, image resize or checkpoint load does not resolve this mismatch.** Keep Lab 10 as the safety-contract teaching example; use LIBERO as the checkpoint's first evaluation embodiment.

## Verified published configuration versus still unverified semantics

| Item | Published checkpoint | Academy requirement |
|---|---|---|
| Model | `lerobot/smolvla_libero` | Record exact pinned revision before benchmarking |
| Input state | `observation.state`, shape [8] | Match environment proprioception and normalisation |
| Images | `observation.images.camera1/camera2`, each [3,256,256] | Confirm environment keys/preprocessing and pixel range |
| Action | `action`, shape [7] | Verify end-effector and gripper conventions, ordering, units, relative/absolute mode |
| Action horizon | `chunk_size=50`, `n_action_steps=50` | Verify execution horizon and latency |
| Normalisation | STATE/ACTION `MEAN_STD` | Use the checkpoint's own processor/statistics |
| Dataset | LIBERO-compatible LeRobot data; see published model metadata | Preserve training/evaluation separation |
| Execution | Not yet tested in the Academy | Run a real checkpoint through LeRobot LIBERO and save artifacts |

These values describe model metadata, not proof of operational compatibility. The checkpoint's published config alone does **not** establish the environment's control mode, preprocessing, revision pin, inference speed or success rate.

## Step-by-step first model evaluation (Linux with GPU and MuJoCo rendering)

The official LeRobot documentation is the authority for installation and CLI flags; versions change. In a **separate** virtual environment from the lightweight Academy package:

```bash
git clone https://github.com/huggingface/lerobot.git
cd lerobot
python -m pip install -e ".[smolvla,libero]"
export MUJOCO_GL=egl
lerobot-eval \
  --policy.path=lerobot/smolvla_libero \
  --env.type=libero \
  --env.task=libero_object \
  --eval.batch_size=1 \
  --eval.n_episodes=3 \
  --env.max_parallel_tasks=1
```

Use this as an initial **smoke experiment**, not a scientifically sufficient success estimate. Confirm the command against the installed LeRobot version's `lerobot-eval --help`. Repeat with a pinned git commit, checkpoint revision and at least 50 test episodes per suite before reporting comparative success. The official guide allows `--env.control_mode=relative` or `absolute`; **do not guess** which mode this checkpoint was trained for. Confirm it from checkpoint/dataset metadata first.

Capture: GPU, CPU, OS, LeRobot version, simulator version, checkpoint SHA, action frame and normalisation, camera mapping, action step rate, seeds, episode count, task names, success count, failures, latency, errors, and logs. Log a scripted or published task baseline where reproducible.

## Fast comprehension exercise

1. Draw the entire path: two RGB camera frames + 8D robot state + language instruction → SmolVLA → 50×7 action chunk → validated execution → new observation.
2. Explain why a Lab 10 **2D absolute joint command** cannot be built by taking the first two coordinates of the LIBERO policy's **7D manipulation command**.
3. Compare the environment's relative versus absolute control semantics, with a concrete failed-action example.
4. Run the offline compatibility inspector (below) and explain why a schema-compatible verdict does not certify action semantics.

## Offline compatibility audit (no weights downloaded)

```bash
python -m physical_ai_lab.checkpoint_audit --profile libero
python -m physical_ai_lab.checkpoint_audit --profile academy
python -m pytest -q tests/test_checkpoint_audit.py
```

The first report verifies metadata dimensions against a *declared* LIBERO-shaped profile; it deliberately reports `execution_verified=false`. The second rejects the Academy's 2-DOF model shape. The auditable, version-pinned checkpoint/model run is the next engineering gate.
