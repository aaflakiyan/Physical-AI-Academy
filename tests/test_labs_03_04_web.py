from fastapi.testclient import TestClient
from physical_ai_lab.app import app, WEB

client = TestClient(app)


def test_pages_and_assets():
    for path, text, assets in [
        ('/legacy/lab03', 'Plan safely (A*)', ['lab03.html', 'lab03.css', 'lab03.js']),
        ('/lab04', 'Learn from', ['lab04.html', 'lab04.js']),
    ]:
        response = client.get(path)
        assert response.status_code == 200
        assert text in response.text
        for item in assets:
            assert (WEB/item).exists()
            assert client.get('/static/'+item).status_code == 200


def test_lab03_main_page_uses_real_ur10e_curriculum():
    response = client.get('/lab03')
    assert response.status_code == 200
    assert 'UR10e' in response.text
    assert 'studio-frame' in response.text
    assert '/static/ur10e.js' in response.text


def test_invalid_requests_are_rejected_before_physics():
    assert client.post('/api/lab03/config', json={'x': 1.0}).status_code == 422
    assert client.post('/api/lab03/plan', json={'mode': 'teleport'}).status_code == 422
    assert client.post('/api/lab03/step', json={'steps': 0}).status_code == 422
    assert client.post('/api/lab04/train', json={'samples': 2}).status_code == 422
    assert client.post('/api/lab04/predict', json={'q2': 100}).status_code == 422


def test_student_online_endpoint_matches_offline_fields():
    response=client.post('/api/lab04/train', json={'samples': 150, 'seed': 42})
    assert response.status_code == 200
    assert response.json()['training_samples'] == 120
    pred=client.post('/api/lab04/predict',json={'q1': -0.65,'q2': 1.35,'x': 0.45,'y': 0.35})
    assert pred.status_code == 200
    values=pred.json()
    assert len(values['student_dq_rad_s'])==2
    assert values['action_error_rad_s'] >= 0
