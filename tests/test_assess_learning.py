"""Learn from actual experiment JSON without mistaking simulation for pretrained success."""
import json
from physical_ai_lab.assess_learning import assess_result,assess_directory
def test_separate_q_learning_from_model_claim():
    obj={"paired_baselines":{"q_learning":{"success_rate":0.9},"untrained_random":{"success_rate":0.2}}}
    assert assess_result("07",obj)["status"]=="reference_met"
    obj["paired_baselines"]["q_learning"]["success_rate"]=0.3
    assert assess_result("07",obj)["status"]=="below_reference"
def test_09_never_becomes_pretrained():
    obj={"pretrained_vla_verified":False,"success_rate":1.0,"episodes":8}
    assert assess_result("09",obj)["pretrained_vla_verified"] is False
def test_10_requires_measured_reference_success():
    obj={"is_vla":False,"success":True,"final_error_m":0.024}
    assert assess_result("10",obj)["status"]=="reference_met"
    obj["final_error_m"]=0.026
    assert assess_result("10",obj)["status"]=="below_reference"
def test_missing_and_malformed_files_are_not_false_success(tmp_path):
    report=assess_directory(tmp_path)
    assert not report["all_reference_gates_met"]
    assert all(v["status"]=="not_run" for v in report["labs"].values())
    (tmp_path/"lab07.json").write_text("{unparseable}")
    assert assess_directory(tmp_path)["labs"]["07"]["status"]=="invalid"
def test_complete_recorded_reference_set(tmp_path):
    samples={
      "lab07":{"paired_baselines":{"q_learning":{"success_rate":0.8},"untrained_random":{"success_rate":0.1}}},
      "lab09":{"pretrained_vla_verified":False,"success_rate":0.8,"episodes":8},
      "lab10":{"is_vla":False,"success":True,"final_error_m":0.024},
    }
    for name,obj in samples.items():(tmp_path/f"{name}.json").write_text(json.dumps(obj))
    result=assess_directory(tmp_path)
    assert result["all_reference_gates_met"]
    assert result["pretrained_vla_evaluated"] is False
