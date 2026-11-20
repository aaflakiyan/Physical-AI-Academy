"""Optional MuJoCo Studio WebViewer attached to an Academy lab's *live* state.

No fake animation: Studio receives the same MjModel/MjData as the Python
controller. Synchronisation must be called after real physics steps and edits.
Only one local, trusted learner/session may control the shared viewer.
"""
from __future__ import annotations

from typing import Any

STUDIO_PORT = 8080


class StudioUnavailable(RuntimeError):
    """Optional Studio package absent, blocked, or unable to launch."""


class StudioBridge:
    """A single MuJoCo Studio WebViewer for the currently selected lab."""

    def __init__(self, port: int = STUDIO_PORT) -> None:
        self.port = port
        self.handle: Any = None
        self.scene: str | None = None
        self._target_xy: tuple[float, float] | None = None

    def running(self) -> bool:
        if self.handle is None:
            return False
        try:
            return bool(self.handle.is_running())
        except Exception:
            self.stop()
            return False

    def start(self, scene: str, lab: Any) -> dict:
        if not self.running():
            try:
                # Import only when requested; MuJoCo core labs do not require Studio.
                from mujoco.studio import launch_web, viewer_protocol
            except (ImportError, OSError) as exc:
                raise StudioUnavailable(
                    'MuJoCo Studio is not available. In the active environment run '
                    'python -m pip install -e ".[dev,studio]". '
                    'For Windows security policy blocks, use WSL2 or Codespaces. '
                    f'Original error: {exc}'
                ) from exc
            try:
                config = viewer_protocol.ViewerConfig(
                    title="Physical AI Academy — live MuJoCo 3D",
                    gfx="web",
                    http_port=self.port,
                    open_browser=False,
                )
                self.handle = launch_web.launch(config, plugins=[])
            except (OSError, RuntimeError, ValueError) as exc:
                self.handle = None
                raise StudioUnavailable(
                    f"Could not start MuJoCo Studio WebViewer on port {self.port}: {exc}. "
                    "Check whether that port is occupied. Never expose Studio "
                    "on an untrusted/public network."
                ) from exc
        if scene != self.scene:
            self._target_xy = None
        self.scene = scene
        try:
            self.sync(scene, lab)
        except Exception:
            self.stop()
            raise
        return self.status()

    def sync(self, scene: str, lab: Any) -> None:
        """Publish the current physics state; never substitute a different model."""
        if scene != self.scene or self.handle is None:
            return
        if not self.running():
            self.scene = None
            return
        try:
            # Most states change in MjData and sync cheaply. The target marker
            # lives in MjModel.site_pos: Studio must receive a fresh model
            # event if that geometry has moved, otherwise 3D would lie.
            target_xy = tuple(float(v) for v in lab.model.site_pos[0, :2])
            if target_xy != self._target_xy:
                self.handle.set_model(lab.model, data=lab.data)
                self._target_xy = target_xy
            model, data = self.handle.sync(lab.model, lab.data)
        except (OSError, RuntimeError, ValueError) as exc:
            self.stop()
            raise StudioUnavailable(f"Studio 3D state synchronisation failed: {exc}") from exc
        # The Academy owns model/data and its safety contract. Studio cannot
        # silently replace them with another scene or modify the controller.
        if model is not lab.model or data is not lab.data:
            self.stop()
            raise StudioUnavailable(
                "Studio attempted to replace the Academy physics model. "
                "Its viewer was stopped; restart the desired lab scene."
            )

    def status(self) -> dict:
        is_running = self.running()
        return {
            "available": is_running,
            "scene": self.scene if is_running else None,
            "port": self.port,
            "source": "MuJoCo Studio WebViewer (official 3D rendering)",
            "shared_physics_state": is_running,
            "auth_required": "Do not make this viewer publicly accessible.",
        }

    def stop(self) -> None:
        handle, self.handle = self.handle, None
        self.scene = None
        self._target_xy = None
        if handle is not None:
            try:
                handle.close()
            except Exception:
                # Viewer shutdown must not prevent Python server shutdown.
                pass
