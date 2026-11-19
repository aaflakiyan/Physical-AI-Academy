"""Replay routes and state contracts: no fake video or automatic simulation on GET."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_replay_page_is_inspectable_without_physics():
    page=TestClient(app).get("/replay")
    assert page.status_code==200
    assert "Replay Studio" in page.text
    assert 'id="scrubber"' in page.text
    assert "actual recorded states" in page.text
    assert 'href="/replay"' in TestClient(app).get("/learn").text
    assert 'id="importFile"' in page.text
    assert "validateReplay" in page.text
    assert 'href="/replay"' in TestClient(app).get("/visuals").text

def test_only_known_scenarios_allowed():
    client=TestClient(app)
    bad=client.post("/api/replay/conveyor",json={"scenario":"make_up_robot"})
    assert bad.status_code==422
    assert client.get("/api/replay/conveyor").status_code==405
