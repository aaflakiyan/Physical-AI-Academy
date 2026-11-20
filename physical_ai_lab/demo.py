"""Run the first three MuJoCo arm scenes with their existing controllers.

The headless route does not require OpenGL, a display, an NVIDIA GPU or Studio.
The optional 3D viewer displays the SAME MuJoCo model and data that are stepped.
"""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import time

SCENES = {
    "reach": ("01 · Feedback reaching", "planar_arm.xml", "physical-ai-lab"),
    "vision": ("02 · Synthetic RGB observations and reaching", "planar_arm.xml", "physical-ai-vision"),
    "plan": ("03 · Collision-checked joint-space planning", "planar_obstacle_arm.xml", "physical-ai-planning"),
}


def make_lab(scene: str):
    """Use the *existing* lab classes so the demonstration cannot drift."""
    if scene == "reach":
        from .engine import ReachingLab
        return ReachingLab(seed=42)
    if scene == "vision":
        from .vision_engine import VisionReachingLab
        return VisionReachingLab(seed=42)
    if scene == "plan":
        from .planning_engine import PlanningLab
        robot = PlanningLab(seed=42)
        result = robot.create_plan("astar")
        if not result["planning"].get("success", False):
            raise RuntimeError("No collision-free path found for the planned scene")
        return robot
    raise ValueError(f"Unsupported scene: {scene}")


def run_demo(scene: str, steps: int, *, viewer: bool = False) -> dict:
    """Advance actual physics and collect observable outcomes, never fixture results."""
    if scene not in SCENES or not isinstance(steps, int) or not 1 <= steps <= 20000:
        raise ValueError("Choose reach, vision or plan and 1–20000 physics steps")
    lab = make_lab(scene)
    initial = lab.snapshot()
    if viewer:
        try:
            from mujoco import viewer as mujoco_viewer
            context = mujoco_viewer.launch_passive(lab.model, lab.data)
        except (ImportError, OSError, RuntimeError) as exc:
            raise RuntimeError(
                'The optional 3D viewer could not start. Install python -m pip install -e ".[render]" '
                'and use a desktop with graphics. On macOS run mjpython -m physical_ai_lab.demo '
                '--scene reach --viewer. Headless runs do not need a viewer.'
            ) from exc
    else:
        context = nullcontext(None)
    with context as window:
        remaining = steps
        while remaining:
            count = min(10, remaining)
            lab.step(count)
            if window is not None:
                window.sync()
                time.sleep(float(lab.model.opt.timestep) * count)
            remaining -= count
    state = lab.snapshot()
    result = {
        "engine": "MuJoCo (actual physics steps)",
        "scene": scene,
        "model": SCENES[scene][1],
        "steps": steps,
        "time_s": state["time_s"],
        "initial_error_m": initial["error_m"],
        "final_error_m": state["error_m"],
        "success": bool(state["success"]),
        "visualisation": "MuJoCo 3D viewer" if viewer else "headless",
        "note": "Classical controllers; vision uses synthetic RGB. No real robot or pretrained VLA.",
    }
    if scene == "plan":
        result.update({
            "minimum_clearance_m": state["minimum_clearance_m"],
            "collision_steps": state["collision_steps"],
            "mujoco_contacts": state["mujoco_contacts"],
        })
    if scene == "vision":
        result["detection_rate"] = state["vision"]["detection_rate"]
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Academy's real MuJoCo two-joint arm scenes")
    parser.add_argument("--list", action="store_true", help="List scenes and their existing lab commands")
    parser.add_argument("--scene", choices=tuple(SCENES), default="reach")
    parser.add_argument("--steps", type=int, default=1200, help="Number of physics steps (1–20000)")
    parser.add_argument("--viewer", action="store_true", help="Optional live MuJoCo 3D desktop viewer")
    parser.add_argument("--out", type=Path, default=Path("results/first-arm.json"))
    args = parser.parse_args(argv)
    if args.list:
        for scene, (title, model, command) in SCENES.items():
            print(f"{scene:7} | {title} | {model} | {command}")
        return 0
    if not 1 <= args.steps <= 20000:
        parser.error("--steps must be between 1 and 20000")
    try:
        result = run_demo(args.scene, args.steps, viewer=args.viewer)
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"MuJoCo scene could not run: {exc}\n"
                    "Use the same virtual environment to run physical-ai-doctor --json. "
                    "See docs/START_HERE.md#troubleshooting.\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved evidence: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
