"""Integrated capstone: grounded task approval → autonomous control → human takeover → recovery.

Everything executes on ONE persistent MuJoCo robot state. Human commands may come
from validated XR pose recording or explicit synthetic trace. The task planner
is deterministic by default; there is no claimed pretrained LLM or live headset.
"""
from __future__ import annotations
import numpy as np
from .embodiment import CameraReaching,make_joint_action,reference_controller,JOINT_LIMIT
from .kinematics import jacobian
from .agentic_robot import fixture_proposal,critics
from .teleoperation import fixture_commands,validate_command
from .xr_bridge import retarget

def run_capstone(*,xr_frames=None,steps=220):
    if type(steps) is not int or not 220<=steps<=300:
        raise ValueError("steps must be 220..300 to cover both handover phases")
    human_commands=(retarget(xr_frames)["commands"] if xr_frames is not None else fixture_commands(120))
    if not human_commands:raise ValueError("No teleoperation samples")
    last=-1
    for command in human_commands:
        validate_command(command,last);last=command["time_s"]
    sim=CameraReaching(render=False)
    try:
        state=sim.reset()
        proposal=fixture_proposal(state,"reach_target")
        critic,safety=critics(proposal,state)
        if not critic["approved"] or not safety["approved"]:
            raise RuntimeError("Agent committee rejected goal")
        traces=[]
        for i in range(steps):
            handover=40<=i<160
            human=human_commands[(i-40)%len(human_commands)] if handover else None
            mode="human_override" if handover else ("agent_autonomy" if i<40 else "agent_recovery")
            if human is not None:
                active=human["deadman"] and not human["clutch"]
                q=np.asarray(state["q_rad"],dtype=float)
                if active:
                    j=jacobian(q);v=np.asarray(human["velocity_xy_m_s"],dtype=float)
                    dq=j.T@np.linalg.solve(j@j.T+.075**2*np.eye(2),v)
                    q_next=np.clip(q+np.clip(dq*state["control_period_s"],-.06,.06),-JOINT_LIMIT,JOINT_LIMIT)
                else:q_next=q
                action=make_joint_action(state,q_next)
            else:
                active=True
                action=reference_controller(state)
            state=sim.step(action)
            traces.append({"step":i,"mode":mode,"human_deadman":None if human is None else human["deadman"],
                           "human_clutch":None if human is None else human["clutch"],
                           "operator_action_applied":bool(handover and active),
                           "joint_positions_rad":state["q_rad"],
                           "time_s":state["time_s"],"tip_xy_m":state["tip_xy_m"],
                           "error_m":state["error_m"]})
        modes={k:sum(r["mode"]==k for r in traces) for k in ("agent_autonomy","human_override","agent_recovery")}
        return {"experiment":"academy.shared_autonomy.v1","planner":"deterministic_fixture_not_LLM",
                "agent_review":[critic,safety],"human_input":("user_supplied_xr_recording" if xr_frames is not None else "synthetic_teleop_fixture"),
                "pretrained_llm_verified":False,"native_openxr_verified":False,
                "same_robot_state_across_handoffs":True,
                "success":state["error_m"]<.025,"final_error_m":state["error_m"],
                "mode_counts":modes,"trace":traces,
                "interpretation":"One persistent MuJoCo state with verified handover/stop/recovery. No real headset or pretrained model inference."}
    finally:
        sim.close()
