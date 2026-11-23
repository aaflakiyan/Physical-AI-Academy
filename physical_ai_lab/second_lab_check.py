"""Single command to diagnose the actual Lab 02 inside the existing Docker image.

    docker compose exec academy python -m physical_ai_lab.second_lab_check

Checks real MuJoCo scene, clean/noisy target observations, full occlusion,
tracking truth metrics and the same stable CPU MuJoCo RGB renderer as Lab 01.
Failures are reported by stage; no fabricated experiment results.
"""
from __future__ import annotations

from io import BytesIO
import json
import math
from threading import RLock
import sys
import traceback


def evaluate() -> tuple[dict, bool]:
    results = {}
    valid = True

    def stage(name, operation):
        nonlocal valid
        print(f"Checking {name}...", file=sys.stderr, flush=True)
        try:
            result = operation()
            passed = bool(result.pop("passed", False))
            results[name] = {"status": "PASS" if passed else "FAIL", **result}
            valid = valid and passed
            print(f"  {results[name]['status']}", file=sys.stderr, flush=True)
        except Exception as exc:
            valid = False
            results[name] = {
                "status": "ERROR",
                "kind": type(exc).__name__,
                "detail": str(exc),
                "traceback": traceback.format_exc(limit=3).strip()
            }
            print(f"  ERROR: {exc}", file=sys.stderr, flush=True)

    def model_scene():
        import numpy as np
        from .ur10e_engine import UR10eLab
        lab = UR10eLab("02", seed=42)
        goal = lab.target
        body = lab.data.mocap_pos[lab.truth_mocap_id]
        site = lab.data.site_xpos[lab.target_site_id]
        return {
            "passed": bool(lab.truth_mocap_id >= 0
                           and lab.observation_mocap_id >= 0
                           and np.allclose(goal, body, atol=1e-6)
                           and np.allclose(site, goal, atol=1e-6)),
            "model": lab.model_variant,
            "robot_joints": len(lab.snapshot()["q_rad"]),
            "has_truth_mocap": lab.truth_mocap_id >= 0,
            "has_observation_mocap": lab.observation_mocap_id >= 0,
        }
    stage("01_real_ur10e_and_observation_scene", model_scene)
    if results["01_real_ur10e_and_observation_scene"]["status"] != "PASS":
        return results, False

    def trial(sigma, loss):
        from .ur10e_engine import UR10eLab
        lab = UR10eLab("02", seed=42)
        lab.configure(offsets_m=(0.07, 0, 0.04),
                      noise_m=sigma, occlusion=loss)
        lab.set_target_tracking(True)
        initial_command = lab.command_q.copy()
        for _ in range(3):
            lab.step(100)
        state = lab.snapshot()
        return state, float(max(abs(lab.command_q-initial_command)))

    def clean():
        state, _ = trial(0, 0)
        return {
            "passed": bool(state["observations_received"] > 0
                           and state["missed_observations"] == 0
                           and state["observation_rmse_m"] == 0
                           and state["tracking_mean_error_m"] is not None),
            "received": state["observations_received"],
            "observation_rmse_cm": (
                None if state["observation_rmse_m"] is None
                else round(state["observation_rmse_m"]*100, 3)
            ),
            "tracking_mean_error_cm": round(
                state["tracking_mean_error_m"]*100, 3
            ) if state["tracking_mean_error_m"] is not None else None
        }
    stage("02_clean_observations", clean)

    def noisy():
        state, _ = trial(0.03, 0)
        error = state["observation_rmse_m"]
        return {
            "passed": bool(error is not None and math.isfinite(error)
                           and error > 0.001
                           and state["observations_received"] > 0),
            "received": state["observations_received"],
            "observation_rmse_cm": None if error is None else round(error*100, 3),
            "tracking_mean_error_cm": (
                None if state["tracking_mean_error_m"] is None
                else round(state["tracking_mean_error_m"]*100, 3)
            )
        }
    stage("03_seeded_noisy_observations", noisy)

    def no_observation():
        state, change = trial(0.03, 1.0)
        return {
            "passed": bool(state["observation_count"] > 0
                           and state["observations_received"] == 0
                           and state["observation_rmse_m"] is None
                           and state["last_observation_xyz_m"] is None
                           and change < 1e-9),
            "attempts": state["observation_count"],
            "missed": state["missed_observations"],
            "new_joint_reference_change_rad": round(change, 7),
        }
    stage("04_full_dropout_holds_servo_reference", no_observation)

    def rgb():
        from PIL import Image
        import numpy as np
        from .ur10e_engine import UR10eLab
        from .ur10e_camera import render_camera_jpeg, close_renderers
        lab = UR10eLab("02", seed=42)
        payload = render_camera_jpeg(lab, RLock())
        img = np.asarray(Image.open(BytesIO(payload)).convert("RGB"))
        close_renderers()
        return {
            "passed": bool(img.shape == (360, 640, 3)
                           and float(img.std()) > 5),
            "size": [int(img.shape[1]), int(img.shape[0])],
            "pixel_variation": round(float(img.std()), 2),
        }
    stage("05_real_cpu_mujoco_rgb_camera", rgb)

    def image_perception():
        from .ur10e_engine import UR10eLab
        from .ur10e_camera import render_lab02_rgb_sensor, close_renderers
        from .rgb_perception import describe_real_image

        lab = UR10eLab("02", seed=42)
        try:
            rgb, camera_pos, camera_rot, fovy, truth, height, stamp = (
                render_lab02_rgb_sensor(lab, RLock())
            )
            report = describe_real_image(
                rgb, camera_pos, camera_rot, fovy, height, truth, stamp
            )
            detected = report["detection"]
            return {
                "passed": bool(detected is not None
                               and report["localisation_error_m"] is not None
                               and report["localisation_error_m"] < 0.4),
                "named_camera": report["camera_name"],
                "pixel_centroid": (
                    detected["centroid_uv_px"] if detected else None
                ),
                "segmented_pixel_count": (
                    detected["pixel_count"] if detected else 0
                ),
                "estimated_xyz_m": report["estimated_target_xyz_m"],
                "localisation_error_m": report["localisation_error_m"],
                "details": report["detail"],
            }
        finally:
            close_renderers()

    stage("06_fixed_rgb_camera_and_real_pixel_detection", image_perception)
    return results, valid


def main() -> int:
    outcomes, success = evaluate()
    print(json.dumps({
        "lab": "02", "all_passed": success,
        "results": outcomes,
        "note": (
            "All observed checks passed; open http://localhost:8000/lab02."
            if success else
            "Investigate the first FAIL or ERROR and run: "
            "docker compose logs --tail=100 academy"
        )
    }, indent=2))
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
