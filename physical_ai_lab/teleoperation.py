"""Lab 14: clutch/deadman teleoperation of a MuJoCo 2-DOF arm.

Human input is a bounded Cartesian joystick command in metres per second.
The controller always validates the underlying joint-position action contract.
No real haptic or VR hardware is represented by the fixture input.
"""
from __future__ import annotations
import math
import numpy as np
from .embodiment import CameraReaching,make_joint_action,JOINT_LIMIT,DELTA_LIMIT
from .kinematics import jacobian

SPEED_LIMIT=.18
SCHEMA="academy.teleop_command.v1"
def validate_command(c,last_timestamp=-1):
    if not isinstance(c,dict) or set(c)!={"schema","time_s","velocity_xy_m_s","deadman","clutch"}:
        raise ValueError("Teleop command schema mismatch")
    if c["schema"]!=SCHEMA or type(c["deadman"]) is not bool or type(c["clutch"]) is not bool:
        raise ValueError("Invalid teleop flags")
    t=c["time_s"]; v=c["velocity_xy_m_s"]
    if type(t) not in (float,int) or not math.isfinite(t) or t<0 or t<=last_timestamp:
        raise ValueError("Non-monotonic teleop time")
    if not isinstance(v,list) or len(v)!=2 or any(type(x) not in (float,int) or not math.isfinite(x) for x in v):
        raise ValueError("Invalid teleoperation velocity vector")
    if math.hypot(*v)>SPEED_LIMIT+1e-9:raise ValueError("Teleoperation speed limit exceeded")
    return c

def command(t,vx,vy,*,deadman=True,clutch=False):
    return {"schema":SCHEMA,"time_s":float(t),"velocity_xy_m_s":[float(vx),float(vy)],
            "deadman":bool(deadman),"clutch":bool(clutch)}

def fixture_commands(count=120):
    if type(count) is not int or not 1<=count<=300:raise ValueError("count outside supported range")
    return [command(i*.05,.045 if i<60 else 0.,.02 if i<60 else 0.,
                    deadman=i not in range(90,105),clutch=i in range(60,75)) for i in range(count)]

def replay(commands,*,max_age_s=.12):
    if not isinstance(commands,list) or not 1<=len(commands)<=500:raise ValueError("Commands must be a bounded list")
    if type(max_age_s) not in (float,int) or not math.isfinite(max_age_s) or not .05<=max_age_s<=.5:
        raise ValueError("Invalid freshness threshold")
    # All commands are validated BEFORE executing any action.
    last=-1
    for c in commands:
        validate_command(c,last)
        if last >= 0 and c["time_s"]-last > max_age_s+1e-9:
            raise ValueError("Stale/disconnected operator stream: sample gap exceeds freshness threshold")
        last=c["time_s"]
    env=CameraReaching(render=False)
    trace=[]
    try:
        state=env.reset()
        for c in commands:
            q=np.asarray(state["q_rad"],dtype=float)
            active=bool(c["deadman"] and not c["clutch"])
            if active:
                J=jacobian(q);d=.075
                v=np.asarray(c["velocity_xy_m_s"],dtype=float)
                dq=J.T@np.linalg.solve(J@J.T+d*d*np.eye(2),v)
                next_q=np.clip(q+np.clip(dq*state["control_period_s"],-.06,.06),-JOINT_LIMIT,JOINT_LIMIT)
            else:next_q=q.copy()
            action=make_joint_action(state,next_q)
            nxt=env.step(action)
            trace.append({"input_time_s":c["time_s"],"sim_time_s":nxt["time_s"],
                          "deadman":c["deadman"],"clutch":c["clutch"],
                          "held":not active,"joint_positions_rad":nxt["q_rad"],
                          "tip_xy_m":nxt["tip_xy_m"],
                          "target_error_m":nxt["error_m"],
                          "intended_cartesian_velocity_m_s":c["velocity_xy_m_s"]})
            state=nxt
        return {"lab":"14","method":"bounded_cartesian_velocity_damped_Jacobian",
                "robot":"academy_planar_2dof_v1","input_origin":"fixture_or_user_supplied_teleop_trace",
                "external_haptic_device_verified":False,"real_robot_verified":False,
                "rate_hz":20,"replay_timing":"one 50 ms physics interval per sample, no wall-clock watchdog",
                "max_input_gap_s":max_age_s,"deadman_and_clutch_enforced":True,
                "trace":trace,"final_error_m":state["error_m"],
                "note":"Cartesian teleop in MuJoCo, not a force-reflecting haptic or remote VR session"}
    finally:env.close()
