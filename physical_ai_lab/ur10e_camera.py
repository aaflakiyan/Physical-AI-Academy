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

# Balanced default improves edges/labels without making every CPU frame
# a 720p render. Learners can explicitly choose sharper or faster frames.
QUALITY_PRESETS = {
    "fast": (640, 360, 78),
    "balanced": (960, 540, 88),
    "sharp": (1280, 720, 92),
}
_RENDERERS: dict[tuple[str, str], tuple[object, object]] = {}


class MuJoCoRenderUnavailable(RuntimeError):
    """The MuJoCo GL camera could not initialise or render RGB pixels."""


def render_camera_jpeg(lab, scene_lock: RLock, *,
                       azimuth: float = 135.0,
                       elevation: float = -30.0,
                       distance: float = 2.4,
                       quality: str = "balanced") -> bytes:
    """Render real MuJoCo geoms in the same single-user simulation state.

    The caller schedules this function on the dedicated single-thread executor.
    Output is an actual MuJoCo RGB frame; there is no fake robot animation.
    """
    if not all(math.isfinite(float(n)) for n in (azimuth, elevation, distance)):
        raise ValueError("Camera values must be finite")
    if not (-360 <= azimuth <= 360 and -85 <= elevation <= -5
            and 1.0 <= distance <= 4.0):
        raise ValueError("Camera outside the teaching viewing limits")
    if quality not in QUALITY_PRESETS:
        raise ValueError("Quality must be fast, balanced or sharp")
    width, height, jpeg_quality = QUALITY_PRESETS[quality]
    import mujoco

    with scene_lock:
        key = (lab.lesson, quality)
        cached = _RENDERERS.get(key)
        if cached is None or cached[0] is not lab.model:
            if cached is not None:
                cached[1].close()
            try:
                # MuJoCo's offscreen framebuffer must be at least as large
                # as the requested render resolution, including sharp mode.
                lab.model.vis.global_.offwidth = max(
                    int(lab.model.vis.global_.offwidth), width
                )
                lab.model.vis.global_.offheight = max(
                    int(lab.model.vis.global_.offheight), height
                )
                renderer = mujoco.Renderer(lab.model, height=height, width=width)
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
    if rgb.shape != (height, width, 3):
        raise MuJoCoRenderUnavailable(
            f"Unexpected MuJoCo RGB frame shape: {rgb.shape!r}"
        )
    image = Image.fromarray(rgb, mode="RGB")
    destination = BytesIO()
    image.save(destination, format="JPEG",
               quality=jpeg_quality, subsampling=0, optimize=False)
    return destination.getvalue()


def close_renderers() -> None:
    """Call on the SAME renderer worker thread during application shutdown."""
    while _RENDERERS:
        _, (_, renderer) = _RENDERERS.popitem()
        renderer.close()
