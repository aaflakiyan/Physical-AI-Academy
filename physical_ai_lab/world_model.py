"""Lab 11: fitted numerical state dynamics and receding-horizon control.

Not a video/world-action foundation model. Uses real MuJoCo carriage transitions.
"""
from __future__ import annotations
from itertools import product
from pathlib import Path
import json
import math
import numpy as np
from .reinforcement import RailReach, ACTION_VALUES, MAX_DECISIONS

SCHEMA="academy.world_model.v1"

def fit_dynamics(samples, ridge=1e-6):
    if not isinstance(samples,list) or len(samples)<12:
        raise ValueError("Need at least 12 transitions")
    if type(ridge) not in (float,int) or not math.isfinite(ridge) or not 0<=ridge<=1:
        raise ValueError("Invalid ridge")
    X=[];Y=[]
    for s in samples:
        if not isinstance(s,dict) or set(s)!={"x","v","action","next_x","next_v"}:
            raise ValueError("Transition schema invalid")
        if type(s["action"]) is not int or s["action"] not in ACTION_VALUES:
            raise ValueError("Invalid action")
        values=[s[k] for k in ("x","v","next_x","next_v")]
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in values):
            raise ValueError("Nonfinite transition")
        x,v,nx,nv=map(float,values)
        X.append([v,float(s["action"]),1.])
        Y.append([nx-x,nv])
    X=np.asarray(X);Y=np.asarray(Y)
    coeff=np.linalg.solve(X.T@X+ridge*np.eye(3),X.T@Y)
    if not np.isfinite(coeff).all():raise ValueError("Nonfinite fit")
    error=X@coeff-Y
    return {"schema":SCHEMA,"features":["velocity_m_s","action_code","bias"],
            "outputs":["delta_position_m","next_velocity_m_s"],"coefficients":coeff.tolist(),
            "training_samples":len(samples),
            "train_position_rmse_m":float(np.sqrt(np.mean(error[:,0]**2))),
            "model_kind":"linear_dynamics_not_video_world_action_model"}

def _coeff(model):
    if not isinstance(model,dict) or model.get("schema")!=SCHEMA:
        raise ValueError("Wrong model schema")
    coeff=np.asarray(model.get("coefficients"),dtype=float)
    if coeff.shape!=(3,2) or not np.isfinite(coeff).all():
        raise ValueError("Invalid coefficients")
    return coeff

def predict_step(model,x,v,action):
    if type(action) is not int or action not in ACTION_VALUES:
        raise ValueError("Invalid action")
    if any(type(z) not in (int,float) or not math.isfinite(z) for z in (x,v)):
        raise ValueError("Invalid state")
    delta,nv=np.asarray([v,action,1.])@_coeff(model)
    return float(x+delta),float(nv)

def plan_action(model,state,horizon=3):
    if type(horizon) is not int or not 1<=horizon<=5:
        raise ValueError("Horizon must be 1..5")
    x,v,target=map(float,(state["position_m"],state["velocity_m_s"],state["target_m"]))
    if not np.isfinite([x,v,target]).all() or abs(target)>.35:
        raise ValueError("Invalid observation")
    coeff=_coeff(model)
    best=None
    for acts in product(ACTION_VALUES,repeat=horizon):
        px,pv=x,v
        cost=0.
        for a in acts:
            dx,nv=np.asarray([pv,a,1.])@coeff
            px,pv=px+dx,nv
            cost+=(target-px)**2+.004*pv**2+.00004*abs(a)
            if abs(px)>.34:cost+=10.
        rank=(float(cost),sum(abs(a) for a in acts),abs(acts[0]),acts)
        if best is None or rank<best[0]:
            best=(rank,acts[0])
    return int(best[1])

def collect_transitions(episodes=65,decisions=22,seed=42):
    if type(episodes) is not int or not 3<=episodes<=500 or type(decisions) is not int or not 3<=decisions<=36:
        raise ValueError("Invalid collection dimensions")
    if type(seed) is not int or seed<0:raise ValueError("Invalid seed")
    env=RailReach()
    rng=np.random.default_rng(seed)
    rows=[]
    for episode in range(episodes):
        s=env.reset(seed=seed*100003+episode)
        for _ in range(decisions):
            a=int(ACTION_VALUES[int(rng.integers(3))])
            after,_,done=env.step(a)
            rows.append({"x":s["position_m"],"v":s["velocity_m_s"],"action":a,
                         "next_x":after["position_m"],"next_v":after["velocity_m_s"]})
            s=after
            if done:break
    return rows

def heldout_prediction(model,rows):
    if not rows:raise ValueError("No heldout transitions")
    errors=[]
    for row in rows:
        x,v=predict_step(model,row["x"],row["v"],row["action"])
        errors.append((x-row["next_x"],v-row["next_v"]))
    e=np.asarray(errors)
    return {"n":len(rows),"position_rmse_m":float(np.sqrt(np.mean(e[:,0]**2))),
            "velocity_rmse_m_s":float(np.sqrt(np.mean(e[:,1]**2)))}

def evaluate_controller(model,method,seeds,horizon):
    env=RailReach()
    runs=[]
    for seed in seeds:
        s=env.reset(seed=seed)
        for _ in range(MAX_DECISIONS):
            if method=="mpc":
                a=plan_action(model,s,horizon)
            elif method=="proportional":
                a=0 if abs(s["error_m"])<.028 else (1 if s["error_m"]>0 else -1)
            elif method=="hold":
                a=0
            else:raise ValueError("Unknown method")
            s,_,done=env.step(a)
            if done:break
        runs.append({"seed":seed,"success":bool(s["success"]),
                     "final_error_m":abs(float(s["error_m"])),"steps":s["decision_steps"]})
    return {"success_rate":sum(int(r["success"]) for r in runs)/len(runs),
            "mean_final_error_m":float(np.mean([r["final_error_m"] for r in runs])),
            "episodes":runs}

def benchmark(seed=42,episodes=12,train_episodes=65,horizon=3):
    if type(seed) is not int or not 0<=seed<=100000:
        raise ValueError("Invalid seed")
    if type(episodes) is not int or not 1<=episodes<=100:
        raise ValueError("Invalid test episode count")
    if type(horizon) is not int or not 1<=horizon<=5:
        raise ValueError("Invalid horizon")
    training=collect_transitions(episodes=train_episodes,seed=seed)
    fitted=fit_dynamics(training)
    holdout=collect_transitions(episodes=6,decisions=12,seed=seed+1_000_000)
    test_seeds=[10_000_000+seed*100003+i for i in range(episodes)]
    compare={k:evaluate_controller(fitted,k,test_seeds,horizon)
             for k in ("mpc","proportional","hold")}
    return {"lab":"11","fitted_model":fitted,"heldout_prediction":heldout_prediction(fitted,holdout),
            "paired_controllers":compare,"test_seeds":test_seeds,
            "world_action_foundation_model":False,"reasoning_model":False,
            "limitation":"Privileged 1D simulator state, not image/video or language-conditioned world-action modeling."}
