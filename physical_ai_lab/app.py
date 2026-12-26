"""Single-user web lab. Server-side MuJoCo; browser draws real state data."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path
from threading import RLock
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StrictBool, StrictInt

from .engine import ReachingLab
from .studio_bridge import StudioBridge, StudioUnavailable
from .ur10e_engine import UR10eLab, SCENE_FILES, collision_fallback_xml
from .ur10e_camera import render_camera_jpeg, close_renderers, MuJoCoRenderUnavailable

WEB = Path(__file__).resolve().parent / "web"
_lab: Optional[ReachingLab] = None
_scene_lock = RLock()  # one trusted user; protect models and 3D snapshots
_studio = StudioBridge()
_camera_executor: ThreadPoolExecutor | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Own one camera-render worker for this app lifetime.

    TestClient starts/stops the same app repeatedly, so the executor must
    be recreated every lifespan rather than left permanently shut down.
    """
    global _camera_executor
    _camera_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mujoco-rgb")
    try:
        yield
    finally:
        _studio.stop()
        executor = _camera_executor
        if executor is not None:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(executor, close_renderers)
            executor.shutdown(wait=True)
        _camera_executor = None


app = FastAPI(
    title="Physical AI Academy — UR10e Simulation", version="0.11.0", lifespan=lifespan
)
app.mount("/static", StaticFiles(directory=WEB), name="static")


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
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            raise HTTPException(status_code=503, detail=(
                f"MuJoCo could not load the Lab 01 robot: {exc}. "
                "Activate the project virtual environment, run physical-ai-doctor --json, "
                "then follow docs/START_HERE.md#troubleshooting. Restart the server afterwards."
            )) from exc
    return _lab


@app.get("/course")
def academy_course_home():
    """Course syllabus: client-only filters and checklist, no simulator state changed."""
    return FileResponse(WEB / "course.html")


@app.get("/")
def _ur10e_page():
    # Cross-origin isolation is needed when embedding threaded WebAssembly
    # Studio on a different localhost port. Some browsers may still require
    # the dedicated 3D tab, which is always offered.
    return FileResponse(WEB / "ur10e.html", headers={
        "Cross-Origin-Opener-Policy": "same-origin",
        "Cross-Origin-Embedder-Policy": "require-corp",
        "Permissions-Policy": 'cross-origin-isolated=(self)',
    })


def index():
    return _ur10e_page()


@app.get("/legacy/planar")
def planar_legacy_index():
    """Preserve the fully working 2-DoF course exercise."""
    return FileResponse(WEB / "index.html")


@app.get("/api/health")
def health():
    """Health reflects the new default UR10e lab, not only the legacy planar arm."""
    try:
        ur10e_lab("01")
    except HTTPException as exc:
        return JSONResponse(status_code=503, content={
            "status": "not_ready", "engine": "mujoco", "robot": "ur10e",
            "single_user": True, "detail": exc.detail,
            "setup": "/learn#setup",
        })
    return {
        "status": "ok", "engine": "mujoco", "robot": "ur10e",
        "single_user": True,
    }


def _publish(scene: str, engine) -> None:
    """3D is optional: its failure must not stop a valid physics lab."""
    try:
        _studio.sync(scene, engine)
    except StudioUnavailable:
        _studio.stop()


def _apply(scene: str, engine, method: str, *args, **kwargs):
    with _scene_lock:
        result = getattr(engine, method)(*args, **kwargs)
        _publish(scene, engine)
        return result


@app.get("/api/state")
def get_state():
    with _scene_lock:
        return lab().snapshot()


@app.post("/api/reset")
def reset():
    with _scene_lock:
        engine = lab()
        return _apply("reach", engine, "reset")


@app.post("/api/config")
def configure(cfg: Config):
    try:
        with _scene_lock:
            return _apply("reach", lab(), "configure",
                          target=(cfg.x, cfg.y), gain=cfg.gain, noise=cfg.noise)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/step")
def step(args: Step):
    with _scene_lock:
        return _apply("reach", lab(), "step", args.steps)


class StudioStart(BaseModel):
    scene: str = Field("reach", pattern="^(reach|vision|plan|ur10e01|ur10e02|ur10e03)$")


@app.get("/api/studio/status")
def studio_status():
    with _scene_lock:
        return _studio.status()


@app.post("/api/studio/start")
def studio_start(request: StudioStart):
    """Share *the selected actual lesson state* with official MuJoCo Studio."""
    with _scene_lock:
        source = {
            "reach": lab,
            "vision": vision_lab,
            "plan": planning_lab,
            "ur10e01": lambda: ur10e_lab("01"),
            "ur10e02": lambda: ur10e_lab("02"),
            "ur10e03": lambda: ur10e_lab("03"),
        }[request.scene]()
        try:
            return _studio.start(request.scene, source)
        except StudioUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/studio/stop")
def studio_stop():
    with _scene_lock:
        _studio.stop()
        return _studio.status()


@app.get("/api/models/{scene}.xml")
def download_scene(scene: str):
    """Offer the exact standalone MJCF to inspect in MuJoCo Live (no Python)."""
    if scene not in ("reach", "vision", "plan"):
        raise HTTPException(status_code=404, detail="Unknown course scene")
    from .engine import MODEL_PATH
    from .planning_engine import MODEL as OBSTACLE_MODEL
    path = OBSTACLE_MODEL if scene == "plan" else MODEL_PATH
    return FileResponse(path, filename=path.name, media_type="application/xml")



# UR10e labs: official Menagerie 6-DoF robot, three learning tasks. The original
# planar APIs remain under /api/* and their pages under /legacy/* for reproducibility.
_ur10e_labs: dict[str, UR10eLab] = {}


def ur10e_lab(lesson: str) -> UR10eLab:
    if lesson not in SCENE_FILES:
        raise HTTPException(status_code=404, detail="Unknown UR10e lesson")
    with _scene_lock:
        if lesson not in _ur10e_labs:
            try:
                _ur10e_labs[lesson] = UR10eLab(lesson)
            except (ImportError, OSError, RuntimeError, ValueError) as exc:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        f"UR10e MuJoCo model could not initialise: {exc}. "
                        "Run python -m physical_ai_lab.doctor --json. "
                        "See docs/UR10E_LEARNING_PATH.md."
                    ),
                ) from exc
        return _ur10e_labs[lesson]


class UR10eConfiguration(BaseModel):
    dx_m: float = Field(0.10, ge=-0.18, le=0.18)
    dy_m: float = Field(0.0, ge=-0.18, le=0.18)
    dz_m: float = Field(0.06, ge=-0.18, le=0.18)
    gain: float = Field(2.5, ge=0, le=5)
    noise_m: float = Field(0.0, ge=0, le=0.06)
    occlusion: float = Field(0.0, ge=0, le=1)


@app.get("/api/ur10e/health")
def ur10e_health():
    try:
        robot = ur10e_lab("01")
    except HTTPException as exc:
        return JSONResponse(status_code=503, content={
            "status": "not_ready", "detail": exc.detail
        })
    return {
        "status": "ok", "robot": "Universal Robots UR10e",
        "physics": "MuJoCo", "model_variant": robot.model_variant,
        "mesh_assets_verified": robot.visual_meshes,
        "lessons": list(SCENE_FILES),
    }


@app.get("/api/ur10e/{lesson}/frame.jpg")
async def ur10e_camera_frame(
    lesson: str,
    azimuth: float = Query(135, ge=-360, le=360),
    elevation: float = Query(-30, ge=-85, le=-5),
    distance: float = Query(2.4, ge=1.0, le=4.0),
):
    """A *real MuJoCo offscreen RGB camera frame*, served on port 8000.

    The renderer runs in one dedicated thread (OpenGL context affinity).
    All physics state reads are protected by the same lock as the controller.
    """
    if lesson not in ("01", "02", "03"):
        raise HTTPException(status_code=404, detail="Real MuJoCo RGB camera is available for Labs 01–03")
    engine = ur10e_lab(lesson)
    loop = asyncio.get_running_loop()
    global _camera_executor
    if _camera_executor is None:
        _camera_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mujoco-rgb")
    try:
        frame = await loop.run_in_executor(
            _camera_executor,
            lambda: render_camera_jpeg(
                engine, _scene_lock,
                azimuth=azimuth, elevation=elevation, distance=distance,
            )
        )
    except (MuJoCoRenderUnavailable, RuntimeError, OSError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Real MuJoCo camera renderer unavailable: {exc}",
        ) from exc
    return Response(
        content=frame,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store, max-age=0",
                 "X-Academy-Renderer": "MuJoCo offscreen RGB"},
    )


@app.get("/api/ur10e/02/rgb-inspect")
async def lab02_real_rgb_perception():
    """Capture actual MuJoCo camera pixels and inspect a simple detector.

    Image capture, colour thresholding and ray-to-plane projection all run
    in the SAME single OpenGL worker as the stable Lab 01 overview camera.
    This is a learner-triggered diagnostic: the default robot controller
    still uses synthetic Cartesian measurements, not these RGB detections.
    """
    from .ur10e_camera import render_lab02_rgb_sensor
    from .rgb_perception import describe_real_image

    engine = ur10e_lab("02")
    loop = asyncio.get_running_loop()
    global _camera_executor
    if _camera_executor is None:
        _camera_executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="mujoco-rgb"
        )

    def capture_and_detect():
        rgb, position, rotation, fovy, truth, height, timestamp = (
            render_lab02_rgb_sensor(engine, _scene_lock)
        )
        return describe_real_image(
            rgb, position, rotation, fovy, height, truth, timestamp
        )

    try:
        report = await loop.run_in_executor(_camera_executor, capture_and_detect)
    except (MuJoCoRenderUnavailable, RuntimeError, ValueError, OSError) as exc:
        raise HTTPException(
            status_code=503, detail=f"Lab 02 real RGB camera unavailable: {exc}"
        ) from exc
    return JSONResponse(content=report, headers={"Cache-Control": "no-store"})


@app.get("/api/ur10e/02/rgb-perception.py")
def lab02_rgb_perception_source():
    """Serve the exact real RGB detector and calibrated ray/plane source."""
    return FileResponse(
        Path(__file__).resolve().parent / "rgb_perception.py",
        media_type="text/plain",
    )


@app.get("/api/ur10e/01/controller.py")
def ur10e_controller_source():
    """Full, exact on-disk six-joint MuJoCo controller for source study."""
    return FileResponse(
        Path(__file__).resolve().parent / "ur10e_engine.py",
        media_type="text/plain; charset=utf-8",
        filename="ur10e_engine.py",
        content_disposition_type="inline",
    )


@app.get("/api/ur10e/{lesson}/state")
def ur10e_state(lesson: str):
    with _scene_lock:
        return ur10e_lab(lesson).snapshot()


@app.post("/api/ur10e/{lesson}/reset")
def ur10e_reset(lesson: str):
    with _scene_lock:
        engine = ur10e_lab(lesson)
        return _apply("ur10e" + lesson, engine, "reset")


@app.post("/api/ur10e/{lesson}/config")
def ur10e_config(lesson: str, config: UR10eConfiguration):
    if lesson not in SCENE_FILES:
        raise HTTPException(status_code=404, detail="Unknown UR10e lesson")
    if lesson != "02" and (config.noise_m or config.occlusion):
        raise HTTPException(status_code=422, detail="Noise/occlusion only apply to Lab 02")
    with _scene_lock:
        engine = ur10e_lab(lesson)
        try:
            return _apply(
                "ur10e" + lesson, engine, "configure",
                offsets_m=(config.dx_m, config.dy_m, config.dz_m),
                gain=config.gain, noise_m=config.noise_m,
                occlusion=config.occlusion,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc


class UR10eTargetTracking(BaseModel):
    enabled: StrictBool


@app.post("/api/ur10e/{lesson}/follow")
def ur10e_follow(lesson: str, command: UR10eTargetTracking):
    """Follow/hold the same bounded MuJoCo target in Labs 01 and 02."""
    if lesson not in SCENE_FILES:
        raise HTTPException(status_code=404, detail="Unknown UR10e lesson")
    if lesson not in ("01", "02"):
        raise HTTPException(status_code=404, detail="Moving-target follow is a Lab 01/02 exercise")
    with _scene_lock:
        engine = ur10e_lab(lesson)
        return _apply("ur10e" + lesson, engine, "set_target_tracking", command.enabled)


@app.post("/api/ur10e/{lesson}/step")
def ur10e_step(lesson: str, args: Step):
    with _scene_lock:
        try:
            return _apply("ur10e" + lesson, ur10e_lab(lesson), "step", args.steps)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/ur10e/{lesson}/plan")
def ur10e_plan(lesson: str):
    if lesson != "03":
        raise HTTPException(status_code=404, detail="Planning is a Lab 03 exercise")
    with _scene_lock:
        return _apply("ur10e03", ur10e_lab(lesson), "create_plan")


@app.get("/api/ur10e/model.xml")
def ur10e_self_contained_model():
    """Offline inspectable UR10e collision-geometry version without OBJ assets."""
    from fastapi.responses import Response
    return Response(
        collision_fallback_xml("01"), media_type="application/xml",
        headers={"Content-Disposition": 'attachment; filename="ur10e_academy_lite.xml"'},
    )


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
    return _ur10e_page()


@app.get('/legacy/lab02')
def lab02_legacy_index():
    return FileResponse(WEB / 'lab02.html')


@app.get('/api/lab02/state')
def lab02_state():
    with _scene_lock:
        return vision_lab().snapshot()


@app.post('/api/lab02/reset')
def lab02_reset():
    with _scene_lock:
        return _apply("vision", vision_lab(), "reset")


@app.post('/api/lab02/step')
def lab02_step(args: Step):
    with _scene_lock:
        return _apply("vision", vision_lab(), "step", args.steps)


@app.post('/api/lab02/config')
def lab02_config(cfg: VisionConfig):
    try:
        with _scene_lock:
            return _apply("vision", vision_lab(), "configure_vision",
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

# Lab 03: sampled joint-space planning checked against MuJoCo contact physics.
from .planning_engine import PlanningLab

_planning_lab: Optional[PlanningLab] = None


class PlanningConfig(BaseModel):
    x: float = Field(0.45, ge=-0.7, le=0.7)
    y: float = Field(0.35, ge=-0.7, le=0.7)


class PlanRequest(BaseModel):
    mode: str = Field('astar', pattern='^(astar|direct)$')


def planning_lab():
    global _planning_lab
    if _planning_lab is None:
        try:
            _planning_lab = PlanningLab()
        except (ImportError, OSError, RuntimeError) as exc:
            raise HTTPException(status_code=503, detail=f'MuJoCo engine unavailable: {exc}') from exc
    return _planning_lab


@app.get('/lab03')
def lab03_index():
    return _ur10e_page()


@app.get('/legacy/lab03')
def lab03_legacy_index():
    return FileResponse(WEB / 'lab03.html')


@app.get('/api/lab03/state')
def lab03_state():
    with _scene_lock:
        return planning_lab().snapshot()


@app.post('/api/lab03/reset')
def lab03_reset():
    with _scene_lock:
        return _apply("plan", planning_lab(), "reset")


@app.post('/api/lab03/config')
def lab03_config(cfg: PlanningConfig):
    try:
        with _scene_lock:
            return _apply("plan", planning_lab(), "configure", target=(cfg.x, cfg.y))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post('/api/lab03/plan')
def lab03_plan(cfg: PlanRequest):
    try:
        with _scene_lock:
            return _apply("plan", planning_lab(), "create_plan", cfg.mode)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post('/api/lab03/step')
def lab03_step(args: Step):
    with _scene_lock:
        return _apply("plan", planning_lab(), "step", args.steps)


# Lab 04 combines offline imitation learning with an explicit physics comparison.
# Training and rollouts never run automatically on page view.
from .imitation import train_and_evaluate
from .kinematics import dls_velocity

_student = None
_student_metrics = None


class TrainingRequest(BaseModel):
    samples: int = Field(1200, ge=100, le=10000)
    seed: int = Field(42, ge=0, le=1000000)


class PredictionRequest(BaseModel):
    q1: float = Field(-0.65, ge=-2.9, le=2.9)
    q2: float = Field(1.35, ge=-2.9, le=2.9)
    x: float = Field(0.45, ge=-0.7, le=0.7)
    y: float = Field(0.35, ge=-0.7, le=0.7)


@app.get('/lab04')
def lab04_index():
    return FileResponse(WEB / 'lab04.html')


@app.post('/api/lab04/train')
def lab04_train(cfg: TrainingRequest):
    global _student, _student_metrics
    _student, _student_metrics = train_and_evaluate(cfg.samples, seed=cfg.seed)
    return _student_metrics


@app.post('/api/lab04/predict')
def lab04_predict(cfg: PredictionRequest):
    import numpy as np
    from .kinematics import forward
    if _student is None:
        raise HTTPException(status_code=409, detail='Train the student before predicting.')
    q = np.array([cfg.q1, cfg.q2])
    target = np.array([cfg.x, cfg.y])
    teacher = dls_velocity(q, target, gain=2.5)
    student = _student.predict(q, target)
    return {'q_rad': q.tolist(), 'target_xy_m': target.tolist(),
            'tip_xy_m': forward(q).tolist(),
            'teacher_dq_rad_s': teacher.tolist(),
            'student_dq_rad_s': student.tolist(),
            'action_error_rad_s': float(np.linalg.norm(teacher - student)),
            'metrics': _student_metrics}

class ImitationRolloutRequest(BaseModel):
    steps: int = Field(2000, ge=100, le=4000)
    x: float = Field(0.45, ge=-0.7, le=0.7)
    y: float = Field(0.35, ge=-0.7, le=0.7)


@app.post('/api/lab04/rollouts')
def lab04_rollouts(cfg: ImitationRolloutRequest):
    from .imitation_cli import compare_rollouts
    from .kinematics import reachable
    model = _student
    if model is None:
        raise HTTPException(status_code=409, detail='Train the student before running rollouts.')
    if not reachable((cfg.x, cfg.y)):
        raise HTTPException(status_code=422, detail='Target must be reachable (0.1–0.7 m from base).')
    try:
        return {'engine': 'mujoco', 'visualisation': 'measured-state replay, not RGB rendering',
                'rollouts': compare_rollouts(model, cfg.steps, target=(cfg.x, cfg.y))}
    except (ImportError, RuntimeError, OSError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo rollout unavailable: {exc}') from exc

# Lab 05 is an independent MuJoCo fixture with a free dynamic object.
# Lab 06 records time-aligned actions and observations from the same fixture.
from .grasping import GraspLab, run_protocol
from .dataset import (collect_episode, replay_episode, inspect_episode,
                      corruption_control, render_replay_frame)

_grasp_lab: Optional[GraspLab] = None


class GraspReset(BaseModel):
    object_x: float = Field(0.0, ge=-0.25, le=0.25)


class GraspCommand(BaseModel):
    lift_m: float = Field(0.0, ge=0.0, le=0.18)
    jaw_closure_m: float = Field(0.0, ge=0.0, le=0.057)


class DatasetRequest(BaseModel):
    object_x: float = Field(0.0, ge=-0.25, le=0.25)
    stride: int = Field(10, ge=1, le=100)
    close: bool = True
    lift: bool = True


def grasp_lab():
    global _grasp_lab
    if _grasp_lab is None:
        try:
            _grasp_lab = GraspLab()
        except (ImportError, OSError, RuntimeError) as exc:
            raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc
    return _grasp_lab


@app.get('/lab05')
def lab05_index():
    return FileResponse(WEB / 'lab05.html')


@app.get('/api/lab05/state')
def lab05_state():
    return grasp_lab().snapshot()


@app.post('/api/lab05/reset')
def lab05_reset(cfg: GraspReset):
    return grasp_lab().reset(cfg.object_x)


@app.post('/api/lab05/command')
def lab05_command(cfg: GraspCommand):
    return grasp_lab().set_command(lift_m=cfg.lift_m, jaw_closure_m=cfg.jaw_closure_m)


@app.post('/api/lab05/step')
def lab05_step(args: Step):
    return grasp_lab().step(args.steps)


class GraspComparison(GraspReset):
    friction: float = Field(0.8, ge=0, le=3)
    closure_m: float = Field(0.052, ge=0, le=0.057)


@app.post('/api/lab05/protocol')
def lab05_protocol(cfg: GraspReset):
    return run_protocol(object_x=cfg.object_x)


@app.post('/api/lab05/compare')
def lab05_compare(cfg: GraspComparison):
    try:
        return {name: run_protocol(object_x=cfg.object_x, **params)
                for name, params in (
                    ('nominal', {}),
                    ('selected', {'friction': cfg.friction, 'closure_m': cfg.closure_m}),
                    ('open_jaws', {'friction': cfg.friction, 'close': False}))}
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


@app.get('/lab06')
def lab06_index():
    return FileResponse(WEB / 'lab06.html')


@app.post('/api/lab06/collect')
def lab06_collect(cfg: DatasetRequest):
    try:
        return collect_episode(object_x=cfg.object_x, stride=cfg.stride,
                               close=cfg.close, lift=cfg.lift)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


@app.post('/api/lab06/replay')
def lab06_replay(episode: dict, trace: bool = False):
    try:
        return replay_episode(episode, include_trace=True) if trace else replay_episode(episode)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


@app.post('/api/lab06/inspect')
def lab06_inspect(episode: dict):
    try:
        return inspect_episode(episode)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post('/api/lab06/control')
def lab06_control(episode: dict, kind: str = Query('timestamp')):
    try:
        altered = corruption_control(episode, kind)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if kind in ('timestamp', 'units'):
        try:
            inspect_episode(altered)
        except ValueError as exc:
            return {'rejected': True, 'reason': str(exc)}
        return {'rejected': False, 'reason': 'Unexpected validator acceptance'}
    try:
        return {'rejected': False, 'replay': replay_episode(altered, include_trace=True)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


@app.post('/api/lab06/frame.jpg')
async def lab06_frame(episode: dict, index: int = Query(0, ge=0, le=12500)):
    from functools import partial
    try:
        if _camera_executor is None:
            raise RuntimeError('Camera worker unavailable; restart the server')
        loop = asyncio.get_running_loop()
        jpg = await loop.run_in_executor(_camera_executor, partial(render_replay_frame, episode, index))
        return Response(jpg, media_type='image/jpeg', headers={'Cache-Control': 'no-store'})
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f'Native MuJoCo RGB unavailable: {exc}') from exc

# Lab 07: explicitly requested, synchronous, bounded MuJoCo Q-learning. This
# single-user teaching server keeps only the most recently trained policy.
from .reinforcement import render_decision, RailReach, QPolicy, benchmark as rl_benchmark, evaluate as rl_evaluate, compare_rollouts as rl_rollouts

_rl_policy: Optional[QPolicy] = None
_rl_metrics: Optional[dict] = None


class RLTrainRequest(BaseModel):
    episodes: int = Field(300, ge=20, le=1200)
    seed: int = Field(42, ge=0, le=1000000)
    evaluation_episodes: int = Field(12, ge=4, le=40)
    alpha: float = Field(.30, gt=0, le=1)
    gamma: float = Field(.96, ge=0, le=1)
    epsilon_initial: float = Field(.9, ge=0, le=1)
    epsilon_floor: float = Field(.06, ge=0, le=1)
    distance_weight: float = Field(1., ge=0, le=5)
    success_bonus: float = Field(5., ge=0, le=20)


class RLEvalRequest(BaseModel):
    seed: int = Field(53, ge=0, le=1000000)
    episodes: int = Field(12, ge=1, le=40)


@app.get('/lab07')
def lab07_index():
    return FileResponse(WEB / 'lab07.html')


@app.post('/api/lab07/train')
def lab07_train(request: RLTrainRequest):
    global _rl_policy, _rl_metrics
    try:
        policy, result = rl_benchmark(request.episodes, request.seed, request.evaluation_episodes,
                                      alpha=request.alpha, gamma=request.gamma,
                                      epsilon_initial=request.epsilon_initial, epsilon_floor=request.epsilon_floor,
                                      distance_weight=request.distance_weight, success_bonus=request.success_bonus)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo training unavailable: {exc}') from exc
    _rl_policy, _rl_metrics = policy, result
    return result


@app.post('/api/lab07/evaluate')
def lab07_evaluate(request: RLEvalRequest):
    if _rl_policy is None:
        raise HTTPException(status_code=409, detail='Train a policy before evaluation')
    policy, metrics = _rl_policy, _rl_metrics or {}
    try:
        return rl_evaluate(policy, seed=request.seed, episodes=request.episodes,
                           env_factory=lambda: RailReach(distance_weight=metrics.get('distance_weight', 1.),
                                                         success_bonus=metrics.get('success_bonus', 5.)))
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


@app.get('/api/lab07/policy')
def lab07_policy():
    if _rl_policy is None:
        raise HTTPException(status_code=409, detail='Train a policy first')
    return _rl_policy.to_dict()

class RLRolloutRequest(BaseModel):
    seed: int = Field(42, ge=0, le=1000000)
    start_m: float = Field(-.18, ge=-.25, le=.25)
    target_m: float = Field(.18, ge=-.25, le=.25)


@app.post('/api/lab07/rollouts')
def lab07_rollouts(request: RLRolloutRequest):
    if _rl_policy is None:
        raise HTTPException(status_code=409, detail='Train a policy first')
    try:
        metrics = _rl_metrics or {}
        return rl_rollouts(_rl_policy, seed=request.seed, start_m=request.start_m, target_m=request.target_m,
                           distance_weight=metrics.get('distance_weight', 1.), success_bonus=metrics.get('success_bonus', 5.))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc


class RLFrameRequest(BaseModel):
    start_m: float = Field(ge=-.25, le=.25)
    target_m: float = Field(ge=-.25, le=.25)
    actions: list[StrictInt] = Field(max_length=36)


@app.post('/api/lab07/frame.jpg')
async def lab07_frame(request: RLFrameRequest):
    from functools import partial
    try:
        if _camera_executor is None:
            raise RuntimeError('Camera worker unavailable')
        jpg = await asyncio.get_running_loop().run_in_executor(
            _camera_executor, partial(render_decision, **request.model_dump()))
        return Response(jpg, media_type='image/jpeg', headers={'Cache-Control': 'no-store'})
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f'Native MuJoCo rendering unavailable: {exc}') from exc


# Lab 08: provider-neutral action contracts. The web page never contacts
# arbitrary policy/model servers; real model gateways are opt-in CLI only.
from .vla_bridge import (ContractError, observation as vla_observation,
                         validate_chunk as vla_validate_chunk, rollout as vla_rollout,
                         compare as vla_compare, reference_policy as vla_reference_policy)

class VLADemoRequest(BaseModel):
    mode: str = Field('reference', pattern='^(reference|hold)$')
    seed: int = Field(42, ge=0, le=1_000_000)
    start_m: Optional[float] = Field(None, ge=-0.25, le=0.25)
    target_m: Optional[float] = Field(None, ge=-0.25, le=0.25)

class VLAComparisonRequest(BaseModel):
    seed: int = Field(42, ge=0, le=1_000_000)
    episodes: int = Field(8, ge=1, le=20)

class VLAContractRequest(BaseModel):
    candidate: dict
    obs_time_s: float = Field(0, ge=0, le=10000)
    period_s: float = Field(0.07, gt=0, le=0.99)

from .vla_bridge import chunk_experiment as vla_chunk_experiment

class VLAChunkRequest(BaseModel):
    seed: int = Field(42, ge=0, le=1_000_000, strict=True)
    horizon: int = Field(4, ge=1, le=4, strict=True)
    steps: int = Field(20, ge=1, le=40, strict=True)
    start_m: float = Field(-0.2, ge=-0.25, le=0.25)
    target_m: float = Field(0.2, ge=-0.25, le=0.25)

@app.post('/api/lab08/chunks')
def lab08_chunks(req: VLAChunkRequest):
    try:
        return vla_chunk_experiment(**req.model_dump())
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get('/lab08')
def lab08_index():
    return FileResponse(WEB / 'lab08.html')

@app.post('/api/lab08/validate')
def lab08_validate(req: VLAContractRequest):
    # Offline contract tutorial: not a physics-executed prediction.
    obs = vla_observation(dict(time_s=req.obs_time_s, position_m=-0.2,
                               velocity_m_s=0., target_m=0.2),
                          control_period_s=req.period_s)
    try:
        discrete = vla_validate_chunk(req.candidate, obs)
        return {'accepted': True, 'actions': list(discrete), 'simulation_executed': False}
    except (ValueError, TypeError) as exc:
        return {'accepted': False, 'reason': str(exc), 'simulation_executed': False}

@app.post('/api/lab08/demo')
def lab08_demo(req: VLADemoRequest):
    try:
        return vla_rollout(mode=req.mode, seed=req.seed, start_m=req.start_m, target_m=req.target_m)
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.post('/api/lab08/compare')
def lab08_compare(req: VLAComparisonRequest):
    try:
        return vla_compare(seed=req.seed, episodes=req.episodes)
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'MuJoCo unavailable: {exc}') from exc

@app.get('/learn')
def learn_index():
    return FileResponse(WEB / 'learn.html')

@app.get('/lab09')
def lab09_index():
    """Local CPU workshop; no external model downloads."""
    return FileResponse(WEB / 'lab09.html')


from threading import Lock
from .learned_adapter import paired_benchmark

_lab09_lock = Lock()


class Lab09Request(BaseModel):
    seed: int = Field(42, strict=True, ge=0, le=1000000)
    episodes: int = Field(2, strict=True, ge=1, le=4)
    training_episodes: int = Field(100, strict=True, ge=1, le=200)


@app.post('/api/lab09/compare')
def lab09_compare(req: Lab09Request):
    if not _lab09_lock.acquire(blocking=False):
        raise HTTPException(status_code=409, detail='Lab 09 experiment already running')
    try:
        _, result = paired_benchmark(seed=req.seed, episodes=req.episodes,
                                     training_episodes=req.training_episodes)
        return result
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=f'Local physics or policy transport unavailable: {exc}') from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        _lab09_lock.release()

# Lab 10 core comparison runs bounded CPU physics; model downloads stay CLI-only.
@app.get('/lab10')
def lab10_index():
    return FileResponse(WEB / 'lab10.html')


from .embodiment import compare_embodiment

class Lab10Request(BaseModel):
    x: float = Field(.45, strict=True, ge=-.69, le=.69)
    y: float = Field(.35, strict=True, ge=-.69, le=.69)
    steps: int = Field(120, strict=True, ge=1, le=300)

@app.post('/api/lab10/compare')
def lab10_compare(req: Lab10Request):
    try:
        return compare_embodiment(steps=req.steps, target=(req.x, req.y))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (ImportError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


# The practice page is entirely static and does not instantiate MuJoCo.
@app.get('/practice')
def practice_index():
    return FileResponse(WEB / 'practice.html')


# Static external model catalogue. No model or simulator instantiated.
@app.get('/models')
def models_index():
    return FileResponse(WEB / 'models.html')


# Labs 11-12 are opt-in. No simulation or training starts when opening a page.
from .world_model import benchmark as world_benchmark
from .task_reasoning import run_task as execute_reasoned_task, PlanningError

class WorldBenchmarkRequest(BaseModel):
    seed: int = Field(42, ge=0, le=100000)
    episodes: int = Field(8, ge=1, le=20)
    train_episodes: int = Field(45, ge=3, le=100)
    horizon: int = Field(3, ge=1, le=5)

class ReasoningRequest(BaseModel):
    task: str = Field("inspect_then_sort", pattern="^(inspect_then_sort|inspect_only|sort_only)$")
    seed: int = Field(42, ge=0, le=100000)

@app.get('/lab11')
def lab11_page():
    return FileResponse(WEB / 'lab11.html')

@app.post('/api/lab11/benchmark')
def lab11_benchmark(config: WorldBenchmarkRequest):
    try:
        return world_benchmark(seed=config.seed,episodes=config.episodes,
                               train_episodes=config.train_episodes,horizon=config.horizon)
    except (ValueError, RuntimeError, ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

@app.get('/lab12')
def lab12_page():
    return FileResponse(WEB / 'lab12.html')

@app.post('/api/lab12/run')
def lab12_run(config: ReasoningRequest):
    try:
        return execute_reasoned_task(config.task,config.seed)
    except (PlanningError,ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


# Lab 13 industry moving-target tracking. No physics is started on page load.
from .industry_tracking import benchmark as industry_benchmark

class IndustryRequest(BaseModel):
    industry: str = Field("manufacturing", pattern="^(manufacturing|recycling|healthcare_logistics)$")
    speed_scale: float = Field(1., ge=.25, le=2.)
    lead_s: float = Field(.35, ge=0, le=1)
    steps: int = Field(120, ge=20, le=180)

@app.get('/industries')
def industries_page():
    return FileResponse(WEB / 'industries.html')

@app.get('/lab13')
def lab13_page():
    return FileResponse(WEB / 'lab13.html')

@app.post('/api/lab13/benchmark')
def lab13_benchmark(args: IndustryRequest):
    try:
        return industry_benchmark(profile=args.industry,steps=args.steps,
                                  speed_scale=args.speed_scale,lead_s=args.lead_s)
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

# Lab 14: optional contact/placement benchmark; no physics on GET.
from .conveyor_transfer import benchmark as conveyor_benchmark
@app.get("/lab14")
def lab14_page():
    return FileResponse(WEB / "lab14.html")
@app.post("/api/lab14/benchmark")
def lab14_benchmark():
    try:
        return conveyor_benchmark()
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

# Static accessible diagrams; page load never starts a simulator.
@app.get("/visuals")
def visual_atlas():
    return FileResponse(WEB / "visuals.html")

# Robot Skill Passport checks supplied JSON only; no simulation starts on page view.
from .skill_passport import audit_records, LABS as PASSPORT_LABS

@app.get("/passport")
def passport_page():
    return FileResponse(WEB / "passport.html")

@app.post("/api/passport/check")
def passport_check(records: dict):
    if len(records)>len(PASSPORT_LABS) or any(k not in PASSPORT_LABS for k in records):
        raise HTTPException(status_code=422,detail="Only Lab 07, 11, 12, 13 and 14 JSON results are accepted")
    try:
        return audit_records(records)
    except (ValueError,TypeError,OverflowError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

# Opt-in replay: real sampled MuJoCo state, not generated animation/video.
from .conveyor_transfer import protocol as conveyor_replay_protocol

class ConveyorReplayRequest(BaseModel):
    scenario: str = Field("nominal", pattern="^(nominal|no_grip|no_transfer)$")

@app.get("/replay")
def replay_page():
    return FileResponse(WEB / "replay.html")

@app.post("/api/replay/conveyor")
def replay_conveyor(config: ConveyorReplayRequest):
    try:
        result=conveyor_replay_protocol(capture_trace=True,
            close=config.scenario!="no_grip", transfer=config.scenario!="no_transfer")
        result["replay_scenario"]=config.scenario
        return result
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

# Lab 15 is optional graphics and never initialises a renderer on page load.
@app.get("/lab15")
def lab15_page():
    return FileResponse(WEB / "lab15.html")

# An accurate illustrated map of the 15 course labs; no simulator starts on GET.
@app.get("/roadmap")
def roadmap_page():
    return FileResponse(WEB / "roadmap.html")

# Refocused Physical AI labs (agentic models, teleoperation and XR retargeting).
from .agentic_robot import run_episode as run_agentic
from .teleoperation import replay as replay_teleop, fixture_commands
from .xr_bridge import xr_fixture
from .xr_bridge import evaluate as evaluate_xr

class AgenticRequest(BaseModel):
    goal: str = Field("reach_target",pattern="^(reach_target|inspect_target|stop)$")
    wrong_target: StrictBool = False

@app.post("/api/agentic/run")
def api_agentic_run(payload:AgenticRequest):
    try:
        if payload.wrong_target:
            if payload.goal == "stop":
                raise ValueError("Wrong target trial requires a movement goal")
            override = {"schema":"academy.agent_proposal.v1", "goal":payload.goal,
                        "reason":"Deliberate wrong target negative control", "target_xy_m":[.3,.2]}
            return run_agentic(goal=payload.goal,proposal_override=override,steps=120)
        return run_agentic(goal=payload.goal,source="fixture",steps=120)
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

class TeleopRequest(BaseModel):
    scenario: str = Field("standard", pattern="^(standard|deadman_off|stale)$")

@app.post("/api/teleop/run")
def api_teleop_run(config: TeleopRequest = TeleopRequest()):
    try:
        commands = fixture_commands()
        if config.scenario == "deadman_off":
            commands = [{**c, "deadman":False} for c in commands]
        elif config.scenario == "stale":
            commands = [{**c, "time_s":c["time_s"]+(1 if i>=30 else 0)} for i,c in enumerate(commands)]
        return replay_teleop(commands)
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

class XRRequest(BaseModel):
    scale: float = Field(.7, strict=True, ge=.1, le=1.)
    invalid_pose: StrictBool = False

@app.post("/api/xr/run")
def api_xr_run(config: XRRequest = XRRequest()):
    try:
        if config.invalid_pose:
            frames=xr_fixture();frames[10]["orientation_xyzw"]=[0.,0.,0.,2.]
            return evaluate_xr(frames,scale=config.scale)
        return evaluate_xr(scale=config.scale)
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc

# Preserve older industrial demonstrations without treating them as required labs.
@app.get("/legacy/lab13")
def legacy_industry_page():
    return FileResponse(WEB / "legacy_industry_lab13.html")

@app.get("/legacy/lab14")
def legacy_contact_page():
    return FileResponse(WEB / "legacy_conveyor_lab14.html")

@app.get("/legacy/lab15")
def legacy_camera_page():
    return FileResponse(WEB / "legacy_camera_lab15.html")

# Optional advanced model studio: documentary, no inference on page load.
@app.get("/cosmos")
def cosmos_studio():
    return FileResponse(WEB / "cosmos.html")

# Capstone keeps the same physical MuJoCo state while transferring control authority.
from .shared_autonomy import run_capstone
@app.get("/capstone")
def capstone_page():
    return FileResponse(WEB / "capstone.html")
@app.post("/api/shared/run")
def capstone_run():
    try:
        return run_capstone()
    except (ValueError,RuntimeError,ImportError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc
