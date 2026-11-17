from fastapi.testclient import TestClient
from physical_ai_lab.app import app, WEB

client = TestClient(app)


def test_pages_and_scripts_available():
    for page, files in [('/lab05', ('lab05.html','lab05.js')),
                        ('/lab06', ('lab06.html','lab06.js'))]:
        response = client.get(page)
        assert response.status_code == 200
        assert 'Physical AI Academy' in response.text
        for name in files:
            assert (WEB/name).is_file()
            assert client.get('/static/'+name).status_code == 200


def test_invalid_parameters_rejected_without_physics():
    assert client.post('/api/lab05/reset', json={'object_x':.5}).status_code == 422
    assert client.post('/api/lab05/command', json={'jaw_closure_m':.08}).status_code == 422
    assert client.post('/api/lab05/step', json={'steps':0}).status_code == 422
    assert client.post('/api/lab06/collect', json={'stride':0}).status_code == 422
    assert client.post('/api/lab06/replay', json={'schema_version':'invented'}).status_code == 422
