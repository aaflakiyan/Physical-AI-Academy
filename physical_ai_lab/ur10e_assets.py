"""Install Google DeepMind MuJoCo Menagerie's pinned UR10e visual meshes.

CPU-only physics can fall back to the real UR10e's simplified collision geoms.
Normal Docker/Codespaces installation downloads the 20 official OBJ meshes
exactly once, verifies each original Git blob SHA-1 and then runs offline.
No dynamic source execution or unverified model substitutions.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE_REPO = "google-deepmind/mujoco_menagerie"
SOURCE_COMMIT = "370c43965323c0944b433b202aac5058b5f907a9"
ROOT = Path(__file__).resolve().parent / "models" / "ur10e"
ASSET_DIR = ROOT / "assets"
ASSETS = {
    "base_0.obj": "0d5c834be9c7214d7c6bf47972a4b4c92204b805",
    "base_1.obj": "27804febdd8f71a4c6271bcdb7e7065ec29b22d0",
    "shoulder_0.obj": "3b64b085211834653f12e617f6ac1aaa97e9d81a",
    "shoulder_1.obj": "b0fe80066801a6b6ae65e0f3a070e965fb2b4ae8",
    "shoulder_2.obj": "4217590f8be8bc32ee434a1ce4185c400eb2fe61",
    "upperarm_0.obj": "7851e4cfc14ad88f7fd727f2d3f75244f0f06d78",
    "upperarm_1.obj": "cd638196e16f786685d918e67f281003b6684316",
    "upperarm_2.obj": "dea989b31a3369b7087e4b16f2cf43477980e17a",
    "upperarm_3.obj": "0bebc754ff6bb7e83bacfaf3acd41bd7cd5237f9",
    "forearm_0.obj": "07d8b8481c8f5d4bacd675f05f9dc8132960d01b",
    "forearm_1.obj": "e5f615e0183c9818e56a971b95b9b340ca13271a",
    "forearm_2.obj": "50a6c83ac6d49e3242c557f575221245b83c83b4",
    "forearm_3.obj": "f2496913d2e33a71dc95d26b263b649bcd9788bf",
    "wrist1_0.obj": "c2f18f641ac4bf53579fbeb8c674f70e66f35cd2",
    "wrist1_1.obj": "9b9d7e9ef98cb7cf603b8ddcde079a68cb3dbdb0",
    "wrist1_2.obj": "16fc91485f407b6b37312598f007e5fb4caca06e",
    "wrist2_0.obj": "eb754862423fa814f420a6d3b67b4a79dd783389",
    "wrist2_1.obj": "11d6429c52647df8fe9694655c6fe1bc7c3c9471",
    "wrist2_2.obj": "7ea12ad79a0e6567d23d819753b2fe92d4cbb724",
    "wrist3.obj": "6d868969ab4b125a6510f5345dbce47e5a42c4b5",
}


def git_blob_digest(content: bytes) -> str:
    """Use the same object hash as git, not a raw file SHA-1."""
    prefix = f"blob {len(content)}\0".encode("ascii")
    return hashlib.sha1(prefix + content).hexdigest()


def valid_assets() -> bool:
    return all(
        (ASSET_DIR / name).is_file()
        and git_blob_digest((ASSET_DIR / name).read_bytes()) == digest
        for name, digest in ASSETS.items()
    )


def install_assets(*, attempts: int = 3, print_progress: bool = True) -> int:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    completed = 0
    for name, digest in ASSETS.items():
        destination = ASSET_DIR / name
        if destination.is_file() and git_blob_digest(destination.read_bytes()) == digest:
            completed += 1
            continue
        url = (
            "https://raw.githubusercontent.com/"
            f"{SOURCE_REPO}/{SOURCE_COMMIT}/universal_robots_ur10e/assets/{name}"
        )
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                request = Request(url, headers={"User-Agent": "Physical-AI-Academy-UR10e/1.0"})
                with urlopen(request, timeout=40) as response:
                    payload = response.read(24_000_001)
                if len(payload) > 24_000_000:
                    raise RuntimeError(f"{name} exceeded 24 MB safety limit")
                actual = git_blob_digest(payload)
                if actual != digest:
                    raise RuntimeError(f"{name} checksum mismatch: {actual} != {digest}")
                temporary = destination.with_suffix(".obj.partial")
                temporary.write_bytes(payload)
                os.replace(temporary, destination)
                completed += 1
                last_error = None
                break
            except (OSError, HTTPError, URLError, RuntimeError) as exc:
                last_error = exc
                if attempt + 1 < attempts:
                    time.sleep(0.25 * (attempt + 1))
        if last_error is not None:
            raise RuntimeError(
                f"Could not download verified official UR10e mesh {name}: {last_error}. "
                "The Academy can still run its original planar lessons or load "
                "UR10e collision-geometry fallback. Retry when online."
            ) from last_error
        if print_progress:
            print(f"[UR10e] Verified {completed}/{len(ASSETS)}: {name}", flush=True)
    return completed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install verified official UR10e meshes")
    parser.add_argument("--verify", action="store_true", help="Check local meshes without network")
    parser.add_argument("--install", action="store_true", help="Download missing/invalid meshes")
    args = parser.parse_args(argv)
    if args.verify:
        ok = valid_assets()
        print(f"UR10e official visual assets: {'verified' if ok else 'missing or invalid'}")
        return 0 if ok else 1
    if not args.install:
        parser.print_help()
        return 2
    try:
        count = install_assets()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Verified {count} official UR10e meshes from pinned Menagerie commit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
