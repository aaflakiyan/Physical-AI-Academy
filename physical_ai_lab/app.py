"""Single-user web lab. Server-side MuJoCo; browser draws real state data."""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional
from .engine import ReachingLab

WEB = Path(__file__).resolve().parent / "web"
app = FastAPI(title="Physical AI Academy — Lab 01", version="0.1.0")
app.mount("/static", StaticFiles(directory=WEB), name="static")
_lab: Optional[ReachingLab] = None


class Config(BaseModel):
    x: float = Field(0.45, ge=-0.7, le=0.7)
    y: float = Field(0.35, ge=-0.7, le=0.7)
    gain: float = Field(2.5, ge=0.1, le=6.0)
    noise: float = Field(0.0, ge=0, le=0.06)


class Step(BaseModel):
    steps: int = Field(10, ge=1, le=100)


def lab():
    global _lab
    if _lab is None:
        try:
            _lab = ReachingLab()
        except (ImportError, OSError, RuntimeError) as exc:
            raise HTTPException(status_code=503, detail=f"MuJoCo engine unavailable: {exc}") from exc
    return _lab


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "engine": "mujoco", "single_user": True}


@app.get("/api/state")
def get_state():
    return lab().snapshot()


@app.post("/api/reset")
def reset():
    return lab().reset()


@app.post("/api/config")
def configure(cfg: Config):
    try:
        return lab().configure(target=(cfg.x, cfg.y), gain=cfg.gain, noise=cfg.noise)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/step")
def step(args: Step):
    return lab().step(args.steps)

# Lab 02 is a separate single-user session; Lab 01 remains unchanged.
from io import BytesIO
from fastapi.responses import Response
from .vision_engine import VisionReachingLab

_vision_lab: Optional[VisionReachingLab] = None


class VisionConfig(BaseModel):
    x: float = Field(0.45, ge=-0.7, le=0.7)
    y: float = Field(0.35, ge=-0.7, le=0.7)
    gain: float = Field(2.5, ge=0.1, le=6.0)
    occlusion: float = Field(0, ge=0, le=1)
    jitter_px: float = Field(0, ge=0, le=12)
    calibration_bias_px: float = Field(0, ge=-20, le=20)
    vision_enabled: bool = True


def vision_lab():
    global _vision_lab
    if _vision_lab is None:
        try:
            _vision_lab = VisionReachingLab()
        except (ImportError, OSError, RuntimeError) as exc:
            raise HTTPException(status_code=503, detail=f'MuJoCo engine unavailable: {exc}') from exc
    return _vision_lab


@app.get('/lab02')
def lab02_index():
    return FileResponse(WEB / 'lab02.html')


@app.get('/api/lab02/state')
def lab02_state():
    return vision_lab().snapshot()


@app.post('/api/lab02/reset')
def lab02_reset():
    return vision_lab().reset()


@app.post('/api/lab02/step')
def lab02_step(args: Step):
    return vision_lab().step(args.steps)


@app.post('/api/lab02/config')
def lab02_config(cfg: VisionConfig):
    try:
        return vision_lab().configure_vision(
            target=(cfg.x, cfg.y), gain=cfg.gain, occlusion=cfg.occlusion,
            jitter_px=cfg.jitter_px, calibration_bias_px=cfg.calibration_bias_px,
            vision_enabled=cfg.vision_enabled)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get('/api/lab02/frame')
def lab02_frame():
    from PIL import Image
    lab = vision_lab()
    if lab.frame is None:
        lab._sense_target()
    output = BytesIO()
    Image.fromarray(lab.frame, mode='RGB').save(output, format='PNG')
    return Response(output.getvalue(), media_type='image/png', headers={'Cache-Control': 'no-store'})
