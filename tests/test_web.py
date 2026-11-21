from fastapi.testclient import TestClient
from physical_ai_lab.app import app

client = TestClient(app)


def test_homepage():
    res = client.get("/")
    assert res.status_code == 200
    assert "Physical AI" in res.text


def test_health_returns_ready_only_if_engine_can_initialise(monkeypatch):
    from physical_ai_lab import app as app_module
    monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: object())
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["engine"] == "mujoco"
    assert r.json()["status"] == "ok"


def test_health_fails_when_simulator_unavailable(monkeypatch):
    from fastapi import HTTPException
    from physical_ai_lab import app as app_module
    def unavailable():
        raise HTTPException(status_code=503, detail="MuJoCo model failed to load")
    monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: unavailable())
    r = client.get("/api/health")
    assert r.status_code == 503
    assert r.json()["status"] == "not_ready"
    assert "failed to load" in r.json()["detail"]
    assert r.json()["setup"] == "/learn#setup"


def test_validation():
    assert client.post("/api/step", json={"steps": 0}).status_code == 422
    assert client.post("/api/config", json={"x": 100}).status_code == 422
