"""Lab 08 numerical/contract and API tests: no MuJoCo required."""
import math
from copy import deepcopy
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from physical_ai_lab.app import app
from physical_ai_lab.vla_bridge import (
    ContractError, action_chunk, execute, hold_policy, local_http_policy,
    observation, reference_policy, validate_chunk, ACTION_INCREMENT_M,
)


def obs():
    return observation(dict(time_s=0.0, position_m=-0.2, velocity_m_s=0.0, target_m=0.2), control_period_s=0.07)


def valid():
    return reference_policy(obs())


def test_valid_reference_and_hold():
    assert validate_chunk(valid(), obs()) == (1,)
    assert validate_chunk(hold_policy(obs()), obs()) == (0,)
    assert validate_chunk(action_chunk(obs(), [-ACTION_INCREMENT_M, 0.0], provider='fixture'), obs()) == (-1, 0)


@pytest.mark.parametrize('key,value,term', [
    ('unit', 'mm', 'unit'), ('frame', 'world', 'frame'), ('robot', 'arm_6dof', 'robot'),
    ('action_kind', 'torque', 'action_kind'), ('based_on_time_s', 0.1, 'stale'),
    ('control_period_s', 0.01, 'control-period'), ('schema', 'v0', 'schema'),
])
def test_metadata_fail_closed(key, value, term):
    bad = valid()
    bad[key] = value
    with pytest.raises(ContractError, match=term):
        validate_chunk(bad, obs())


@pytest.mark.parametrize('values', [[0.01], [0.045 * 10], [float('nan')],
                                     [float('inf')], [True], [], [0.0] * 5,
                                     ['0.045'], [None]])
def test_invalid_actions(values):
    with pytest.raises(ContractError):
        validate_chunk(action_chunk(obs(), values, provider='external'), obs())


def test_extra_fields_fail_closed():
    p = valid()
    p['ignore_safety'] = True
    with pytest.raises(ContractError, match='extra keys'):
        validate_chunk(p, obs())


def test_observation_requires_finite_and_explicit_units():
    o = dict(time_s=0, position_m=0, velocity_m_s=0, target_m=0)
    with pytest.raises(ContractError):
        observation(dict(o, velocity_m_s=math.nan), control_period_s=0.07)
    with pytest.raises(ContractError):
        observation(o, control_period_s=0.07, instruction='')


def test_dont_accept_non_loopback_endpoints():
    for url in ['http://example.com/predict', 'https://127.0.0.1:8765/predict',
                'http://127.0.0.1:8765/else', 'http://localhost@evil.com:8765/predict']:
        with pytest.raises(ValueError, match='loopback only'):
            local_http_policy(obs(), url)


class FakeRail:
    def __init__(self):
        self.done = False
        self.model = SimpleNamespace(opt=SimpleNamespace(timestep=0.005))
        self.state = dict(time_s=0., position_m=-0.2, velocity_m_s=0., target_m=0.2,
                          error_m=0.4, success=False, decision_steps=0)
    def snapshot(self):
        return dict(self.state)
    def step(self, act):
        self.state['position_m'] += act * ACTION_INCREMENT_M
        self.state['time_s'] += 0.07
        self.state['decision_steps'] += 1
        self.state['error_m'] = self.state['target_m'] - self.state['position_m']
        return self.snapshot(), -abs(self.state['error_m']), False


def test_execute_uses_fresh_simulator_state():
    env = FakeRail()
    o = observation(env.snapshot(), control_period_s=0.07)
    result = execute(env, o, action_chunk(o, [0.045, 0.045], provider='example'))
    assert result['accepted'] and result['executed'] == 2
    assert result['state']['position_m'] == pytest.approx(-0.11)
    with pytest.raises(ContractError, match='current MuJoCo state'):
        execute(env, o, valid())


def test_api_contract_preview_and_input_validation():
    client = TestClient(app)
    good = client.post('/api/lab08/validate', json={'candidate':valid()})
    assert good.status_code == 200 and good.json()['accepted']
    assert good.json()['simulation_executed'] is False
    bad = valid(); bad['unit'] = 'cm'
    rejected = client.post('/api/lab08/validate', json={'candidate':bad})
    assert rejected.status_code == 200 and not rejected.json()['accepted']
    invalid = client.post('/api/lab08/demo', json={'mode':'external', 'seed':42})
    assert invalid.status_code == 422
    assert client.get('/lab08').status_code == 200


def test_chunk_api_rejects_invalid_horizons():
    client = TestClient(app)
    for horizon in (0, 5, True, 1.5):
        assert client.post('/api/lab08/chunks', json={'horizon': horizon}).status_code == 422


def test_chunk_physics_paired_reset_and_budget():
    pytest.importorskip('mujoco')
    from physical_ai_lab.vla_bridge import chunk_experiment
    result = chunk_experiment(horizon=4, steps=8)
    runs = result['runs']
    assert result['trained_vla'] is False
    assert runs['feedback']['initial'] == runs['chunked']['initial'] == runs['hold']['initial']
    for run in runs.values():
        assert 0 < run['executed_decisions'] <= 8
        assert run['executed_decisions'] == len(run['trace'])
        assert run['policy_calls'] <= run['executed_decisions']
        assert all(row['time_s'] > row['prediction_time_s'] for row in run['trace'])
    assert runs['feedback']['policy_calls'] == runs['feedback']['executed_decisions']
    assert runs['chunked']['policy_calls'] < runs['chunked']['executed_decisions']
    assert all(row['action'] == 0 for row in runs['hold']['trace'])
