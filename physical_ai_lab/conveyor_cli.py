"""Lab 14 reproducible physics-driven conveyor transfer benchmark."""
import argparse
import json
from pathlib import Path
from .conveyor_transfer import benchmark, protocol

def main():
    p=argparse.ArgumentParser(description="MuJoCo moving-object contact pick, transfer and release")
    p.add_argument("--out",type=Path,default=Path("results/lab14.json"))
    p.add_argument("--object-start-x",type=float,default=-.17)
    p.add_argument("--belt-speed",type=float,default=.055)
    p.add_argument("--nominal-only",action="store_true")
    a=p.parse_args()
    if a.nominal_only:
        result={"lab":"14","nominal":protocol(object_start_x=a.object_start_x,belt_speed=a.belt_speed)}
    else:
        result=benchmark()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    summary={name:{"success":value["success"],
                   "picked_up":value["grasp_verified"],
                   "object_position_m":value["final"]["object_xyz_m"],
                   "failure":value["failure"]}
             for name,value in result.items() if isinstance(value,dict)}
    print(json.dumps(summary,indent=2))
    if not result["nominal"]["success"]:
        raise SystemExit("MuJoCo contact pick-and-place did not meet measured completion gate")
    if not a.nominal_only and (result["no_grip"]["success"] or result["no_transfer"]["success"]):
        raise SystemExit("A negative control reported false placement success")
if __name__=="__main__":
    main()
