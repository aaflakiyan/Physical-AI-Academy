"""Export exact sampled MuJoCo free-object states for reproducible replay."""
import argparse
import json
from pathlib import Path
from .conveyor_transfer import protocol

SCENARIOS=("nominal","no_grip","no_transfer")

def replay_result(scenario):
    if scenario not in SCENARIOS:
        raise ValueError("Unknown scenario")
    result=protocol(close=scenario!="no_grip",transfer=scenario!="no_transfer",
                    capture_trace=True)
    result["replay_scenario"]=scenario
    return result

def main():
    parser=argparse.ArgumentParser(description="Save actual MuJoCo state snapshots, not invented animation frames")
    parser.add_argument("--scenario",choices=SCENARIOS,default="nominal")
    parser.add_argument("--out",type=Path,default=Path("results/lab14-replay.json"))
    args=parser.parse_args()
    result=replay_result(args.scenario)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"scenario":args.scenario,"success":result["success"],
                     "recorded_frames":len(result["replay"]["frames"]),
                     "source":result["replay"]["origin"],
                     "last_simulated_time_s":result["replay"]["frames"][-1]["time_s"],
                     "out":str(args.out)},indent=2))
    if args.scenario=="nominal" and not result["success"]:
        raise SystemExit("Nominal physics run did not complete placement")
    if args.scenario!="nominal" and result["success"]:
        raise SystemExit("Negative control unexpectedly met placement success")
if __name__=="__main__":
    main()
