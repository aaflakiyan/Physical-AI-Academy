"""Run measured MuJoCo state dynamics prediction and receding horizon control."""
import argparse
import json
from pathlib import Path
from .world_model import benchmark
def main():
    p=argparse.ArgumentParser(description="Lab 11 learned dynamics and MPC on real MuJoCo state transitions")
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--episodes",type=int,default=12)
    p.add_argument("--train-episodes",type=int,default=65)
    p.add_argument("--horizon",type=int,default=3)
    p.add_argument("--out",type=Path,default=Path("results/lab11.json"))
    a=p.parse_args()
    result=benchmark(seed=a.seed,episodes=a.episodes,train_episodes=a.train_episodes,horizon=a.horizon)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    comparisons=result["paired_controllers"]
    print(json.dumps({"heldout_prediction":result["heldout_prediction"],
        "success_rate":{k:v["success_rate"] for k,v in comparisons.items()},
        "mean_final_error_m":{k:v["mean_final_error_m"] for k,v in comparisons.items()}},indent=2))
    if comparisons["mpc"]["mean_final_error_m"]>=comparisons["hold"]["mean_final_error_m"]:
        raise SystemExit("MPC failed to improve mean final error over hold; inspect the model")
if __name__=="__main__":
    main()
