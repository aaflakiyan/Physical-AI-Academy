"""Lab 08: a provider-neutral robot action contract and a MuJoCo test harness.

This is NOT a trained VLA. It tests the infrastructure a VLA output must pass
before execution. Only a deliberately simple 1-DOF simulated carriage is supported.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

from .reinforcement import ACTION_INCREMENT_M, INNER_STEPS, MAX_DECISIONS, RailReach

SCHEMA = "physical-ai-academy.action.v1"
ROBOT = "mujoco_rail_v1"
FRAME = "rail_base"
ACTION_KIND = "relative_position"
UNIT = "m"
MAX_CHUNK = 4
BOUNDARY_EPS = 1e-8
ALLOWED_DELTAS = (-ACTION_INCREMENT_M, 0.0, ACTION_INCREMENT_M)


class ContractError(ValueError):
    """A policy response violates an action or observation safety contract."""


def _real(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ContractError(f"{name} must be a finite number (booleans are not valid numbers)")
    return float(value)


def _keys_exact(value: Any, expected: set[str], name: str) -> dict:
    if not isinstance(value, dict):
        raise ContractError(f"{name} must be a JSON object")
    extra, missing = set(value).difference(expected), expected.difference(value)
    if extra or missing:
        raise ContractError(f"{name} has extra keys {sorted(extra)} or missing keys {sorted(missing)}")
    return value


def observation(state: dict, *, control_period_s: float, instruction: str = "Move the carriage to the target") -> dict:
    """Create an explicit proprioceptive + instruction observation (no camera)."""
    if not isinstance(instruction, str) or not (1 <= len(instruction.strip()) <= 120):
        raise ContractError("instruction must be a non-empty string up to 120 characters")
    obs = dict(schema=SCHEMA, robot=ROBOT, frame=FRAME, instruction=instruction,
               time_s=_real(state['time_s'], 'time_s'),
               position_m=_real(state['position_m'], 'position_m'),
               velocity_m_s=_real(state['velocity_m_s'], 'velocity_m_s'),
               target_m=_real(state['target_m'], 'target_m'),
               control_period_s=_real(control_period_s, 'control_period_s'))
    if obs['time_s'] < 0 or not 0 < obs['control_period_s'] < 1:
        raise ContractError("simulation time and control period are invalid")
    if not all(-0.35 <= obs[k] <= 0.35 for k in ('position_m', 'target_m')):
        raise ContractError("position/target outside fixture range")
    return obs


def action_chunk(obs: dict, actions: list[float], *, provider: str) -> dict:
    """Construct candidate output; separate from validating it."""
    return dict(schema=SCHEMA, robot=ROBOT, frame=FRAME, action_kind=ACTION_KIND,
                unit=UNIT, based_on_time_s=obs['time_s'],
                control_period_s=obs['control_period_s'], provider=provider,
                actions=list(actions))


def validate_chunk(candidate: Any, obs: dict) -> tuple[int, ...]:
    """Fail closed: never clip or silently convert model actions.

    A list is an open-loop chunk: after validation, the controller executes at
    most four 14-step MuJoCo decisions. The model's own confidence is not a
    safety measure, so no confidence score bypasses the guard.
    """
    required = {"schema", "robot", "frame", "action_kind", "unit", "based_on_time_s",
                "control_period_s", "provider", "actions"}
    raw = _keys_exact(candidate, required, 'action chunk')
    for k, v in [('schema', SCHEMA), ('robot', ROBOT), ('frame', FRAME),
                 ('action_kind', ACTION_KIND), ('unit', UNIT)]:
        if raw[k] != v:
            raise ContractError(f"{k} mismatch: expected {v!r}, received {raw[k]!r}")
    if not isinstance(raw['provider'], str) or not (1 <= len(raw['provider']) <= 100):
        raise ContractError('provider must be a non-empty identifier')
    if abs(_real(raw['based_on_time_s'], 'based_on_time_s') - _real(obs['time_s'], 'observation time')) > BOUNDARY_EPS:
        raise ContractError('stale prediction: action does not match latest observation time')
    if abs(_real(raw['control_period_s'], 'control_period_s') - _real(obs['control_period_s'], 'observation period')) > BOUNDARY_EPS:
        raise ContractError('control-period mismatch; no resampling is performed')
    actions = raw['actions']
    if not isinstance(actions, list) or not 1 <= len(actions) <= MAX_CHUNK:
        raise ContractError(f'actions must be a list with 1–{MAX_CHUNK} elements')
    discrete = []
    for i, a in enumerate(actions):
        metres = _real(a, f'actions[{i}]')
        options = [(-1, -ACTION_INCREMENT_M), (0, 0.), (1, ACTION_INCREMENT_M)]
        matching = [j for j, expected in options if abs(metres - expected) <= BOUNDARY_EPS]
        if not matching:
            raise ContractError(f'actions[{i}] not in permitted setpoint changes (metres): {ALLOWED_DELTAS}')
        discrete.append(matching[0])
    return tuple(discrete)


def reference_policy(obs: dict) -> dict:
    """Hand-written controller. NOT a VLA, AI foundation model or learned policy."""
    error = obs['target_m'] - obs['position_m']
    discrete = 0 if abs(error) < 0.028 else (1 if error > 0 else -1)
    return action_chunk(obs, [discrete * ACTION_INCREMENT_M], provider='scripted_reference_not_vla')


def hold_policy(obs: dict) -> dict:
    return action_chunk(obs, [0.0], provider='hold_baseline_not_vla')


def control_period(env: RailReach) -> float:
    return float(env.model.opt.timestep) * INNER_STEPS


def execute(env: RailReach, obs: dict, candidate: Any) -> dict:
    """Validate against a fresh real-simulator observation BEFORE any mj_step."""
    actual = observation(env.snapshot(), control_period_s=control_period(env),
                         instruction=obs.get('instruction', 'Move the carriage to the target'))
    if not isinstance(obs, dict) or obs != actual:
        raise ContractError('provided observation does not match the current MuJoCo state')
    sequence = validate_chunk(candidate, actual)
    trace = []
    for a in sequence:
        if env.done:
            break
        next_state, reward, terminated = env.step(a)
        trace.append(dict(action=int(a), delta_m=float(a * ACTION_INCREMENT_M),
                          time_s=next_state['time_s'], position_m=next_state['position_m'],
                          error_m=next_state['error_m'], reward=reward, done=terminated))
        if terminated:
            break
    return dict(accepted=True, executed=len(trace), trace=trace, state=env.snapshot())


def rollout(*, mode: str = 'reference', seed: int = 42,
            start_m: float | None = None, target_m: float | None = None,
            steps: int = MAX_DECISIONS) -> dict:
    """Evaluate only supported scripted baselines on the real MuJoCo fixture."""
    if mode not in {'reference', 'hold'}:
        raise ValueError('Unsupported policy mode. Use reference or hold.')
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0 or seed > 2**48:
        raise ValueError('seed must be a non-negative integer <= 2**48')
    if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= MAX_DECISIONS:
        raise ValueError('steps outside permitted episode length')
    env = RailReach()
    state = env.reset(seed=seed, start_m=start_m, target_m=target_m)
    trace = [dict(time_s=state['time_s'], position_m=state['position_m'],
                  target_m=state['target_m'], error_m=state['error_m'])]
    for _ in range(steps):
        obs = observation(state, control_period_s=control_period(env))
        cmd = reference_policy(obs) if mode == 'reference' else hold_policy(obs)
        result = execute(env, obs, cmd)
        state = result['state']
        trace.append(dict(time_s=state['time_s'], position_m=state['position_m'],
                          target_m=state['target_m'], error_m=state['error_m']))
        if state['done']:
            break
    return dict(mode=mode, is_vla=False, seed=seed, success=bool(state['success']),
                final_error_m=float(abs(state['error_m'])), decision_steps=int(state['decision_steps']),
                trace=trace, control_period_s=control_period(env))


def compare(*, seed: int = 42, episodes: int = 8) -> dict:
    if not isinstance(episodes, int) or isinstance(episodes, bool) or not 1 <= episodes <= 100:
        raise ValueError('episodes must be 1–100')
    # Compare paired identical targets/start states across modes, but fresh seeds
    # from the training set used for Lab 07.
    test_seeds = [10_000_000 + seed * 100_003 + i for i in range(episodes)]
    runs = {mode: [rollout(mode=mode, seed=s) for s in test_seeds] for mode in ('reference', 'hold')}
    return dict(task='MuJoCo 1-DOF carriage', trained_vla=False, episodes=episodes, seed=seed,
                comparisons={mode: dict(success_rate=sum(v['success'] for v in values) / episodes,
                                        mean_final_error_m=sum(v['final_error_m'] for v in values) / episodes)
                             for mode, values in runs.items()})


def local_http_policy(obs: dict, endpoint: str, *, timeout_s: float = 2.0) -> dict:
    """Explicit CLI-only loopback example of a JSON policy gateway.

    A real VLA must be wrapped in a separate server that implements this schema.
    No external endpoint is available from the teaching browser; localhost only.
    """
    p = urlsplit(endpoint)
    if p.scheme != 'http' or p.hostname not in ('127.0.0.1', 'localhost') or p.username or p.password or p.fragment or p.query or p.path != '/predict' or not p.port:
        raise ValueError('Policy server must use http://127.0.0.1:<port>/predict (loopback only)')
    if not 0.1 <= timeout_s <= 10:
        raise ValueError('timeout must be between 0.1 and 10 seconds')
    body = json.dumps(obs, allow_nan=False).encode('utf-8')
    req = Request(endpoint, data=body, headers={'Content-Type': 'application/json'}, method='POST')
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise ContractError('policy server redirects are forbidden')

    with build_opener(NoRedirect()).open(req, timeout=timeout_s) as response:
        data = response.read(16_385)
        if len(data) > 16_384:
            raise ContractError('policy response too large')
    try:
        result = json.loads(data)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ContractError('policy response is not valid JSON') from exc
    validate_chunk(result, obs)
    return result


def external_rollout(*, endpoint: str, seed: int = 42, steps: int = MAX_DECISIONS) -> dict:
    """Opt-in real-simulator execution of locally served *validated* actions."""
    if not 1 <= steps <= MAX_DECISIONS:
        raise ValueError('invalid steps')
    env = RailReach()
    state = env.reset(seed=seed)
    trace = []
    for _ in range(steps):
        obs = observation(state, control_period_s=control_period(env))
        candidate = local_http_policy(obs, endpoint)
        result = execute(env, obs, candidate)
        trace.extend(result['trace'])
        state = result['state']
        if state['done']:
            break
    return dict(source=endpoint, model_unverified=True,
                success=bool(state['success']), final_error_m=float(abs(state['error_m'])),
                decision_steps=int(state['decision_steps']), trace=trace)


def chunk_experiment(*, seed: int = 42, horizon: int = 4,
                     steps: int = 40, start_m: float = -0.2,
                     target_m: float = 0.2) -> dict:
    """Paired real-physics experiment: fresh feedback versus repeated commands.

    The chunk provider is a scripted fixture, not a learned model. Each run
    starts from the same state and has the same decision budget.
    """
    if type(horizon) is not int or not 1 <= horizon <= MAX_CHUNK:
        raise ValueError("horizon must be an integer from 1 to 4")
    if type(steps) is not int or not 1 <= steps <= MAX_DECISIONS:
        raise ValueError("invalid decision budget")
    if type(seed) is not int or not 0 <= seed <= 2**48:
        raise ValueError("invalid seed")
    start_m = _real(start_m, "start_m")
    target_m = _real(target_m, "target_m")
    runs = {}
    for mode, length in (("feedback", 1), ("chunked", horizon), ("hold", 1)):
        env = RailReach()
        state = env.reset(seed=seed, start_m=start_m, target_m=target_m)
        initial = dict(state)
        trace = []
        calls = 0
        while len(trace) < steps and not env.done:
            obs = observation(state, control_period_s=control_period(env))
            proposal = hold_policy(obs) if mode == "hold" else reference_policy(obs)
            candidate = action_chunk(
                obs, proposal["actions"] * min(length, steps - len(trace)),
                provider=proposal["provider"],
            )
            calls += 1
            result = execute(env, obs, candidate)
            if not result["executed"]:
                break
            for row in result["trace"]:
                trace.append(dict(row, prediction_time_s=obs["time_s"],
                                  prediction_index=calls))
            state = result["state"]
        runs[mode] = dict(initial=initial, trace=trace, policy_calls=calls,
                          executed_decisions=len(trace),
                          final_error_m=abs(float(state["error_m"])),
                          success=bool(state["success"]),
                          simulated_duration_s=float(state["time_s"] - initial["time_s"]))
    return dict(provenance="scripted policies; real MuJoCo physics",
                trained_vla=False, seed=seed, horizon=horizon,
                decision_budget=steps, runs=runs)
