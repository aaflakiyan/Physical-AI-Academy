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
                "This is an operating-system security policy, not a missing package. "
                "Reproduce the error, then inspect Event Viewer > Applications and Services Logs "
                "> Microsoft > Windows > CodeIntegrity > Operational for Event ID 3077 and the "
                "blocked file path. On a managed computer ask IT to review the block; "
                "do not disable security policies. Using Python 3.11 alone may not fix this."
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
    supported_python = sys.version_info >= (3, 11)  # pyproject.toml requires-python
    tested_python = (3, 11) <= sys.version_info[:2] <= (3, 13)  # documented course range
    dependencies = {name: _version(name) for name in ("numpy", "mujoco-core", "fastapi", "uvicorn")}
    physics = check_physics()
    ready = supported_python and all(dependencies.values()) and physics["ok"]
    return {
        "course_ready": bool(ready),
        "python": platform.python_version(),
        "python_supported": supported_python,
        "python_tested_by_course": tested_python,
        "platform": platform.system(),
        "dependencies": dependencies,
        "physics": physics,
        "rendering_required": False,
        "next_step": (
            "Run physical-ai-lab --steps 1200 --out results/lab01.json"
            if ready else
            physics.get("hint") or (
                'Use a Python 3.11–3.13 environment, run python -m pip install -e ".[dev]", '
                "then run the diagnostic again. The MuJoCo model must load and step."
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
        if not result.get("python_tested_by_course", True):
            print("  Note: Academy documented/tested range is Python 3.11–3.13. "
                  "MuJoCo 4.0.1 itself supports 3.14; an application-control error "
                  "is a separate Windows policy problem.")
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
