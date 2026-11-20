"""Regression: importing the Academy and managing its lifecycle must work
with the FastAPI versions allowed by pyproject.toml.
"""
from fastapi.testclient import TestClient

from physical_ai_lab import app as academy_app


def test_app_starts_and_closes_studio_with_lifespan(monkeypatch):
    calls = []

    class Studio:
        def stop(self):
            calls.append("stopped")

    monkeypatch.setattr(academy_app, "_studio", Studio())
    with TestClient(academy_app.app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Physical AI" in response.text
        assert calls == []
    assert calls == ["stopped"]
