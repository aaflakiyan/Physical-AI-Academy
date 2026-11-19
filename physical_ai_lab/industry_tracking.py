"""Lab 13: industry-flavoured moving-target tracking in real MuJoCo.

A 2-DOF end effector follows a kinematically moving target marker. This is NOT
a conveyor grasp, warehouse autonomy, medical device or industrial safety proof.
"""
from __future__ import annotations

import math
from typing import Literal
import numpy as np
from .embodiment import CameraReaching, make_joint_action, JOINT_LIMIT
from .kinematics import dls_velocity, reachable

PROFILES = {
    "manufacturing": {"label": "Conveyor visual tracking", "start": (0.36, 0.27), "velocity": (0.018, 0.0)},
    "recycling": {"label": "Moving-component inspection", "start": (0.38, 0.26), "velocity": (0.010, 0.0)},
    "healthcare_logistics": {"label": "Moving-tray alignment", "start": (0.35, 0.30), "velocity": (0.014, 0.0)},
}
METHODS = ("reactive", "feedforward")


def validate_profile(profile: str, speed_scale: float, steps: int) -> tuple[np.ndarray,np.ndarray]:
    if profile not in PROFILES:
        raise ValueError("Unknown industry example")
    if type(speed_scale) not in (int,float) or not math.isfinite(speed_scale) or not 0.25 <= speed_scale <= 2:
        raise ValueError("Speed scale must be finite in [0.25,2]")
    if type(steps) is not int or not 20 <= steps <= 180:
        raise ValueError("Steps must be between 20 and 180")
    preset = PROFILES[profile]
    start = np.asarray(preset["start"], dtype=float)
    velocity = np.asarray(preset["velocity"], dtype=float) * speed_scale
    final = start + velocity * (steps * 0.05 + 0.5)
    if not reachable(start) or not reachable(final):
        raise ValueError("Target would exit reachable workspace")
    return start, velocity


def control_target(observation: dict, measured_target: np.ndarray, velocity: np.ndarray,
                   method: str, lead_s: float = 0.35) -> dict:
    if method not in METHODS:
        raise ValueError("Unknown control method")
    if type(lead_s) not in (int,float) or not math.isfinite(lead_s) or not 0 <= lead_s <= 1:
        raise ValueError("Invalid prediction lead")
    if not np.isfinite(measured_target).all() or measured_target.shape != (2,):
        raise ValueError("Invalid measured target")
    if velocity.shape != (2,) or not np.isfinite(velocity).all():
        raise ValueError("Invalid target velocity")
    target = measured_target if method == "reactive" else measured_target + velocity * lead_s
    if not reachable(target):
        raise ValueError("Predicted target outside workspace")
    q = np.asarray(observation["q_rad"], dtype=float)
    dq = dls_velocity(q, target, gain=2.5)
    command = np.clip(q + np.clip(dq * observation["control_period_s"], -.065, .065), -JOINT_LIMIT, JOINT_LIMIT)
    return make_joint_action(observation, command)


def run_example(profile="manufacturing", method="feedforward", speed_scale=1.0,
                steps=120, lead_s=0.35) -> dict:
    start,velocity = validate_profile(profile,speed_scale,steps)
    if method not in METHODS:raise ValueError("Unknown control method")
    if type(lead_s) not in (float,int) or not math.isfinite(lead_s) or not 0 <= lead_s <= 1:
        raise ValueError("Invalid lead_s")
    env = CameraReaching(render=False)
    try:
        state=env.reset(target=tuple(start))
        target_site=env.mj.mj_name2id(env.model,env.mj.mjtObj.mjOBJ_SITE,"cup_target")
        records=[]
        for _ in range(steps):
            position=start+velocity*float(env.data.time)
            env.target=position.copy()
            env.model.site_pos[target_site,:2]=position
            env.mj.mj_forward(env.model,env.data)
            state=env.observe()
            action=control_target(state,position,velocity,method,lead_s=lead_s)
            after=env.step(action)
            true_target=start+velocity*float(env.data.time)
            env.target=true_target.copy()
            env.model.site_pos[target_site,:2]=true_target
            env.mj.mj_forward(env.model,env.data)
            after=env.observe()
            records.append({"time_s":after["time_s"],
                            "target_xy_m":true_target.tolist(),"tip_xy_m":after["tip_xy_m"],
                            "tracking_error_m":after["error_m"]})
        tail=records[-max(10,steps//3):]
        return {"industry":profile,"example":PROFILES[profile]["label"],
                "method":method,"marker_is_kinematic":True,"grasping":False,
                "camera_used_for_feedback":False,"control_type":"absolute_joint_position_radians",
                "control_hz":20,"target_velocity_m_s":velocity.tolist(),"steps":steps,
                "mean_tail_error_m":float(np.mean([r["tracking_error_m"] for r in tail])),
                "final_tracking_error_m":records[-1]["tracking_error_m"],
                "within_35mm_final":records[-1]["tracking_error_m"]<0.035,
                "trajectory":records,
                "limitations":"No belt physics, object grasp, visual detection, clinical functionality or real robot certification"}
    finally:
        env.close()


def benchmark(profile="manufacturing",steps=120,speed_scale=1.,lead_s=0.35):
    return {"lab":"13","industry":profile,"method_comparison":{
        name:run_example(profile,name,speed_scale,steps,lead_s) for name in METHODS},
        "pretrained_vla":False,"model_based_prediction":"constant_velocity_target_extrapolation"}
