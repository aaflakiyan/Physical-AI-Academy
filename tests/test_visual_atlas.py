"""The visual course atlas contains real accessible static diagrams and no automatic simulation."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app
def test_visual_atlas_and_five_diagrams():
    c=TestClient(app)
    r=c.get("/visuals")
    assert r.status_code==200 and "Visual Atlas" in r.text
    names=("action-contract.svg","world-model-loop.svg","reasoning-flow.svg","conveyor-stages.svg","conveyor-evidence.svg")
    for name in names:
        assert name in r.text
        asset=c.get("/static/"+name)
        assert asset.status_code==200
        assert asset.content.startswith(b"<svg")
        assert b"<title" in asset.content and b"<desc" in asset.content
def test_learner_can_find_visual_atlas():
    r=TestClient(app).get("/learn")
    assert r.status_code==200
    assert 'href="/visuals"' in r.text
