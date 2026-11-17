from pathlib import Path
from physical_ai_lab.app import WEB
from physical_ai_lab.engine import MODEL_PATH


def test_shipped_assets_and_source_files():
    assert MODEL_PATH.is_file(), f"Missing packaged MuJoCo model: {MODEL_PATH}"
    assert (WEB / 'index.html').is_file(), "Missing packaged lab HTML"
    assert (WEB / 'app.js').is_file(), "Missing packaged browser JS"
    assert (WEB / 'style.css').is_file(), "Missing packaged CSS"


def test_essential_docs_exist():
    root = Path(__file__).parents[1]
    for p in ['README.md', 'LICENSE', 'docs/LESSON_01.md', 'docs/PLATFORMS.md', 'docs/ARCHITECTURE.md']:
        assert (root / p).is_file(), p
