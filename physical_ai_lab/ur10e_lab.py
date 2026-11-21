"""Lab 01: six-DoF UR10e reaching in MuJoCo, with measured 3-D TCP feedback.

The scene is an educational mesh-free UR10e model based on MuJoCo Menagerie.
It has the real six-axis kinematic layout, but simplified collision/visual geometry,
no grasping tool, and no physical robot interface. Lab 02 retains its own planar arm.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
from pathlib import Path
from threading import RLock

import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / "models" / "ur10e" / "scene.xml"
JOINT_NAMES = (
    "shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint",
    "wrist_1_joint", "wrist_2_joint", "wrist_3_joint",
)
LINK_NAMES = (
    "base", "shoulder_link", "upper_arm_link", "forearm_link",
    "wrist_1_link", "wrist_2_link", "wrist_3_link",
)
HOME = np.array([-1.5708, -1.5708, 1.5708, -1.5708, -1.5708, 0.0])
DEFAULT_OFFSET = np.array([0.10, -0.08, 0.06])
CONTROL_PERIOD_STEPS = 5
DAMPING = 0.08
MAX_JOINT_SPEED_RAD_S = 0.70
GOAL_TOLERANCE_M = 0.03


class UR10eReachingLab:
    """Single-user stateful demonstration; actions are strictly simulation-only."""

    def __init__(self, seed: int = 42):
        import mujoco
        self.mujoco = mujoco
        self.model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
        self.data = mujoco.MjData(self.model)
        self.lock = RLock()
        self.site_id = self.model.site("tcp").id
        self.target_site_id = self.model.site("target").id
        self.qpos_ids = np.array([self.model.joint(name).qposadr for name in JOINT_NAMES])
        self.dof_ids = np.array([self.model.joint(name).dofadr for name in JOINT_NAMES])
        self.ctrl_ids = np.array([self.model.actuator(name).id for name in (
            "shoulder_pan", "shoulder_lift", "elbow", "wrist_1", "wrist_2", "wrist_3"
        )])
        self.limits = np.array([self.model.joint(name).range for name in JOINT_NAMES])
        self.gain = 1.8
        self.noise = 0.0
        self.seed = seed
        self._renderer = None
        self.home_tcp = np.zeros(3)
        self.offset = DEFAULT_OFFSET.copy()
        self.target = np.zeros(3)
        self.reset()

    def reset(self, seed: int | None = None) -> dict:
        with self.lock:
            self.rng = np.random.default_rng(self.seed if seed is None else seed)
            self.mujoco.mj_resetData(self.model, self.data)
            self.data.qpos[self.qpos_ids] = HOME
            self.data.ctrl[self.ctrl_ids] = HOME
            self.mujoco.mj_forward(self.model, self.data)
            self.home_tcp = self.data.site("tcp").xpos.copy()
            self.target = self.home_tcp + self.offset
            self.model.site_pos[self.target_site_id] = self.target
            self.mujoco.mj_forward(self.model, self.data)
            self._tick = 0
            self.history: list[dict] = []
            return self.snapshot()

    def configure(self, *, offset=None, gain=None, noise=None) -> dict:
        with self.lock:
            if offset is not None:
                new_offset = np.asarray(offset, dtype=float)
                if new_offset.shape != (3,) or not np.all(np.isfinite(new_offset)) or np.any(np.abs(new_offset) > 0.18):
                    raise ValueError("Target offsets must be finite and within ±0.18 m per axis")
                target = self.home_tcp + new_offset
                if target[2] < 0.16:
                    raise ValueError("Target must remain at least 0.16 m above the floor")
                self.offset = new_offset.copy()
                self.target = target
                self.model.site_pos[self.target_site_id] = target
            if gain is not None:
                if not np.isfinite(gain) or not 0 <= gain <= 4.0:
                    raise ValueError("Controller gain must be between 0 and 4")
                self.gain = float(gain)
            if noise is not None:
                if not np.isfinite(noise) or not 0 <= noise <= 0.03:
                    raise ValueError("Observation noise must be between 0 and 0.03 m")
                self.noise = float(noise)
            self.mujoco.mj_forward(self.model, self.data)
            return self.snapshot()

    def step(self, steps: int = 25) -> dict:
        if type(steps) is not int or not 1 <= steps <= 100:
            raise ValueError("Steps must be an integer between 1 and 100")
        with self.lock:
            dt = float(self.model.opt.timestep)
            for _ in range(steps):
                if self._tick % CONTROL_PERIOD_STEPS == 0:
                    q = self.data.qpos[self.qpos_ids].copy()
                    observed_tcp = self.data.site("tcp").xpos.copy()
                    observed_tcp += self.rng.normal(0, self.noise, size=3)
                    error = self.target - observed_tcp
                    jac_pos = np.zeros((3, self.model.nv))
                    jac_rot = np.zeros((3, self.model.nv))
                    self.mujoco.mj_jacSite(
                        self.model, self.data, jac_pos, jac_rot, self.site_id
                    )
                    J = jac_pos[:, self.dof_ids]  # m/rad, 3x6
                    dq = J.T @ np.linalg.solve(
                        J @ J.T + DAMPING**2 * np.eye(3), self.gain * error
                    )
                    dq = np.clip(dq, -MAX_JOINT_SPEED_RAD_S, MAX_JOINT_SPEED_RAD_S)
                    proposed = q + (CONTROL_PERIOD_STEPS * dt) * dq
                    lower = self.limits[:, 0] + 0.02
                    upper = self.limits[:, 1] - 0.02
                    self.data.ctrl[self.ctrl_ids] = np.clip(proposed, lower, upper)
                self.mujoco.mj_step(self.model, self.data)
                self._tick += 1
            state = self.snapshot()
            self.history.append({"t": state["time_s"], "error": state["error_m"]})
            self.history = self.history[-140:]
            state["history"] = self.history.copy()
            return state

    def snapshot(self) -> dict:
        with self.lock:
            tcp = self.data.site("tcp").xpos.copy()
            error = float(np.linalg.norm(self.target - tcp))
            return {
                "engine": "mujoco", "robot": "UR10e", "simulation_only": True,
                "geometry": "simplified_ur10e_menagerie", "time_s": round(float(self.data.time), 4),
                "timestep_s": float(self.model.opt.timestep),
                "control_period_s": float(self.model.opt.timestep) * CONTROL_PERIOD_STEPS,
                "joints_rad": self.data.qpos[self.qpos_ids].tolist(),
                "joint_names": list(JOINT_NAMES),
                "links_xyz_m": [self.data.body(name).xpos.tolist() for name in LINK_NAMES]
                + [tcp.tolist()],
                "tcp_xyz_m": tcp.tolist(), "target_xyz_m": self.target.tolist(),
                "home_tcp_xyz_m": self.home_tcp.tolist(),
                "target_offset_xyz_m": self.offset.tolist(),
                "error_m": round(error, 6), "success": error < GOAL_TOLERANCE_M,
                "gain": self.gain, "noise_m": self.noise,
                "history": list(self.history),
            }

    def render_png(self) -> bytes:
        """Optional true MuJoCo camera rendering; core lessons use CPU-only 3-D projection."""
        with self.lock:
            if not hasattr(self.mujoco, "Renderer"):
                raise RuntimeError("Native rendering is optional: install the '[render]' extra")
            if self._renderer is None:
                self._renderer = self.mujoco.Renderer(self.model, width=960, height=600)
            self._renderer.update_scene(self.data, camera="overview")
            from PIL import Image
            image = Image.fromarray(self._renderer.render())
            buf = BytesIO()
            image.save(buf, format="PNG")
            return buf.getvalue()


def benchmark(steps: int = 1500) -> dict:
    """Repeatable positive control and zero-gain negative control; no success fabrication."""
    results = {}
    for name, gain in (("feedback", 1.8), ("zero_gain", 0.0)):
        lab = UR10eReachingLab(seed=42)
        lab.configure(gain=gain)
        initial_error = lab.snapshot()["error_m"]
        remaining = steps
        while remaining:
            batch = min(100, remaining)
            lab.step(batch)
            remaining -= batch
        last = lab.snapshot()
        results[name] = {
            "initial_error_m": initial_error, "final_error_m": last["error_m"],
            "success": last["success"], "simulated_time_s": last["time_s"],
        }
    return {"robot": "UR10e", "engine": "mujoco", "seed": 42,
            "steps": steps, "scenarios": results,
            "feedback_improves_over_zero_gain": (
                results["feedback"]["final_error_m"] < results["zero_gain"]["final_error_m"]
            )}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Lab 01 UR10e feedback and zero-gain controls")
    parser.add_argument("--steps", type=int, default=1500)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not 1 <= args.steps <= 50000:
        parser.error("--steps must be between 1 and 50000")
    result = benchmark(args.steps)
    text = json.dumps(result, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
