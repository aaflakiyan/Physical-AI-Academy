"""Lab 12 headless symbolic planning and measured two-stage MuJoCo execution."""
import argparse
import json
from pathlib import Path
from .task_reasoning import benchmark,run_task,PlanningError,TASKS

def main():
    parser=argparse.ArgumentParser(description="Transparent rules plus real MuJoCo subtask verification")
    parser.add_argument("--task",choices=tuple(TASKS),default="inspect_then_sort")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--episodes",type=int,default=5)
    parser.add_argument("--out",type=Path,default=Path("results/lab12.json"))
    args=parser.parse_args()
    result=benchmark(seed=args.seed,count=args.episodes) if args.task=="inspect_then_sort" else run_task(args.task,args.seed)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"task":args.task,"success_rate":result.get("success_rate"),
                      "task_success":result.get("task_success"),
                      "pretrained_reasoning_model":False},indent=2))
    if result.get("success_rate",float(result.get("task_success",False)))<.5:
        raise SystemExit("Too few subtasks completed in real MuJoCo; inspect traces")
if __name__=="__main__":
    main()
