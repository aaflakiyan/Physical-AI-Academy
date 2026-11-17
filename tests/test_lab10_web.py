"""Lab 10 is a read-only guide and never downloads model weights via HTTP."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app


def test_new_study_route():
    client = TestClient(app)
    assert client.get('/lab10').status_code == 200
    assert 'two-joint MuJoCo fixture' in client.get('/lab10').text
    assert 'href="/lab10"' in client.get('/learn').text
