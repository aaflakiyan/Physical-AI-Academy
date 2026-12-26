"""Lab 13: agentic robot task planning with hard action gates.

A planner proposes; a critic checks; a safety agent authorises; MuJoCo executes.
The default planner is a transparent fixture, NOT an LLM or VLM.
Optional compatible chat-completions providers use an explicit external endpoint.
No model output is directly converted to unrestricted robot actuator commands.
"""
from __future__ import annotations
import json
import math
import os
import urllib.request
from .embodiment import CameraReaching, reference_controller

SCHEMA="academy.agent_proposal.v1"
ALLOWED_GOALS={"reach_target","inspect_target","stop"}
MAX_TEXT=3000

def validate_proposal(raw):
    if not isinstance(raw,dict) or set(raw)!={"schema","goal","reason","target_xy_m"}:
        raise ValueError("Proposal must have exactly schema, goal, reason and target_xy_m")
    if raw["schema"]!=SCHEMA or raw["goal"] not in ALLOWED_GOALS:
        raise ValueError("Unsupported proposal")
    reason=raw["reason"]
    if not isinstance(reason,str) or not 1<=len(reason)<=320:
        raise ValueError("Reason must be a short string")
    target=raw["target_xy_m"]
    if raw["goal"]=="stop":
        if target is not None:raise ValueError("Stop cannot have a target")
    elif not isinstance(target,list) or len(target)!=2 or any(
        type(v) not in (int,float) or not math.isfinite(v) for v in target
    ):
        raise ValueError("Invalid target coordinates")
    return raw

def fixture_proposal(observation,goal="reach_target"):
    if goal not in ALLOWED_GOALS:raise ValueError("Unsupported task")
    return {"schema":SCHEMA,"goal":goal,"reason":"Deterministic teaching baseline; not pretrained inference",
            "target_xy_m":None if goal=="stop" else list(observation["target_xy_m"])}

def critics(proposal,observation,*,requested_goal=None):
    """Separate critic and deterministic safety decision with explicit evidence."""
    p=validate_proposal(proposal)
    expected=observation["target_xy_m"]
    mismatch=(p["goal"]!="stop" and math.dist(p["target_xy_m"],expected)>.02)
    goal_matches=requested_goal is None or p["goal"]==requested_goal
    frame_ok=observation.get("frame")=="joint_shoulder_elbow"
    critic={"agent":"goal_critic","approved":not mismatch and goal_matches,
            "reason":"Target matches measured simulator task" if not mismatch and goal_matches else "Goal or target not grounded in requested task"}
    safety={"agent":"safety_gate","approved":bool(frame_ok and not mismatch and goal_matches and p["goal"] in ALLOWED_GOALS),
            "reason":"Allowed instruction and grounded target" if frame_ok and not mismatch and goal_matches else "Unverified frame/goal/target"}
    return critic,safety

def _extract_chat(content):
    if not isinstance(content,str) or len(content)>MAX_TEXT:
        raise ValueError("Model content too long or invalid")
    return validate_proposal(json.loads(content))

def external_proposal(observation,*,endpoint,model,api_key=None,image_data_url=None,goal="reach_target"):
    """Opt-in OpenAI-compatible POST; provider capabilities and weights must be tested separately."""
    if not isinstance(endpoint,str) or not endpoint.startswith(("http://127.0.0.1:","http://localhost:","https://")):
        raise ValueError("Use localhost or explicit HTTPS for external models")
    if not isinstance(model,str) or not model.strip() or len(model)>200:
        raise ValueError("Model identifier required")
    if goal not in ALLOWED_GOALS:raise ValueError("Unsupported goal")
    if image_data_url is not None and (not isinstance(image_data_url,str) or
         not image_data_url.startswith("data:image/") or len(image_data_url)>2_000_000):
        raise ValueError("Invalid image payload")
    text=("Return only a JSON object containing EXACTLY keys: schema, goal, reason, target_xy_m. "
          "schema must be academy.agent_proposal.v1. goal must be reach_target, inspect_target or stop. "
          "reason length <=320. target_xy_m must be a two-element list in metres from the supplied task, "
          "or null for stop. No motor commands or novel action types. "
          f"Requested goal: {goal}. Grounded target in metres: {observation['target_xy_m']}.")
    content=[{"type":"text","text":text}]
    if image_data_url:content.append({"type":"image_url","image_url":{"url":image_data_url}})
    payload={"model":model,"temperature":0,"max_tokens":350,
             "messages":[{"role":"user","content":content}]}
    data=json.dumps(payload).encode("utf-8")
    headers={"Content-Type":"application/json"}
    if api_key:headers["Authorization"]="Bearer "+api_key
    req=urllib.request.Request(endpoint,data=data,headers=headers,method="POST")
    with urllib.request.urlopen(req,timeout=35) as response:
        body=response.read(200_001)
    if len(body)>200_000:raise ValueError("Provider response too large")
    result=json.loads(body)
    return _extract_chat(result["choices"][0]["message"]["content"])

def run_episode(*,goal="reach_target",source="fixture",endpoint=None,model=None,
                image_data_url=None,proposal_override=None,steps=120):
    if type(steps) is not int or not 1<=steps<=250:raise ValueError("steps outside 1..250")
    if goal not in ALLOWED_GOALS:raise ValueError("Unsupported requested task")
    env=CameraReaching(render=False)
    try:
        state=env.reset()
        if proposal_override is not None:proposal=validate_proposal(proposal_override);provider="supplied_proposal"
        elif source=="fixture":proposal=fixture_proposal(state,goal);provider="deterministic_fixture"
        elif source=="external":
            proposal=external_proposal(state,endpoint=endpoint,model=model,
                                       api_key=os.environ.get("ACADEMY_MODEL_API_KEY"),
                                       image_data_url=image_data_url,goal=goal)
            provider="external_chat_completions"
        else:raise ValueError("Unknown proposal provider")
        critic,safety=critics(proposal,state,requested_goal=goal)
        decision=critic["approved"] and safety["approved"]
        trace=[]
        if decision and proposal["goal"]!="stop":
            for _ in range(steps):
                action=reference_controller(state)
                state=env.step(action)
                trace.append({"time_s":state["time_s"],"error_m":state["error_m"],
                              "joint_positions_rad":state["q_rad"],
                              "action_schema":action["schema"]})
                if state["error_m"]<.025:break
        return {"lab":"13","task":goal,"proposal":proposal,"proposal_source":provider,"model_identifier":model if source=="external" else None,
                "external_image_supplied":bool(image_data_url) if source=="external" else False,
                "foundation_model_inference_verified":False,
                "agents":[{"agent":"task_planner","source":provider},critic,safety,
                          {"agent":"MuJoCo_executor","executed":bool(trace)}],
                "execution_authorised":decision,"simulator":"MuJoCo_two_joint_arm",
                "success":bool(trace and state["error_m"]<.025) if goal!="stop" else bool(decision),
                "trace":trace,"final_error_m":state["error_m"],
                "note":"External inference is used only if source=external, with actual configured model endpoint; ground truth still supplies the reference task."}
    finally:env.close()
