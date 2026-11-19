from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_shared_autonomy_capstone_page_and_lazy_post():
    c=TestClient(app)
    p=c.get("/capstone")
    assert p.status_code==200
    assert "AI plans, human intervenes" in p.text
    assert c.get("/api/shared/run").status_code==405
    assert "href=\"/capstone\"" in c.get("/learn").text
