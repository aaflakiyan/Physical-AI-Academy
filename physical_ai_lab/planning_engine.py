"""Lab 03: MuJoCo position-actuated tracking of a collision-checked joint path."""
from __future__ import annotations

from pathlib import Path
import numpy as np

from .engine import ReachingLab
from .kinematics import forward
from .planning import (DEFAULT_OBSTACLE, CircleObstacle, inverse_kinematics,
                       link_clearance, plan_joint_path, safe_configuration, safe_edge)

MODEL = Path(__file__).resolve().parent / "models" / "planar_obstacle_arm.xml"


class PlanningLab(ReachingLab):
    """Single-user lab. An unsafe 'direct' baseline is clearly labelled as such."""

    def __init__(self, target=(0.45, 0.35), seed=42):
        import mujoco
        self.mujoco = mujoco
        self.model = mujoco.MjModel.from_xml_path(str(MODEL))
        self.data = mujoco.MjData(self.model)
        self.obstacle = DEFAULT_OBSTACLE
        self.rng = np.random.default_rng(seed)
        self.gain = 2.5
        self.noise = 0.
        self.target = np.asarray(target, float)
        self.mode = "idle"
        self.path: list[np.ndarray] = []
        self.waypoint = 0
        self.reference = np.array([-.65, 1.35], float)
        self.planning_info = {}
        self.min_clearance_m = float('inf')
        self.collision_steps = 0
        self.completed = False
        self.reset()

    def reset(self, seed=42):
        self.mode = "idle"
        self.path = []
        self.waypoint = 0
        self.reference = np.array([-.65, 1.35], float)
        self.planning_info = {}
        self.min_clearance_m = float('inf')
        self.collision_steps = 0
        self.completed = False
        return super().reset(seed=seed)

    def configure(self, *, target=None):
        if target is not None:
            t = np.asarray(target, dtype=float)
            if not np.all(np.isfinite(t)) or not np.any(inverse_kinematics(t)):
                raise ValueError("target must be reachable within joint limits")
            self.target = t
        self.reset()
        return self.snapshot()

    def create_plan(self, mode="astar"):
        if mode not in {"astar", "direct"}:
            raise ValueError("mode must be 'astar' or 'direct'")
        self.reset()
        start = self.data.qpos[:2].copy()
        if mode == "astar":
            result = plan_joint_path(start, self.target, self.obstacle)
            self.planning_info = result.as_dict()
            if not result.success:
                return self.snapshot()
            self.path = result.path
        else:
            candidates = [q for q in inverse_kinematics(self.target)
                          if safe_configuration(q, self.obstacle)]
            if not candidates:
                self.planning_info = {"success": False, "reason": "no collision-free IK goal"}
                return self.snapshot()
            goal = min(candidates, key=lambda q: float(np.linalg.norm(q - start)))
            self.path = [start, goal]
            self.planning_info = {
                "success": True, "reason": "direct baseline — NO collision avoidance",
                "path_q_rad": [p.tolist() for p in self.path],
                "joint_path_length_rad": float(np.linalg.norm(goal - start)),
                "explored_nodes": 0,
                "path_geometrically_safe": safe_edge(start, goal, self.obstacle),
            }
        self.mode = mode
        self.reference = start.copy()
        self.waypoint = 1
        return self.snapshot()

    def step(self, steps=10):
        if not isinstance(steps, int) or not 1 <= steps <= 100:
            raise ValueError("steps must be 1..100")
        dt = float(self.model.opt.timestep)
        for _ in range(steps):
            if self.path and not self.completed:
                if self.waypoint >= len(self.path):
                    self.completed = True
                else:
                    goal = self.path[self.waypoint]
                    diff = goal - self.reference
                    maxstep = 0.9 * dt
                    norm = float(np.linalg.norm(diff))
                    if norm > maxstep:
                        diff *= maxstep / norm
                    self.reference = self.reference + diff
                    self.data.ctrl[:2] = self.reference
                    if (float(np.linalg.norm(self.data.qpos[:2] - goal)) < 0.025 and
                            float(np.linalg.norm(self.reference - goal)) < 0.025):
                        self.waypoint += 1
            self.mujoco.mj_step(self.model, self.data)
            self._tick += 1
            clearance = link_clearance(self.data.qpos[:2], self.obstacle)
            self.min_clearance_m = min(self.min_clearance_m, clearance)
            if clearance < 0:
                self.collision_steps += 1
        state = self.snapshot()
        self.history.append({"t": state["time_s"], "error": state["error_m"],
                             "clearance": state["clearance_m"]})
        self.history = self.history[-180:]
        state["history"] = self.history
        return state

    def snapshot(self):
        state = super().snapshot()
        q = self.data.qpos[:2].copy()
        clearance = link_clearance(q, self.obstacle)
        # MuJoCo contacts are a separate physics measure from the inflated
        # analytic safety buffer used by the planning model.
        obs_id = self.mujoco.mj_name2id(self.model, self.mujoco.mjtObj.mjOBJ_GEOM, 'obstacle')
        contacts = sum(1 for c in self.data.contact if c.geom1 == obs_id or c.geom2 == obs_id)
        state.update({
            "mode": self.mode,
            "obstacle": {"x": self.obstacle.x, "y": self.obstacle.y,
                         "radius": self.obstacle.radius},
            "planning": self.planning_info,
            "waypoint_index": self.waypoint,
            "completed": self.completed,
            "clearance_m": round(float(clearance), 5),
            "minimum_clearance_m": None if not np.isfinite(self.min_clearance_m)
                                   else round(float(self.min_clearance_m), 5),
            "collision_steps": self.collision_steps,
            "mujoco_contacts": contacts,
            "path_tip_xy_m": [forward(p).tolist() for p in self.path],
        })
        return state
