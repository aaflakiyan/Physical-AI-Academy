"""CI smoke test for actual MuJoCo Studio WebViewer attachment.

Tests the headless Studio thread with a real lab state. Browser WebGL rendering
must still be checked separately in a browser; this is not a visual test.
"""
from __future__ import annotations

import json
import time

from .engine import ReachingLab
from .studio_bridge import StudioBridge


def main() -> int:
    lab = ReachingLab(seed=42)
    studio = StudioBridge(port=8080)
    try:
        status = studio.start("reach", lab)
        if not status["available"]:
            raise RuntimeError("Studio viewer did not initialise")
        for _ in range(10):
            lab.step(10)
            studio.sync("reach", lab)
        lab.configure(target=(0.38, 0.25))
        studio.sync("reach", lab)
        time.sleep(0.15)  # allow the headless thread to report startup failure
        if not studio.running():
            raise RuntimeError("MuJoCo Studio WebViewer stopped unexpectedly")
        print(json.dumps({
            "engine": "MuJoCo real physics",
            "renderer": "MuJoCo Studio WebViewer (headless thread)",
            "studio_running": True,
            "model": lab.model.names if False else "planar_arm.xml",
            "steps": 100,
            "time_s": lab.snapshot()["time_s"],
            "browser_render_tested": False,
        }, indent=2))
        return 0
    finally:
        studio.stop()


if __name__ == "__main__":
    raise SystemExit(main())
