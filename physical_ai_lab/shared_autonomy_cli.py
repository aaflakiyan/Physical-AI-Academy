"""Agent → human takeover → agent recovery in a single MuJoCo run."""
import argparse,json
from pathlib import Path
from .shared_autonomy import run_capstone
def main():
    p=argparse.ArgumentParser(description="Shared autonomy capstone with real MuJoCo and optional XR pose recording")
    p.add_argument("--xr-input",type=Path,help="Optional user-supplied valid XR pose JSON array")
    p.add_argument("--out",type=Path,default=Path("results/shared_autonomy.json"))
    a=p.parse_args()
    poses=json.loads(a.xr_input.read_text()) if a.xr_input else None
    result=run_capstone(xr_frames=poses)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"human_input":result["human_input"],"success":result["success"],
                     "final_error_m":result["final_error_m"],
                     "mode_counts":result["mode_counts"]},indent=2))
    if not result["success"]:raise SystemExit("Robot did not recover to measured target")
if __name__=="__main__":main()
