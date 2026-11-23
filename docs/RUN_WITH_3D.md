# MuJoCo 3D viewer — technical notes

**Start with the [README](../README.md).** It contains the only supported installation sequence: prerequisites, `git clone`, Docker startup, the real UR10e smoke test and the 15-lab links. This page explains the *optional higher-detail viewer*; it is not a second installation guide.

## Lab 02: real MuJoCo scene with uncertain observations

Open **http://localhost:8000/lab02**. The same 640 × 360 CPU MuJoCo camera now shows an **orange ground-truth box** and a **green kinematic observation marker**, beside the six-joint UR10e. The green marker is generated from deliberately added 3D Gaussian noise, not from pixels in the image. At missing observations it disappears. The simulator remains available on port **8000**, with the original optional Studio path unchanged.

If the scene fails, run:

```bash
docker compose exec academy python -m physical_ai_lab.second_lab_check
docker compose logs --tail=100 academy
```

Use the same **Retry real camera** control as Lab 01. Refer to [the complete perception lesson](LESSON_02.md).

## Two separate components

| Component | How it works | Required? |
| --- | --- | --- |
| MuJoCo physics | Python advances the six-joint UR10e model, and the API provides joint angles, body transforms, TCP and target positions and error | **Yes** |
| Built-in 3D teaching view | Labs 01 and 02 render actual MuJoCo camera RGB images on port 8000 using CPU OSMesa in Docker. When the real camera is unavailable the page explicitly labels a browser WebGL2/Canvas skeleton as a schematic fallback, not a MuJoCo-rendered scene | Included |
| MuJoCo Studio | An optional high-detail WebViewer using a separate package and web server (normally port 8080). It receives the same MuJoCo model and data | **No** |

The distinction matters: `GET /api/ur10e/01/state 200 OK` establishes that the physics model can initialise and return state, but does not show that the controller has stepped. Use the README's **`ur10e_smoke`** to check simulation stepping. A `503` response from `POST /api/studio/start` is a failure of optional Studio startup, not automatically a failure of the physics engine.

## Using Studio, when available

Start the Academy using the README and open `http://localhost:8000`. The built-in measured 3D renderer does not need Studio. To opt in to the official Studio package, build with `docker compose build --build-arg INSTALL_STUDIO=1 academy`, then `docker compose up -d`. Expand the page's **Advanced: official MuJoCo Studio mesh viewer** section and choose **Try Studio inside this panel**. If Studio starts, the Academy attempts to open its WebViewer on port `8080`. If embedded WebAssembly graphics are restricted by the browser, choose **Open 3D in separate tab**. Keep the lesson at `localhost:8000`.

The Docker Compose configuration exposes both ports **only on `127.0.0.1`**, because the Studio service does not provide authenticated public access. If running the Academy in Codespaces or another remote environment, make the corresponding forwarded ports private and follow that platform's forwarding rules. Do not publish an unauthenticated Studio port.

The highest-detail UR10e meshes are distributed separately from the base model. The Academy attempts to download checksum-verified mesh assets during installation. If download or verification fails, it can use a labelled simplified collision-geometry visual while retaining MuJoCo dynamics. This is a simulated robot model, not a photograph, full CAD model, physical UR10e safety certification or a real gripper.

## Diagnostics

**The Academy page cannot load:** check Docker Desktop/Engine, `docker compose ps` and `docker compose logs --tail=80 academy`. The image builds the runtime without running potentially failing tracking/rendering experiments. Once the container is running, test real MuJoCo physics and camera with `docker compose exec academy python -m physical_ai_lab.first_lab_check`. Keep the first failing check output.

**Studio returns HTTP 503:** read the detailed message beneath the Studio button. Common reasons include a missing optional Studio package, a native binary or security-policy restriction, and port `8080` already being in use. The built-in 3D view remains available if physics is working.

**Studio shows a blank embedded frame:** open port `8080` in a separate tab using the button. A successful Studio server start does not guarantee that a browser can embed or render its WebGL/WebAssembly content.

**Windows blocks native MuJoCo DLLs:** use the documented Docker/Linux-container route rather than disabling Windows security protections. A host Python installation and the Docker container are separate Python environments.

**The robot doesn't move:** click Run/Play, check that simulated time increases, and use the README's real physics smoke test. A zero-gain experiment deliberately commands no feedback correction.

## Official references

- [MuJoCo Studio WebViewer](https://mujoco.readthedocs.io/en/4.0.1/studio/web_viewers.html)
- [MuJoCo Python API](https://mujoco.readthedocs.io/en/4.0.1/python.html)
- [UR10e model and license (MuJoCo Menagerie)](https://github.com/google-deepmind/mujoco_menagerie/tree/main/universal_robots_ur10e)
