"""Exercise evidence gates and rejection controls without needing MuJoCo."""
import json
from pathlib import Path
import pytest
from physical_ai_lab.skill_passport import audit_records,audit_directory,evaluate,SCHEMA

def lab07(q=.9,r=.2):
    return {"paired_baselines":{"q_learning":{"success_rate":q},
                                "untrained_random":{"success_rate":r}}}

def lab11():
    return {"world_action_foundation_model":False,"heldout_prediction":{"n":20,"position_rmse_m":.003},
            "paired_controllers":{"mpc":{"mean_final_error_m":.012,"success_rate":.8,
                                         "episodes":[{"success":True}]},
                                  "hold":{"mean_final_error_m":.15,"success_rate":0,
                                          "episodes":[{"success":False}]}},
            "test_seeds":[99]}

def lab12():
    return {"pretrained_reasoning_model":False,"success_rate":1.,
            "episodes":[{"planner":"handwritten_symbolic_rules_not_LLM","task_success":True,
                         "actual_stages":[{"name":"inspect","completed":True},
                                          {"name":"sort","completed":True}]}]}

def lab13():
    v={"marker_is_kinematic":True,"grasping":False,"steps":2,"trajectory":[{"t":0},{"t":1}]}
    return {"method_comparison":{"reactive":{**v,"mean_tail_error_m":.012},
                                 "feedforward":{**v,"mean_tail_error_m":.018}}}

def lab14():
    def case(success,grasp,x):
        return {"success":success,"grasp_verified":grasp,"object_kinematically_attached":False,
                "final":{"object_xyz_m":[x,0,.029]},"stages":[{"stage":"approach"}]}
    return {"nominal":case(True,True,.22),"no_grip":case(False,False,0),
            "no_transfer":case(False,True,0)}

def all_samples():
    return {"07":lab07(),"11":lab11(),"12":lab12(),"13":lab13(),"14":lab14()}

def test_valid_self_reported_gates_are_not_model_certifications():
    report=audit_records(all_samples())
    assert report["schema"]==SCHEMA
    assert report["evidence_check_complete"] is True
    assert report["counts"]["evidence_gate_met"]==5
    assert report["real_robot_verified"] is False
    assert report["pretrained_vla_verified"] is False
    assert report["checks"]["14"]["content_sha256"]

def test_missing_invalid_and_negative_controls_never_earn_pass():
    empty=audit_records({})
    assert empty["counts"]["missing"]==5
    bad=all_samples()
    bad["07"]=lab07(.3,.2)
    bad["14"]["no_grip"]["success"]=True
    bad["12"]["episodes"][0]["actual_stages"][1]["completed"]=False
    bad["13"]["method_comparison"]["reactive"]["trajectory"]=[]
    summary=audit_records(bad)
    assert summary["counts"]["evidence_gate_met"]==1
    assert summary["checks"]["07"]["status"]=="below_reference"
    assert summary["checks"]["12"]["status"]=="invalid"
    assert summary["checks"]["13"]["status"]=="invalid"
    assert summary["checks"]["14"]["status"]=="below_reference"

def test_false_foundation_model_claim_is_rejected():
    sample=lab11()
    sample["world_action_foundation_model"]=True
    with pytest.raises(ValueError):
        evaluate("11",sample)

def test_forged_placement_pose_is_rejected():
    sample=lab14()
    sample["nominal"]["final"]["object_xyz_m"][0]=.55
    with pytest.raises(ValueError):
        evaluate("14",sample)

def test_directory_requires_actual_files_and_handles_invalid_json(tmp_path):
    samples=all_samples()
    for lab,obj in samples.items():
        (tmp_path/f"lab{lab}.json").write_text(json.dumps(obj))
    assert audit_directory(tmp_path)["evidence_check_complete"]
    (tmp_path/"lab12.json").write_text("{bad json")
    report=audit_directory(tmp_path)
    assert report["checks"]["12"]["status"]=="invalid"
    assert not report["evidence_check_complete"]

def test_finite_numbers_and_rejected_categories():
    bad=all_samples();bad["07"]["paired_baselines"]["q_learning"]["success_rate"]=float("nan")
    assert audit_records(bad)["checks"]["07"]["status"]=="invalid"
    with pytest.raises(ValueError):
        evaluate("99",{})
