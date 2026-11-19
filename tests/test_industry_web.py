"""Industry lab routes, request validation and source transparency."""
import json
from pathlib import Path
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

ROOT=Path(__file__).resolve().parents[1]

def test_industry_browser_pages_load_without_simulator():
    client=TestClient(app)
    assert client.get("/industries").status_code==200
    page=client.get("/legacy/lab13")
    assert page.status_code==200
    assert "not physical conveyor pick-and-place" in page.text
    assert "/api/lab13/benchmark" in page.text

def test_reject_unknown_industry_before_simulation():
    client=TestClient(app)
    bad=client.post("/api/lab13/benchmark",json={"industry":"unsafe_unlisted"})
    assert bad.status_code==422

def test_validated_industry_catalog_and_materials():
    data=json.loads((ROOT/"physical_ai_lab/web/industry_catalog.json").read_text(encoding="utf8"))
    assert len(data)>=5
    assert sum(bool(item["preset"]) for item in data)==3
    assert all(all(url.startswith("https://") for _,url in item["links"]) for item in data)
    assert "not pick-and-place" in (ROOT/"docs/archive/LEGACY_LESSON_13.md").read_text(encoding="utf8").lower()
