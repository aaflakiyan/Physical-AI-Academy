"""Lab 09: trained Q-learning policy served through the validated Lab 08 gateway.

Not a pretrained VLA. The 1-DOF MuJoCo carriage is the sole supported embodiment.
"""
from __future__ import annotations
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
from threading import Thread
from time import perf_counter_ns

from .reinforcement import QPolicy, RailReach, train, ACTION_INCREMENT_M, MAX_DECISIONS
from .vla_bridge import (
    SCHEMA, ROBOT, FRAME, ACTION_KIND, UNIT, ContractError, action_chunk,
    observation, validate_chunk, control_period, execute, local_http_policy,
    hold_policy, reference_policy,
)

class CompatibilityError(ValueError):
    pass

def expected_manifest():
    return dict(schema=SCHEMA, robot=ROBOT, frame=FRAME, action_kind=ACTION_KIND,
                action_unit=UNIT, observation='target_minus_position_m',
                action_dim=1, policy_kind='tabular_q_learning')

def check_manifest(manifest):
    expected=expected_manifest()
    if not isinstance(manifest, dict) or set(manifest)!=set(expected) or any(
        type(manifest[k]) is not type(v) or manifest[k] != v for k,v in expected.items()
    ):
        raise CompatibilityError('Policy embodiment, fields or action semantics do not match this robot')
    return expected

def load_policy(path):
    path=Path(path)
    if not path.is_file() or path.stat().st_size > 1_000_000:
        raise CompatibilityError('Checkpoint missing or exceeds 1 MB')
    def reject(value):
        raise CompatibilityError('JSON non-finite constant: '+value)
    return QPolicy.from_dict(json.loads(path.read_text(encoding='utf-8'),parse_constant=reject))

def predict(policy, obs):
    required={'schema','robot','frame','instruction','time_s','position_m',
              'velocity_m_s','target_m','control_period_s'}
    if not isinstance(obs, dict) or set(obs)!=required or any(
        obs.get(k)!=v for k,v in [('schema',SCHEMA),('robot',ROBOT),('frame',FRAME)]
    ):
        raise ContractError('Observation schema or robot does not match')
    if not isinstance(obs['instruction'],str) or not obs['instruction'].strip():
        raise ContractError('Instruction missing')
    for key in ['time_s','position_m','velocity_m_s','target_m','control_period_s']:
        value=obs[key]
        if type(value) not in (int,float) or not math.isfinite(value):
            raise ContractError('Observation must contain finite numbers')
    if obs['time_s'] < 0 or not 0 < obs['control_period_s'] < 1:
        raise ContractError('Invalid timing')
    if max(abs(obs['position_m']),abs(obs['target_m'])) > 0.35:
        raise ContractError('Outside workspace')
    direction=policy.choose(float(obs['target_m']-obs['position_m']),epsilon=0)
    cmd=action_chunk(obs,[direction*ACTION_INCREMENT_M],provider='trained_q_not_vla')
    validate_chunk(cmd,obs)
    return cmd

@contextmanager
def policy_server(policy):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != '/predict':
                self.send_error(404); return
            try:
                size=int(self.headers.get('Content-Length','-1'))
                if not 0 < size <= 8192 or self.headers.get('Content-Type','').split(';')[0].strip().lower() != 'application/json':
                    raise ContractError('Invalid request')
                obs=json.loads(self.rfile.read(size))
                response=json.dumps(predict(policy,obs),allow_nan=False).encode()
                status=200
            except (ValueError,TypeError,KeyError,UnicodeError,ContractError):
                response=b'{"error":"Invalid observation"}'; status=422
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        def log_message(self,*args):
            pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}/predict'
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3)

def evaluate_episode(policy,seed,endpoint=None, *, baseline=None):
    env=RailReach(); state=env.reset(seed=seed)
    if baseline not in (None, 'hold', 'reference') or (baseline is not None and endpoint is not None):
        raise ValueError('Invalid baseline/endpoint combination')
    trace=[]
    initial=dict(state)
    for _ in range(MAX_DECISIONS):
        obs=observation(state,control_period_s=control_period(env))
        started=perf_counter_ns()
        if baseline == 'hold':
            cmd=hold_policy(obs)
        elif baseline == 'reference':
            cmd=reference_policy(obs)
        else:
            cmd=predict(policy,obs) if endpoint is None else local_http_policy(obs,endpoint)
        elapsed_ms=(perf_counter_ns()-started)/1e6
        result=execute(env,obs,cmd)
        state=result['state']
        trace.append(dict(observation=obs, action=cmd, inference_ms=elapsed_ms,
                          position_m=float(state['position_m']), time_s=float(state['time_s'])))
        if state['done']:
            break
    return dict(seed=seed,success=bool(state['success']),final_error_m=abs(float(state['error_m'])),
                decision_steps=state['decision_steps'], initial_position_m=float(initial['position_m']),
                target_m=float(initial['target_m']), trace=trace)

def benchmark(seed=42,episodes=8,training_episodes=800,policy=None,transport='http'):
    if type(episodes) is not int or not 1 <= episodes <= 100:
        raise ValueError('episodes must be 1..100')
    if transport not in ('http','direct'):
        raise ValueError('transport must be http or direct')
    check_manifest(expected_manifest())
    if policy is None:
        policy,training=train(training_episodes,seed=seed)
    else:
        training={'training_source':'saved_checkpoint'}
    seeds=[10_000_000+seed*100_003+i for i in range(episodes)]
    if transport == 'http':
        with policy_server(policy) as endpoint:
            runs=[evaluate_episode(policy,s,endpoint) for s in seeds]
    else:
        runs=[evaluate_episode(policy,s) for s in seeds]
    return policy,dict(lesson='09',model_type='learned_q_policy_not_pretrained_vla',
                       pretrained_vla_verified=False,transport=transport,
                       training=training,test_seeds=seeds,episodes=episodes,
                       success_rate=sum(x['success'] for x in runs)/episodes,
                       mean_final_error_m=sum(x['final_error_m'] for x in runs)/episodes,
                       results=runs)


def paired_benchmark(seed=42, episodes=4, training_episodes=200, policy=None):
    """One checkpoint, fresh physics per mode, identical held-out seeds."""
    if type(seed) is not int or not 0 <= seed <= 1000000:
        raise ValueError('seed must be an integer in 0..1000000')
    if type(episodes) is not int or not 1 <= episodes <= 20:
        raise ValueError('episodes must be 1..20')
    if type(training_episodes) is not int or not 1 <= training_episodes <= 2000:
        raise ValueError('training_episodes must be 1..2000')
    if policy is None:
        policy, training = train(training_episodes, seed=seed)
    else:
        training = {'training_source': 'saved_checkpoint'}
    seeds = [10_000_000 + seed * 100_003 + i for i in range(episodes)]
    runs = {}
    for mode in ('direct', 'reference', 'hold'):
        runs[mode] = [evaluate_episode(policy, s, baseline=None if mode == 'direct' else mode)
                      for s in seeds]
    with policy_server(policy) as endpoint:
        runs['http'] = [evaluate_episode(policy, s, endpoint) for s in seeds]
    summaries = {}
    for mode, values in runs.items():
        times = sorted(t['inference_ms'] for v in values for t in v['trace'])
        summaries[mode] = dict(
            success_rate=sum(v['success'] for v in values)/episodes,
            mean_final_error_m=sum(v['final_error_m'] for v in values)/episodes,
            mean_inference_ms=sum(times)/len(times) if times else None,
            p95_inference_ms=times[math.ceil(.95*len(times))-1] if times else None,
            results=values)
    def signature(v):
        return [(t['action']['actions'], t['position_m'], t['time_s']) for t in v['trace']]
    parity = [signature(a)==signature(b) for a,b in zip(runs['direct'],runs['http'])]
    return policy, dict(lesson='09', model_type='learned_q_policy_not_pretrained_vla',
                        pretrained_vla_verified=False, training=training,
                        episodes=episodes, test_seeds=seeds, comparisons=summaries,
                        direct_http_trace_equal=parity,
                        timing_scope='wall-clock policy call including HTTP transport and response validation; excludes physics')
