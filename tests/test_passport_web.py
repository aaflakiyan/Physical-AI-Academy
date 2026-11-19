"""Passport routes and strict scoping without requiring MuJoCo."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_passport_portal_and_study_discovery():
    c=TestClient(app)
    p=c.get("/passport")
    assert p.status_code==200 and "Robot Skill Passport" in p.text
    assert "lab14.json" in p.text
    assert 'href="/passport"' in c.get("/learn").text

def test_auditing_missing_files_no_physics():
    c=TestClient(app)
    result=c.post("/api/passport/check",json={})
    assert result.status_code==200
    assert result.json()["counts"]["missing"]==5
    assert result.json()["real_robot_verified"] is False

def test_arbitrary_categories_rejected_before_audit():
    c=TestClient(app)
    assert c.post("/api/passport/check",json={"99":{"success":True}}).status_code==422
    assert c.post("/api/passport/check",data="broken",headers={"content-type":"application/json"}).status_code==422
