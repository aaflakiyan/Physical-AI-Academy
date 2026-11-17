from fastapi.testclient import TestClient
from physical_ai_lab.app import app

def test_lab09_lesson_page_and_hub():
    c=TestClient(app)
    r=c.get('/lab09')
    assert r.status_code==200
    assert 'not a pretrained vision-language-action model' in r.text
    assert 'Lab 09' in r.text
    hub=c.get('/learn')
    assert hub.status_code==200
    assert '/lab09' in hub.text
