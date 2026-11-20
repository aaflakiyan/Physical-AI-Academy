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
