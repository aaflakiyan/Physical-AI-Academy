import pytest
from fastapi.testclient import TestClient
from physical_ai_lab.app import app


def test_lab09_page_and_bounds():
    with TestClient(app) as client:
        page = client.get('/lab09')
        assert page.status_code == 200
        assert '/static/lab09.js' in page.text
        assert client.get('/static/lab09.js').status_code == 200
        for body in ({'episodes': 5}, {'training_episodes': 201},
                     {'seed': True}, {'episodes': 0}):
            assert client.post('/api/lab09/compare', json=body).status_code == 422


def test_lab09_native_comparison():
    pytest.importorskip('mujoco')
    with TestClient(app) as client:
        response = client.post('/api/lab09/compare', json={
            'seed': 42, 'episodes': 1, 'training_episodes': 10})
        assert response.status_code == 200, response.text
        report = response.json()
        assert report['direct_http_trace_equal'] == [True]
        assert report['pretrained_vla_verified'] is False
        assert set(report['comparisons']) == {'direct', 'http', 'reference', 'hold'}
