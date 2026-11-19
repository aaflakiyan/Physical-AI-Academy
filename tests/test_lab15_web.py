"""Graphics-optional Lab 15 course entry and calibrated pixel exercises."""
from pathlib import Path
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_lab15_page_and_picture_without_mujoco_render():
    c=TestClient(app)
    r=c.get("/legacy/lab15")
    assert r.status_code==200
    assert "actual MuJoCo" in r.text
    assert "not yet been independently verified" in r.text
    pic=c.get("/static/conveyor-perception.svg")
    assert pic.status_code==200
    assert pic.content.startswith(b"<svg")
    assert 'href="/lab15"' in c.get("/learn").text

def test_correctly_scoped_lesson():
    text=(Path(__file__).resolve().parents[1]/"docs"/"archive"/"LEGACY_LESSON_15.md").read_text(encoding="utf8")
    assert "has not yet been verified" in text
    assert "camera-guided-transfer" in text
