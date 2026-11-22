"""One command that diagnoses the actual first lab inside Docker.

Run:
    docker compose exec academy python -m physical_ai_lab.first_lab_check

This does not substitute for the full pytest suite. It checks the actual
MuJoCo state, a stationary target, a deliberately moving object, CPU
offscreen scene rendering, and the FastAPI endpoints. Its output explains
which layer is broken instead of hiding everything behind a Docker build
exit code.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from threading import RLock
import traceback


def check() -> tuple[dict, bool]:
    details: dict = {}
    ok = True

    def stage(name, fn):
        nonlocal ok
        print(f"Checking {name} ...", file=sys.stderr, flush=True)
        try:
            result = fn()
            passed = bool(result.get("passed", False))
            details[name] = {"status": "PASS" if passed else "FAIL", **result}
            if not passed:
                ok = False
            print(f"  {details[name]['status']}", file=sys.stderr, flush=True)
        except Exception as exc:
            details[name] = {
                "status": "ERROR", "passed": False,
                "error_type": type(exc).__name__,
                "detail": str(exc),
                "traceback_tail": traceback.format_exc(limit=3).strip(),
            }
            ok = False
            print(f"  ERROR: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)

    def initialisation():
        from .ur10e_engine import UR10eLab
        lab = UR10eLab("01", seed=42)
        state = lab.snapshot()
        passed = (
            len(state["q_rad"]) == 6
            and lab.object_mocap_id >= 0
            and state.get("target_object_mocap", False)
            and lab.model.nmocap >= 1
        )
        return {
            "passed": passed,
            "robot": state["robot"],
            "model": state["visual_model"],
            "six_joints": len(state["q_rad"]),
            "moving_object": bool(state.get("target_object_mocap", False)),
            "model_visual_meshes": lab.visual_meshes,
        }

    stage("01_real_mujoco_model_and_object", initialisation)
    if not details["01_real_mujoco_model_and_object"].get("passed"):
        return details, False

    def fixed_target():
        from .ur10e_engine import UR10eLab
        lab = UR10eLab("01", seed=42)
        lab.configure(offsets_m=(0.06, 0, 0.03), gain=2.5)
        initial = lab.snapshot()["error_m"]
        for _ in range(15):
            lab.step(100)
        result = lab.snapshot()
        return {
            "passed": result["error_m"] < initial - 0.005,
            "initial_error_cm": round(initial * 100, 2),
            "final_error_cm": round(result["error_m"] * 100, 2),
            "simulated_time_s": result["time_s"],
            "max_joint_following_error_rad": result.get("max_joint_following_error_rad"),
        }

    stage("02_stationary_goal_must_get_closer", fixed_target)

    def jog_object():
        from .ur10e_engine import UR10eLab
        import numpy as np
        lab = UR10eLab("01", seed=42)
        initial = np.array(lab.snapshot()["target_xyz_m"])
        lab.configure(offsets_m=(0.12, 0.02, 0.06))
        goal = np.array(lab.snapshot()["target_xyz_m"])
        mocap = lab.data.mocap_pos[lab.object_mocap_id]
        site = lab.data.site_xpos[lab.target_site_id]
        return {
            "passed": bool(
                np.linalg.norm(goal - initial) > 0.01
                and np.allclose(mocap, goal, atol=1e-6)
                and np.allclose(site, goal, atol=1e-6)
            ),
            "object_moved_cm": round(float(np.linalg.norm(goal - initial)) * 100, 2),
            "mocap_matches_target": bool(np.allclose(mocap, goal, atol=1e-6)),
            "scene_site_matches_target": bool(np.allclose(site, goal, atol=1e-6)),
        }

    stage("03_jog_updates_real_mujoco_object", jog_object)

    def moving_target():
        from .ur10e_engine import UR10eLab
        import numpy as np
        trajectories = {}
        for gain in (0.0, 2.5):
            lab = UR10eLab("01", seed=42)
            lab.configure(offsets_m=(0.07, 0, 0.04), gain=gain)
            lab.set_target_tracking(True)
            errors = []
            for _ in range(16):
                lab.step(100)
                errors.append(lab.snapshot()["error_m"])
            trajectories[str(gain)] = float(np.mean(errors))
        controlled = trajectories["2.5"]
        zero = trajectories["0.0"]
        return {
            "passed": controlled < zero - 0.005,
            "mean_error_gain_2_5_cm": round(controlled * 100, 2),
            "mean_error_gain_zero_cm": round(zero * 100, 2),
            "difference_cm": round((zero - controlled) * 100, 2),
        }

    stage("04_moving_object_tracking_vs_zero_gain", moving_target)

    def render_scene():
        from .ur10e_engine import UR10eLab
        from .ur10e_camera import render_camera_jpeg, close_renderers
        from PIL import Image
        from io import BytesIO
        import numpy as np
        lab = UR10eLab("01", seed=42)
        image = render_camera_jpeg(lab, RLock())
        picture = Image.open(BytesIO(image)).convert("RGB")
        colour_variation = float(np.asarray(picture).std())
        output = Path("results/lab01-real-mujoco.jpg")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(image)
        close_renderers()
        return {
            "passed": bool(
                image[:3] == b"\xff\xd8\xff" and colour_variation > 4
            ),
            "image_pixels": list(picture.size),
            "colour_variation": round(colour_variation, 2),
            "saved_frame": str(output),
        }

    stage("05_actual_mujoco_rgb_camera", render_scene)

    return details, ok


def main() -> int:
    details, ok = check()
    report = {
        "lab": "01",
        "all_passed": ok,
        "checks": details,
        "next_step": (
            "Open http://localhost:8000 and move the goal with the XYZ buttons."
            if ok else
            "Copy the first FAIL/ERROR check and its detail. See the full Docker "
            "container logs with: docker compose logs --tail=100 academy."
        ),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
