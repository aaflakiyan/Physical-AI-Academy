"""Lab 15: XR controller motion retargeting through validated teleoperation.

OpenXR-compatible pose *recordings* can be consumed via a JSON adapter. No claim
of live headset, stereo video or robotics SDK integration. The fixture is synthetic
and is never labelled as real XR hardware.
"""
from __future__ import annotations
import math
from .teleoperation import command,replay,SPEED_LIMIT

SCHEMA="academy.xr_pose.v1"
def validate_pose(p,last_t=-1):
    if not isinstance(p,dict) or set(p)!={"schema","time_s","position_xyz_m","orientation_xyzw","trigger","clutch"}:
        raise ValueError("XR pose fields must match fixed schema")
    if p["schema"]!=SCHEMA or type(p["trigger"]) is not bool or type(p["clutch"]) is not bool:
        raise ValueError("Invalid XR pose controls")
    t=p["time_s"]
    if type(t) not in (int,float) or not math.isfinite(t) or t<0 or t<=last_t:raise ValueError("Non-monotonic XR timestamps")
    xyz=p["position_xyz_m"];q=p["orientation_xyzw"]
    if not isinstance(xyz,list) or len(xyz)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>3 for v in xyz):
        raise ValueError("Invalid XR position")
    if not isinstance(q,list) or len(q)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in q):
        raise ValueError("Invalid XR rotation")
    norm=math.sqrt(sum(v*v for v in q))
    if not .98<=norm<=1.02:raise ValueError("XR orientation quaternion not normalised")
    return p

def xr_fixture(n=120):
    if type(n) is not int or not 10<=n<=300:raise ValueError("XR frame count out of range")
    return [{"schema":SCHEMA,"time_s":round(i*.05,6),
             "position_xyz_m":[round(i*.0015,6),1.,round(-i*.0007,6)],
             "orientation_xyzw":[0.,0.,0.,1.],
             "trigger":not 85<=i<96,"clutch":40<=i<55} for i in range(n)]

def retarget(frames,*,scale=.7):
    if not isinstance(frames,list) or not 2<=len(frames)<=500:raise ValueError("XR recording needs 2..500 samples")
    if type(scale) not in (int,float) or not math.isfinite(scale) or not .1<=scale<=1.:raise ValueError("Bad mapping scale")
    last=-1
    for frame in frames:
        validate_pose(frame,last);last=frame["time_s"]
    commands=[]
    # Neutral and clutch frames always stop motion. On clutch release, re-anchor
    # to prevent the next frame jumping across accumulated controller travel.
    previous=frames[0]["position_xyz_m"]
    previous_clutch=False
    previous_trigger=False
    for i,f in enumerate(frames):
        now=f["position_xyz_m"]
        dt=f["time_s"]-(frames[i-1]["time_s"] if i else f["time_s"]-.05)
        if not .005<=dt<=.20:raise ValueError("XR frame interval outside 5..200 ms")
        if f["clutch"] or not f["trigger"] or previous_clutch or not previous_trigger or i==0:
            vx=vy=0.
        else:
            # XR coordinate convention: x right, y up, -z forward.
            vx=scale*(now[0]-previous[0])/dt
            vy=-scale*(now[2]-previous[2])/dt
            if math.hypot(vx,vy)>SPEED_LIMIT+1e-9:
                raise ValueError("XR mapped speed exceeds robot limit, refusing unsafe jump")
        commands.append(command(f["time_s"],vx,vy,deadman=f["trigger"],clutch=f["clutch"]))
        previous=now
        previous_clutch=f["clutch"]
        previous_trigger=f["trigger"]
    return {"input_schema":SCHEMA,"input_origin":"user_supplied_or_synthetic_xr_pose_samples",
            "robot_frame":"Cartesian XY metres per second","xr_mapping":"right_x_to_robot_x;forward_minus_z_to_robot_y",
            "clutch_release_reanchored":True,"quaternion_handling":"validated_only_not_mapped_to_two_joint_arm",
            "translation_mapping":"x_and_negative_z_only","commands":commands}

def evaluate(frames=None,scale=.7):
    source="synthetic_xr_fixture" if frames is None else "user_supplied_pose_recording"
    mapping=retarget(xr_fixture() if frames is None else frames,scale=scale)
    physics=replay(mapping["commands"])
    return {"lab":"15","source":source,"mapping":{k:v for k,v in mapping.items() if k!="commands"},
            "live_openxr_connected":False,"headset_verified":False,
            "simulation":physics,"note":"A pose/command adapter tested in MuJoCo; no native OpenXR session or stereo-video transport is present."}
