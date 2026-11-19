"""Lab 14 teleop with generated demonstration or supplied JSON command trace."""
import argparse,json
from pathlib import Path
from .teleoperation import replay,fixture_commands
def main():
    p=argparse.ArgumentParser(description="20Hz deadman+clutch Cartesian teleop over strict joint contract")
    p.add_argument("--input",type=Path,help="Optional user-supplied JSON array of validated teleop commands")
    p.add_argument("--out",type=Path,default=Path("results/teleop_lab14.json"))
    a=p.parse_args()
    commands=json.loads(a.input.read_text()) if a.input else fixture_commands()
    result=replay(commands)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"steps":len(result["trace"]),"held":sum(int(x["held"]) for x in result["trace"]),
                      "hardware_verified":result["external_haptic_device_verified"]},indent=2))
if __name__=="__main__":main()
