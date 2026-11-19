import pytest
from physical_ai_lab.task_reasoning import task_plan, PlanningError

def test_goal_decomposition_checks_precendence():
    plan=task_plan("inspect_then_sort")
    assert [x["stage"] for x in plan["proposed_steps"]]==["inspect","sort"]
    assert plan["expected_final_facts"]=={"inspected":True,"sorted":True}
    assert plan["planner"]=="handwritten_symbolic_rules_not_LLM"

def test_sorting_without_inspection_is_rejected_before_simulation():
    with pytest.raises(PlanningError,match="Missing precondition"):
        task_plan("sort_only")
    plan=task_plan("sort_only",{"inspected":True,"sorted":False})
    assert plan["proposed_steps"][0]["stage"]=="sort"

def test_invalid_tasks_and_facts_are_rejected():
    for task in ("", "go anywhere", "__import__('os')"):
        with pytest.raises(PlanningError):task_plan(task)
    with pytest.raises(PlanningError):
        task_plan("inspect_only",{"inspected":1,"sorted":False})
