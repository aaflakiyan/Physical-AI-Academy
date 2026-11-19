"""Command-line benchmark for Lab 13 moving-target industrial examples."""
import argparse
import json
from pathlib import Path
from .industry_tracking import PROFILES,benchmark
def main():
    p=argparse.ArgumentParser(description="MuJoCo moving-target tracking with industry use-case presets")
    p.add_argument("--industry",choices=tuple(PROFILES),default="manufacturing")
    p.add_argument("--steps",type=int,default=120)
    p.add_argument("--speed-scale",type=float,default=1.0)
    p.add_argument("--lead-s",type=float,default=0.35)
    p.add_argument("--out",type=Path,default=Path("results/lab13.json"))
    args=p.parse_args()
    result=benchmark(profile=args.industry,steps=args.steps,speed_scale=args.speed_scale,lead_s=args.lead_s)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({k:{"final_error_mm":1000*v["final_tracking_error_m"],
                        "mean_tail_error_mm":1000*v["mean_tail_error_m"],
                        "within_35mm_final":v["within_35mm_final"]}
                      for k,v in result["method_comparison"].items()},indent=2))
if __name__=="__main__":main()
