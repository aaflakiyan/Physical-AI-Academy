"""Lab 08 static teaching hub, route and packaged docs integrity tests."""
from pathlib import Path
from fastapi.testclient import TestClient
from physical_ai_lab.app import app

ROOT = Path(__file__).resolve().parents[1]


def test_study_routes_and_svg():
    client = TestClient(app)
    home = client.get('/learn')
    assert home.status_code == 200
    assert 'Fourteen runnable lessons' in home.text
    assert 'href="/lab08"' in home.text
    lab = client.get('/lab08')
    assert lab.status_code == 200
    assert 'No motor or physics state changes' in lab.text
    assert 'scripted, not pretrained VLA' in lab.text
    svg = client.get('/static/lab08-flow.svg')
    assert svg.status_code == 200
    assert b'Invalid commands stop here' in svg.content
    script = client.get('/static/lab08.js')
    assert script.status_code == 200
    assert '/api/lab08/validate' in script.text


def test_educational_materials_and_urls_exist():
    for name in ('FAST_TRACK.md', 'CHEAT_SHEET.md', 'CURATED_RESOURCES.md',
                 'LESSON_08.md', 'MODEL_INTEGRATIONS.md', 'PRACTICE_AND_CHECKPOINTS.md'):
        text = (ROOT / 'docs' / name).read_text(encoding='utf-8')
        assert len(text) > 1100
        assert '\x00' not in text
    assert 'physical-ai-vla' in (ROOT / 'pyproject.toml').read_text()
    assert 'model_unverified' in (ROOT / 'physical_ai_lab/vla_bridge.py').read_text()
