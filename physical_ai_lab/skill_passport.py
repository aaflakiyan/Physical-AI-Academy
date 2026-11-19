"""Evidence-first Robot Skill Passport.

Checks *user-supplied results*, never certifies their provenance, model inference,
real-robot safety or course completion. Supports official Academy benchmark JSON.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path

SCHEMA="academy.robot_skill_passport.v1"
LIMIT_BYTES=5_000_000
LABS=("07","11","12","13","14")
LABELS={
    "07":"Learning versus randomness",
    "11":"Predict before acting",
    "12":"Plans need verified outcomes",
    "13":"Tracking and prediction",
    "14":"Grasp, transfer, place",
}
COMMANDS={
    "07":"physical-ai-rl --episodes 800 --eval-episodes 24 --out results/lab07.json",
    "11":"physical-ai-world-model --out results/lab11.json",
    "12":"physical-ai-reasoning --out results/lab12.json",
    "13":"physical-ai-industry --out results/lab13.json",
    "14":"physical-ai-conveyor --out results/lab14.json",
}
CHALLENGES={
    "07":"Compare trained Q-learning against the untrained random controller on held-out starts.",
    "11":"Inspect held-out one-step prediction error AND compare MPC against hold on the same seeds.",
    "12":"Inspect the two-stage plan and verify the real MuJoCo success flag for each stage.",
    "13":"Compare reactive and predictive target tracking on the same number of steps.",
    "14":"Prove nominal grasp AND final placement, then show no-grip and no-transfer controls fail.",
}

def _real(x,label,*,min_value=0.,max_value=None):
    if type(x) not in (int,float) or not math.isfinite(x):
        raise ValueError(label+" must be a finite number")
    if x<min_value or (max_value is not None and x>max_value):
        raise ValueError(label+" outside expected range")
    return float(x)

def _rate(x,label):
    return _real(x,label,max_value=1.)

def _boolean(x,label):
    if type(x) is not bool:
        raise ValueError(label+" must be a Boolean")
    return x

def _positive_int(x,label):
    if type(x) is not int or x<1:
        raise ValueError(label+" must be a positive integer")
    return x

def evaluate(lab,obj):
    """Return stable evidence labels; never guess missing metrics."""
    if lab not in LABS:
        raise ValueError("Unsupported lab number")
    if not isinstance(obj,dict):
        raise ValueError("Benchmark must be a JSON object")
    evidence={}
    if lab=="07":
        d=obj["paired_baselines"]
        trained=_rate(d["q_learning"]["success_rate"],"trained success rate")
        random=_rate(d["untrained_random"]["success_rate"],"random success rate")
        evidence={"trained_success_rate":trained,"random_success_rate":random,
                  "improvement_percentage_points":round(100*(trained-random),3)}
        passed=trained>=.75 and trained-random>=.20
        reason="Pass requires at least 75% trained success and 20 percentage points over random."
    elif lab=="11":
        if obj.get("world_action_foundation_model") is not False:
            raise ValueError("Lab 11 must disclose it is not a world-action foundation model")
        prediction=obj["heldout_prediction"]
        n=_positive_int(prediction["n"],"held-out prediction count")
        rmse=_real(prediction["position_rmse_m"],"position RMSE",max_value=100)
        ctrl=obj["paired_controllers"]
        mpc=ctrl["mpc"];hold=ctrl["hold"]
        for name,x in (("MPC",mpc),("hold",hold)):
            _rate(x["success_rate"],name+" success rate")
            _positive_int(len(x["episodes"]),name+" episode count")
        mm=_real(mpc["mean_final_error_m"],"MPC error",max_value=100)
        hm=_real(hold["mean_final_error_m"],"hold error",max_value=100)
        if not isinstance(obj.get("test_seeds"),list) or not obj["test_seeds"]:
            raise ValueError("Held-out test seeds missing")
        if len(obj["test_seeds"])!=len(mpc["episodes"]) or len(obj["test_seeds"])!=len(hold["episodes"]):
            raise ValueError("Controller evaluation counts do not match seeds")
        evidence={"heldout_transitions":n,"one_step_position_rmse_m":rmse,
                  "mpc_mean_error_m":mm,"hold_mean_error_m":hm}
        passed=mm<hm
        reason="Pass means model-based MPC improves mean final error over hold on supplied paired seeds; not superiority to classical control."
    elif lab=="12":
        if obj.get("pretrained_reasoning_model") is not False:
            raise ValueError("Lab 12 must disclose it is not a pretrained reasoning model")
        episodes=obj["episodes"]
        if not isinstance(episodes,list) or not episodes:
            raise ValueError("Missing task episodes")
        successes=[]
        for ep in episodes:
            if ep.get("planner")!="handwritten_symbolic_rules_not_LLM":
                raise ValueError("Unknown planner type")
            done=_boolean(ep["task_success"],"task success")
            stages=ep["actual_stages"]
            if not isinstance(stages,list) or not stages:
                raise ValueError("Missing stage traces")
            if done and ([s["name"] for s in stages]!=["inspect","sort"] or not all(
                    s.get("completed") is True for s in stages)):
                raise ValueError("Claimed task success without verified ordered stages")
            successes.append(done)
        rate=sum(successes)/len(successes)
        stated=_rate(obj["success_rate"],"declared success rate")
        if abs(rate-stated)>1e-9:
            raise ValueError("Claimed success rate disagrees with episode outcomes")
        evidence={"task_episodes":len(episodes),"measured_success_rate":rate}
        passed=rate>=.5
        reason="Pass requires at least half of inspect-then-sort tasks to succeed with verified stages."
    elif lab=="13":
        d=obj["method_comparison"]
        reactive=d["reactive"];predictive=d["feedforward"]
        for name,value in (("reactive",reactive),("feedforward",predictive)):
            if value.get("grasping") is not False or value.get("marker_is_kinematic") is not True:
                raise ValueError(name+" must identify moving marker tracking, not grasping")
            _positive_int(value["steps"],name+" step count")
            if not isinstance(value.get("trajectory"),list) or len(value["trajectory"])!=value["steps"]:
                raise ValueError("Missing real-step trajectory")
        if reactive["steps"]!=predictive["steps"]:
            raise ValueError("Tracking trials have unequal step counts")
        er=_real(reactive["mean_tail_error_m"],"reactive tracking error",max_value=100)
        ep=_real(predictive["mean_tail_error_m"],"feed-forward tracking error",max_value=100)
        evidence={"reactive_mean_tail_error_m":er,"predictive_mean_tail_error_m":ep,
                  "paired_control_steps":reactive["steps"]}
        passed=True
        reason="Pass verifies comparable trajectories and finite errors; predictive tracking is NOT required to win."
    else:
        def check_case(key):
            case=obj[key]
            if not isinstance(case,dict):
                raise ValueError(key+" case is missing")
            final=case["final"]["object_xyz_m"]
            if not isinstance(final,list) or len(final)!=3:
                raise ValueError("Final physical pose missing")
            if any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>100 for v in final):
                raise ValueError("Final pose must contain three finite metre coordinates")
            x,y,z=map(float,final)
            return case,x,y,z
        nominal,x,y,z=check_case("nominal")
        nogrip,_,_,_=check_case("no_grip")
        nomove,_,_,_=check_case("no_transfer")
        for name,c in (("nominal",nominal),("no_grip",nogrip),("no_transfer",nomove)):
            _boolean(c["success"],name+" success")
            _boolean(c["grasp_verified"],name+" grasp")
            if c.get("object_kinematically_attached") is not False:
                raise ValueError("Free-object physics declaration missing")
            if not isinstance(c.get("stages"),list) or len(c["stages"])<1:
                raise ValueError("Measured stage records missing")
        if nominal["success"] and (not nominal["grasp_verified"] or
             abs(x-.22)>.055 or not .022<=z<=.044):
            raise ValueError("Nominal success claim conflicts with measured object pose")
        evidence={"nominal_success":nominal["success"],
                  "nominal_grasp_verified":nominal["grasp_verified"],
                  "final_destination_error_m":abs(x-.22),
                  "no_grip_success":nogrip["success"],
                  "no_transfer_success":nomove["success"]}
        passed=nominal["success"] and nominal["grasp_verified"] and not nogrip["success"] and not nomove["success"]
        reason="Pass requires measured nominal pickup and placement, with both negative controls failing."
    return {"lab":lab,"label":LABELS[lab],"status":"evidence_gate_met" if passed else "below_reference",
            "reason":reason,"evidence":evidence,"claim_scope":"educational_simulation_only",
            "result_authenticity_verified":False,
            "pretrained_foundation_model_verified":False}

def _canonical_digest(obj):
    encoded=json.dumps(obj,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()

def audit_records(records):
    if not isinstance(records,dict) or len(records)>20:
        raise ValueError("Expected a small map of lab result objects")
    results={}
    for lab in LABS:
        if lab not in records:
            results[lab]={"lab":lab,"label":LABELS[lab],"status":"missing",
                         "reason":"Run the experiment and supply the original JSON result.",
                         "command":COMMANDS[lab],"challenge":CHALLENGES[lab]}
            continue
        try:
            obj=records[lab]
            digest=_canonical_digest(obj)
            outcome=evaluate(lab,obj)
            outcome["content_sha256"]=digest
            outcome["command"]=COMMANDS[lab]
            outcome["challenge"]=CHALLENGES[lab]
            results[lab]=outcome
        except (ValueError,KeyError,TypeError,IndexError,OverflowError,AttributeError) as exc:
            results[lab]={"lab":lab,"label":LABELS[lab],"status":"invalid",
                         "reason":str(exc),"command":COMMANDS[lab],"challenge":CHALLENGES[lab]}
    counts={key:sum(v["status"]==key for v in results.values())
            for key in ("evidence_gate_met","below_reference","missing","invalid")}
    return {"schema":SCHEMA,"result_kind":"self_reported_benchmark_evidence",
            "checks":results,"counts":counts,"evidence_check_complete":counts["evidence_gate_met"]==len(LABS),
            "pretrained_vla_verified":False,"world_action_foundation_model_verified":False,
            "real_robot_verified":False,
            "notice":"File hashes detect content changes, not authenticity. These gates inspect self-supplied simulation JSON; they do not verify source execution, safety, model performance or course mastery."}

def audit_directory(folder):
    root=Path(folder)
    records={}
    for lab in LABS:
        file=root/f"lab{lab}.json"
        if not file.is_file():
            continue
        try:
            if file.stat().st_size>LIMIT_BYTES:
                records[lab]={"error":"file_too_large"}
            else:
                records[lab]=json.loads(file.read_text(encoding="utf-8"),
                    parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
        except (OSError,UnicodeError,ValueError) as exc:
            records[lab]={"error":type(exc).__name__}
    return audit_records(records)

def main():
    parser=argparse.ArgumentParser(description="Robot Skill Passport: self-supplied benchmark evidence checks (no simulator required)")
    parser.add_argument("--results-dir",type=Path,default=Path("results"))
    parser.add_argument("--out",type=Path,default=Path("results/skill_passport.json"))
    parser.add_argument("--strict",action="store_true",help="Nonzero exit if any evidence gate is missing or below threshold")
    args=parser.parse_args()
    report=audit_directory(args.results_dir)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf8")
    print(json.dumps({"counts":report["counts"],"evidence_check_complete":report["evidence_check_complete"],
                      "out":str(args.out),"notice":report["notice"]},indent=2))
    if args.strict and not report["evidence_check_complete"]:
        raise SystemExit(1)
if __name__=="__main__":
    main()
