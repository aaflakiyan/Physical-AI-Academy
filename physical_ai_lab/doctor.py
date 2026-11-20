"""First-run checks for the simulation-first Physical AI Academy.

This command checks the actual installed runtime rather than predicting whether
an environment will be able to run the simulator from package metadata alone.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import sys
from pathlib import Path
from typing import Any


MODEL_FILE = Path(__file__).resolve().parent / "models" / "planar_arm.xml"


def _version(package: str) -> str | None:
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return None


def _import_failure(exc: ImportError | OSError) -> dict[str, Any]:
    """Distinguish missing imports from Windows policy blocking a native library."""
    message = str(exc)
    if getattr(exc, "winerror", None) == 4551 or (
        "4551" in message and "application control" in message.lower()
    ):
        return {
            "ok": False,
            "reason": "Windows Application Control blocked a MuJoCo binary or dependency",
            "detail": message,
            "hint": (
                "Windows blocked a native MuJoCo DLL; reinstalling pip packages or downgrading "
                "Python is unlikely to help. Check Windows CodeIntegrity Event 3077 for the "
                "blocked file and policy ID. If it is policy 0283ac0f-fff1-49ae-ada1-8a933130cad6, "
                "that is Windows 11 Smart App Control (even on personal PCs). "
                "For a supported next step use an authorised Python 3.14 GitHub Codespace "
                "or Linux/WSL2 environment, or have the software publisher/device administrator "
                "address native binary trust. Keep Windows security protections enabled. "
                "See docs/WINDOWS_SMART_APP_CONTROL.md."
            ),
        }
    return {
        "ok": False,
        "reason": "MuJoCo import failed",
        "detail": message,
        "hint": (
            'Check the active interpreter and package: python -m pip show mujoco-core; '
            'python -m pip install -e ".[dev]".'
        ),
    }


def check_physics(model_file: Path = MODEL_FILE) -> dict[str, Any]:
    """Load the actual course model and advance physics; no graphics required."""
    try:
        import mujoco
    except (ImportError, OSError) as exc:
        return _import_failure(exc)
    if not model_file.is_file():
        return {"ok": False, "reason": "Course MJCF model is missing", "model": str(model_file)}
    try:
        model = mujoco.MjModel.from_xml_path(str(model_file))
        data = mujoco.MjData(model)
        mujoco.mj_step(model, data)
        if not data.time > 0:
            raise RuntimeError("Physics did not advance simulation time")
    except Exception as exc:
        return {"ok": False, "reason": "Could not advance course MuJoCo model", "detail": str(exc)}
    return {"ok": True, "model": model_file.name, "simulated_time_s": float(data.time)}


def diagnosis() -> dict[str, Any]:
    supported_python = (3, 11) <= sys.version_info[:2] <= (3, 14)  # pyproject.toml requires-python
    full_ci_python = sys.version_info[:2] in ((3, 11), (3, 13), (3, 14))
    smoke_ci_python = sys.version_info[:2] == (3, 14)
    dependencies = {name: _version(name) for name in ("numpy", "mujoco-core", "fastapi", "uvicorn")}
    physics = check_physics()
    ready = supported_python and all(dependencies.values()) and physics["ok"]
    return {
        "course_ready": bool(ready),
        "python": platform.python_version(),
        "python_supported": supported_python,
        "python_full_ci_matrix": full_ci_python,
        "python_314_smoke_ci_matrix": smoke_ci_python,
        "platform": platform.system(),
        "dependencies": dependencies,
        "physics": physics,
        "rendering_required": False,
        "next_step": (
            "Run physical-ai-lab --steps 1200 --out results/lab01.json"
            if ready else
            physics.get("hint") or (
                'Use Python 3.11–3.14, run python -m pip install -e ".[dev]", '
                "then check the real MuJoCo physics result and installation error."
            )
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the Academy's real MuJoCo simulation environment")
    parser.add_argument("--json", action="store_true", help="Write machine-readable diagnosis")
    args = parser.parse_args(argv)
    result = diagnosis()
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        status = "READY" if result["course_ready"] else "NOT READY"
        print(f"Physical AI Academy: {status}")
        print(f"Python {result['python']} on {result['platform']}")
        if result.get("python_314_smoke_ci_matrix", False):
            print("  Python 3.14 has full 15-lab and Studio smoke CI configured; "
                  "pass/fail status must be checked in GitHub Actions.")
        elif not result.get("python_supported", True):
            print("  Academy supports Python 3.11–3.14.")
        for name, version in result["dependencies"].items():
            print(f"  {name}: {version or 'missing'}")
        print(f"MuJoCo physics: {'passed' if result['physics']['ok'] else 'failed'}")
        if not result["physics"]["ok"]:
            print(f"  {result['physics']['reason']}")
            if "detail" in result["physics"]:
                print(f"  {result['physics']['detail']}")
        print(result["next_step"])
    return 0 if result["course_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
