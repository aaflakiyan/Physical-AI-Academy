"""Release-contract checks: CLI examples and CI must agree with installed commands."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_lab09_cli_documents_both_supported_transports():
    completed = subprocess.run([sys.executable, '-m', 'physical_ai_lab.learned_cli', '--help'],
                               check=True, capture_output=True, text=True)
    assert '--transport {direct,http}' in completed.stdout


def test_ci_and_guide_use_supported_transport():
    workflow = (ROOT / '.github/workflows/physical-ai-academy.yml').read_text()
    lesson = (ROOT / 'docs/LESSON_09.md').read_text()
    assert 'physical-ai-learned --train-episodes 800 --episodes 8 --transport http' in workflow
    assert '--transport http' in lesson and '--transport direct' in lesson
    assert 'physical-ai-embodiment --steps 250' in workflow


def test_current_roadmap_has_all_ten_lessons():
    roadmap = (ROOT / 'docs/WHAT_NEXT.md').read_text()
    for number in range(1, 11):
        assert f'LESSON_{number:02}.md' in roadmap
    assert 'not implemented' not in roadmap.lower()
