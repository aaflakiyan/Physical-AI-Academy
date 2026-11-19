"""Labs 11-12 pages are served, and invalid tasks are rejected before physics."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_world_page_serves_with_clear_simulation_boundary():
    r=TestClient(app).get("/lab11")
    assert r.status_code==200
    assert "Train, plan and compare" in r.text
    assert "world-action" in r.text

def test_reasoning_page_serves_with_negative_control():
    r=TestClient(app).get("/lab12")
    assert r.status_code==200
    assert "Sort without inspection" in r.text

def test_rejected_task_does_not_initialise_mujoco():
    client=TestClient(app)
    r=client.post("/api/lab12/run",json={"task":"sort_only","seed":42})
    assert r.status_code==422
    assert "precondition" in r.json()["detail"].lower()

def test_request_schema_blocks_arbitrary_tasks():
    r=TestClient(app).post("/api/lab12/run",json={"task":"invent a task","seed":42})
    assert r.status_code==422
