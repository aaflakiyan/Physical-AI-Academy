"""Lab 02: a deterministic synthetic RGB camera and colour-based localisation.

Camera faces the horizontal XY workplane. This is a pinhole projection of a
MuJoCo world-space target, NOT a MuJoCo-rendered scene or real camera driver.
Image coordinates are (u right, v down), world coordinates (x right, y up).
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Camera:
    size: int = 256
    fx_px: float = 230.0
    fy_px: float = 230.0
    height_m: float = 1.5
    target_height_m: float = 0.05
    radius_m: float = 0.045

    @property
    def centre_px(self):
        return self.size / 2.0

    @property
    def depth_m(self):
        return self.height_m - self.target_height_m

    def project(self, xy_m):
        x, y = np.asarray(xy_m, dtype=float)
        return np.array([self.centre_px + self.fx_px * x / self.depth_m,
                         self.centre_px - self.fy_px * y / self.depth_m])

    def backproject(self, uv_px, calibration_bias_px=0.0):
        """Pixel centre -> world XY on the known target-height plane.

        calibration_bias_px shifts the assumed principal point in both axes.
        """
        u, v = np.asarray(uv_px, dtype=float)
        cx = self.centre_px + calibration_bias_px
        cy = self.centre_px + calibration_bias_px
        return np.array([(u-cx)*self.depth_m/self.fx_px,
                         -(v-cy)*self.depth_m/self.fy_px])


def synthetic_rgb(camera, target_xy_m, *, occlusion=0.0, jitter_px=0.0, rng=None):
    """Construct pixels from MuJoCo target pose using a simplified camera model.

    `jitter_px` is frame-to-frame image-position jitter (camera shake analogue).
    Occlusion hides a fraction of the coloured marker from the left.
    """
    if not 0 <= occlusion <= 1 or not 0 <= jitter_px <= 12:
        raise ValueError("occlusion must be 0..1 and jitter_px must be 0..12")
    if rng is None:
        rng = np.random.default_rng(0)
    uv = camera.project(target_xy_m) + rng.normal(0, jitter_px, 2)
    y, x = np.ogrid[:camera.size, :camera.size]
    image = np.empty((camera.size, camera.size, 3), dtype=np.uint8)
    image[:] = (239, 246, 249)
    grid = ((x % 32 == 0) | (y % 32 == 0))
    image[grid] = (215, 228, 235)
    radius_px = camera.fx_px * camera.radius_m / camera.depth_m
    circle = ((x-uv[0])**2 + (y-uv[1])**2) <= radius_px**2
    image[circle] = (232, 96, 48)
    if occlusion:
        # Occluding geometry covers the leftmost fraction of the target marker.
        cutoff = uv[0] - radius_px + 2 * radius_px * occlusion
        cover = circle & (x <= cutoff)
        image[cover] = (62, 79, 91)
    return image


def locate_orange_marker(image):
    """Return measured centroid in pixels, or None if the target is invisible."""
    a = np.asarray(image)
    if a.ndim != 3 or a.shape[2] != 3:
        raise ValueError("expected an RGB image of shape (height, width, 3)")
    # The detector sees pixels, not the original world position.
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    mask = (r > 180) & (r > g * 1.45) & (r > b * 1.6) & (g < 145)
    yy, xx = np.nonzero(mask)
    if xx.size < 3:
        return None
    return np.array([float(xx.mean()), float(yy.mean())])


def observe(camera, target_xy_m, *, occlusion=0.0, jitter_px=0.0,
            calibration_bias_px=0.0, rng=None):
    """Generate a camera frame; estimate target position using only its pixels."""
    frame = synthetic_rgb(camera, target_xy_m, occlusion=occlusion,
                          jitter_px=jitter_px, rng=rng)
    uv = locate_orange_marker(frame)
    xy = None if uv is None else camera.backproject(uv, calibration_bias_px)
    return frame, uv, xy
