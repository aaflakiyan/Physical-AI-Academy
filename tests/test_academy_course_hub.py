"""The Academy course hub must be a genuine, navigable curriculum.

These checks are intentionally independent of GPU, native MuJoCo rendering
and network downloads, so navigation failures do not hide behind physics.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re

from fastapi.testclient import TestClient

from physical_ai_lab.app import app

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "physical_ai_lab" / "web"


class _Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.ids.append(data["id"])
        if tag == "a" and "href" in data:
            self.links.append(data["href"])


def test_curriculum_hub_assets_and_working_first_lab():
    with TestClient(app) as client:
        page = client.get("/course")
        assert page.status_code == 200
        assert "text/html" in page.headers["content-type"]
        html = page.text
        parsed = _Markup()
        parsed.feed(html)
        assert len(parsed.ids) == len(set(parsed.ids)), "Duplicate IDs in course page"
        for element in (
            "hero-title", "curriculum", "pathway", "lab-search",
            "phase-sections", "no-matches", "review-progress",
            "review-count", "reset-review", "result-count",
        ):
            assert element in parsed.ids
        assert "/" in parsed.links, "First lab must be directly launchable"
        assert "/static/course.css" in html
        assert "/static/course.js" in html
        assert "not live MuJoCo rendering" in html or "not simulation" in html
        for asset in ("course.css", "course.js"):
            response = client.get("/static/" + asset)
            assert response.status_code == 200, asset
        # This route must not replace the working MuJoCo lab on /.
        root = client.get("/")
        assert root.status_code == 200
        assert 'id="mujoco-frame"' in root.text
        assert 'href="/course"' in root.text


def test_all_fifteen_real_lab_routes_are_in_the_searchable_catalogue():
    js = (WEB / "course.js").read_text(encoding="utf-8")
    entries = [int(n) for n in re.findall(r'^\s*\[(\d+),"(?:foundation|learning|intelligence|human)"', js, re.M)]
    assert entries == list(range(1, 16))
    assert 'link.href=n===1?"/":"/lab"+n2(n)' in js
    assert 'textContent' in js
    assert 'aria-pressed' in js
    assert 'localStorage' in js and 'physical-ai-academy-reviewed-v1' in js
    assert "not an exam result" in js or "never an exam result" in js
    assert not re.search(r"eval\(|new Function\(", js)
    for n in range(4, 16):
        page = (WEB / f"lab{n:02}.html").read_text(encoding="utf-8")
        assert 'href="/course"' in page, f"Lab {n:02} has no syllabus return link"


def test_course_is_offline_ready_and_classifies_simulation_honestly():
    html = (WEB / "course.html").read_text(encoding="utf-8")
    css = (WEB / "course.css").read_text(encoding="utf-8")
    js = (WEB / "course.js").read_text(encoding="utf-8")
    assert "http://" not in css and "https://" not in css
    assert "https://fonts.googleapis.com" not in html
    assert "MuJoCo physics" in js
    assert "synthetic sensing" in js.lower() and "Capture real MuJoCo RGB images" in js
    assert "Agent fixtures" in js
    assert "Trained student" in js
    assert "not pretrained VLMs" in js
    assert "One connected skill set" in html
    assert 'aria-label="Course chapters"' in html
    assert "ILLUSTRATIVE KINEMATIC SCHEMATIC" in html
    assert len(re.findall(r'data-phase="', html)) == 5


def test_lab01_guided_learning_uses_measured_state_and_does_not_change_camera():
    html = (WEB / "ur10e.html").read_text(encoding="utf-8")
    js = (WEB / "ur10e.js").read_text(encoding="utf-8")
    for element in ("guided-lab", "record-sample", "clear-samples",
                    "notebook-rows", "notebook-summary", "guided-live-value"):
        assert f'id="{element}"' in html
    assert len(re.findall(r'data-guided-step="', html)) == 4
    assert 'id="experiment-notebook" hidden' in html
    assert '$("experiment-notebook").hidden = id !== "measure"' in js
    assert "recordedMeasurements.push" in js
    assert "state.time_s" in js
    assert "state.error_m" in js
    assert "target_offset_xyz_m" in js
    assert "timeGap>0.1" in js
    assert 'id="mujoco-frame"' in html
    assert 'id="jog-controls"' in html
    assert '" /frame.jpg?"' not in js
    assert '"/frame.jpg?"' in js
    assert "cameraQuality" not in js
    # Keep the exact last user-confirmed working CPU camera settings.
    from physical_ai_lab.ur10e_camera import _WIDTH, _HEIGHT
    assert (_WIDTH, _HEIGHT) == (640, 360)


def test_readme_still_preserves_canonical_install_and_labs():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.count("git clone https://github.com/aaflakiyan/Physical-AI-Academy.git") == 1
    assert "docker compose up -d --build" in readme
    assert "localhost:8000/course" in readme
    assert len([line for line in readme.splitlines()
                if line.startswith("| [") and " · " in line]) == 15
