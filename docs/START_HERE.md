# Start here — install MuJoCo and move your first arm

**One route:** clone → install → verify physics → run a moving robot → open the browser → continue to Lab 02. The core needs no NVIDIA GPU, physical robot, paid AI service or headset. You do need Git, Python **3.11–3.14** (Python 3.14 full CI jobs are configured; results still require verification), internet for the first installation and access to this private GitHub repository.

**Using Windows?** If Windows Smart App Control blocks MuJoCo DLLs, use the [Python 3.14 Docker Desktop / WSL2 / Codespaces guide](RUN_WITH_3D.md) first. Docker Compose provides a local Windows-friendly route **without installing Python or MuJoCo on Windows**.\n\n## 1. Clone and create a Python environment

In a terminal:

```bash
git clone https://github.com/aaflakiyan/Physical-AI-Academy.git
cd Physical-AI-Academy
python -m venv .venv
```

Activate the virtual environment:

| Operating system | Command |
| --- | --- |
| macOS / Linux (Bash or Zsh) | `source .venv/bin/activate` |
| Windows PowerShell | `.\\.venv\\Scripts\\Activate.ps1` |
| Windows Command Prompt | `.venv\\Scripts\\activate.bat` |

Use `python3` on macOS/Linux if necessary, or `py -3.11 -m venv .venv` on Windows if `python` selects the wrong version. If PowerShell blocks activation, use `.\\.venv\\Scripts\\python.exe` to run pip and uvicorn without activating. **Do not install into one Python and launch the web server from another.**

## 2. Install MuJoCo and prove physics is available

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev,studio]"
physical-ai-doctor --json
```

The core uses `mujoco-core` without a graphics requirement. `.[studio]` installs **optional** official MuJoCo Studio for the new real browser 3D view. For just physics use `.[dev]`. The doctor loads the Academy's actual MJCF and advances simulation time. It should report `"course_ready": true` and `"physics": {"ok": true, ...}`. Do **not** interpret a running web server as proof that physics works.

## 3. Run the first arm controller in MuJoCo

```bash
physical-ai-demo --list
physical-ai-demo --scene reach --steps 1200 --out results/first-arm.json
```

The demo runs the same two-joint arm and feedback controller as Lab 01, advancing real MuJoCo physics and reporting initial/final target error and success. The cup is a **target marker**, not a graspable object; this is classical control, not a pretrained robot policy.

**Recommended real 3D view in the web Academy (no host graphics/GPU required):** Run the Python server in step 4, open **Lab 01**, click **Start live 3D**, then **Open 3D MuJoCo viewer**. The official viewer on port 8080 displays the **same** robot and physics state as the lesson's controls. The Studio client opens in a separate browser tab. To run on Windows despite Smart App Control, use the [Docker, WSL2 or Codespaces setup guide](RUN_WITH_3D.md).\n\n**Alternative optional 3D desktop viewer** (a separate CLI simulation):

```bash
python -m pip install -e ".[render]"
physical-ai-demo --scene reach --steps 1200 --viewer
```

On macOS use `mjpython -m physical_ai_lab.demo --scene reach --steps 1200 --viewer` for the second command. In this mode the viewer and the controller share the same MuJoCo model/data. The default headless simulation does not require this package or a display. [MuJoCo Live](https://live.mujoco.org/) can inspect MJCF models but does not execute the Academy's controller.

## 4. Open the browser lessons

Run this from the repository root in the **same activated environment**:

```bash
python -m uvicorn physical_ai_lab.app:app --host 127.0.0.1 --port 8000
```

Leave the server terminal running. Open **http://127.0.0.1:8000/learn**, then Lab 01; or visit **http://127.0.0.1:8000** directly. Click **Run physics**, reset, change the gain and compare measured target errors. The browser's 2D drawing uses actual MuJoCo joint positions but is **not a 3D renderer**. The **Studio 3D viewer on port 8080** is a separate browser tab mirroring this same lab physics state. The optional desktop `physical-ai-demo --viewer` CLI is an independent simulation.

## 5. Build on the robot in the next scenes

```bash
physical-ai-demo --scene vision --steps 1200 --out results/first-vision.json
physical-ai-demo --scene plan --steps 1800 --out results/first-plan.json
```

Lab 02 reuses the **same two-joint arm** with a **synthetic RGB** observation and the same underlying MuJoCo physics. Lab 03 adds an **obstacle** and a collision-checked joint-space planner to the same arm geometry. Explore them in the browser at `/lab02` and `/lab03`. Grasping and rail-learning later introduce different models when appropriate. See the [exact lab-to-scene map](SCENE_PROGRESSION.md).

## Troubleshooting

**Lab 01 says “Engine unavailable” / HTTP 503:** Stop the server with Ctrl+C, activate your project virtual environment and run:

```bash
python -m pip show mujoco-core
python -c "import mujoco; print(mujoco.__version__)"
physical-ai-doctor --json
```

- **Windows `[WinError 4551] An Application Control policy has blocked this file`:** [Go to the dedicated Windows 11 recovery guide](WINDOWS_SMART_APP_CONTROL.md) for **Python 3.14 Codespaces, WSL2, and native Windows** options. MuJoCo is installed but Windows blocked a binary or DLL during import. This is **not** a pip dependency error and Python 3.11 alone might not solve it. Reproduce the import failure, then in PowerShell run:
  
  ```powershell
  Get-WinEvent -FilterHashtable @{
      LogName = 'Microsoft-Windows-CodeIntegrity/Operational'
      Id = 3077
      StartTime = (Get-Date).AddMinutes(-30)
  } -ErrorAction SilentlyContinue | Select-Object -First 5 TimeCreated, Message | Format-List
  ```
  
  Policy ID `{0283ac0f-fff1-49ae-ada1-8a933130cad6}` identifies Windows 11 Smart App Control, including on personal computers. Look for the blocked file path in the event message (Microsoft: [App Control troubleshooting](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/operations/appcontrol-debugging-and-troubleshooting)). If this is an institution-managed PC, contact IT with the path and timestamp to request a policy review. Do **not** turn off system protections to make a lesson run. If nothing appears, check **Event Viewer → Applications and Services Logs → Microsoft → Windows → CodeIntegrity → Operational**, including Event 3089 for related signing details.
- If `mujoco-core` is missing, rerun `python -m pip install -e ".[dev]"` and inspect the full install error (network access and a supported Python installation are required).
- If MuJoCo imports but the doctor fails, read the reported MJCF/model/step error. Reinstalling is not necessarily the answer.
- If the doctor passes, restart Uvicorn from **the same virtual environment** and reload Lab 01. Check **http://127.0.0.1:8000/api/health**: it should return HTTP 200 and `"status":"ok"` only when the actual Lab 01 engine initialises.
- If there is no connection at all, check the terminal and port; try `--port 8001` if needed.
- If only the optional viewer fails, use the headless demo; macOS passive rendering requires `mjpython`.
- A failed private repository clone can reflect missing GitHub account permissions or authentication.

## Continue studying

[Lab 01](LESSON_01.md) → [Lab 02](LESSON_02.md) → [Lab 03](LESSON_03.md) → [all 15 labs](WHAT_NEXT.md). For shorter routes use the [90-minute orientation](LEARN_IN_90_MINUTES.md), [fast-track plan](FAST_TRACK.md) or [platform instructions](PLATFORMS.md). Read the [validation limitations](COMPLETION_CRITERIA.md) before interpreting benchmark results.

### Read more (optional)

[Official MuJoCo Python documentation](https://mujoco.readthedocs.io/en/4.0.1/python.html) · [MuJoCo Studio](https://mujoco.readthedocs.io/en/4.0.1/studio/) · [Python virtual environments](https://docs.python.org/3/library/venv.html)
