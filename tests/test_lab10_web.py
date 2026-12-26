"""Lab 10 is a read-only guide and never downloads model weights via HTTP."""
from fastapi.testclient import TestClient
from physical_ai_lab.app import app


def test_new_study_route():
    client = TestClient(app)
    assert client.get('/lab10').status_code == 200
    assert 'two-joint MuJoCo fixture' in client.get('/lab10').text
    assert 'href="/lab10"' in client.get('/learn').text


def test_paired_api():
    import pytest
    pytest.importorskip('mujoco')
    with TestClient(app) as c:
        for bad in ({'steps': True}, {'steps': 301}, {'x':0,'y':0}):
            assert c.post('/api/lab10/compare',json=bad).status_code==422
        response=c.post('/api/lab10/compare',json={})
        assert response.status_code==200, response.text
        assert response.json()['wrong_unit']['state_unchanged']
        assert c.get('/static/lab10.js').status_code==200
