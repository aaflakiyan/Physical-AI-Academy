"""Lab 15: optional real rendered MuJoCo RGB observations, never synthetic fallback.

Detect the orange block in pixels then estimate its world x from fixed overhead
camera calibration. Ground-truth object pose is used solely for held-out scoring.
The renderer requires the full MuJoCo installation and working OpenGL/EGL.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from .conveyor_transfer import ConveyorTransfer

CAMERA_NAME="block_top"
CAMERA_X_M=.03
CAMERA_HEIGHT_M=.75
BLOCK_TOP_Z_M=.058
CAMERA_FOVY_DEGREES=55.
PIXEL_PROFILE="academy.conveyor_overhead_rgb.v1"

def detect_block(rgb):
    image=np.asarray(rgb)
    if image.ndim!=3 or image.shape[2]!=3 or image.dtype!=np.uint8:
        raise ValueError("Expected RGB uint8 image of shape (height,width,3)")
    r=image[:,:,0].astype(np.float32)
    g=image[:,:,1].astype(np.float32)
    b=image[:,:,2].astype(np.float32)
    # Colour chosen for the physical orange block; unlike a green station marker
    # or cyan gripper, this region should have both red and green dominance.
    mask=(r>135)&(r>g*1.25)&(g>b*1.35)&(b<165)
    ys,xs=np.nonzero(mask)
    if xs.size<8:
        return None
    return {"centroid_uv_px":[float(xs.mean()),float(ys.mean())],
            "orange_pixels":int(xs.size)}

def estimate_world_x(detection,*,image_width,image_height,
                     camera_x_m=CAMERA_X_M,camera_height_m=CAMERA_HEIGHT_M,
                     block_top_z_m=BLOCK_TOP_Z_M,fovy_degrees=CAMERA_FOVY_DEGREES):
    if detection is None:return None
    vals=(camera_x_m,camera_height_m,block_top_z_m,fovy_degrees)
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in vals):
        raise ValueError("Nonfinite camera calibration")
    if type(image_width) is not int or type(image_height) is not int or image_width<64 or image_height<64:
        raise ValueError("Image dimensions too small")
    if not 10<=fovy_degrees<=110 or camera_height_m<=block_top_z_m:
        raise ValueError("Invalid perspective calibration")
    u=detection["centroid_uv_px"][0]
    if type(u) not in (int,float) or not math.isfinite(u):
        raise ValueError("Invalid pixel centroid")
    focal_px=image_height/(2*math.tan(math.radians(fovy_degrees)/2))
    depth=camera_height_m-block_top_z_m
    return float(camera_x_m+(u-(image_width-1)/2)*depth/focal_px)

class RenderedCamera:
    """Camera-only sensor adapter; the controller receives no object world pose."""
    def __init__(self,sim,width=320,height=320):
        if type(width) is not int or type(height) is not int or not (128<=width<=640 and 128<=height<=640):
            raise ValueError("Camera resolution must be 128..640")
        if not hasattr(sim.mj,"Renderer"):
            raise RuntimeError("Full mujoco renderer unavailable; cannot claim camera observations")
        self.sim=sim
        self.width=width
        self.height=height
        try:
            self.renderer=sim.mj.Renderer(sim.model,width=width,height=height)
        except (RuntimeError,ImportError,OSError) as exc:
            raise RuntimeError("Real MuJoCo rendering unavailable. Install optional graphics support and configure GL/EGL.") from exc
        self.last_detection=None

    def observe(self):
        self.renderer.update_scene(self.sim.data,camera=CAMERA_NAME)
        frame=np.asarray(self.renderer.render()).copy()
        det=detect_block(frame)
        estimated=estimate_world_x(det,image_width=frame.shape[1],image_height=frame.shape[0])
        self.last_detection={"detected":det is not None,
            "pixel_centroid_uv":None if det is None else det["centroid_uv_px"],
            "orange_pixels":0 if det is None else det["orange_pixels"],
            "estimated_x_m":estimated}
        return self.last_detection,frame

    def estimated_x(self):
        detected,_=self.observe()
        return detected["estimated_x_m"]

    def close(self):
        self.renderer.close()

def camera_probe(*,steps=20,speed=.055,width=320,height=320):
    """Score rendered-pixel localisation; ground truth used only AFTER inference."""
    if type(steps) is not int or not 2<=steps<=100:
        raise ValueError("steps must be 2..100")
    sim=ConveyorTransfer(belt_speed=speed)
    # Park the gripper at the right-side station before the overhead infeed probe.
    # The previous centred raised palm occluded the incoming block.
    sim.command(x=.29,lift=.13,jaw=0)
    sim.advance(330)
    camera=RenderedCamera(sim,width=width,height=height)
    observations=[]
    try:
        for _ in range(steps):
            sim.advance(15,belt=True)
            detected,_=camera.observe()
            # This privileged state is used *only to score* pixel-derived estimates.
            truth=float(sim.snapshot()["object_xyz_m"][0])
            estimate=detected["estimated_x_m"]
            observations.append({"time_s":float(sim.data.time),"estimated_x_m":estimate,
                "truth_x_m_evaluation_only":truth,"detected":bool(detected["detected"]),
                "absolute_error_m":None if estimate is None else abs(estimate-truth),
                "centroid_uv_px":detected["pixel_centroid_uv"]})
    finally:
        camera.close()
    errs=[item["absolute_error_m"] for item in observations if item["absolute_error_m"] is not None]
    return {"lab":"15","sensor":"actual_rendered_MuJoCo_RGB","camera_name":CAMERA_NAME,
        "observation_model":PIXEL_PROFILE,
        "source":"real_MuJoCo_renderer_no_synthetic_fallback","observations":observations,
        "frames":len(observations),"detections":len(errs),
        "detection_rate":len(errs)/len(observations),
        "mean_absolute_localisation_error_m":None if not errs else float(np.mean(errs)),
        "closed_loop_camera_control_verified":False,
        "pretrained_policy":False,
        "limitations":"Fixed colour threshold and nominal calibration; no 6-DOF grasping or camera-controlled pick-and-place."}

def camera_guided_transfer(*,object_start_x=-.17,belt_speed=.055):
    """Optional image-derived *approach and alignment* used by the existing contact fixture.

    Source ground-truth x is never read by the pickup controller if the camera
    is available. A missed detection stops the episode rather than using truth.
    """
    from .conveyor_transfer import protocol
    holder={}
    def estimator(sim):
        if "camera" not in holder:
            holder["camera"]=RenderedCamera(sim)
        x=holder["camera"].estimated_x()
        if x is None:return None
        return x
    try:
        result=protocol(object_start_x=object_start_x,belt_speed=belt_speed,
                        position_estimator=estimator)
    finally:
        if "camera" in holder:holder["camera"].close()
    result["camera_sensor"]="actual_rendered_MuJoCo_RGB"
    result["perception_mode"]="orange_pixel_centroid_and_calibrated_pinhole"
    result["pretrained_policy"]=False
    return result
