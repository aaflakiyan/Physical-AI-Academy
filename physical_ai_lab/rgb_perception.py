"""Real-pixel perception for MuJoCo Lab 02; no pretrained detector.

Unlike the core synthetic XYZ-noise fixture, the segmentation function accepts
ONLY a rendered RGB array and finds an orange region by pixel colour. Pixel to
world conversion uses a fixed, explicitly calibrated target-height plane; no
ground truth position is read by the detector or the back-projector.
"""
from __future__ import annotations

from io import BytesIO
import base64
import math

import numpy as np
from PIL import Image, ImageDraw


def detect_orange(rgb: np.ndarray, *, min_pixels: int = 8) -> tuple[dict | None, np.ndarray]:
    """Return pixel-only colour segmentation and a same-size boolean mask.

    No simulator state, target position or robot pose is accepted. A simple
    threshold is intentionally sensitive to lighting and similarly coloured
    objects; students should experiment with these failure cases.
    """
    if rgb.ndim != 3 or rgb.shape[2] != 3 or rgb.dtype != np.uint8:
        raise ValueError("Expected an H×W×3 uint8 MuJoCo RGB array")
    r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
    mask = (r > 112) & (r > g * 1.28) & (g > b * 1.20) & (g > 34)
    ys, xs = np.nonzero(mask)
    if xs.size < min_pixels:
        return None, mask
    return {
        "centroid_uv_px": [round(float(xs.mean()), 3), round(float(ys.mean()), 3)],
        "bbox_xyxy_px": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "pixel_count": int(xs.size),
        "image_width_px": int(rgb.shape[1]),
        "image_height_px": int(rgb.shape[0]),
    }, mask


def backproject_to_plane(
    uv: tuple[float, float] | list[float], image_shape: tuple[int, int],
    camera_position: np.ndarray, camera_rotation: np.ndarray,
    fovy_deg: float, plane_z_m: float,
) -> np.ndarray:
    """Intersect the RGB camera's world-frame ray with a *known-height* plane.

    In MuJoCo a camera views along local -Z, +X is pixel right and +Y is up.
    Pixel v increases downward. No unknown depth can be reconstructed from
    a single pinhole ray without this plane or another independent constraint.
    """
    h, w = image_shape
    if min(w, h) < 2 or not (1 < fovy_deg < 179):
        raise ValueError("Invalid sensor dimensions or vertical field of view")
    camera_position = np.asarray(camera_position, dtype=float)
    R = np.asarray(camera_rotation, dtype=float)
    if camera_position.shape != (3,) or R.shape != (3, 3):
        raise ValueError("Expected world camera position (3,) and rotation (3,3)")
    if (not np.isfinite(plane_z_m) or not np.all(np.isfinite(R))
            or not np.all(np.isfinite(camera_position))):
        raise ValueError("Camera calibration must be finite")
    if not np.allclose(R.T @ R, np.eye(3), atol=1e-5, rtol=0) or not np.isclose(
        np.linalg.det(R), 1.0, atol=1e-5, rtol=0
    ):
        raise ValueError("Expected a proper camera rotation matrix")
    pixel = np.asarray(uv, dtype=float)
    if pixel.shape != (2,) or not np.all(np.isfinite(pixel)):
        raise ValueError("Expected a finite pixel coordinate (2,)")
    u, v = pixel
    if not (0 <= u <= w - 1 and 0 <= v <= h - 1):
        raise ValueError("Pixel is outside the calibrated image")
    fx = fy = (h * 0.5) / math.tan(math.radians(fovy_deg) * 0.5)
    ray_camera = np.array([
        (u - (w - 1) / 2) / fx,
        - (v - (h - 1) / 2) / fy,
        -1.0,
    ], dtype=float)
    ray_world = R @ ray_camera
    if abs(ray_world[2]) < 1e-8:
        raise ValueError("Camera ray is parallel to the target plane")
    distance = (plane_z_m - camera_position[2]) / ray_world[2]
    if distance <= 0 or not math.isfinite(distance):
        raise ValueError("Target plane is not in front of the RGB camera")
    return camera_position + distance * ray_world


def describe_real_image(
    rgb: np.ndarray, camera_position: np.ndarray,
    camera_rotation: np.ndarray, fovy_deg: float,
    known_plane_z_m: float, truth_xyz_m: np.ndarray,
    simulation_time_s: float,
) -> dict:
    """Serialise a captured RGB image, pixel-only threshold mask and metrics.

    Ground truth is passed ONLY to the evaluator after segmentation/
    back-projection: it is never used to choose a pixel or estimate a ray.
    """
    detection, mask = detect_orange(rgb)
    image = Image.fromarray(rgb, mode="RGB")
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=82)
    source = base64.b64encode(buffer.getvalue()).decode("ascii")

    mask_image = Image.new("RGB", (rgb.shape[1], rgb.shape[0]), (19, 44, 52))
    if mask.any():
        mask_image.paste((244, 153, 73), mask=Image.fromarray((mask * 255).astype("uint8")))
    if detection is not None:
        u, v = detection["centroid_uv_px"]
        draw = ImageDraw.Draw(mask_image)
        draw.ellipse((u - 7, v - 7, u + 7, v + 7), outline=(92, 241, 196), width=2)
        x0, y0, x1, y1 = detection["bbox_xyxy_px"]
        draw.rectangle((x0, y0, x1, y1), outline=(255, 212, 160), width=1)
    mask_buffer = BytesIO()
    mask_image.save(mask_buffer, format="PNG")
    segmentation = base64.b64encode(mask_buffer.getvalue()).decode("ascii")

    estimated = None
    error = None
    reason = "No orange pixels passed the minimum-area threshold"
    if detection is not None:
        try:
            point = backproject_to_plane(
                detection["centroid_uv_px"], rgb.shape[:2],
                camera_position, camera_rotation, fovy_deg, known_plane_z_m,
            )
            estimated = [round(float(v), 5) for v in point]
            error = round(float(np.linalg.norm(point - truth_xyz_m)), 5)
            reason = "Detected orange region; 3D estimate assumes the known-height plane"
        except ValueError as exc:
            reason = str(exc)

    return {
        "method": "MuJoCo RGB pixels → orange threshold → centroid → ray/plane",
        "camera_name": "academy_rgb_camera",
        "simulation_time_s": round(float(simulation_time_s), 4),
        "width_px": int(rgb.shape[1]),
        "height_px": int(rgb.shape[0]),
        "fovy_deg": round(float(fovy_deg), 3),
        "camera_position_world_m": np.asarray(camera_position).round(5).tolist(),
        "camera_rotation_world_from_camera": np.asarray(camera_rotation).round(6).tolist(),
        "assumed_plane_z_m": round(float(known_plane_z_m), 5),
        "detection": detection,
        "estimated_target_xyz_m": estimated,
        "localisation_error_m": error,
        "ground_truth_xyz_m": np.asarray(truth_xyz_m).round(5).tolist(),
        "status": "detected" if estimated is not None else "no_detection",
        "detail": reason,
        "rgb_jpeg_base64": source,
        "segmentation_png_base64": segmentation,
        "uses_rgb_pixels": True,
        "controls_robot": False,
        "requires_known_target_height": True,
        "trained_detector": False,
    }
