"""Lab 13: verified agent planning with optional actual model provider."""
import argparse,json
from pathlib import Path
from .agentic_robot import run_episode

def main():
    p=argparse.ArgumentParser(description="Plan → critic → safety gate → measured MuJoCo; fixture or real chat endpoint")
    p.add_argument("--source",choices=("fixture","external"),default="fixture")
    p.add_argument("--model")
    p.add_argument("--endpoint",help="Explicit OpenAI-compatible /v1/chat/completions endpoint")
    p.add_argument("--goal",choices=("reach_target","inspect_target","stop"),default="reach_target")
    p.add_argument("--out",type=Path,default=Path("results/agentic_lab13.json"))
    a=p.parse_args()
    if a.source=="external" and (not a.model or not a.endpoint):
        p.error("External source requires --model and --endpoint")
    result=run_episode(source=a.source,model=a.model,endpoint=a.endpoint,goal=a.goal)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"provider":result["proposal_source"],"approved":result["execution_authorised"],
                      "success":result["success"],"steps":len(result["trace"])},indent=2))
    if not result["execution_authorised"] or not result["success"]:
        raise SystemExit(1)
if __name__=="__main__":main()
