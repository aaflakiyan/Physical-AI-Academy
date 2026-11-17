import json
import pytest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from physical_ai_lab.learned_adapter import (
    CompatibilityError,check_manifest,expected_manifest,predict,policy_server,benchmark
)
from physical_ai_lab.reinforcement import QPolicy,error_bin,ACTION_INCREMENT_M
from physical_ai_lab.vla_bridge import validate_chunk,ContractError

def obs():
    return dict(schema='physical-ai-academy.action.v1',robot='mujoco_rail_v1',frame='rail_base',
                instruction='Move to target',time_s=1.0,position_m=0.02,
                velocity_m_s=0.0,target_m=0.22,control_period_s=0.028)

def model():
    p=QPolicy()
    p.q[error_bin(.2),2]=3
    return p

def test_rejects_wrong_embodiment():
    assert check_manifest(expected_manifest()) == expected_manifest()
    for field,value in [('robot','so101'),('action_dim',7),('action_unit','rad'),('frame','camera'),('action_dim',True)]:
        x=expected_manifest(); x[field]=value
        with pytest.raises(CompatibilityError):check_manifest(x)

def test_learned_policy_through_http():
    o=obs()
    with policy_server(model()) as endpoint:
        req=Request(endpoint,data=json.dumps(o).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=3) as result:cmd=json.load(result)
        assert validate_chunk(cmd,o)==(1,)
        assert cmd['actions']==[ACTION_INCREMENT_M]

@pytest.mark.parametrize('changes',[{'frame':'camera'},{'time_s':-1},{'target_m':float('nan')},{'control_period_s':0},{'position_m':False}])
def test_bad_observation_is_rejected(changes):
    with pytest.raises(ContractError):
        predict(model(),{**obs(),**changes})

def test_real_mujoco_training_and_gateway():
    pytest.importorskip('mujoco')
    _,result=benchmark(seed=42,episodes=4,training_episodes=800)
    assert result['pretrained_vla_verified'] is False
    assert result['success_rate'] >= .75
