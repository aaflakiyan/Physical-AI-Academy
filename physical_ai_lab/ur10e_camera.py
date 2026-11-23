"""Actual MuJoCo camera RGB frames for Lab 01, not a drawn robot substitute.

Offscreen images are rendered by MuJoCo's *classic* renderer. Docker uses
software OpenGL (OSMesa) so students do not need a discrete NVIDIA GPU.
The same MuJoCo MjModel/MjData drive both the controller and these frames.

OpenGL contexts stay on ONE dedicated worker thread; never share a Renderer
across arbitrary FastAPI thread-pool workers.
"""
from __future__ import annotations

from io import BytesIO
import math
from threading import RLock

from PIL import Image

_WIDTH, _HEIGHT = 640, 360
_RENDERERS: dict[str, tuple[object, object]] = {}


class MuJoCoRenderUnavailable(RuntimeError):
    """The MuJoCo GL camera could not initialise or render RGB pixels."""


def render_camera_jpeg(lab, scene_lock: RLock, *,
                       azimuth: float = 135.0,
                       elevation: float = -30.0,
                       distance: float = 2.4) -> bytes:
    """Render real MuJoCo geoms in the same single-user simulation state.

    The caller schedules this function on the dedicated single-thread executor.
    Output is an actual MuJoCo RGB frame; there is no fake robot animation.
    """
    if not all(math.isfinite(float(n)) for n in (azimuth, elevation, distance)):
        raise ValueError("Camera values must be finite")
    if not (-360 <= azimuth <= 360 and -85 <= elevation <= -5
            and 1.0 <= distance <= 4.0):
        raise ValueError("Camera outside the teaching viewing limits")
    import mujoco

    with scene_lock:
        key = lab.lesson
        cached = _RENDERERS.get(key)
        if cached is None or cached[0] is not lab.model:
            if cached is not None:
                cached[1].close()
            try:
                renderer = mujoco.Renderer(lab.model, height=_HEIGHT, width=_WIDTH)
            except (Exception,) as exc:
                raise MuJoCoRenderUnavailable(
                    "MuJoCo offscreen renderer needs software OpenGL/OSMesa. "
                    f"Underlying problem: {exc}"
                ) from exc
            _RENDERERS[key] = (lab.model, renderer)
        renderer = _RENDERERS[key][1]
        camera = mujoco.MjvCamera()
        mujoco.mjv_defaultFreeCamera(lab.model, camera)
        camera.type = mujoco.mjtCamera.mjCAMERA_FREE
        camera.azimuth = float(azimuth)
        camera.elevation = float(elevation)
        camera.distance = float(distance)
        base = lab.data.body("base").xpos
        goal = lab.target
        camera.lookat[:] = [
            float(0.55 * base[0] + 0.45 * goal[0]),
            float(0.55 * base[1] + 0.45 * goal[1]),
            float(0.55 * base[2] + 0.45 * goal[2] + 0.04),
        ]
        try:
            renderer.update_scene(lab.data, camera=camera)
            rgb = renderer.render().copy()
        except (Exception,) as exc:
            raise MuJoCoRenderUnavailable(
                f"MuJoCo camera rendering failed: {exc}"
            ) from exc
    if rgb.shape != (_HEIGHT, _WIDTH, 3):
        raise MuJoCoRenderUnavailable(
            f"Unexpected MuJoCo RGB frame shape: {rgb.shape!r}"
        )
    image = Image.fromarray(rgb, mode="RGB")
    destination = BytesIO()
    image.save(destination, format="JPEG", quality=79, optimize=False)
    return destination.getvalue()



def render_lab02_rgb_sensor(lab, scene_lock: RLock):
    """Capture pixels from the named MuJoCo camera using the EXISTING renderer.

    Call only on the same single-thread OpenGL executor as render_camera_jpeg.
    A second GL context/Renderer is deliberately NOT created when the Lab 02
    overview has already initialised its renderer. The result includes the
    fixed camera pose and the world-frame target for evaluation only.
    """
    if lab.lesson != "02":
        raise ValueError("The image-perception camera belongs to Lab 02")
    import mujoco

    with scene_lock:
        camera_id = mujoco.mj_name2id(
            lab.model, mujoco.mjtObj.mjOBJ_CAMERA, "academy_rgb_camera"
        )
        if camera_id < 0:
            raise MuJoCoRenderUnavailable("Lab 02 RGB camera missing in MJCF")
        key = lab.lesson
        cached = _RENDERERS.get(key)
        if cached is None or cached[0] is not lab.model:
            if cached is not None:
                cached[1].close()
            try:
                renderer = mujoco.Renderer(lab.model, height=_HEIGHT, width=_WIDTH)
            except Exception as exc:
                raise MuJoCoRenderUnavailable(
                    f"MuJoCo OSMesa camera unavailable: {exc}"
                ) from exc
            _RENDERERS[key] = (lab.model, renderer)
        renderer = _RENDERERS[key][1]
        try:
            renderer.update_scene(lab.data, camera="academy_rgb_camera")
            rgb = renderer.render().copy()
        except Exception as exc:
            raise MuJoCoRenderUnavailable(
                f"MuJoCo named RGB camera failed: {exc}"
            ) from exc

        pose = lab.data.cam_xpos[camera_id].copy()
        rotation = lab.data.cam_xmat[camera_id].reshape(3, 3).copy()
        fovy = float(lab.model.cam_fovy[camera_id])
        truth = lab.target.copy()  # evaluator ONLY, never an input to detection
        # A known, calibrated reference plane established at the home pose.
        # Moving the target along Z intentionally violates this assumption.
        plane_z = float(lab.home_tcp[2] + 0.06)
        stamp = float(lab.data.time)

    if rgb.shape != (_HEIGHT, _WIDTH, 3):
        raise MuJoCoRenderUnavailable(
            f"RGB camera produced unexpected pixel shape {rgb.shape!r}"
        )
    return rgb, pose, rotation, fovy, truth, plane_z, stamp


def close_renderers() -> None:
    """Call on the SAME renderer worker thread during application shutdown."""
    while _RENDERERS:
        _, (_, renderer) = _RENDERERS.popitem()
        renderer.close()
