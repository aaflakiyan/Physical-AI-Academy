"""Keep the public course order, quick starts and links truthful.

These are documentation contracts; they do not substitute for MuJoCo tests.
"""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
LESSONS=ROOT/"docs"

def test_readme_is_a_clear_course_entry_not_a_legacy_lab_dump():
    body=(ROOT/"README.md").read_text(encoding="utf8")
    assert body.startswith("# Physical AI Academy\n\n![")
    assert "docs/START_HERE.md" in body
    assert "docs/COMPLETION_CRITERIA.md" in body
    assert len(body)<13000
    assert "## The 15-lab curriculum" in body
    assert "Cosmos 3" in body
    assert "human + agent + robot" in body
    assert "Archived exercise: real MuJoCo RGB camera" not in body
    for i in range(1,16):
        assert f"docs/LESSON_{i:02d}.md" in body

def test_every_lab_has_a_fast_path_and_bidirectional_navigation():
    for i in range(1,16):
        body=(LESSONS/f"LESSON_{i:02d}.md").read_text(encoding="utf8")
        assert body.startswith(f"# Lab {i:02d}") or body.startswith(f"# Lab {i} ")
        assert "**Fast path:**" in body
        assert "**Evidence to inspect:**" in body
        assert "[All 15 labs](WHAT_NEXT.md)" in body
        if i>1:assert f"LESSON_{i-1:02d}.md" in body
        if i<15:assert f"LESSON_{i+1:02d}.md" in body

def test_core_study_materials_have_valid_relative_links():
    from pathlib import PurePosixPath
    for file in [ROOT/"README.md",*[
        LESSONS/name for name in ("START_HERE.md","FAST_TRACK.md",
        "WHAT_NEXT.md","LEARN_IN_90_MINUTES.md")]]:
        text=file.read_text(encoding="utf8")
        for url in re.findall(r"!?(?:\[[^\]]*\])\(([^)]+)\)",text):
            url=url.split("#",1)[0]
            if not url or "://" in url or url.startswith(("/", "mailto:")):
                continue
            path=(file.parent/url).resolve()
            assert path.is_file(),f"{file.relative_to(ROOT)} has broken local link: {url}"

def test_advanced_tracks_are_not_falsely_verified():
    b=(LESSONS/"COMPLETION_CRITERIA.md").read_text(encoding="utf8")
    assert "NOT FINISHED" in b
    assert "OpenXR" in b
    assert "Cosmos" in b
    assert "pretrained" in b.lower()
