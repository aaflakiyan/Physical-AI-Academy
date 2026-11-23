"""Real six-joint UR10e MuJoCo teaching tasks (source: DeepMind Menagerie).

Uses Menagerie UR10e joint chain, inertias, position actuators and collision
geometries. Certified real-robot safety is NOT claimed. The visual OBJ assets
are optional but pinned/verified; a visibly-labelled primitive COLLISION
fallback lets CPU-only learners run before downloading them.
"""
from __future__ import annotations

import math
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

from .ur10e_assets import ROOT, valid_assets

SCENE_FILES = {
    "01": "academy_reach.xml",
    "02": "academy_vision.xml",
    "03": "academy_plan.xml",
}
JOINT_NAMES = (
    "shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint",
    "wrist_1_joint", "wrist_2_joint", "wrist_3_joint",
)
ACTUATOR_NAMES = ("shoulder_pan", "shoulder_lift", "elbow",
                  "wrist_1", "wrist_2", "wrist_3")
HOME_Q = np.array([-math.pi / 2, -math.pi / 2, math.pi / 2,
                   -math.pi / 2, -math.pi / 2, 0], dtype=float)
INITIAL_OFFSET = np.array([0.10, 0.0, 0.06])
MAX_Q_SPEED_RAD_S = 0.38
# Servo setpoints must not follow a sagging measured joint position.
MAX_SERVO_FOLLOWING_ERROR_RAD = 0.14
SUCCESS_TOLERANCE_M = 0.035


def collision_fallback_xml(lesson: str) -> str:
    """Official UR10e mechanics, without its optional visual mesh files.

    The original visual geoms are removed, *not* replaced by fake robot meshes.
    The Menagerie collision capsules/cylinders are drawn as simple geometry.
    """
    if lesson not in SCENE_FILES:
        raise ValueError("Unknown UR10e lesson")
    root = ET.parse(ROOT / "ur10e.xml").getroot()
    root.set("model", f"academy_ur10e_{lesson}_collision_visualisation")
    compiler = root.find("compiler")
    if compiler is not None:
        compiler.attrib.pop("meshdir", None)
    assets = root.find("asset")
    if assets is not None:
        for item in list(assets):
            if item.tag == "mesh":
                assets.remove(item)
    for body in root.findall(".//body"):
        for geom in list(body):
            if geom.tag != "geom":
                continue
            if geom.get("class") == "visual" or geom.get("mesh"):
                body.remove(geom)
            elif geom.get("class") in ("collision", "eef_collision"):
                geom.set("group", "0")
                geom.set("rgba", "0.72 0.80 0.86 1")
    world = root.find("worldbody")
    assert world is not None
    ET.SubElement(world, "light", pos="0 -2 3", dir="0 0.5 -1", directional="true")
    ET.SubElement(world, "geom", name="academy_floor", type="plane",
                  size="2.4 2.4 0.04", pos="0 0 -0.06",
                  rgba="0.85 0.9 0.96 1", contype="0", conaffinity="0")
    if lesson == "01":
        prop = ET.SubElement(world, "body", name="academy_object",
                             mocap="true", pos="0.3 -0.5 0.7")
        ET.SubElement(prop, "geom", name="academy_object_visual",
                      type="box", size="0.035 0.035 0.035",
                      rgba="0.97 0.40 0.13 1",
                      contype="0", conaffinity="0")
        ET.SubElement(prop, "site", name="academy_target",
                      type="sphere", pos="0 0 0", size="0.009",
                      rgba="1 0.95 0.65 1", group="0")
    else:
        ET.SubElement(world, "site", name="academy_target", type="sphere",
                      pos="0.3 -0.5 0.7", size="0.009" if lesson == "02" else "0.045",
                      rgba="0.97 0.38 0.1 0.85", group="0")
    if lesson == "02":
        # The two visual bodies never collide. Neither is a camera detection.
        truth = ET.SubElement(world, "body", name="academy_truth_object",
                              mocap="true", pos="0.3 -0.5 0.7")
        ET.SubElement(truth, "geom", name="academy_truth_visual", type="box",
                      size="0.035 0.035 0.035", rgba="0.98 0.43 0.16 1",
                      contype="0", conaffinity="0", group="0")
        seen = ET.SubElement(world, "body", name="academy_observed_marker",
                             mocap="true", pos="0 0 -4")
        ET.SubElement(seen, "geom", name="academy_observed_visual", type="sphere",
                      size="0.018", rgba="0.10 0.85 0.76 0.95",
                      contype="0", conaffinity="0", group="0")
    if lesson == "03":
        ET.SubElement(world, "geom", name="academy_obstacle",
                      type="box", pos="-0.55 -0.35 0.48",
                      size="0.09 0.09 0.23", rgba="0.8 0.27 0.15 0.8",
                      contype="1", conaffinity="1", group="0")
    if lesson == "02":
        # Real MJCF fixed camera for the optional image-based perception lab.
        # Local -Z looks down, +X is image right, +Y is image up.
        ET.SubElement(world, "camera", name="academy_rgb_camera",
                      pos="-0.40 -0.45 2.00", xyaxes="1 0 0 0 1 0",
                      fovy="65")
    ET.SubElement(world, "camera", name="academy_overview",
                  pos="1.5 -1.6 1.55",
                  xyaxes="0.72 0.69 0 -0.36 0.38 0.86")
    return ET.tostring(root, encoding="unicode")


class UR10eLab:
    """A seeded, bounded, measured UR10e lab; no physical-robot connection."""

    def __init__(self, lesson: str = "01", *, seed: int = 42):
        if lesson not in SCENE_FILES:
            raise ValueError("Choose lesson 01, 02 or 03")
        import mujoco
        self.mujoco = mujoco
        self.lesson = lesson
        self.visual_meshes = valid_assets()
        if self.visual_meshes:
            self.model = mujoco.MjModel.from_xml_path(str(ROOT / SCENE_FILES[lesson]))
            self.model_variant = "verified Menagerie UR10e visual meshes"
        else:
            self.model = mujoco.MjModel.from_xml_string(collision_fallback_xml(lesson))
            self.model_variant = "Menagerie UR10e collision-geometry fallback"
        self.data = mujoco.MjData(self.model)
        self.target_site_id = int(mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_SITE, "academy_target"
        ))
        self.object_mocap_id = -1
        if self.lesson == "01":
            body_id = mujoco.mj_name2id(
                self.model, mujoco.mjtObj.mjOBJ_BODY, "academy_object"
            )
            if body_id < 0:
                raise ValueError("Lab 01 must contain its real MuJoCo target object")
            self.object_mocap_id = int(self.model.body_mocapid[body_id])
            if self.object_mocap_id < 0:
                raise ValueError("Lab 01 target object must be MuJoCo mocap-driven")
        # Lab 02 visualises truth versus synthetic observation using real
        # kinematic MuJoCo geoms; neither changes the UR10e dynamics.
        self.truth_mocap_id = -1
        self.observation_mocap_id = -1
        if self.lesson == "02":
            for name, attribute in (
                ("academy_truth_object", "truth_mocap_id"),
                ("academy_observed_marker", "observation_mocap_id"),
            ):
                body_id = mujoco.mj_name2id(
                    self.model, mujoco.mjtObj.mjOBJ_BODY, name
                )
                if body_id < 0 or self.model.body_mocapid[body_id] < 0:
                    raise ValueError(f"Lab 02 missing real MuJoCo mocap body {name}")
                setattr(self, attribute, int(self.model.body_mocapid[body_id]))
        self.tcp_site_id = int(mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_SITE, "attachment_site"
        ))
        self.joint_ids = np.array([
            mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)
            for name in JOINT_NAMES
        ], dtype=int)
        self.qpos_idx = self.model.jnt_qposadr[self.joint_ids].astype(int)
        self.dof_idx = self.model.jnt_dofadr[self.joint_ids].astype(int)
        self.actuator_ids = np.array([
            mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, name)
            for name in ACTUATOR_NAMES
        ], dtype=int)
        self.ctrl_limits = self.model.actuator_ctrlrange[self.actuator_ids].copy()
        if any(np.any(ids < 0) for ids in (
            self.joint_ids, self.qpos_idx, self.dof_idx, self.actuator_ids
        )) or self.target_site_id < 0 or self.tcp_site_id < 0:
            raise ValueError("Official UR10e model is missing an expected joint, site or actuator")
        self.obstacle_geom_id = (
            int(mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_GEOM, "academy_obstacle"))
            if lesson == "03" else -1
        )
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.gain = 2.5
        self.noise_m = 0.008 if lesson == "02" else 0.0
        self.occlusion = 0.0
        self.offset_m = INITIAL_OFFSET.copy()
        self.last_observation = None
        self.last_observation_error_m = None
        self.observation_count = 0
        self.missed_observations = 0
        self.observation_error_sq_sum_m2 = 0.0
        self.tracking_error_sum_m = 0.0
        self.tracking_error_samples = 0
        self.contact_steps = 0
        self.plan_state = {"planned": False, "reason": "Run the planner first" if lesson == "03" else ""}
        self.waypoints: list[np.ndarray] = []
        self.waypoint_index = 0
        self.stopped_on_contact = False
        self.tracking_enabled = False
        self.tracking_start_time_s = 0.0
        self.reset(seed=seed)

    def _place_target(self, target, *, forward: bool = True) -> None:
        """Move the world-frame true target in one MuJoCo simulation.

        Lab 01 uses a mocap target containing its centre site. Lab 02 keeps
        the original world-frame truth site plus a separate noncolliding mocap
        prop at the same coordinates; Lab 03 retains the original truth site.
        Neither kinematic prop is a dynamically graspable object.
        """
        self.target = np.asarray(target, dtype=float).copy()
        if self.object_mocap_id >= 0:
            self.data.mocap_pos[self.object_mocap_id] = self.target
        else:
            self.model.site_pos[self.target_site_id] = self.target
            if self.truth_mocap_id >= 0:
                self.data.mocap_pos[self.truth_mocap_id] = self.target
        # During physics stepping mj_step itself updates the complete
        # kinematics/dynamics. Repeating mj_forward for the mocap target
        # on every substep needlessly doubles expensive CPU work.
        if forward:
            self.mujoco.mj_forward(self.model, self.data)

    def _q(self) -> np.ndarray:
        return np.asarray(self.data.qpos[self.qpos_idx], dtype=float).copy()

    def _tcp(self, data=None) -> np.ndarray:
        data = self.data if data is None else data
        return np.asarray(data.site_xpos[self.tcp_site_id], dtype=float).copy()

    def _jacobian(self, data=None) -> np.ndarray:
        data = self.data if data is None else data
        jacp = np.zeros((3, self.model.nv))
        jacr = np.zeros((3, self.model.nv))
        self.mujoco.mj_jacSite(
            self.model, data, jacp, jacr, self.tcp_site_id
        )
        return jacp[:, self.dof_idx]

    def reset(self, *, seed: int | None = None) -> dict:
        if seed is not None:
            self.seed = seed
        self.rng = np.random.default_rng(self.seed)
        self.mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[self.qpos_idx] = HOME_Q
        self.command_q = np.clip(HOME_Q.copy(), self.ctrl_limits[:, 0], self.ctrl_limits[:, 1])
        self.data.ctrl[self.actuator_ids] = self.command_q
        self.mujoco.mj_forward(self.model, self.data)
        self.home_tcp = self._tcp()
        self._place_target(self.home_tcp + self.offset_m)
        self.ticks = 0
        self.observation_count = self.missed_observations = self.contact_steps = 0
        self.observation_error_sq_sum_m2 = 0.0
        self.tracking_error_sum_m = 0.0
        self.tracking_error_samples = 0
        self.last_observation = None
        self.last_observation_error_m = None
        if self.observation_mocap_id >= 0:
            # Hidden marker means no noisy sample has been received yet.
            self.data.mocap_pos[self.observation_mocap_id] = [0, 0, -4]
            self.mujoco.mj_forward(self.model, self.data)
        self.waypoints = []
        self.waypoint_index = 0
        self.stopped_on_contact = False
        self.tracking_enabled = False
        self.tracking_start_time_s = 0.0
        self.plan_state = {
            "planned": False,
            "reason": "Run the planner first" if self.lesson == "03" else "",
        }
        return self.snapshot()

    def configure(
        self, *, offsets_m=None, gain=None, noise_m=None, occlusion=None
    ) -> dict:
        new_offsets = self.offset_m.copy()
        new_gain, new_noise, new_occlusion = self.gain, self.noise_m, self.occlusion
        if offsets_m is not None:
            new_offsets = np.asarray(offsets_m, dtype=float)
            if new_offsets.shape != (3,) or not np.all(np.isfinite(new_offsets)):
                raise ValueError("Target offsets require three finite metre values")
            if np.any(np.abs(new_offsets) > 0.18):
                raise ValueError("Each target offset must lie between -0.18 and 0.18 m")
            target = self.home_tcp + new_offsets
            if target[2] < 0.12 or np.linalg.norm(target) > 1.4:
                raise ValueError("Target is outside the teaching workspace")
        if gain is not None:
            if not np.isfinite(gain) or not 0 <= gain <= 5:
                raise ValueError("Controller gain must be 0–5")
            new_gain = float(gain)
        if noise_m is not None:
            if self.lesson != "02" and noise_m > 0:
                raise ValueError("Synthetic measurement noise is a Lab 02 exercise")
            if not np.isfinite(noise_m) or not 0 <= noise_m <= 0.06:
                raise ValueError("Noise must be between 0 and 0.06 m")
            new_noise = float(noise_m)
        if occlusion is not None:
            if self.lesson != "02" and occlusion > 0:
                raise ValueError("Occlusion is a Lab 02 exercise")
            if not np.isfinite(occlusion) or not 0 <= occlusion <= 1:
                raise ValueError("Occlusion must be between 0 and 1")
            new_occlusion = float(occlusion)
        self.offset_m = new_offsets.copy()
        self.gain, self.noise_m, self.occlusion = new_gain, new_noise, new_occlusion
        self.target = self.home_tcp + self.offset_m
        if self.tracking_enabled:
            # A new slider command re-centres the active moving trajectory.
            self.tracking_start_time_s = float(self.data.time)
            self._update_moving_target()
        self._place_target(self.target)
        if self.lesson == "03":
            self.waypoints = []
            self.plan_state = {"planned": False, "reason": "Target changed. Replan."}
        return self.snapshot()

    def set_target_tracking(self, enabled: bool) -> dict:
        """Follow/hold a kinematic inspection object in actual MuJoCo.

        The orange prop is mocap-driven in Labs 01 and 02: it is
        a noncolliding kinematic object, not an image detection or grasp.
        Lab 02 separately simulates noisy/missing Cartesian observations.
        Both labs use the same six real MuJoCo position actuators.
        """
        if self.lesson not in ("01", "02"):
            raise ValueError("Moving-target tracking is a Lab 01/02 exercise")
        if not isinstance(enabled, bool):
            raise ValueError("Tracking enabled must be a boolean")
        self.tracking_enabled = enabled
        if enabled:
            self.tracking_start_time_s = float(self.data.time)
            self._update_moving_target()
        # When disabled, freeze the marker in place rather than teleporting.
        self._place_target(self.target)
        return self.snapshot()

    def _update_moving_target(self, *, forward: bool = True) -> None:
        """Move the MuJoCo inspection object without teleporting the robot.

        Motion uses simulation time and stays in the teaching workspace.
        Kinematic prop motion is not physical contact interaction.
        """
        if not self.tracking_enabled:
            return
        elapsed = float(self.data.time) - self.tracking_start_time_s
        phase = 0.9 * elapsed  # radians per simulated second
        # Relative to the selected target centre, move at most 4 cm in X/Y
        # and 2 cm in Z.
        movement = np.array([
            0.04 * math.sin(phase),
            0.02 * (1.0 - math.cos(phase)),
            0.02 * math.sin(phase),
        ], dtype=float)
        # Keep the marker within the same bounded world-frame teaching
        # workspace as the learner's manually entered target offset.
        candidate = self.home_tcp + np.clip(
            self.offset_m + movement, -0.18, 0.18
        )
        candidate[2] = max(0.12, candidate[2])
        distance = float(np.linalg.norm(candidate))
        if distance > 1.4:
            candidate = candidate * (1.4 / distance)
        self._place_target(candidate, forward=forward)

    def _dls(self, error: np.ndarray, data=None, gain=None) -> np.ndarray:
        jac = self._jacobian(data)
        damping = 0.08
        velocity = jac.T @ np.linalg.solve(
            jac @ jac.T + damping**2 * np.eye(3),
            float(self.gain if gain is None else gain) * error,
        )
        return np.clip(velocity, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S)

    def _command(self, dq: np.ndarray, control_dt: float) -> None:
        """Integrate bounded IK velocities into persistent servo references.

        Previously the setpoint was rebuilt as measured_q + dq*dt at every
        update. As the arm sagged under gravity the *command* sagged too,
        producing an unstable-looking follower even for a fixed target.
        Holding a persistent position reference avoids that positive drift.
        """
        if not np.all(np.isfinite(dq)) or not np.isfinite(control_dt):
            raise ValueError("Non-finite UR10e joint command")
        actual_q = self._q()
        increment = np.clip(
            dq, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S
        ) * control_dt
        following_lag = self.command_q - actual_q
        # Anti-windup: if an actuator is already lagging badly, do not grow
        # its error with another command in the same direction. Crucially,
        # NEVER move a held servo setpoint towards a joint sagging under
        # gravity: that would let the robot collapse even with gain zero.
        pushing_further = (
            ((following_lag >= MAX_SERVO_FOLLOWING_ERROR_RAD) & (increment > 0))
            | ((following_lag <= -MAX_SERVO_FOLLOWING_ERROR_RAD) & (increment < 0))
        )
        increment[pushing_further] = 0.0
        self.command_q = np.clip(
            self.command_q + increment, self.ctrl_limits[:, 0],
            self.ctrl_limits[:, 1],
        )
        self.data.ctrl[self.actuator_ids] = self.command_q

    def _collision_at(self, q: np.ndarray, probe) -> bool:
        probe.qpos[self.qpos_idx] = q
        self.mujoco.mj_forward(self.model, probe)
        for i in range(probe.ncon):
            contact = probe.contact[i]
            if self.obstacle_geom_id in (contact.geom1, contact.geom2):
                return True
        return False

    def _segment_clear(self, a, b, probe, samples=24) -> bool:
        return all(
            not self._collision_at(a + float(t) * (b - a), probe)
            for t in np.linspace(0, 1, samples)
        )

    def create_plan(self) -> dict:
        if self.lesson != "03":
            raise ValueError("Planning is only available in Lab 03")
        probe = self.mujoco.MjData(self.model)
        q = self._q()
        probe.qpos[self.qpos_idx] = q
        self.mujoco.mj_forward(self.model, probe)
        goal_q = q.copy()
        for _ in range(180):
            error = self.target - self._tcp(probe)
            if np.linalg.norm(error) < 0.018:
                break
            dq = self._dls(error, data=probe, gain=2.0)
            goal_q = np.clip(
                goal_q + dq * 0.07,
                self.ctrl_limits[:, 0], self.ctrl_limits[:, 1]
            )
            probe.qpos[self.qpos_idx] = goal_q
            self.mujoco.mj_forward(self.model, probe)
        remaining = float(np.linalg.norm(self.target - self._tcp(probe)))
        self.waypoints = []
        self.waypoint_index = 0
        if remaining > 0.055:
            self.plan_state = {
                "planned": False, "reason": "Local IK did not reach the target",
                "ik_error_m": round(remaining, 5),
            }
            return self.snapshot()
        direct_clear = self._segment_clear(q, goal_q, probe)
        candidates = []
        if direct_clear:
            candidates = [goal_q]
        else:
            # Small bounded demonstration search, NOT full robot motion planning.
            for j, delta in ((0, 0.45), (0, -0.45), (1, 0.45), (1, -0.45),
                             (2, 0.45), (2, -0.45)):
                via = q.copy()
                via[j] = np.clip(via[j] + delta, *self.ctrl_limits[j])
                if (self._segment_clear(q, via, probe)
                        and self._segment_clear(via, goal_q, probe)):
                    candidates = [via, goal_q]
                    break
        if not candidates:
            self.plan_state = {
                "planned": False,
                "reason": "No collision-free route found by the bounded waypoint search",
                "direct_collision_free": False,
                "ik_error_m": round(remaining, 5),
            }
            return self.snapshot()
        self.waypoints = [p.copy() for p in candidates]
        self.plan_state = {
            "planned": True, "planner": "bounded collision-checked waypoint search",
            "direct_collision_free": bool(direct_clear),
            "waypoint_count": len(candidates),
            "ik_error_m": round(remaining, 5),
            "collision_check": "MuJoCo obstacle contacts at sampled configurations",
            "limitations": "No continuous-time or certified collision guarantee",
        }
        return self.snapshot()

    def _has_obstacle_contact(self) -> bool:
        if self.obstacle_geom_id < 0:
            return False
        for i in range(self.data.ncon):
            c = self.data.contact[i]
            if self.obstacle_geom_id in (c.geom1, c.geom2):
                return True
        return False

    def step(self, steps: int = 20) -> dict:
        if not isinstance(steps, int) or not 1 <= steps <= 100:
            raise ValueError("Steps must be an integer between 1 and 100")
        if self.lesson == "03" and not self.plan_state.get("planned"):
            raise ValueError("Create a collision-checked plan before running Lab 03")
        dt = float(self.model.opt.timestep)
        for _ in range(steps):
            self._update_moving_target(forward=False)
            if self._has_obstacle_contact():
                self.contact_steps += 1
                self.stopped_on_contact = True
                self.data.ctrl[self.actuator_ids] = self._q()
            elif self.ticks % 10 == 0 and not self.stopped_on_contact:
                if self.lesson == "03":
                    if self.waypoint_index < len(self.waypoints):
                        destination = self.waypoints[self.waypoint_index]
                        error = destination - self._q()
                        if np.max(np.abs(error)) < 0.025:
                            self.waypoint_index += 1
                        else:
                            self._command(
                                np.clip(1.8 * error, -MAX_Q_SPEED_RAD_S, MAX_Q_SPEED_RAD_S),
                                10 * dt,
                            )
                else:
                    self.observation_count += 1
                    if self.lesson == "02" and self.rng.random() < self.occlusion:
                        self.missed_observations += 1
                        self.last_observation = None
                        self.last_observation_error_m = None
                        if self.observation_mocap_id >= 0:
                            self.data.mocap_pos[self.observation_mocap_id] = [0, 0, -4]
                        # Keep the last commanded servo reference under
                        # gravity. No new perception or IK correction occurs.
                        self.data.ctrl[self.actuator_ids] = self.command_q
                    else:
                        observed = self.target.copy()
                        if self.lesson == "02" and self.noise_m:
                            observed += self.rng.normal(0, self.noise_m, 3)
                        self.last_observation = observed.copy()
                        if self.lesson == "02":
                            # Ground truth at the sample timestamp, not at
                            # the later rendering time of a moving object.
                            residual = observed - self.target
                            self.last_observation_error_m = float(np.linalg.norm(residual))
                            self.observation_error_sq_sum_m2 += float(residual @ residual)
                        if self.observation_mocap_id >= 0:
                            self.data.mocap_pos[self.observation_mocap_id] = observed
                        self._command(
                            self._dls(observed - self._tcp()), 10 * dt
                        )
            self.mujoco.mj_step(self.model, self.data)
            self.ticks += 1
            if self.lesson == "02" and self.ticks % 10 == 0:
                # Score against simulator truth, never the noisy input.
                self.tracking_error_sum_m += float(
                    np.linalg.norm(self._tcp() - self.target)
                )
                self.tracking_error_samples += 1
        if self.tracking_enabled:
            self._update_moving_target()
            self.mujoco.mj_forward(self.model, self.data)
        return self.snapshot()

    def snapshot(self) -> dict:
        tcp = self._tcp()
        error = float(np.linalg.norm(tcp - self.target))
        return {
            "robot": "Universal Robots UR10e (MuJoCo Menagerie model)",
            "engine": "MuJoCo rigid-body physics",
            "lesson": self.lesson,
            "visual_model": self.model_variant,
            "mesh_assets_verified": self.visual_meshes,
            "joint_names": list(JOINT_NAMES),
            "q_rad": self._q().round(5).tolist(),
            "joint_reference_rad": self.command_q.round(5).tolist(),
            "max_joint_following_error_rad": round(
                float(np.max(np.abs(self._q() - self.command_q))), 5
            ),
            # Positions measured from MuJoCo body transforms, for the
            # GPU-free 3-D teaching view when optional Studio is unavailable.
            # The drawing is schematic; the geometry is not a rendered mesh.
            "links_xyz_m": [
                self.data.body(name).xpos.round(5).tolist()
                for name in ("base", "shoulder_link", "upper_arm_link",
                             "forearm_link", "wrist_1_link", "wrist_2_link",
                             "wrist_3_link")
            ] + [tcp.round(5).tolist()],
            "tcp_xyz_m": tcp.round(5).tolist(),
            "target_xyz_m": self.target.round(5).tolist(),
            "target_offset_xyz_m": self.offset_m.round(5).tolist(),
            "tracking_enabled": self.tracking_enabled,
            "target_source": (
                "MuJoCo kinematic object (no perception)" if self.lesson == "01"
                else "MuJoCo ground-truth object; synthetic Cartesian observations"
                if self.lesson == "02" else "synthetic target site"
            ),
            "target_object_mocap": self.lesson in ("01", "02"),
            "observation_source": "seeded synthetic Cartesian noise/dropout" if self.lesson == "02" else "exact goal",
            "observation_valid": self.last_observation is not None,
            "observation_error_m": (
                None if self.last_observation_error_m is None
                else round(self.last_observation_error_m, 5)
            ),
            "observations_received": self.observation_count - self.missed_observations,
            "observation_rmse_m": (
                round(math.sqrt(self.observation_error_sq_sum_m2 /
                                (self.observation_count - self.missed_observations)), 6)
                if self.lesson == "02" and self.observation_count > self.missed_observations
                else None
            ),
            "tracking_mean_error_m": (
                round(self.tracking_error_sum_m / self.tracking_error_samples, 6)
                if self.lesson == "02" and self.tracking_error_samples > 0
                else None
            ),
            "tracking_error_samples": self.tracking_error_samples if self.lesson == "02" else 0,
            "error_m": round(error, 5),
            "success": bool(error < SUCCESS_TOLERANCE_M),
            "time_s": round(float(self.data.time), 4),
            "steps": self.ticks,
            "gain": self.gain,
            "noise_m": self.noise_m,
            "occlusion_probability": self.occlusion,
            "last_observation_xyz_m": None if self.last_observation is None
                else self.last_observation.round(5).tolist(),
            "observation_count": self.observation_count,
            "missed_observations": self.missed_observations,
            "obstacle_contact_steps": self.contact_steps,
            "stopped_on_contact": self.stopped_on_contact,
            "plan": self.plan_state,
            "waypoint_index": self.waypoint_index,
            "simulation_only": True,
            "control_frequency_hz": round(1.0 / (10 * float(self.model.opt.timestep)), 2),
            "position_tolerance_m": SUCCESS_TOLERANCE_M,
            "model_limitations": "Simplified model, non-certified servo gains and collision geometry",
        }
