# Run the Academy with real MuJoCo 3D on Windows, macOS or Linux

The Academy's **core** uses MuJoCo physics and runs headlessly. The **default Labs 01–03 now use the same six-joint UR10e** from MuJoCo Menagerie. The teaching page has an orbitable schematic 3D view of measured MuJoCo positions **beside** the lesson. The higher-detail official Studio viewer is optional and requires the `studio` package extra. It renders the same authoritative MuJoCo model and data that the controllers step, not an independent animation. Because browsers may restrict cross-origin WebAssembly embedding, the panel also offers **Open 3D in separate tab**. The original two-joint educational diagrams remain available under /legacy routes.

No NVIDIA GPU or pretrained AI model downloads are needed. The visual UR10e meshes are initially downloaded from a pinned, checksum-verified Menagerie revision; an explicitly labelled collision-geometry fallback works if offline. The **user's browser needs WebGL 2**; the machine running Python Studio WebViewer needs no graphical desktop or GPU. [MuJoCo's official documentation](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html) explains the architecture.

## Which setup should I choose?

| Route | Good for | One-time requirement | Python 3.14? | Offline after install? |
| --- | --- | --- | --- | --- |
| **Docker Desktop / Linux container** | Windows learner who wants a repeatable local setup | Docker Desktop with Linux containers and WSL2 virtualisation | Yes (image pins 3.14) | Yes for core lessons and 3D web viewer |
| **WSL2 + Python** | Windows learner who wants native-like Python development | Ubuntu/WSL2 and Python + pip | Yes with a Python 3.14 interpreter installed in WSL2 | Yes after packages install |
| **GitHub Codespaces** | Quick first run; no local Linux configuration | Internet, repository access and a Codespaces allowance | Yes (devcontainer uses 3.14) | No; hosted service |
| Native Windows | Computers where Windows permits the MuJoCo native DLLs | Python and `pip` | Yes subject to tests and OS policy | Yes |
| **MuJoCo Live** | Immediate zero-install model exploration, including Windows | Modern WebGL-capable browser | No Python needed | Depends on browser cache; **does not run Academy Python controllers** |

**For Windows Smart App Control Error 4551:** the operating system is blocking `sdf_plugin.dll`, not rejecting Python 3.14. Choose a Linux environment, or obtain a trusted and approved native MuJoCo release. Do **not** disable OS security. See [Windows recovery](WINDOWS_SMART_APP_CONTROL.md).

### Option A — Windows + Docker Desktop (local, consistent, Python 3.14)

1. Install [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) and use **Linux containers**. Enable the supported WSL2 backend. This may require administrator rights and virtualisation support; Docker Desktop licensing conditions depend on organisation size.
2. Open **Docker Desktop** from the Windows Start menu and wait until the **Linux Docker Engine** is running. Confirm **Settings → General → Use the WSL 2 based engine** where supported. **Before** running the Academy, confirm `docker version` displays both **Client** and **Server** and `docker info` succeeds. If the server is unavailable, do not start `docker compose up`; Docker has not started yet.

   **If you see `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`**, it means the Docker CLI cannot reach the Linux engine. Open Docker Desktop first. If the app shows an engine-startup error, check `wsl --status` and `wsl --list --verbose`; if Docker is running but PowerShell targets the wrong context, inspect `docker context ls` and choose `docker context use desktop-linux` when that context exists. See [Docker's official WSL2 backend instructions](https://docs.docker.com/desktop/features/wsl/) and [troubleshooting](https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/topics/). Do **not** disable Windows security or assume that reinstalling MuJoCo will fix a stopped Docker engine.

3. In PowerShell, use your authorised checkout on the current feature branch or clone if you have repository access:

```powershell
git clone -b academy/first-run-and-course-contract-2026-11 https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
docker compose up --build
```

4. Open **http://localhost:8000/learn**, then **Lab 01**. Click **Start live MuJoCo 3D**, then **Open 3D in separate tab** if necessary. Keep the two browser tabs open side by side if convenient. Port 8080 is reserved for the official WebViewer; both ports are **bound to 127.0.0.1** on your computer.

If the project is already cloned, use `git switch academy/first-run-and-course-contract-2026-11` instead of cloning again. `docker compose down` stops the service. No Windows Python, native MuJoCo DLL or NVIDIA GPU is required to use the Linux container.

**Verification:** the Docker image build runs `physical_ai_lab.doctor` and fails if real physics cannot step. Python and Studio are installed in the same image; no separate environment activation is needed.

**Docker container exits with `AttributeError: 'FastAPI' object has no attribute 'add_event_handler'`:** your checkout contains an older Academy startup implementation. The Academy now uses FastAPI's `lifespan` context manager, and the Docker image build checks the actual web app's health endpoint. In PowerShell:

```powershell
cd D:\\Physical-AI-Academy
git fetch origin
git switch academy/first-run-and-course-contract-2026-11
git pull --ff-only
docker compose down
docker compose up --build
```

Do not downgrade FastAPI to work around this error. If the updated build still fails, copy the **first** traceback and the Docker build output; the new preflight deliberately fails before container startup when the web application is broken.

### Option B — Windows + WSL2 (local developer workflow)

Follow [Microsoft's WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install), open Ubuntu and use **Linux** Python:

```bash
cd /mnt/d/Physical-AI-Academy
python3 -m venv .venv-linux
source .venv-linux/bin/activate
python -m pip install -e ".[dev,studio]"
python -m physical_ai_lab.doctor --json
python -m uvicorn physical_ai_lab.app:app --host 0.0.0.0 --port 8000
```

If Ubuntu is missing the `venv` or `pip` packages, run `sudo apt update && sudo apt install -y python3-venv python3-pip`. `python3` uses your Linux distribution's version, which may **not** be 3.14. For a specifically Python 3.14 experience install 3.14 **inside WSL** before making the environment, or use Docker's pinned image.

Open **http://localhost:8000** in a Windows browser. Studio runs on port 8080; ensure both WSL ports are accessible through Windows localhost forwarding. If not, use the documented WSL networking options.

### Option C — Codespaces (cloud; convenient, not always free)

In GitHub, choose the Academy's **Python 3.14** devcontainer when starting a Codespace for this feature branch. The image installs `.[dev,studio]`, and ports **8000** (learning portal) and **8080** (MuJoCo Studio) are forwarded with **private** visibility. Open port 8000 to use the course; select **Start live MuJoCo 3D** and open the 8080 link if necessary. If the automatic port link does not resolve, open port 8080 from the Codespaces **Ports** tab instead.

Codespaces has finite monthly allowances; verify your account quota or charges before starting a long-running course. It is not an offline Windows solution.

### Option D — Native Windows (where the binary is permitted)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,studio]"
.\.venv\Scripts\python.exe -m physical_ai_lab.doctor --json
.\.venv\Scripts\python.exe -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

If the doctor reports Windows App Control blocked the bundled library, **stop**. Changing Python or reinstalling repeatedly will not reliably fix that policy. Follow the supported Linux routes above.

### Option E — No Python installation: explore the genuine 3D physics model

Open [MuJoCo Live](https://live.mujoco.org/) in a supported browser. Obtain the standalone Academy MJCF file `physical_ai_lab/models/planar_arm.xml` from your authorised repository checkout, or download it from **Lab 01 → Download the MuJoCo scene (MJCF)** when your Academy portal is running. Drop the XML into MuJoCo Live.

This is **real browser-based MuJoCo simulation**, not a screenshot or a custom 3D renderer. However, the course's Python DLS controller, evaluation metrics, synthetic vision and agentic exercises **do not automatically run in MuJoCo Live**. It is an inspection/physics exploration route only.

## How the live 3D link works

The user presses **Start live MuJoCo 3D** in Lab 01, 02 or 03. The local Academy Python server launches the official Studio WebViewer on port 8080 and publishes that lab's exact MuJoCo model and state.

1. The learner presses **Open 3D MuJoCo viewer**. The Studio client runs WebGL 2 in the new browser tab.
2. The learner changes targets, gains, resets or steps physics in the Academy tab; the same model/data is synchronised to the 3D tab.
3. Moving the target changes an `MjModel` site rather than a joint state. The integration republishes the model when that site's geometry changes so the 3D target marker stays in the right place.
4. Opening the 3D viewer for Lab 02 or Lab 03 selects that lab's scene; only the currently selected scene is mirrored. Other labs are independent until specifically integrated.
5. You can inspect contact geometry and cameras in Studio, but the browser 3D view **does not turn the Lab 02 synthetic RGB camera into a rendered MuJoCo camera**.

### Viewer security and limitations

**MuJoCo WebViewer has no built-in authentication and binds broadly.** Do not expose its port publicly. Docker Compose binds it to loopback, and Codespaces configures port 8080 as **private**. WSL2 should be used only on a trusted machine/network. Studio's browser client needs HTTPS (for remote Codespaces) or localhost and COOP/COEP headers for its WebAssembly threads; avoid embedding it inside an arbitrary iframe or forwarding it over untrusted HTTP.

The Studio bridge is a **single-user development feature**. It is not a hosted multi-student service or a security boundary. The student controls the authoritative physics through the Academy, not through a second independent replay. The optional viewer's failure should not prevent the core physics experiments from working.

## Validation

For any native, WSL, Codespaces or Docker route:

```bash
python -m physical_ai_lab.doctor --json
python -m physical_ai_lab.demo --scene reach --steps 1200
python -m physical_ai_lab.studio_smoke
```

`studio_smoke` starts the real headless MuJoCo Studio server, runs real physics, synchronises the target and stops. **It does not test the WebGL pixels in a browser.** Final browser confirmation requires opening the live 3D tab in a recent browser with WebGL 2 support.

### Read more (optional)

- [Official MuJoCo Studio WebViewer](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html)
- [Official MuJoCo Live](https://live.mujoco.org/)
- [WSL2 setup](https://learn.microsoft.com/en-us/windows/wsl/install)
- [Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
- [GitHub Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)
