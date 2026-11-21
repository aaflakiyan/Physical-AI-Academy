from fastapi.testclient import TestClient
from physical_ai_lab.app import app, WEB

client = TestClient(app)


def test_lab02_page_and_static_assets():
    response = client.get('/legacy/lab02')
    assert response.status_code == 200
    assert 'How does a robot see?' in response.text
    modern = client.get('/lab02')
    assert modern.status_code == 200
    assert 'UR10e' in modern.text
    assert 'ur10e.js' in modern.text
    for file in ['lab02.html','lab02.js','lab02.css']:
        assert (WEB/file).is_file()


def test_vision_config_input_validation():
    assert client.post('/api/lab02/config', json={'occlusion': 1.1}).status_code == 422
    assert client.post('/api/lab02/config', json={'jitter_px': 13}).status_code == 422
    assert client.post('/api/lab02/config', json={'calibration_bias_px': 30}).status_code == 422
    assert client.post('/api/lab02/step', json={'steps': -1}).status_code == 422
