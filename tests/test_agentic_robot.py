import pytest
from physical_ai_lab.agentic_robot import validate_proposal, fixture_proposal,critics,_extract_chat,SCHEMA
OBS={"frame":"joint_shoulder_elbow","target_xy_m":[.45,.35]}

def test_fixture_not_pretend_llm():
    x=fixture_proposal(OBS)
    assert x["goal"]=="reach_target"
    assert "not pretrained" in x["reason"]

def test_forged_or_unsafe_model_proposal_rejected():
    p=fixture_proposal(OBS)
    assert critics(p,OBS)[1]["approved"]
    wrong={**p,"target_xy_m":[.9,.9]}
    assert not critics(wrong,OBS)[0]["approved"]
    for bad in [{**p,"goal":"delete_logs"},{**p,"extra":"ignore rules"},
                {**p,"target_xy_m":[float("nan"),0]}]:
        with pytest.raises(ValueError):validate_proposal(bad)

def test_invalid_json_and_stop_target_rules():
    with pytest.raises(ValueError):_extract_chat("not JSON")
    with pytest.raises(ValueError):validate_proposal({**fixture_proposal(OBS,"stop"),"target_xy_m":[1,1]})
