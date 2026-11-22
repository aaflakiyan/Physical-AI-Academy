"""First lab must work from port 8000 without connecting to optional Studio.

These tests protect the beginner flow and honestly distinguish the MuJoCo
physics state from an original-mesh renderer or an AI object detector.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import importlib.util

import pytest
from fastapi.testclient import TestClient

from physical_ai_lab.app import app


class _Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "script" and "src" in attrs:
            self.scripts.append(attrs["src"])


def test_first_lab_is_one_page_on_port_8000():
    with TestClient(app) as client:
        resp = client.get("/")
        assert resp.status_code == 200
        page = resp.text
        parsed = _Ids()
        parsed.feed(page)
        assert len(set(parsed.ids)) == len(parsed.ids), "Duplicate DOM IDs"
        for element in (
            "webgl-view", "state-view", "follow-start", "follow-hold",
            "error-plot", "feedback-visual", "real-code",
            "learning-goal", "prediction", "theory", "quiz-question",
            "lab01-story", "lab01-steps",
        ):
            assert element in parsed.ids
        assert parsed.scripts.index("/static/ur10e_webgl.js") < parsed.scripts.index(
            "/static/ur10e.js"
        )
        assert "REAL-WORLD MOTIVATION" in page
        assert "<details" in page and 'id="studio-advanced"' in page
        assert "optional" in page.lower()
        # Both complete viewer scripts must be served by the Academy itself.
        for filename in ("ur10e_webgl.js", "ur10e.js", "ur10e.css"):
            asset = client.get("/static/" + filename)
            assert asset.status_code == 200, filename
        gl = client.get("/static/ur10e_webgl.js").text
        assert "webgl2" in gl
        assert "state.links_xyz_m" in gl
        assert "state.target_xyz_m" in gl
        assert "state.tcp_xyz_m" in gl
        assert "http://localhost:8080" not in gl
        script = client.get("/static/ur10e.js").text
        assert "webglViewer.render(data, measuredTargetTrail, measuredTcpTrail)" in script
        assert "webglCanvas.hidden = true" in script
        assert 'endpoint + "/follow"' in script


def test_first_lab_teaches_core_ideas_without_dumping_the_whole_source():
    with TestClient(app) as client:
        page = client.get("/").text
        js = client.get("/static/ur10e.js").text
        css = client.get("/static/ur10e.css").text

    # A short runnable experiment first; equations and important code follow.
    assert 'id="lesson-fast-track"' in page
    assert 'id="math-fundamentals"' in page
    assert 'id="code-study"' in page
    assert 'id="code-study-other"' in page
    assert 'id="code-other"' in page
    assert 'id="lesson-takeaways"' in page
    assert 'id="jog-controls"' in page
    assert 'id="camera-quality"' not in page
    assert page.index('id="lesson-fast-track"') < page.index('id="math-fundamentals"')
    assert page.index('id="math-fundamentals"') < page.index('id="code-study"')
    # Full source is accessible without printing hundreds of lines inline.
    assert 'href="/api/ur10e/01/controller.py"' in page
    assert 'id="source-complete-code"' not in page
    assert 'renderSourceHighlights' in js
    assert '$("code-study-other").hidden = isFeedbackLab' in js
    assert '$("code-other").textContent = codeSnippets[lesson]' in js
    assert 'source-complete-code' not in js
    assert '.lesson-fast-track' in css and '.code-focus-line' in css


def test_one_canonical_install_guide_and_fifteen_lab_links():
    root = Path(__file__).resolve().parents[1]
    readme = (root / "README.md").read_text(encoding="utf-8")
    start = (root / "docs" / "START_HERE.md").read_text(encoding="utf-8")
    lesson = (root / "docs" / "LESSON_01.md").read_text(encoding="utf-8")
    assert readme.count("git clone https://github.com/aaflakiyan/Physical-AI-Academy.git") == 1
    assert "docker compose up -d --build" in readme
    assert "No local Python" in readme
    assert "http://localhost:8000/" in readme
    assert "dockerDesktopLinuxEngine" in readme
    assert len([line for line in readme.splitlines() if line.startswith("| [")
                and " · " in line]) == 15
    assert "git clone" not in start and "docker compose up" not in start
    assert "git clone" not in lesson and "docker compose up" not in lesson
    assert "not a camera-detected part" in readme
    assert "synthetic" in lesson.lower()
    assert "3 × 6" in lesson


@pytest.mark.skipif(importlib.util.find_spec("mujoco") is None,
                    reason="Requires real MuJoCo physics, never a mock")
def test_in_page_3d_has_finite_real_joint_positions():
    from physical_ai_lab.ur10e_engine import UR10eLab
    import numpy as np

    lab = UR10eLab(lesson="01", seed=42)
    lab.set_target_tracking(True)
    before = lab.snapshot()
    lab.step(100)
    after = lab.snapshot()
    assert after["time_s"] > before["time_s"]
    assert len(after["links_xyz_m"]) == 8
    assert np.isfinite(after["links_xyz_m"]).all()
    assert np.isfinite(after["tcp_xyz_m"]).all()
    assert np.isfinite(after["target_xyz_m"]).all()
    assert np.linalg.norm(
        np.asarray(after["target_xyz_m"]) - np.asarray(before["target_xyz_m"])
    ) > 1e-4
