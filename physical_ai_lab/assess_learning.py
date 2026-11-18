"""Assess reproducible Academy benchmarks; never infer pretrained-VLA success."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path

def _prob(x, name):
    if type(x) not in (int, float) or not math.isfinite(x) or not 0 <= x <= 1:
        raise ValueError(name + " must be finite in [0, 1]")
    return float(x)

def _distance(x):
    if type(x) not in (int, float) or not math.isfinite(x) or x < 0:
        raise ValueError("final error must be nonnegative finite metres")
    return float(x)

def assess_result(lab, result):
    if not isinstance(result, dict):
        raise ValueError("JSON result must be an object")
    if lab == "07":
        baseline=result["paired_baselines"]
        learned=_prob(baseline["q_learning"]["success_rate"],"Q-learning rate")
        random=_prob(baseline["untrained_random"]["success_rate"],"random rate")
        passed=learned >= 0.75 and learned-random >= 0.20
        explanation=f"Q-learning {learned:.1%}; random {random:.1%}; difference {learned-random:+.1%} (gates: at least 75% and +20 percentage points)."
    elif lab == "09":
        if result.get("pretrained_vla_verified") is not False:
            raise ValueError("Lab 09 must identify its Q-policy as not a pretrained VLA")
        learned=_prob(result["success_rate"],"held-out success rate")
        episodes=result["episodes"]
        if type(episodes) is not int or episodes < 1:
            raise ValueError("episode count must be positive")
        passed=learned >= 0.75
        explanation=f"Trained Q-policy reached {learned:.1%} over {episodes} episodes (gate: at least 75%). It is NOT pretrained VLA inference."
    elif lab == "10":
        if result.get("is_vla") is not False:
            raise ValueError("Lab 10 reference must not claim to be VLA")
        error=_distance(result["final_error_m"])
        if type(result.get("success")) is not bool:
            raise ValueError("success must be a Boolean")
        passed=result["success"] and error < 0.025
        explanation=f"Two-joint DLS reference error {error*1000:.2f} mm (gate: <25 mm and simulator success). It is NOT pretrained VLA."
    else:
        raise ValueError("Unsupported lab")
    return {"status":"reference_met" if passed else "below_reference", "explanation":explanation,
            "pretrained_vla_verified":False}

def assess_directory(folder):
    out={}
    for lab in ("07","09","10"):
        path=Path(folder)/f"lab{lab}.json"
        if not path.is_file():
            out[lab]={"status":"not_run","explanation":f"Run Lab {lab} to create {path.name}","pretrained_vla_verified":False}
            continue
        try:
            if path.stat().st_size > 5_000_000:
                raise ValueError("JSON file exceeds 5MB")
            obj=json.loads(path.read_text(encoding="utf-8"),
                 parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
            out[lab]=assess_result(lab,obj)
        except (KeyError,TypeError,ValueError,UnicodeError,OSError,AttributeError) as exc:
            out[lab]={"status":"invalid", "explanation":type(exc).__name__+": "+str(exc),
                      "pretrained_vla_verified":False}
    return {"schema":"academy.learning_feedback.v1", "labs":out,
            "all_reference_gates_met":all(v["status"]=="reference_met" for v in out.values()),
            "pretrained_vla_evaluated":False,
            "caveat":"Reference task thresholds are educational checks, not robot safety or generalisation certification."}

def main():
    parser=argparse.ArgumentParser(description="Check Lab 07/09/10 benchmark evidence without a simulator")
    parser.add_argument("--results-dir",type=Path,default=Path("results"))
    parser.add_argument("--out",type=Path,help="Optional summary JSON path")
    parser.add_argument("--strict",action="store_true",help="Exit nonzero if any benchmark is missing/invalid/below threshold")
    args=parser.parse_args()
    summary=assess_directory(args.results_dir)
    if args.out:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(summary,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(summary,indent=2,allow_nan=False))
    if args.strict and not summary["all_reference_gates_met"]:
        raise SystemExit(1)
if __name__=="__main__":
    main()
