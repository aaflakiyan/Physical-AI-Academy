# Windows 11: MuJoCo blocked by Smart App Control

This page handles **the exact Windows problem diagnosed on 20 November 2026**. It does not advise weakening Windows application-control protections or editing MuJoCo's installed native libraries.

## What fails, and why

A learner with Python 3.14.6 and `mujoco-core==4.0.1` encountered:

```text
OSError: [WinError 4551] An Application Control policy has blocked this file
```

Windows **Code Integrity, Event 3077** identified `mujoco/plugin/sdf_plugin.dll` as the blocked binary under policy ID `{0283ac0f-fff1-49ae-ada1-8a933130cad6}`.

That ID identifies Windows 11 **Smart App Control / VerifiedAndReputableDesktop**, a Microsoft-provided inbox policy. It may be enabled on an ordinary personal Windows computer, not just enterprise-managed machines ([Microsoft's inbox policy list](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/windows-defender-application-control/operations/inbox-wdac-policies)).

This is **not** a missing Python package and **not** proof that Python 3.14 is incompatible: [MuJoCo 4.0.1 officially publishes Python 3.14 support](https://pypi.org/project/mujoco-core/4.0.1/). The Python bindings load bundled native plugins during import, even when the first robot arm does not use the SDF plugin. If the Windows policy blocks a plugin's DLL, the import fails **before** Lab 01 can start.

## Diagnose without changing security policy

In PowerShell from the project root, use the explicit venv interpreter:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable); import mujoco; print(mujoco.__version__)"
.\.venv\Scripts\python.exe -m physical_ai_lab.doctor --json
```

If the import fails with `WinError 4551`, immediately run:

```powershell
Get-WinEvent -FilterHashtable @{
    LogName = 'Microsoft-Windows-CodeIntegrity/Operational'
    Id = 3077
    StartTime = (Get-Date).AddMinutes(-30)
} -ErrorAction SilentlyContinue |
Select-Object -First 5 TimeCreated, Message | Format-List
```

The event message gives the blocked binary and policy ID. [Microsoft's Event ID reference](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/operations/event-id-explanations) explains Event 3077 and related signing event 3089. Do **not** uninstall, rename, delete or modify plugin DLLs to hide the policy block.

## First local choice — Python 3.14 Docker Compose\n\nFor Windows with Docker Desktop + Linux containers/WSL2, use the Academy's `Dockerfile` and `compose.yaml` to run Python **3.14** and the official Studio WebViewer inside Linux. From your authorised feature-branch checkout:\n\n```powershell\ndocker compose up --build\n```\n\nOpen **http://localhost:8000**, press **Start live 3D**, then open the 3D Studio link. The container's ports 8000 and 8080 are published to **127.0.0.1** only. This avoids Windows DLL loading but requires Docker Desktop and enabled WSL2 virtualisation; [see full options](RUN_WITH_3D.md).\n\n## Route A — Continue immediately in Python 3.14 using Codespaces (recommended when WSL is unavailable)

The Academy supplies a [Python 3.14 devcontainer](../.devcontainer/physical-ai-academy/devcontainer.json) using Microsoft's published development-container image. If GitHub Codespaces is enabled for the account:

1. Open your private Academy repository and select **Code → Codespaces → Create codespace**. Select the **Physical AI Academy (MuJoCo, Python 3.14)** devcontainer configuration if prompted. For an unmerged development change select the feature branch first.
2. The devcontainer installs the Academy. In its terminal check:

```bash
python --version
python -m physical_ai_lab.doctor --json
python -m physical_ai_lab.demo --scene reach --steps 1200
```

3. The server uses port `8000`. Open the Codespaces **Ports** tab and open the forwarded address. This should be **private** by default. The browser is a 2D view of real MuJoCo measurements, not a 3D rendering.

Codespaces is a hosted Linux machine, not native Windows execution. Usage may have account quotas or charges. The workflow and the first scene still require a passing physics check before being called verified. See [GitHub's Codespaces quickstart](https://docs.github.com/en/codespaces/quickstart).

## Route B — Local Linux simulation using Microsoft's WSL2

If your Windows installation permits WSL2, first check from **PowerShell**:

```powershell
wsl --list --verbose
```

If Ubuntu is not installed, follow [Microsoft's WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install). On a permitted, administrator-controlled device, installation is commonly:

```powershell
wsl --install -d Ubuntu
```

A restart and Ubuntu account setup may be required. Do not try this if the device policy prohibits Linux virtualisation; ask the device administrator instead.

In the **Ubuntu terminal**, use its own Linux Python (not the Windows `.venv`):

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 --version
cd /mnt/d/Physical-AI-Academy
python3 -m venv .venv-linux
source .venv-linux/bin/activate
python -m pip install -e ".[dev]"
python -m physical_ai_lab.doctor --json
python -m physical_ai_lab.demo --scene reach --steps 1200
python -m uvicorn physical_ai_lab.app:app --host 0.0.0.0 --port 8000
```

On most supported WSL configurations, open **http://localhost:8000/learn** from your Windows browser ([Microsoft's WSL networking documentation](https://learn.microsoft.com/en-us/windows/dev-environment/wsl-interop)). The browser does **not** depend on a Windows native MuJoCo DLL.

This direct `/mnt/d` path uses the existing checkout to avoid cloning again. For frequent simulation or dataset work, a checkout inside the Linux home directory is generally preferable for filesystem performance. The Ubuntu-provided Python version may be 3.12 or later; if you specifically require 3.14 in WSL, install an official Python 3.14 distribution there and create the venv with that interpreter. Do **not** assume Ubuntu's default is 3.14.

## Route C — Native Windows with native MuJoCo

On Windows where `python -m physical_ai_lab.doctor --json` reports `course_ready: true`, use the normal [Start Here](START_HERE.md) commands. If Smart App Control is enforcing a block, the sustainable upstream route is a MuJoCo binary release that passes Microsoft's trust requirements, or an approved device-policy remedy where permitted. A reinstall into another folder or switching from Python 3.14 to 3.11 is **not** a reliable solution.

Microsoft's [Smart App Control overview](https://learn.microsoft.com/en-us/windows/apps/develop/smart-app-control/overview) explains why unrecognised or unsigned code may be blocked. No universal per-file allow rule should be assumed for consumer Smart App Control. The Academy does not instruct users to turn it off.

## Project reliability expectations\n\n- Real Studio 3D is attached to the same Lab 01–03 physics state and works with a supported WebGL 2 browser, not a fabricated render.\n- The optional Windows Docker route must remain localhost-only.\n

- The preflight must distinguish a missing dependency from a Windows native-library policy block, and direct the user to supported options **without returning a false success**.
- The 3.14 course smoke tests must install packages and execute the real MuJoCo model and controller on Linux, macOS and normal Windows CI. **These checks do not simulate Windows Smart App Control**, which is a separate system security policy.
- Each learner route reports actual simulation evidence. External tools such as browser MJCF viewers are not substitutes for a passing core physics run.
