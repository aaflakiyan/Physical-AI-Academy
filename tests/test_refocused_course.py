from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_new_agentic_teleop_xr_and_cosmos_pages():
    c=TestClient(app)
    for route,text in [("/lab13","Multi-agent"),("/lab14","Teleoperation"),("/lab15","XR / VR"),("/cosmos","Cosmos 3")]:
        r=c.get(route)
        assert r.status_code==200
        assert text in r.text
    for route in ("/legacy/lab13","/legacy/lab14","/legacy/lab15"):
        assert c.get(route).status_code==200

def test_active_benchmark_routes_are_explicit_opt_in():
    c=TestClient(app)
    for route in ("/api/agentic/run","/api/teleop/run","/api/xr/run"):
        assert c.get(route).status_code==405
    assert c.post("/api/agentic/run",json={"goal":"destroy"}).status_code==422

def test_cosmos_does_not_claim_pretrained_evaluation():
    r=TestClient(app).get("/cosmos")
    assert "not verified Cosmos 3 inference" in r.text
    assert "cosmos-framework" in r.text
