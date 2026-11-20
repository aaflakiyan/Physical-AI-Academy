"""Web 3D contract: Studio must reflect the learner's real physics session."""
from fastapi.testclient import TestClient

from physical_ai_lab import app as api_module
from physical_ai_lab.studio_bridge import StudioUnavailable

client = TestClient(api_module.app)


class DummyPhysics:
    def __init__(self):
        self.steps = 0

    def snapshot(self):
        return {"steps": self.steps}

    def step(self, steps):
        self.steps += steps
        return self.snapshot()


class DummyStudio:
    def __init__(self):
        self.active = False
        self.scene = None
        self.published = []
        self.stopped = False
        self.fail_sync = False

    def status(self):
        return {"available": self.active, "scene": self.scene, "port": 8080}

    def start(self, scene, lab):
        self.scene, self.active = scene, True
        self.published.append((scene, lab))
        return self.status()

    def sync(self, scene, lab):
        if self.fail_sync:
            raise StudioUnavailable("web viewer died")
        self.published.append((scene, lab))

    def stop(self):
        self.stopped, self.active = True, False


def test_start_studio_with_actual_authoritative_lab_instance(monkeypatch):
    physics, studio = DummyPhysics(), DummyStudio()
    monkeypatch.setattr(api_module, "lab", lambda: physics)
    monkeypatch.setattr(api_module, "_studio", studio)
    start = client.post("/api/studio/start", json={"scene": "reach"})
    assert start.status_code == 200
    assert start.json()["port"] == 8080
    assert studio.published[0] == ("reach", physics)
    step = client.post("/api/step", json={"steps": 5})
    assert step.status_code == 200
    assert step.json()["steps"] == 5
    assert studio.published[-1] == ("reach", physics)


def test_optional_studio_failure_does_not_fail_physics(monkeypatch):
    physics, studio = DummyPhysics(), DummyStudio()
    studio.fail_sync = True
    monkeypatch.setattr(api_module, "lab", lambda: physics)
    monkeypatch.setattr(api_module, "_studio", studio)
    result = client.post("/api/step", json={"steps": 10})
    assert result.status_code == 200
    assert result.json()["steps"] == 10
    assert studio.stopped


def test_studio_scene_input_rejects_unknown_scene(monkeypatch):
    studio = DummyStudio()
    monkeypatch.setattr(api_module, "_studio", studio)
    result = client.post("/api/studio/start", json={"scene": "../../../secret"})
    assert result.status_code == 422
    assert studio.published == []


def test_downloaded_mjcf_is_exact_academy_model():
    reach = client.get("/api/models/reach.xml")
    plan = client.get("/api/models/plan.xml")
    assert reach.status_code == plan.status_code == 200
    assert b"<mujoco" in reach.content
    assert b"<mujoco" in plan.content
    assert reach.content != plan.content
    assert client.get("/api/models/../../secret.xml").status_code == 404
    assert client.get("/api/models/unknown.xml").status_code == 404


def test_homepage_is_the_real_ur10e_3d_with_tutorial():
    response = client.get("/")
    assert response.status_code == 200
    assert "UR10e" in response.text
    assert 'id="studio-frame"' in response.text
    assert "/static/ur10e.js" in response.text
    assert "HANDS-ON LESSON" in response.text

    legacy = client.get("/legacy/planar")
    assert legacy.status_code == 200
    assert 'data-studio-scene="reach"' in legacy.text
