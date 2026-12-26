#!/usr/bin/env python3
"""Replay a selected hand into the existing planar MuJoCo lab, never hardware."""
import argparse
import json
from pathlib import Path

from physical_ai_lab.hardware_capture import SCHEMA, replay_capture

def synthetic():
    return {"source":"synthetic_dual_device_fixture","schema":SCHEMA,
            "rows":[{"schema":SCHEMA,"device":device,"frame_id":"fixture_right_up_back",
                     "time_s":round(i*.05,6),
                     "position_xyz_m":[round(i*.001,6),0.,round(-i*.0005,6)],
                     "orientation_xyzw":[0.,0.,0.,1.],
                     "deadman":i not in range(25,30),"clutch":10<=i<15}
                    for i in range(40) for device in ("left","right")]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,help="Recording in right/up/back tracking coordinates")
    p.add_argument("--device",choices=("left","right"),default="left")
    p.add_argument("--scale",type=float,default=.3)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    data=json.loads(a.input.read_text()) if a.input else synthetic()
    report={"input_source":"user_supplied" if a.input else "synthetic_dual_device_fixture",
            "selected_device":a.device,"real_hardware_verified":False,
            "timing_note":"Source intervals determine velocity; physics executes one 20 Hz decision per row, not wall-clock synchronisation.",
            "simulation":replay_capture(data,device=a.device,scale=a.scale)}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("Saved planar simulation evidence to",a.out)

if __name__=="__main__":
    main()
