from fastapi.testclient import TestClient
from physical_ai_lab.app import app, WEB
client=TestClient(app)


def test_rl_assets_load_without_implicit_training():
    r=client.get('/lab07')
    assert r.status_code==200 and 'Reinforcement Learning' in r.text
    for file in ['lab07.html','lab07.js']:
        assert (WEB/file).is_file()
        assert client.get('/static/'+file).status_code==200
    assert client.get('/api/lab07/policy').status_code==409


def test_rl_bounded_requests_and_untrained_evaluation():
    assert client.post('/api/lab07/train',json={'episodes':50000}).status_code==422
    assert client.post('/api/lab07/train',json={'episodes':0}).status_code==422
    assert client.post('/api/lab07/evaluate',json={'episodes':500}).status_code==422
    assert client.post('/api/lab07/evaluate',json={'episodes':12}).status_code==409
