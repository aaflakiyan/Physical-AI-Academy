"""Opt-in external LeRobot/LIBERO evaluation launcher.

This is NOT a pretrained policy inference implementation. It delegates to the
official lerobot-eval CLI, keeps heavyweight dependencies separate, and records
provenance without inventing task-success measurements.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

from .checkpoint_audit import CheckpointAuditError, audit

SUITES = ("libero_object", "libero_spatial", "libero_goal", "libero_10")
REPORT_SCHEMA = "physical_ai_academy.external_vla.v1"


class ExternalEvaluationError(ValueError):
    """A checkpoint or evaluation contract cannot be validated."""


def read_checkpoint_config(directory: Path) -> dict:
    """Read the *local* checkpoint config; never download or resolve Hub IDs."""
    path = directory / "config.json"
    if not directory.is_dir() or not path.is_file() or path.stat().st_size > 1_000_000:
        raise ExternalEvaluationError("A local checkpoint directory with config.json (<=1MB) is required")
    try:
        data = json.loads(path.read_text(encoding="utf-8"),
                          parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
    except (ValueError, UnicodeError) as exc:
        raise ExternalEvaluationError("Checkpoint config is not valid strict JSON") from exc
    if not isinstance(data, dict):
        raise ExternalEvaluationError("Checkpoint config must be a JSON object")
    try:
        verdict = audit(data, "libero")
    except (CheckpointAuditError, AttributeError, TypeError) as exc:
        raise ExternalEvaluationError(str(exc)) from exc
    if not verdict["shape_compatible"]:
        raise ExternalEvaluationError("LIBERO checkpoint feature contract mismatch: "
                                      + "; ".join(verdict["problems"]))
    return verdict


def evaluation_command(checkpoint: str, *, suite: str = "libero_object",
                       episodes: int = 3, seed: int = 42,
                       control_mode: str | None = None) -> list[str]:
    """Build args for the official CLI without shell interpolation or inference."""
    if not isinstance(checkpoint, str) or not checkpoint.strip() or checkpoint.startswith("-"):
        raise ExternalEvaluationError("A non-empty local checkpoint path is required")
    if suite not in SUITES:
        raise ExternalEvaluationError("Unsupported LIBERO suite")
    if type(episodes) is not int or not 1 <= episodes <= 200:
        raise ExternalEvaluationError("Episodes must be an integer from 1 to 200")
    if type(seed) is not int or not 0 <= seed <= 2**31-1:
        raise ExternalEvaluationError("Invalid random seed")
    if control_mode not in (None, "relative", "absolute"):
        raise ExternalEvaluationError("Control mode must be relative or absolute")
    command = [
        "lerobot-eval",
        "--policy.path=" + checkpoint,
        "--env.type=libero",
        "--env.task=" + suite,
        "--eval.batch_size=1",
        "--eval.n_episodes=" + str(episodes),
        "--env.max_parallel_tasks=1",
        "--seed=" + str(seed),
    ]
    if control_mode is not None:
        command.append("--env.control_mode=" + control_mode)
    return command


def build_manifest(*, checkpoint: str, suite: str, episodes: int, seed: int,
                   control_mode: str | None = None, revision: str | None = None,
                   checkpoint_verdict: dict | None = None) -> dict:
    command = evaluation_command(checkpoint, suite=suite, episodes=episodes,
                                 seed=seed, control_mode=control_mode)
    return {
        "schema": REPORT_SCHEMA,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "evaluation_kind": "external_lerobot_libero",
        "checkpoint_path": checkpoint,
        "checkpoint_revision_user_declared": revision,
        "checkpoint_revision_cryptographically_verified": False,
        "checkpoint_feature_audit": checkpoint_verdict,
        "suite": suite, "episodes_per_task": episodes, "seed": seed,
        "control_mode": control_mode,
        "command_argv": command,
        "host_platform": platform.platform(),
        "python_version": sys.version.split()[0],
        "weights_loaded": False,
        "inference_executed": False,
        "task_success_measured": False,
        "task_success_rate": None,
        "limitations": [
            "Shape compatibility is not semantic compatibility",
            "Exit status alone does not verify checkpoint behaviour",
            "Task success must be obtained from genuine LIBERO evaluation artifacts",
        ],
    }


def run_external(*, checkpoint: Path, suite: str, episodes: int, seed: int,
                 control_mode: str, report_dir: Path,
                 revision: str | None = None, timeout_s: int = 7200,
                 runner=subprocess.run) -> dict:
    """Execute only with a local checkpoint, explicit control mode and no shell."""
    if not isinstance(checkpoint, Path):
        raise ExternalEvaluationError("checkpoint must be a local Path")
    if control_mode not in ("relative", "absolute"):
        raise ExternalEvaluationError("Choose an explicit control mode from training evidence")
    if type(timeout_s) is not int or not 10 <= timeout_s <= 86400:
        raise ExternalEvaluationError("Invalid timeout")
    verdict = read_checkpoint_config(checkpoint)
    command_checkpoint = str(checkpoint.resolve())
    report_dir.mkdir(parents=True, exist_ok=True)
    report = build_manifest(checkpoint=command_checkpoint, suite=suite,
                            episodes=episodes, seed=seed, control_mode=control_mode,
                            revision=revision, checkpoint_verdict=verdict)
    report_path = report_dir / "manifest.json"
    report_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    environment = os.environ.copy()
    # Do not change the user's rendering backend silently.
    try:
        process = runner(report["command_argv"], cwd=str(report_dir),
                         env=environment, capture_output=True, text=True,
                         timeout=timeout_s, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        report["error"] = type(exc).__name__ + ": " + str(exc)
        report_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        raise ExternalEvaluationError(report["error"]) from exc
    (report_dir / "stdout.log").write_text(process.stdout or "", encoding="utf-8")
    (report_dir / "stderr.log").write_text(process.stderr or "", encoding="utf-8")
    report["exit_code"] = int(process.returncode)
    report["runner_completed"] = process.returncode == 0
    # This runner deliberately never infers a score from exit code or log text.
    report["task_success_measured"] = False
    report["task_success_rate"] = None
    report["evaluation_artifact_review_required"] = True
    report_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Opt-in LeRobot LIBERO evaluation; no automatic downloads")
    parser.add_argument("--checkpoint-dir", type=Path, help="Local checkpoint directory containing config.json")
    parser.add_argument("--suite", choices=SUITES, default="libero_object")
    parser.add_argument("--episodes", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--control-mode", choices=("relative", "absolute"))
    parser.add_argument("--checkpoint-revision", help="Revision supplied by user; not independently verified")
    parser.add_argument("--out", type=Path, default=Path("results/external_vla"))
    parser.add_argument("--execute", action="store_true", help="Explicitly launch lerobot-eval")
    arguments = parser.parse_args()
    if arguments.execute:
        if arguments.checkpoint_dir is None or arguments.control_mode is None:
            parser.error("--execute requires --checkpoint-dir and --control-mode")
        try:
            report = run_external(checkpoint=arguments.checkpoint_dir, suite=arguments.suite,
                                  episodes=arguments.episodes, seed=arguments.seed,
                                  control_mode=arguments.control_mode,
                                  revision=arguments.checkpoint_revision,
                                  report_dir=arguments.out)
        except ExternalEvaluationError as exc:
            parser.error(str(exc))
        print(json.dumps(report, indent=2, allow_nan=False))
        if not report["runner_completed"]:
            raise SystemExit(1)
    else:
        try:
            verdict = read_checkpoint_config(arguments.checkpoint_dir) if arguments.checkpoint_dir else None
            report = build_manifest(checkpoint=str(arguments.checkpoint_dir or
                         "LOCAL_CHECKPOINT_DIRECTORY"), suite=arguments.suite,
                         episodes=arguments.episodes, seed=arguments.seed,
                         control_mode=arguments.control_mode,
                         revision=arguments.checkpoint_revision, checkpoint_verdict=verdict)
        except ExternalEvaluationError as exc:
            parser.error(str(exc))
        report["mode"] = "dry_run"
        print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
