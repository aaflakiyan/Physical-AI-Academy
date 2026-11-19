"""Lab 14: real MuJoCo contact pick, horizontal transfer, placement.

A gripper teaching fixture and free object, not a belt-driven 6-DOF arm.
A controlled external horizontal force moves the free body into pickup range.
No kinematic object teleport/weld is used during an episode.
"""
from __future__ import annotations
from pathlib import Path
import math
import numpy as np

MODEL = Path(__file__).resolve().parent / "models" / "conveyor_transfer.xml"
STAGES = ("approach", "close", "lift", "transfer", "lower", "release", "settle")
DROP_X = .22
DROP_TOLERANCE_M = .055

def validate_settings(*, object_start_x=-.17, belt_speed=.055, close=True, transfer=True):
    if type(object_start_x) not in (int,float) or not math.isfinite(object_start_x) or not -.23<=object_start_x<=-.13:
        raise ValueError("Object must start within the supported approach track")
    if type(belt_speed) not in (int,float) or not math.isfinite(belt_speed) or not .025<=belt_speed<=.11:
        raise ValueError("Belt approach speed must be between .025 and .11 m/s")
    if type(close) is not bool or type(transfer) is not bool:
        raise ValueError("Boolean negative-control switches required")

def placement_success(*, picked_up, final_x, final_z, destination_x=DROP_X, tolerance=DROP_TOLERANCE_M):
    values=(final_x,final_z,destination_x,tolerance)
    if type(picked_up) is not bool or any(type(v) not in (int,float) or not math.isfinite(v) for v in values):
        return False
    return bool(picked_up and .01<tolerance<=.10 and abs(final_x-destination_x)<=tolerance
                and 0.022<=final_z<=.044)

class ConveyorTransfer:
    def __init__(self, *, object_start_x=-.17, belt_speed=.055, capture_trace=False):
        import mujoco
        validate_settings(object_start_x=object_start_x,belt_speed=belt_speed)
        self.mj=mujoco
        self.model=mujoco.MjModel.from_xml_path(str(MODEL))
        self.data=mujoco.MjData(self.model)
        self.object_body=self.model.body("object").id
        self.block=self.model.geom("block").id
        self.left=self.model.geom("left_pad").id
        self.right=self.model.geom("right_pad").id
        self.free_adr=int(self.model.jnt_qposadr[self.model.joint("object_free").id])
        self.initial_x=float(object_start_x)
        self.speed=float(belt_speed)
        self.capture_trace=bool(capture_trace)
        self.trace=[]
        self.phase="initial"
        self.tick=0
        self.picked_up=False
        self.contact_seen=[False,False]
        self.max_elevation=0.
        self.reset()

    def reset(self):
        self.mj.mj_resetData(self.model,self.data)
        a=self.free_adr
        self.data.qpos[a:a+3]=[self.initial_x,0,.029]
        self.data.qpos[a+3:a+7]=[1,0,0,0]
        self.data.ctrl[:]=[0,0,0,0]
        self.data.xfrc_applied[:]=0
        self.mj.mj_forward(self.model,self.data)
        self.baseline_z=float(self.data.xpos[self.object_body,2])
        self.picked_up=False
        self.max_elevation=0.
        self.contact_seen=[False,False]
        self.trace=[]
        self.tick=0
        self.phase="initial"
        if self.capture_trace:
            self.trace.append({"stage":self.phase,**self.snapshot()})
        return self.snapshot()

    def contacts(self):
        flags=[False,False]
        for k in range(self.data.ncon):
            c=self.data.contact[k]
            pair={int(c.geom1),int(c.geom2)}
            if pair=={self.block,self.left}:flags[0]=True
            if pair=={self.block,self.right}:flags[1]=True
        return flags

    def snapshot(self):
        p=self.data.xpos[self.object_body].copy()
        left_right=self.contacts()
        return {"time_s":float(self.data.time),
                "object_xyz_m":p.tolist(),
                "object_velocity_m_s":float(self.data.cvel[self.object_body,3]),
                "gripper_x_m":float(self.data.qpos[int(self.model.jnt_qposadr[self.model.joint("travel").id])]),
                "gripper_lift_m":float(self.data.qpos[int(self.model.jnt_qposadr[self.model.joint("lift").id])]),
                "jaw_contacts":[bool(v) for v in left_right],
                "contact_ever_seen":list(self.contact_seen),
                "object_ever_lifted":self.picked_up,
                "max_elevation_m":self.max_elevation}

    def command(self, *, x=0.,lift=0.,jaw=0.):
        vals=(x,lift,jaw)
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in vals):
            raise ValueError("Command must be finite numeric")
        if not -.025<=x<=.29 or not 0<=lift<=.18 or not 0<=jaw<=.057:
            raise ValueError("Command exceeds constrained servo range")
        self.data.ctrl[:]=[x,lift,jaw,jaw]

    def advance(self,ticks,*,belt=False):
        if type(ticks) is not int or not 1<=ticks<=3000:
            raise ValueError("Invalid physics tick count")
        for _ in range(ticks):
            # External contact force models an idealised controlled infeed drive.
            # It is not a simulated moving belt surface or object teleport.
            if belt:
                adr=int(self.model.jnt_dofadr[self.model.joint("object_free").id])
                vx=float(self.data.qvel[adr])
                error=self.speed-vx
                self.data.xfrc_applied[self.object_body,0]=max(-8.,min(8.,25.*error+1.5))
            else:
                self.data.xfrc_applied[self.object_body,0]=0.
            self.mj.mj_step(self.model,self.data)
            flags=self.contacts()
            self.contact_seen=[a or b for a,b in zip(self.contact_seen,flags)]
            z=float(self.data.xpos[self.object_body,2])
            self.max_elevation=max(self.max_elevation,z-self.baseline_z)
            if z-self.baseline_z>.055 and all(flags):
                self.picked_up=True
            self.tick+=1
            if self.capture_trace and self.tick%25==0:
                self.trace.append({"stage":self.phase,**self.snapshot()})
        if self.capture_trace and (not self.trace or self.trace[-1]["time_s"]!=float(self.data.time)):
            self.trace.append({"stage":self.phase,**self.snapshot()})
        return self.snapshot()

def protocol(*,object_start_x=-.17,belt_speed=.055,close=True,transfer=True,capture_trace=False,position_estimator=None):
    validate_settings(object_start_x=object_start_x,belt_speed=belt_speed,close=close,transfer=transfer)
    if position_estimator is not None and not callable(position_estimator):
        raise ValueError("position_estimator must be callable")
    sim=ConveyorTransfer(object_start_x=object_start_x,belt_speed=belt_speed,capture_trace=capture_trace)
    traces=[]
    def sensed_position():
        if position_estimator is None:
            return float(sim.snapshot()["object_xyz_m"][0])
        detected=position_estimator(sim)
        if detected is None:
            return None
        if type(detected) not in (int,float) or not math.isfinite(detected):
            raise ValueError("Camera estimate must be a finite metre coordinate")
        return float(detected)
    def advance(stage,ticks,*,belt=False):
        sim.phase=stage
        return sim.advance(ticks,belt=belt)
    def finish(result):
        result.setdefault("pickup_sensor","privileged_simulator_state" if position_estimator is None else "external_position_estimator")
        if capture_trace:
            result["replay"]={"schema":"academy.mujoco_contact_replay.v1",
                "origin":"actual_mujoco_state_samples",
                "sample_every_physics_ticks":25,"simulation_step_s":float(sim.model.opt.timestep),
                "frames":sim.trace,"object_attached_kinematically":False,
                "visual_kind":"state_derived_schematic_not_rendered_video"}
        return result
    def record(stage,result):
        traces.append({"stage":stage,**result})
    # Infeed, with the object moving by force and MuJoCo contact.
    # Short chunks allow a measurement-triggered stop, not a pre-scripted teleport.
    # Raise fingers above the moving body until it reaches the pickup station.
    sim.command(x=0,lift=.13,jaw=0)
    advance("raise_for_infeed",330)
    reached=False
    for _ in range(180):
        result=advance("approach",15,belt=True)
        sensed=sensed_position()
        if sensed is not None and sensed>=-.007:
            reached=True
            break
    record("approach",{**result,"infeed_reached":reached})
    if not reached:
        return finish({"success":False,"failure":"infeed_did_not_reach_pickup",
                "stages":traces,"final":result,"grasp_verified":False,
                "placement_verified":False,"object_kinematically_attached":False})
    # Let free body decelerate after infeed force is disabled, then align the
    # gripper carriage to the *measured* final block position before descent.
    advance("decelerate",170)
    pickup_x=sensed_position()
    if pickup_x is None:
        return finish({"success":False,"failure":"pickup_target_not_detected",
            "stages":traces,"final":sim.snapshot(),"grasp_verified":False,
            "placement_verified":False,"object_kinematically_attached":False})
    if not -.024<=pickup_x<=.285:
        return finish({"success":False,"failure":"estimated_pickup_outside_workspace",
            "stages":traces,"final":sim.snapshot(),"grasp_verified":False,
            "placement_verified":False,"object_kinematically_attached":False})
    sim.command(x=pickup_x,lift=0,jaw=0)
    record("align",advance("align",400))
    sim.command(x=pickup_x,lift=0,jaw=.052 if close else 0)
    record("close",advance("close",300))
    sim.command(x=pickup_x,lift=.13,jaw=.052 if close else 0)
    record("lift",advance("lift",650))
    record("hold",advance("hold",130))
    # Transport is an *actuated gripper slide*, not movement of the object state.
    sim.command(x=DROP_X if transfer else 0,lift=.13,jaw=.052 if close else 0)
    record("transfer",advance("transfer",800))
    sim.command(x=DROP_X if transfer else 0,lift=0,jaw=.052 if close else 0)
    record("lower",advance("lower",650))
    sim.command(x=DROP_X if transfer else 0,lift=0,jaw=0)
    record("release",advance("release",300))
    final=advance("settle",330)
    record("settle",final)
    result=placement_success(picked_up=sim.picked_up,
            final_x=final["object_xyz_m"][0],final_z=final["object_xyz_m"][2])
    return finish({"success":result,"failure":None if result else "grasp_or_placement_not_verified",
            "stages":traces,"final":final,"grasp_verified":sim.picked_up,
            "placement_verified":result,"object_kinematically_attached":False,
            "infeed_mechanism":"external_force_velocity_approximation",
            "pickup_sensor":"privileged_simulator_state" if position_estimator is None else "external_position_estimator",
            "geometry":"free_joint_block_and_contact_jaws",
            "limitation":("Idealised infeed, open-loop jaw commands, no camera perception, not industrial conveyor or physical robot" if position_estimator is None else "Idealised infeed, fixed camera-derived pickup estimate, open-loop jaw commands, not a mechanical conveyor or industrial robot")})

def benchmark():
    return {"lab":"14","nominal":protocol(),"no_grip":protocol(close=False),
            "no_transfer":protocol(transfer=False)}
