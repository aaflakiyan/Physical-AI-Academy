"""Evidence-first visual material is reachable and explicitly separates simulation from certification."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app
from pathlib import Path

def test_passport_learning_image_is_accessible():
    client=TestClient(app)
    result=client.get("/static/passport-learning-loop.svg")
    assert result.status_code==200
    assert b"<svg" in result.content
    assert b"does not authenticate a file" in result.content
    source=Path(__file__).resolve().parents[1]/"docs"/"UNIQUE_LEARNING_DESIGN.md"
    assert "physical mechanism" in source.read_text(encoding="utf8")
