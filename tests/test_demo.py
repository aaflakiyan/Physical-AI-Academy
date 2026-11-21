"""Demo CLI must be useful before optional graphics or physics are installed."""
from types import SimpleNamespace

import pytest
from physical_ai_lab import demo


def test_scene_list_needs_no_mujoco(capsys):
    assert demo.main(["--list"]) == 0
    output = capsys.readouterr().out
    assert "reach" in output and "plan" in output
    assert "planar_obstacle_arm.xml" in output


def test_demo_uses_measured_state_not_made_up_results(monkeypatch):
    class FakeRobot:
        model = SimpleNamespace(opt=SimpleNamespace(timestep=0.005))
        data = object()

        def __init__(self):
            self.elapsed = 0

        def snapshot(self):
            return {"time_s": self.elapsed * 0.005, "error_m": 0.2 if self.elapsed == 0 else 0.02,
                    "success": self.elapsed >= 20}

        def step(self, steps):
            self.elapsed += steps

    monkeypatch.setattr(demo, "make_lab", lambda name: FakeRobot())
    outcome = demo.run_demo("reach", 20)
    assert outcome["time_s"] == 0.1
    assert outcome["initial_error_m"] == 0.2
    assert outcome["final_error_m"] == 0.02
    assert outcome["success"] is True
    assert outcome["visualisation"] == "headless"


def test_invalid_step_count_never_starts_simulation(monkeypatch):
    monkeypatch.setattr(demo, "make_lab", lambda name: pytest.fail("must not load model"))
    with pytest.raises(ValueError, match="steps"):
        demo.run_demo("reach", 0)


def test_demo_reports_unavailable_mujoco_without_creating_result(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "make_lab", lambda scene: (_ for _ in ()).throw(ImportError("no mujoco")))
    target = tmp_path / "report.json"
    with pytest.raises(SystemExit) as exc:
        demo.main(["--scene", "reach", "--out", str(target)])
    assert exc.value.code == 1
    assert not target.exists()
