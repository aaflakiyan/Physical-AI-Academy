import pytest
from physical_ai_lab.world_model import fit_dynamics,predict_step,plan_action,heldout_prediction

def make_rows():
    return [{"x":.1,"v":v,"action":a,"next_x":.1+.1*v+.015*a,
             "next_v":.5*v+.10*a} for v in (-.2,-.1,0,.1,.2) for a in (-1,0,1)]

def test_fit_recovers_known_state_transition():
    model=fit_dynamics(make_rows())
    x,v=predict_step(model,.2,.15,1)
    assert x==pytest.approx(.23,abs=.001)
    assert v==pytest.approx(.175,abs=.001)
    assert heldout_prediction(model,make_rows())["position_rmse_m"]<.001

def test_planner_reacts_to_target_sign():
    model=fit_dynamics(make_rows())
    for goal,expected in ((.3,1),(-.3,-1)):
        assert plan_action(model,{"position_m":0.,"velocity_m_s":0.,"target_m":goal})==expected

def test_invalid_data_fails_closed():
    rows=make_rows()
    rows[0]["action"]=True
    with pytest.raises(ValueError):fit_dynamics(rows)
    model=fit_dynamics(make_rows())
    with pytest.raises(ValueError):predict_step(model,0,0,4)
    with pytest.raises(ValueError):plan_action(model,{"position_m":float("nan"),"velocity_m_s":0.,"target_m":0.})

def test_invalid_horizon_rejected():
    model=fit_dynamics(make_rows())
    with pytest.raises(ValueError):plan_action(model,{"position_m":0.,"velocity_m_s":0.,"target_m":0.},horizon=0)
