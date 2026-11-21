# Start here — move a real UR10e in MuJoCo

Use the single supported `main` checkout. The Academy starts with the **six-joint Universal Robots UR10e** (Google DeepMind MuJoCo Menagerie model). Your first three labs build on the same robot: **control → perception uncertainty → obstacle planning**. The simulation runs on a laptop without a physical robot, NVIDIA GPU or paid AI service. The lessons and measurements appear beside an optional official 3D MuJoCo Studio view.

The existing two-joint exercises are preserved under `/legacy/planar`, `/legacy/lab02` and `/legacy/lab03`. The other 12 labs still use their established robot models. See [exact implementation status](SCENE_PROGRESSION.md).

## Windows: easiest local route (Docker Desktop, Linux containers)

This route avoids Smart App Control blocking native Windows MuJoCo DLLs. You need Git, Docker Desktop running with its Linux/WSL2 engine, and access to the private Academy repository. In PowerShell:

```powershell
# Only clone if you have not already downloaded the repository:
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy

git fetch origin
git switch main
git pull --ff-only
docker version  # must report BOTH Client and Server
docker compose up --build
```

If you already have a checkout at `D:\Physical-AI-Academy`, use `cd D:\Physical-AI-Academy` instead of cloning. There is no need to delete your existing virtual environment. The Docker build verifies MuJoCo physics and tries to download/checksum-verify the source UR10e visual meshes once. If the mesh download is unavailable, the page explicitly labels the simplified UR10e collision-geometry view.

Open **http://localhost:8000**. The left panel is the live MuJoCo simulation area and the right panel is the complete lesson. Press **Start live MuJoCo 3D**. If the iframe is blank, click **Open 3D in separate tab** (same simulation state). Keep ports 8000 and 8080 private; they have no user authentication.

To stop: press Ctrl+C in the Docker terminal or run `docker compose down`. For Docker daemon errors, check Docker Desktop itself and its Linux engine before rebuilding. [Windows troubleshooting](RUN_WITH_3D.md).

## Linux, macOS, or authorised WSL2 Python environment

Requires Python 3.11–3.14, Git, internet for initial install, and repository access.

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
git switch main
git pull --ff-only
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,studio]"
python -m physical_ai_lab.ur10e_assets --install
python -m physical_ai_lab.doctor --json
python -m physical_ai_lab.ur10e_smoke --steps 1000
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

The asset installation uses a pinned Menagerie revision and verifies all 20 original OBJ mesh files. If it fails (no internet), you can still run the UR10e mechanical model using its collision-geometry fallback; the installed package and source MJCF remain available. Open **http://localhost:8000**.

## What happens in the first lessons?

| Lab | UR10e simulator scene | What you do |
| --- | --- | --- |
| **01 — Robot control** | `ur10e/academy_reach.xml` | Change the TCP's XYZ target, control gain, observe six joint angles and true position error |
| **02 — Perception uncertainty** | `ur10e/academy_vision.xml` | Add synthetic target noise and missing observations to the same robot; compare errors |
| **03 — Collision-aware planning** | `ur10e/academy_plan.xml` | Add a physical obstacle; compute a sampled collision-checked joint-space waypoint route |

**Lab 02 limitation:** Synthetic observations are not actual camera-rendered detections. **Lab 03 limitation:** The bounded discrete planner is not certified collision avoidance. The orange target marker is not a graspable cup. The servo model is educational, not validated for a real industrial robot.

When finished, continue through Labs 04–15 in the Academy. Their specialist embodiments remain intentionally separate until the corresponding UR10e observation/action contracts and physical tasks are validated.

## When something fails

- **Docker Desktop Linux engine missing:** `docker version` must show Client and Server; start Docker Desktop and confirm Linux containers/WSL2 support.
- **App does not start:** read the first Docker build/uvicorn traceback. The Dockerfile preflights the UR10e MuJoCo simulation and checks the API before startup.
- **UR10e 3D looks like simplified cylinders:** original meshes could not be fetched or verified. Check `python -m physical_ai_lab.ur10e_assets --verify` in the container; the fallback is explicitly labelled.
- **Viewer frame is blank:** use **Open 3D in separate tab**; cross-origin isolation restrictions can prevent embedded WebAssembly. Ensure the Studio port 8080 is reachable and private.
- **Python import raises Windows `WinError 4551`:** Windows Smart App Control has blocked a native DLL. Use Docker/WSL2/Codespaces rather than disabling security. [Explanation and recovery](WINDOWS_SMART_APP_CONTROL.md).
- **Port 8000 already in use:** stop the previous Academy server; do not start two apps using the same local port.

### Read more (optional)

- [UR10e source model and licence](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
- [MuJoCo 4.0 Python API](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [Official MuJoCo Studio WebViewer](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html)
- [Detailed UR10e hands-on lesson](UR10E_LEARNING_PATH.md)
- [Full Windows/Docker/WSL2/Codespaces setup](RUN_WITH_3D.md)
