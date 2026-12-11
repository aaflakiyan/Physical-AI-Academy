"""Lab 05: genuine MuJoCo free-object contact grasping, not kinematic attachment.

The gripper is a teaching fixture with a single vertical lift axis and two
independent finger slides. It is not a 6-DOF robot or a learned grasp policy.
A valid result requires both jaw contacts *and* a free object's elevation.
"""
from pathlib import Path
from typing import Literal

import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / "models" / "parallel_gripper.xml"


def grasp_success(contacts: tuple[bool, bool], height_m: float,
                  initial_height_m: float, lift_m: float) -> bool:
    """Conservative contact-based outcome, never just actuator completion."""
    values = (height_m, initial_height_m, lift_m)
    if not all(np.isfinite(v) for v in values):
        return False
    return bool(all(contacts) and height_m - initial_height_m >= .05 and lift_m >= .08)


class GraspLab:
    """Controlled one-user simulation; every operation advances real physics."""

    def __init__(self, object_x: float = 0.0):
        import mujoco
        self.mj = mujoco
        self.model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
        self.data = mujoco.MjData(self.model)
        self.object_joint_id = self.model.joint("object_free").id
        self.object_qpos_adr = int(self.model.jnt_qposadr[self.object_joint_id])
        self.object_body = self.model.body("object").id
        self.geom_block = self.model.geom("block").id
        self.geom_l = self.model.geom("left_pad").id
        self.geom_r = self.model.geom("right_pad").id
        self.lift_joint = self.model.joint("lift").id
        self.jaw_ids = (self.model.joint("left_close").id,
                        self.model.joint("right_close").id)
        self.reset(object_x)

    def reset(self, object_x: float = 0.0):
        if not np.isfinite(object_x) or abs(object_x) > .25:
            raise ValueError("object_x must be finite and inside [-0.25, 0.25] metres")
        self.mj.mj_resetData(self.model, self.data)
        # Initial pose configuration only. Never modify object pose after reset.
        self.data.qpos[self.object_qpos_adr:self.object_qpos_adr + 3] = [object_x, 0, .029]
        self.data.qpos[self.object_qpos_adr + 3:self.object_qpos_adr + 7] = [1, 0, 0, 0]
        self.data.ctrl[:] = [0, 0, 0]
        self.mj.mj_forward(self.model, self.data)
        self.initial_object_height = float(self.data.xpos[self.object_body, 2])
        self.contact_history = [False, False]
        self.ever_lifted = False
        self.steps = 0
        return self.snapshot()

    def set_command(self, *, lift_m: float, jaw_closure_m: float):
        """Targets are metres, not forces; saturation enforced before stepping."""
        if not np.isfinite(lift_m) or not 0 <= lift_m <= .18:
            raise ValueError("lift_m must be in [0, 0.18]")
        if not np.isfinite(jaw_closure_m) or not 0 <= jaw_closure_m <= .057:
            raise ValueError("jaw_closure_m must be in [0, 0.057]")
        self.data.ctrl[:] = [lift_m, jaw_closure_m, jaw_closure_m]
        return self.snapshot()

    def _jaw_contacts(self):
        flags = [False, False]
        normal_forces = [0., 0.]
        for idx in range(self.data.ncon):
            contact = self.data.contact[idx]
            pair = {int(contact.geom1), int(contact.geom2)}
            for k, jaw_id in enumerate((self.geom_l, self.geom_r)):
                if pair == {jaw_id, self.geom_block}:
                    flags[k] = True
                    f = np.zeros(6)
                    self.mj.mj_contactForce(self.model, self.data, idx, f)
                    normal_forces[k] += max(0., float(f[0]))
        return flags, normal_forces

    def step(self, steps: int = 25):
        if not isinstance(steps, int) or not 1 <= steps <= 1000:
            raise ValueError("steps must be an integer between 1 and 1000")
        for _ in range(steps):
            self.mj.mj_step(self.model, self.data)
            flags, _ = self._jaw_contacts()
            self.contact_history = [a or b for a, b in zip(self.contact_history, flags)]
            height = float(self.data.xpos[self.object_body, 2])
            if height - self.initial_object_height > .05:
                self.ever_lifted = True
            self.steps += 1
        return self.snapshot()

    def snapshot(self):
        flags, forces = self._jaw_contacts()
        pose = self.data.xpos[self.object_body].copy()
        lift = float(self.data.qpos[self.model.jnt_qposadr[self.lift_joint]])
        jaw = [float(self.data.qpos[self.model.jnt_qposadr[j]]) for j in self.jaw_ids]
        result = {
            'engine': 'mujoco', 'time_s': round(float(self.data.time), 5),
            'object_xyz_m': pose.tolist(),
            'object_elevation_m': round(float(pose[2] - self.initial_object_height), 5),
            'gripper_lift_m': round(lift, 5), 'jaw_closure_m': jaw,
            'jaw_contacts': flags, 'jaw_normal_forces_N': [round(f, 4) for f in forces],
            'contacts_ever_seen': list(self.contact_history),
            'object_ever_lifted': self.ever_lifted, 'steps': self.steps,
            'command': {'lift_m': float(self.data.ctrl[0]), 'jaw_closure_m': float(self.data.ctrl[1])},
        }
        result['success'] = grasp_success(tuple(flags), float(pose[2]),
                                          self.initial_object_height, lift)
        return result


# One common command sequence for automatic benchmark and interactive teaching.
# Manually changing the stage order is an experiment, not a guaranteed success.
PROTOCOL = (('settle', 0., 0., 100),
            ('close', 0., .052, 300),
            ('lift', .13, .052, 650),
            ('hold', .13, .052, 200))


def run_protocol(*, object_x=0.0, close=True, lift=True, seed=0,
                 friction=None, closure_m=.052):
    """Return stage-by-stage real MuJoCo outputs, including a miss control."""
    if not isinstance(seed, int) or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    lab = GraspLab(object_x=object_x)
    if not np.isfinite(closure_m) or not 0 <= closure_m <= .057:
        raise ValueError('closure_m must be in [0, 0.057]')
    if friction is not None:
        if not np.isfinite(friction) or not 0 <= friction <= 3:
            raise ValueError('friction must be in [0, 3]')
        for geom in (lab.geom_l, lab.geom_r, lab.geom_block):
            lab.model.geom_friction[geom, 0] = friction
    stages = []
    hold = []
    for name, lift_target, jaw_target, ticks in PROTOCOL:
        if jaw_target > 0:
            jaw_target = closure_m
        if not close:
            jaw_target = 0.
        if not lift:
            lift_target = 0.
        lab.set_command(lift_m=lift_target, jaw_closure_m=jaw_target)
        if name == 'hold':
            for _ in range(ticks):
                hold.append(lab.step(1))
            stages.append({'stage': name, **hold[-1]})
        else:
            stages.append({'stage': name, **lab.step(ticks)})
    return {'seed': seed, 'object_initial_x_m': object_x,
            'close_enabled': close, 'lift_enabled': lift,
            'final': lab.snapshot(), 'stages': stages,
            'closure_m': closure_m, 'sliding_friction': friction,
            'hold_metrics': {'samples': len(hold),
                'sample_period_s': float(lab.model.opt.timestep),
                'bilateral_contact_fraction': sum(all(s['jaw_contacts']) for s in hold)/len(hold),
                'minimum_elevation_m': min(s['object_elevation_m'] for s in hold),
                'stable_success': all(s['success'] for s in hold)}}
