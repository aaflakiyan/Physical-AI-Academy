from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_course_roadmap_and_aligned_vector():
    c=TestClient(app)
    page=c.get("/roadmap")
    assert page.status_code==200
    assert "15-lab" in page.text
    image=c.get("/static/academy-roadmap.svg")
    assert image.status_code==200
    body=image.text
    assert body.count("YOU WILL LEARN")==15
    for index in range(1,16):
        assert f"LAB {index:02d}" in body
        assert ('href="/"' if index==1 else f'href="/lab{index:02d}"') in body
    assert "Learned Policy Gateway" in body
    assert "World-Model MPC" in body
    assert "External models and XR hardware not yet validated" in body
