"""Lab 12: transparent symbolic task planner with real MuJoCo execution.

The task reasoning is authored rules, not an LLM, G0.5 or Fast-ThinkAct.
It exposes preconditions/postconditions and does not allow unsupported tasks.
"""
from __future__ import annotations
from .reinforcement import RailReach, MAX_DECISIONS

TASKS={
    "inspect_then_sort":("inspect","sort"),
    "inspect_only":("inspect",),
    "sort_only":("sort",),
}
STATIONS={"inspect":-0.18,"sort":0.18}
PRECONDITIONS={"inspect":(),"sort":("inspected",)}
POSTCONDITIONS={"inspect":"inspected","sort":"sorted"}

class PlanningError(ValueError):
    pass

def task_plan(task:str,facts:dict|None=None)->dict:
    if not isinstance(task,str) or task not in TASKS:
        raise PlanningError("Unsupported task. Choose inspect_then_sort, inspect_only or sort_only")
    if facts is None:facts={"inspected":False,"sorted":False}
    if not isinstance(facts,dict) or set(facts)!={"inspected","sorted"} or any(type(v) is not bool for v in facts.values()):
        raise PlanningError("Invalid initial state predicates")
    simulated=dict(facts);steps=[]
    for name in TASKS[task]:
        needs=PRECONDITIONS[name]
        missing=[p for p in needs if not simulated[p]]
        if missing:
            raise PlanningError("Missing precondition for "+name+": "+",".join(missing))
        steps.append({"stage":name,"target_m":STATIONS[name],
                      "preconditions":list(needs),"postcondition":POSTCONDITIONS[name]})
        simulated[POSTCONDITIONS[name]]=True
    return {"task":task,"initial_facts":facts,"proposed_steps":steps,
            "expected_final_facts":simulated,"planner":"handwritten_symbolic_rules_not_LLM"}

def run_task(task:str="inspect_then_sort",seed:int=42,initial_facts:dict|None=None)->dict:
    if type(seed) is not int or not 0<=seed<=100000:
        raise PlanningError("Invalid seed")
    # Compile and validate the whole symbolic plan BEFORE moving the robot.
    plan=task_plan(task,initial_facts)
    env=RailReach()
    env.reset(seed=seed)
    facts=dict(plan["initial_facts"])
    stages=[]
    for stage in plan["proposed_steps"]:
        if any(not facts[p] for p in stage["preconditions"]):
            raise PlanningError("Runtime precondition changed; refuse to execute")
        # Switching the *goal* does not reset underlying robot position/velocity.
        env.target_m=stage["target_m"]
        env.steps=0
        env.on_target_count=0
        env.done=False
        env.success=False
        trace=[]
        state=env.snapshot()
        for _ in range(MAX_DECISIONS):
            # Explicit, constrained low-level baseline; not a generated action.
            action=0 if abs(state["error_m"])<.028 else (1 if state["error_m"]>0 else -1)
            state,_,done=env.step(action)
            trace.append({"time_s":state["time_s"],"action":action,
                          "position_m":state["position_m"],"target_m":state["target_m"],
                          "error_m":state["error_m"]})
            if done:break
        completed=bool(state["success"])
        if completed:facts[stage["postcondition"]]=True
        stages.append({"name":stage["stage"],"completed":completed,
                       "final_error_m":abs(float(state["error_m"])),
                       "actions":len(trace),"trace":trace})
        if not completed:break
    return {"task":task,"planner":plan["planner"],"seed":seed,"plan":plan,
            "actual_stages":stages,"verified_facts":facts,
            "task_success":len(stages)==len(plan["proposed_steps"]) and all(s["completed"] for s in stages),
            "reasoning_foundation_model":False,
            "interpretation":"Predicates are set only after measured MuJoCo task outcomes."}

def benchmark(seed:int=42,count:int=5)->dict:
    if type(count) is not int or not 1<=count<=25:
        raise ValueError("Count must be 1..25")
    episodes=[run_task(seed=seed+i) for i in range(count)]
    return {"lab":"12","task":"inspect_then_sort","episodes":episodes,
            "success_rate":sum(int(r["task_success"]) for r in episodes)/count,
            "explicit_preconditions":True,"pretrained_reasoning_model":False}
