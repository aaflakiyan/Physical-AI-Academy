# Installation: Windows, Linux, macOS, Codespaces

## Requirements

Python 3.11–3.14 (3.14 smoke CI configured; verification pending), Git and internet for the first package installation, and an ordinary computer. No NVIDIA GPU, ROS 2 or Isaac Sim needed. Tested automatically on Windows, macOS and Ubuntu in GitHub Actions once the pull request workflow runs. A green CI badge should only be claimed after the workflow has passed.

From the **repository root**:

```bash
python -m venv .venv
```

Activate the virtual environment:

- **Windows PowerShell:** `.venv\\Scripts\\Activate.ps1`
- **Linux / macOS:** `source .venv/bin/activate`

Then install and start:

```bash
python -m pip install --upgrade pip
python -m pip install -e '.[dev,studio]'
physical-ai-doctor
python -m pytest -q
python -m uvicorn physical_ai_lab.app:app --port 8000
```

Open **http://localhost:8000** in your browser. In Codespaces, forward port 8000, open the forwarded URL and ensure visibility is private unless you intentionally want to share the single-user simulation.

**Windows note:** use `py -3.11 -m venv .venv` if `python` points to an unsupported installation. PowerShell execution policy can prevent activation; you may instead run `.venv\\Scripts\\python.exe -m pip ...` and `.venv\\Scripts\\python.exe -m uvicorn ...` without activation.

**macOS note:** use a supported 3.11+ Python distribution appropriate to Apple Silicon or Intel.

## First moving arm and real live 3D MuJoCo Studio\n\nFor the **actual same-session browser 3D view**, start Uvicorn, open Lab 01, click **Start live 3D** and then **Open 3D MuJoCo viewer**. The viewer runs on port **8080** and is linked to that lab's current physics state. Browser WebGL 2 is required but the Python host does not need a display or GPU. See [all supported platforms including Docker Desktop on Windows](RUN_WITH_3D.md).\n\n## Independent desktop viewer (optional)

Run `physical-ai-demo --scene reach --steps 1200` to advance real headless MuJoCo physics. For a live 3D **desktop** view of the demo's model/data, install `python -m pip install -e ".[render]"` and run `physical-ai-demo --scene reach --viewer` (macOS: `mjpython -m physical_ai_lab.demo --scene reach --viewer`). Standard labs do not require a viewer. See the [scene-by-scene progression](SCENE_PROGRESSION.md).

## Zero-install viewing (inspection only)

[MuJoCo Live](https://live.mujoco.org/) can open MJCF models in a browser. Load `physical_ai_lab/models/planar_arm.xml` by dragging the file into MuJoCo Live. This lets you view the model without Python, but **does not run the Academy's custom controller or sliders**. For the full interactive lab use the Python server, including via Codespaces.

## Troubleshooting

- **ModuleNotFoundError:** ensure your venv is activated, then reinstall `-e '.[dev]'` from the repository root.
- **Port in use:** change `--port 8001` and browse to the same port.
- **Doctor reports NOT READY:** `physical-ai-doctor --json` gives the missing package or actual MJCF load/step failure. The command deliberately exits non-zero when physics is unavailable.
- **HTTP 503 / engine unavailable:** the Python server started but the actual MuJoCo model could not initialise. From the same virtual environment run `physical-ai-doctor --json`, `python -m pip show mujoco-core` and `python -c "import mujoco; print(mujoco.__version__)"`. Correct the reported dependency/model error, restart the server and check `/api/health`; it returns HTTP 503 while physics is unavailable.
- **Simulation gets stuck:** press Reset and lower controller gain or sensor noise. Capture `results/benchmark.json` before filing an issue.
- **Codespaces idle or closed:** Codespaces is not a permanently hosted public site; reopen it and start the server.

For course publication, do not expose the single-user API to the public internet without authentication and session isolation.

## Devcontainer integration

The repository has `.devcontainer/physical-ai-academy/devcontainer.json`. On GitHub, open **Code → Codespaces → ... → New with options**, select the Academy configuration when available, and create the environment. The browser interface uses forwarded port 8000. If the setup UI does not expose named configurations, use the manual Codespaces instructions above.

**Windows Smart App Control:** a `WinError 4551` block of `mujoco/plugin/sdf_plugin.dll` is a Windows 11 policy problem, not proof the simulator was installed incorrectly or Python 3.14 is unsupported. Follow [the dedicated Windows recovery guide](WINDOWS_SMART_APP_CONTROL.md) for a supported Python 3.14 Codespace or WSL2 setup. Do not disable Windows security to make an educational example work.
