"""First-run diagnosis should never claim physics ran if it did not."""

import json

from physical_ai_lab import doctor


def test_doctor_physics_missing_model_is_honest(tmp_path, monkeypatch):
    class FakeMujoco:
        class MjModel:
            @staticmethod
            def from_xml_path(path):
                raise AssertionError("should not attempt to open an absent model")

    monkeypatch.setitem(__import__("sys").modules, "mujoco", FakeMujoco)
    result = doctor.check_physics(tmp_path / "missing.xml")
    assert result["ok"] is False
    assert "missing" in result["reason"].lower()


def test_doctor_cli_returns_nonzero_for_unready_environment(monkeypatch, capsys):
    monkeypatch.setattr(doctor, "diagnosis", lambda: {
        "course_ready": False,
        "python": "3.13.0",
        "python_supported": True,
        "platform": "Linux",
        "dependencies": {"mujoco-core": None},
        "physics": {"ok": False, "reason": "MuJoCo is not importable"},
        "rendering_required": False,
        "next_step": "Install MuJoCo",
    })
    assert doctor.main(["--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["course_ready"] is False
    assert report["physics"]["ok"] is False


def test_doctor_cli_returns_zero_for_verified_environment(monkeypatch, capsys):
    monkeypatch.setattr(doctor, "diagnosis", lambda: {
        "course_ready": True,
        "python": "3.13.0",
        "platform": "Linux",
        "dependencies": {"mujoco-core": "4.0.1"},
        "physics": {"ok": True},
        "next_step": "Run Lab 01",
    })
    assert doctor.main([]) == 0
    assert "READY" in capsys.readouterr().out


def test_windows_application_control_is_not_reported_as_missing_package():
    message = "[WinError 4551] An Application Control policy has blocked this file"
    problem = doctor._import_failure(OSError(message))
    assert problem["ok"] is False
    assert "Application Control" in problem["reason"]
    assert "CodeIntegrity" in problem["hint"]
    assert "3077" in problem["hint"]
    assert "install -e" not in problem["hint"]


def test_doctor_uses_policy_specific_next_step(monkeypatch):
    monkeypatch.setattr(doctor, "check_physics", lambda: doctor._import_failure(
        OSError("[WinError 4551] An Application Control policy has blocked this file")
    ))
    monkeypatch.setattr(doctor, "_version", lambda package: "4.0.1")
    result = doctor.diagnosis()
    assert result["course_ready"] is False
    assert "CodeIntegrity" in result["next_step"]
    assert "3077" in result["next_step"]
    assert "python_314_smoke_ci_matrix" in result


def test_normal_import_failure_has_package_guidance():
    result = doctor._import_failure(ImportError("No module named 'mujoco'"))
    assert result["reason"] == "MuJoCo import failed"
    assert "pip show mujoco-core" in result["hint"]


def test_python_314_is_permitted_without_claiming_full_course_ci(monkeypatch):
    monkeypatch.setattr(doctor.sys, "version_info", (3, 14, 6))
    monkeypatch.setattr(doctor, "_version", lambda package: "4.0.1")
    monkeypatch.setattr(doctor, "check_physics", lambda: {
        "ok": True, "model": "planar_arm.xml", "simulated_time_s": 0.002,
    })
    result = doctor.diagnosis()
    assert result["python_supported"] is True
    assert result["python_314_smoke_ci_matrix"] is True
    assert result["python_full_ci_matrix"] is False
    assert result["course_ready"] is True


def test_winerror_4551_policy_hint_contains_no_security_disable_instruction():
    error = OSError("[WinError 4551] An Application Control policy has blocked this file")
    outcome = doctor._import_failure(error)
    assert "Smart App Control" in outcome["hint"]
    assert "Codespace" in outcome["hint"]
    assert "WSL2" in outcome["hint"]
    assert "0283ac0f-fff1-49ae-ada1-8a933130cad6" in outcome["hint"]
    assert "Keep Windows security protections enabled" in outcome["hint"]
