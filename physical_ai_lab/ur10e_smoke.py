"""Actual (not mocked) UR10e MuJoCo smoke checks for Docker and CI."""
from __future__ import annotations

import argparse
import json
import math

from .ur10e_engine import JOINT_NAMES, UR10eLab


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Advance the real Menagerie UR10e in MuJoCo")
    parser.add_argument("--require-meshes", action="store_true",
                        help="Fail unless all official UR10e visual meshes are verified")
    parser.add_argument("--steps", type=int, default=1000)
    args = parser.parse_args(argv)
    if not 1 <= args.steps <= 20000:
        parser.error("--steps must be 1–20000")

    results = {}
    for lesson in ("01", "02", "03"):
        lab = UR10eLab(lesson=lesson, seed=42)
        if args.require_meshes and not lab.visual_meshes:
            raise RuntimeError("Official Menagerie visual meshes are required but missing")
        initial = lab.snapshot()
        if len(initial["q_rad"]) != 6 or lab.model.nu < 6:
            raise RuntimeError("This is not a six-actuator UR10e simulation")
        planned = None
        if lesson == "03":
            planned = lab.create_plan()["plan"]
        if lesson != "03" or planned["planned"]:
            remaining = args.steps
            while remaining:
                n = min(remaining, 100)
                lab.step(n)
                remaining -= n
        result = lab.snapshot()
        if not math.isfinite(result["error_m"]) or not math.isfinite(result["time_s"]):
            raise RuntimeError("Non-finite MuJoCo UR10e simulation results")
        if lesson != "03" and result["time_s"] <= 0:
            raise RuntimeError("MuJoCo did not advance physics")
        results[lesson] = {
            "robot": "UR10e (MuJoCo Menagerie)",
            "source": "actual MuJoCo rigid-body stepping",
            "visual_model": result["visual_model"],
            "mesh_assets_verified": result["mesh_assets_verified"],
            "joint_count": len(JOINT_NAMES),
            "initial_error_m": initial["error_m"],
            "final_error_m": result["error_m"],
            "simulation_time_s": result["time_s"],
            "success": result["success"],
            "plan": planned,
            "simulation_only": True,
        }
    print(json.dumps({"ur10e_labs": results, "all_physics_real": True}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
