"""Lab 15 OpenXR-compatible JSON recording to controlled MuJoCo teleoperation."""
import argparse,json
from pathlib import Path
from .xr_bridge import evaluate
def main():
    p=argparse.ArgumentParser(description="XR 6D pose recording → clutch/deadman robot commands → MuJoCo")
    p.add_argument("--input",type=Path,help="Recording JSON array; omit for explicitly synthetic fixture")
    p.add_argument("--scale",type=float,default=.7)
    p.add_argument("--out",type=Path,default=Path("results/xr_lab15.json"))
    a=p.parse_args()
    frames=json.loads(a.input.read_text()) if a.input else None
    report=evaluate(frames,scale=a.scale)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"source":report["source"],"samples":len(report["simulation"]["trace"]),
                      "native_headset_connected":report["live_openxr_connected"]},indent=2))
if __name__=="__main__":main()
