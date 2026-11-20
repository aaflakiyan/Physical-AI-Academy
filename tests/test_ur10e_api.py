"""UR10e web API tests that do not pretend to exercise MuJoCo physics."""
from fastapi.testclient import TestClient

from physical_ai_lab import app as app_module

client = TestClient(app_module.app)


class FakeUR10e:
    def __init__(self):
        self.target_site_id = 0
        self.model_variant = "Menagerie UR10e collision-geometry fallback"
        self.visual_meshes = False
        self.commands = 0
        self.plan_requested = False

    def snapshot(self):
        return {
            "robot": "Universal Robots UR10e (MuJoCo Menagerie model)",
            "lesson": "01",
            "error_m": 0.05, "target_xyz_m": [0.3, -0.4, 0.7],
            "q_rad": [0.0] * 6, "steps": self.commands,
        }

    def configure(self, **kwargs):
        return self.snapshot()

    def reset(self):
        self.commands = 0
        return self.snapshot()

    def step(self, steps):
        self.commands += steps
        return self.snapshot()

    def create_plan(self):
        self.plan_requested = True
        return {"plan": {"planned": True}}


class FakeStudio:
    def sync(self, scene, engine):
        self.last = (scene, engine)

    def stop(self):
        pass


def test_primary_ur10e_pages_offer_real_3d_next_to_tutorial():
    for path in ("/", "/lab02", "/lab03"):
        response = client.get(path)
        assert response.status_code == 200
        assert "UR10e" in response.text
        assert 'id="studio-frame"' in response.text
        assert 'class="workspace"' in response.text
        assert "/static/ur10e.js" in response.text
        assert "cross-origin-isolated" in response.headers.get("Permissions-Policy", "")
    assert client.get("/legacy/planar").status_code == 200


def test_ur10e_api_uses_same_authoritative_robot(monkeypatch):
    engine, studio = FakeUR10e(), FakeStudio()
    monkeypatch.setattr(app_module, "ur10e_lab", lambda lesson: engine)
    monkeypatch.setattr(app_module, "_studio", studio)

    configuration = client.post("/api/ur10e/01/config", json={
        "dx_m": 0.1, "dy_m": 0.0, "dz_m": 0.06,
        "gain": 2.5, "noise_m": 0, "occlusion": 0,
    })
    assert configuration.status_code == 200
    assert studio.last == ("ur10e01", engine)
    stepped = client.post("/api/ur10e/01/step", json={"steps": 20})
    assert stepped.status_code == 200
    assert stepped.json()["steps"] == 20
    assert studio.last == ("ur10e01", engine)
    reset = client.post("/api/ur10e/01/reset")
    assert reset.status_code == 200
    assert reset.json()["steps"] == 0

    planning = client.post("/api/ur10e/03/plan")
    assert planning.status_code == 200
    assert engine.plan_requested is True
    assert studio.last == ("ur10e03", engine)


def test_ur10e_validation_rejects_out_of_bounds_requests_before_physics():
    assert client.post("/api/ur10e/01/step", json={"steps": 0}).status_code == 422
    assert client.post("/api/ur10e/01/config", json={"dx_m": 1}).status_code == 422
    assert client.post("/api/ur10e/01/config", json={"noise_m": 0.03}).status_code == 422
    assert client.post("/api/ur10e/08/step", json={"steps": 20}).status_code == 404
    assert client.post("/api/ur10e/02/plan").status_code == 404


def test_ur10e_no_assets_download_required_to_get_xml():
    response = client.get("/api/ur10e/model.xml")
    assert response.status_code == 200
    assert b"academy_target" in response.content
    assert b"shoulder_pan_joint" in response.content
    assert b"academy_ur10e_01_collision_visualisation" in response.content
