"""Lab 02: same MuJoCo physics, with its target estimate supplied by pixels."""
import numpy as np
from .engine import ReachingLab
from .vision import Camera, observe


class VisionReachingLab(ReachingLab):
    """Lab 01 physics and DLS, but with synthetic RGB-based target observations."""

    def __init__(self, *args, **kwargs):
        self.camera = Camera()
        self.occlusion = 0.0
        self.jitter_px = 0.0
        self.calibration_bias_px = 0.0
        self.vision_enabled = True
        self.frame = None
        self.detected_uv_px = None
        self.estimated_xy_m = None
        self.frames_processed = 0
        self.detections = 0
        super().__init__(*args, **kwargs)

    def _sense_target(self):
        # Source target is the simulated world-space site, not an invented pose.
        target = np.asarray(self.data.site('cup_target').xpos[:2], dtype=float)
        self.frame, self.detected_uv_px, self.estimated_xy_m = observe(
            self.camera, target, occlusion=self.occlusion, jitter_px=self.jitter_px,
            calibration_bias_px=self.calibration_bias_px, rng=self.rng)
        self.frames_processed += 1
        if self.estimated_xy_m is not None:
            self.detections += 1
        return self.estimated_xy_m

    def _target_observation(self, q):
        if not self.vision_enabled:
            return super()._target_observation(q)
        return self._sense_target()

    def reset(self, seed=42):
        self.frames_processed = 0
        self.detections = 0
        result = super().reset(seed=seed)
        self._sense_target()
        return self.snapshot()

    def configure_vision(self, *, target=None, gain=None, occlusion=None,
                         jitter_px=None, calibration_bias_px=None,
                         vision_enabled=None):
        # Validate the whole transaction before changing anything.
        if occlusion is not None and (not np.isfinite(occlusion) or not 0 <= occlusion <= 1):
            raise ValueError('occlusion must be between 0 and 1')
        if jitter_px is not None and (not np.isfinite(jitter_px) or not 0 <= jitter_px <= 12):
            raise ValueError('jitter_px must be between 0 and 12')
        if calibration_bias_px is not None and (
                not np.isfinite(calibration_bias_px) or not -20 <= calibration_bias_px <= 20):
            raise ValueError('calibration_bias_px must be between -20 and 20')
        # Base class enforces target reachability and gain limits.
        super().configure(target=target, gain=gain)
        if occlusion is not None:
            self.occlusion = float(occlusion)
        if jitter_px is not None:
            self.jitter_px = float(jitter_px)
        if calibration_bias_px is not None:
            self.calibration_bias_px = float(calibration_bias_px)
        if vision_enabled is not None:
            self.vision_enabled = bool(vision_enabled)
        self._sense_target()
        return self.snapshot()

    def snapshot(self):
        state = super().snapshot()
        est = self.estimated_xy_m
        state['vision'] = {
            'enabled': self.vision_enabled,
            'detected': est is not None,
            'estimate_xy_m': None if est is None else est.tolist(),
            'centroid_uv_px': None if self.detected_uv_px is None else self.detected_uv_px.tolist(),
            'localisation_error_m': None if est is None else round(float(np.linalg.norm(est-self.target)), 6),
            'occlusion': self.occlusion,
            'jitter_px': self.jitter_px,
            'calibration_bias_px': self.calibration_bias_px,
            'frames_processed': self.frames_processed,
            'detection_rate': round(self.detections/self.frames_processed, 4) if self.frames_processed else 0,
            'camera': {'width_px': self.camera.size, 'fx_px': self.camera.fx_px,
                       'fy_px': self.camera.fy_px, 'height_m': self.camera.height_m,
                       'target_plane_z_m': self.camera.target_height_m},
        }
        return state
