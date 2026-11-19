from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_conveyor_page_and_diagrams_are_server_accessible():
    c=TestClient(app)
    p=c.get("/legacy/lab14")
    assert p.status_code==200
    assert "Run simulated contact benchmark" in p.text
    for name in ("conveyor-stages.svg","conveyor-evidence.svg"):
        response=c.get("/static/"+name)
        assert response.status_code==200
        assert b"<svg" in response.content

def test_only_post_can_launch_protocol():
    c=TestClient(app)
    assert c.get("/api/lab14/benchmark").status_code==405
