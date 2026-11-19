"""Check model explorer route, genuine links and honest validation status."""
import json
from pathlib import Path
from fastapi.testclient import TestClient
from physical_ai_lab.app import app
ROOT=Path(__file__).resolve().parents[1]
def test_models_route_without_mujoco():
    result=TestClient(app).get("/models")
    assert result.status_code==200
    assert "Real robot AI models" in result.text
    assert "smolvla_libero" in result.text
def test_catalog_sources_are_external_and_no_false_claims():
    data=json.loads((ROOT/"physical_ai_lab/web/model_catalog.json").read_text())
    assert len(data)>=6
    assert len({v["id"] for v in data})==len(data)
    assert all(v["model"].startswith("https://") and v["docs"].startswith("https://") and v["verified"] is False for v in data)
def test_model_guide_and_portal_are_linked():
    assert "huggingface.co/lerobot/smolvla_libero" in (ROOT/"docs/MODELS_HANDS_ON.md").read_text()
    assert 'href="/models"' in (ROOT/"physical_ai_lab/web/learn.html").read_text()
