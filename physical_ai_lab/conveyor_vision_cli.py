"""Opt-in actual rendered MuJoCo RGB localisation and image-driven contact transfer."""
import argparse
import json
from pathlib import Path
from .conveyor_vision import camera_probe,camera_guided_transfer
def main():
    p=argparse.ArgumentParser(description="Run actual MuJoCo RGB camera: no synthetic fallback")
    p.add_argument("--mode",choices=("probe","camera-guided-transfer"),default="probe")
    p.add_argument("--steps",type=int,default=25)
    p.add_argument("--out",type=Path,default=Path("results/lab15.json"))
    a=p.parse_args()
    try:
        report=camera_probe(steps=a.steps) if a.mode=="probe" else camera_guided_transfer()
    except (RuntimeError,ImportError,OSError) as exc:
        p.exit(2,"Actual MuJoCo rendering unavailable: "+str(exc)+"\nInstall optional [render] extras and configure GL/EGL. No synthetic fallback.\n")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"mode":a.mode,"detections":report.get("detections"),
                      "localisation_mae_m":report.get("mean_absolute_localisation_error_m"),
                      "success":report.get("success"),"failure":report.get("failure"),
                      "out":str(a.out)},indent=2))
    if a.mode=="probe" and report["detections"]==0:
        p.exit(1,"No real camera detection obtained\n")
    if a.mode=="camera-guided-transfer" and not report["success"]:
        p.exit(1,"Camera-guided transfer failed; inspect recorded metrics\n")
if __name__=="__main__":main()
