"""Unit and simulated-runner tests: no MuJoCo or model downloads required."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from physical_ai_lab.external_vla_eval import (
    ExternalEvaluationError, build_manifest, evaluation_command,
    read_checkpoint_config, run_external,
)
from physical_ai_lab.checkpoint_audit import PUBLISHED_METADATA


def test_command_contract_is_explicit_and_shell_free():
    command = evaluation_command("/tmp/a", suite="libero_object", episodes=3, seed=9)
    assert command[0] == "lerobot-eval"
    assert "--env.type=libero" in command
    assert "--env.task=libero_object" in command
    assert "--eval.n_episodes=3" in command
    assert not any(item.startswith("--env.control_mode=") for item in command)


@pytest.mark.parametrize("kwargs", [
    {"suite": "made_up"}, {"episodes": 0}, {"episodes": True},
    {"seed": -1}, {"control_mode": "joint"}, {"checkpoint": "--unsafe"},
])
def test_invalid_options_fail_closed(kwargs):
    data = {"checkpoint": "/tmp/example"}
    data.update(kwargs)
    with pytest.raises(ExternalEvaluationError):
        evaluation_command(**data)


def test_dry_run_cannot_claim_inference():
    report = build_manifest(checkpoint="/local", suite="libero_object", episodes=3, seed=42)
    assert report["inference_executed"] is False
    assert report["task_success_measured"] is False
    assert report["task_success_rate"] is None
    assert report["checkpoint_revision_cryptographically_verified"] is False


def test_local_checkpoint_audit_and_negative_contract(tmp_path):
    checkpoint = tmp_path / "policy"
    checkpoint.mkdir()
    (checkpoint / "config.json").write_text(json.dumps(PUBLISHED_METADATA))
    assert read_checkpoint_config(checkpoint)["shape_compatible"] is True
    mismatch = json.loads((checkpoint / "config.json").read_text())
    mismatch["output_features"]["action"]["shape"] = [2]
    (checkpoint / "config.json").write_text(json.dumps(mismatch))
    with pytest.raises(ExternalEvaluationError, match="feature contract mismatch"):
        read_checkpoint_config(checkpoint)


def test_fake_runner_reports_only_execution_not_success(tmp_path):
    checkpoint = tmp_path / "policy"
    checkpoint.mkdir()
    (checkpoint / "config.json").write_text(json.dumps(PUBLISHED_METADATA))
    observed = []
    def fake_runner(argv, **kwargs):
        observed.append((argv, kwargs))
        return SimpleNamespace(stdout="Fake runner completed", stderr="", returncode=0)
    report = run_external(checkpoint=checkpoint, suite="libero_object", episodes=2,
                          seed=14, control_mode="relative", report_dir=tmp_path / "out",
                          runner=fake_runner)
    assert len(observed) == 1
    assert observed[0][1]["check"] is False
    assert observed[0][0][-1] == "--env.control_mode=relative"
    assert report["runner_completed"] is True
    assert report["task_success_measured"] is False
    assert report["task_success_rate"] is None
    saved = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert saved["task_success_measured"] is False
    assert (tmp_path / "out" / "stdout.log").exists()


def test_failure_is_preserved_and_never_claims_success(tmp_path):
    checkpoint = tmp_path / "policy"
    checkpoint.mkdir()
    (checkpoint / "config.json").write_text(json.dumps(PUBLISHED_METADATA))
    report = run_external(checkpoint=checkpoint, suite="libero_object", episodes=1,
                          seed=1, control_mode="absolute", report_dir=tmp_path / "out",
                          runner=lambda *_args, **_kwargs: SimpleNamespace(
                              stdout="", stderr="failed", returncode=2))
    assert report["runner_completed"] is False
    assert report["exit_code"] == 2
    assert report["task_success_measured"] is False


def test_help_dry_run_does_not_require_lerobot():
    from physical_ai_lab.external_vla_eval import main
    # Constructing the command never imports or invokes the heavyweight model.
    assert evaluation_command("/local/checkpoint", episodes=1)[0] == "lerobot-eval"
