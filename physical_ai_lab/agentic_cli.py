"""Lab 13: verified agent planning with optional actual model provider."""
import argparse,json,base64
from pathlib import Path
from .agentic_robot import run_episode

def main():
    p=argparse.ArgumentParser(description="Plan → critic → safety gate → measured MuJoCo; fixture or real chat endpoint")
    p.add_argument("--source",choices=("fixture","external"),default="fixture")
    p.add_argument("--model")
    p.add_argument("--endpoint",help="Explicit OpenAI-compatible /v1/chat/completions endpoint")
    p.add_argument("--image",type=Path,help="Optional actual PNG/JPEG for a multimodal model endpoint")
    p.add_argument("--goal",choices=("reach_target","inspect_target","stop"),default="reach_target")
    p.add_argument("--out",type=Path,default=Path("results/agentic_lab13.json"))
    a=p.parse_args()
    if a.source=="external" and (not a.model or not a.endpoint):
        p.error("External source requires --model and --endpoint")
    image=None
    if a.image:
        suffix=a.image.suffix.lower()
        if suffix not in (".png",".jpg",".jpeg"):p.error("--image must be PNG or JPEG")
        data=a.image.read_bytes()
        if not 0<len(data)<=900_000:p.error("Image must be smaller than 900 KB")
        magic=(data.startswith(b"\\x89PNG\\r\\n\\x1a\\n") if suffix==".png"
               else data.startswith(b"\\xff\\xd8\\xff"))
        if not magic:p.error("Image file signature does not match the extension")
        mime="image/png" if suffix==".png" else "image/jpeg"
        image="data:"+mime+";base64,"+base64.b64encode(data).decode("ascii")
        if a.source!="external":p.error("--image requires --source external")
    result=run_episode(source=a.source,model=a.model,endpoint=a.endpoint,goal=a.goal,image_data_url=image)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"provider":result["proposal_source"],"approved":result["execution_authorised"],
                      "success":result["success"],"steps":len(result["trace"])},indent=2))
    if not result["execution_authorised"] or not result["success"]:
        raise SystemExit(1)
if __name__=="__main__":main()
