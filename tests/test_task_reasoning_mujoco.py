import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.task_reasoning import run_task, benchmark

def test_measured_mujoco_two_stage_symbolic_plan():
    result=run_task("inspect_then_sort",seed=42)
    assert [s["name"] for s in result["actual_stages"]]==["inspect","sort"]
    assert result["task_success"] is True
    assert result["verified_facts"]=={"inspected":True,"sorted":True}
    assert result["reasoning_foundation_model"] is False

def test_reasoning_benchmark_on_separate_starts():
    outcome=benchmark(seed=51,count=3)
    assert 0<=outcome["success_rate"]<=1
    assert outcome["success_rate"]>=.5
