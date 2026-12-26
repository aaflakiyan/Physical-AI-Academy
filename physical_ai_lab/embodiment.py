"""Lab 10: a two-joint MuJoCo robot with explicit observations and guarded actions.

This is a real physics scene, but the reference controller is hand-written, not a VLA.
An RGB camera requires the optional full `mujoco` package and an OpenGL context.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math
import numpy as np

from .kinematics import forward, dls_velocity

MODEL = Path(__file__).resolve().parent / 'models' / 'planar_arm.xml'
ROBOT_ID = 'academy_planar_2dof_v1'
FRAME = 'joint_shoulder_elbow'
SCHEMA = 'academy.embodiment.v1'
JOINT_LIMIT = 3.12
DELTA_LIMIT = 0.075  # radians per command, max every 0.05 s
CONTROL_STEPS = 10


class EmbodimentError(ValueError):
    pass


def _real(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise EmbodimentError(f'{name} must be finite numeric')
    return float(value)


def validate_joint_action(candidate, current, *, max_delta_rad=DELTA_LIMIT):
    """Absolute joint position action; neither silently clip nor convert units."""
    if not isinstance(candidate, dict):
        raise EmbodimentError('action must be a dictionary')
    keys = {'schema', 'robot', 'frame', 'unit', 'kind', 'based_on_time_s', 'positions'}
    if set(candidate) != keys:
        raise EmbodimentError('action field mismatch')
    for key, expected in [('schema', SCHEMA), ('robot', ROBOT_ID), ('frame', FRAME),
                          ('unit', 'rad'), ('kind', 'joint_position')]:
        if candidate[key] != expected:
            raise EmbodimentError(f'{key} mismatch: expected {expected}')
    if abs(_real(candidate['based_on_time_s'], 'based_on_time_s') -
           _real(current['time_s'], 'current time')) > 1e-7:
        raise EmbodimentError('stale observation')
    positions = candidate['positions']
    if not isinstance(positions, list) or len(positions) != 2:
        raise EmbodimentError('exactly two joint positions required')
    values = np.array([_real(x, 'joint position') for x in positions])
    current_q = np.array(current['q_rad'], dtype=float)
    if np.any(np.abs(values) > JOINT_LIMIT):
        raise EmbodimentError('joint position exceeds allowed range')
    if np.any(np.abs(values - current_q) > max_delta_rad + 1e-10):
        raise EmbodimentError('command exceeds per-step joint motion bound')
    return values


def make_joint_action(observation, values):
    return {'schema': SCHEMA, 'robot': ROBOT_ID, 'frame': FRAME,
            'unit': 'rad', 'kind': 'joint_position',
            'based_on_time_s': observation['time_s'], 'positions': list(map(float, values))}


def reference_controller(observation):
    """Damped least-squares reference; deliberately no learned weights."""
    q = np.asarray(observation['q_rad'], dtype=float)
    target = np.asarray(observation['target_xy_m'], dtype=float)
    v = np.asarray(dls_velocity(q, target, gain=2.5), dtype=float)
    delta = np.clip(v * observation['control_period_s'], -0.065, 0.065)
    q_next = np.clip(q + delta, -JOINT_LIMIT, JOINT_LIMIT)
    return make_joint_action(observation, q_next)


class CameraReaching:
    """Physics model with optional actual rendered RGB observations."""

    def __init__(self, *, render=False, width=256, height=256):
        import mujoco  # type: ignore
        self.mj = mujoco
        self.model = mujoco.MjModel.from_xml_path(str(MODEL))
        self.data = mujoco.MjData(self.model)
        self.renderer = None
        if render:
            if not (64 <= width <= 1024 and 64 <= height <= 1024):
                raise ValueError('image resolution outside supported range')
            if not hasattr(mujoco, 'Renderer'):
                raise RuntimeError('The full mujoco rendering package is required')
            self.renderer = mujoco.Renderer(self.model, width=width, height=height)
        self.target = np.array([0.45, 0.35], dtype=float)
        self.reset()

    def reset(self, *, target=(0.45, 0.35)):
        target = np.asarray(target, dtype=float)
        radius = np.linalg.norm(target)
        if target.shape != (2,) or not np.all(np.isfinite(target)) or not 0.105 <= radius <= 0.69:
            raise ValueError('target must be finite and reachable')
        self.target = target
        self.mj.mj_resetData(self.model, self.data)
        self.data.qpos[:2] = [-0.65, 1.35]
        self.data.ctrl[:2] = self.data.qpos[:2]
        target_site = self.mj.mj_name2id(self.model, self.mj.mjtObj.mjOBJ_SITE, 'cup_target')
        self.model.site_pos[target_site, :2] = target
        self.mj.mj_forward(self.model, self.data)
        return self.observe()

    def observe(self):
        q = np.asarray(self.data.qpos[:2], dtype=float)
        tip = np.asarray(self.data.site('tip').xpos[:2], dtype=float)
        return {'schema': SCHEMA, 'robot': ROBOT_ID, 'frame': FRAME,
                'instruction': 'Move the robot tip to the orange target',
                'q_rad': q.tolist(), 'qvel_rad_s': self.data.qvel[:2].tolist(),
                'target_xy_m': self.target.tolist(),
                'tip_xy_m': tip.tolist(),
                'time_s': float(self.data.time),
                'control_period_s': CONTROL_STEPS * float(self.model.opt.timestep),
                'error_m': float(np.linalg.norm(tip-self.target))}

    def image_rgb(self):
        if self.renderer is None:
            raise RuntimeError('render=True is required; no synthetic image is substituted')
        self.renderer.update_scene(self.data, camera='top')
        return np.asarray(self.renderer.render()).copy()

    def step(self, action):
        state = self.observe()
        positions = validate_joint_action(action, state)
        self.data.ctrl[:2] = positions
        for _ in range(CONTROL_STEPS):
            self.mj.mj_step(self.model, self.data)
        return self.observe()

    def close(self):
        if self.renderer is not None:
            self.renderer.close()


def reference_rollout(*, steps=250, target=(0.45, 0.35)):
    if not 1 <= steps <= 300:
        raise ValueError('steps out of range')
    env = CameraReaching(render=False)
    try:
        state = env.reset(target=target)
        trace = []
        for _ in range(steps):
            state = env.step(reference_controller(state))
            trace.append({'time_s': state['time_s'], 'error_m': state['error_m']})
            if state['error_m'] < 0.025:
                break
        return {'policy': 'dls_reference_not_pretrained', 'is_vla': False,
                'success': state['error_m'] < 0.025, 'final_error_m': state['error_m'],
                'steps': len(trace), 'trace': trace}
    finally:
        env.close()


def compare_embodiment(*, steps=120, target=(.45,.35)):
    """Paired actual MuJoCo runs; rejected command is checked on fresh physics."""
    if type(steps) is not int or not 1 <= steps <= 300:
        raise ValueError('steps out of range')
    report = {}
    for mode in ('reference', 'hold'):
        env = CameraReaching()
        try:
            state = env.reset(target=target)
            initial = state
            trace = [{'observation': state, 'action': None}]
            for _ in range(steps):
                action = reference_controller(state) if mode == 'reference' else make_joint_action(state, initial['q_rad'])
                state = env.step(action)
                trace.append({'observation': state, 'action': action})
                if state['error_m'] < .025:
                    break
            report[mode] = {'success': state['error_m'] < .025,
                            'final_error_m': state['error_m'], 'steps': len(trace)-1, 'trace': trace}
        finally:
            env.close()
    env = CameraReaching()
    try:
        before = env.reset(target=target)
        invalid = reference_controller(before)
        invalid['unit'] = 'degrees'
        try:
            env.step(invalid)
        except EmbodimentError as exc:
            rejection = {'rejected': True, 'reason': str(exc), 'state_unchanged': env.observe() == before}
        else:
            raise RuntimeError('Invalid command unexpectedly accepted')
    finally:
        env.close()
    return {'lab': '10', 'simulator': 'MuJoCo_two_joint_arm', 'target_xy_m': list(map(float,target)),
            'pretrained_vla_verified': False, 'control_period_s': before['control_period_s'],
            'tolerance_m': .025, 'comparisons': report, 'wrong_unit': rejection}
