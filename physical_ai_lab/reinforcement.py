"""Lab 07: online tabular Q-learning through real MuJoCo transitions.

No demonstrations, supervised labels, physics shortcuts or pre-filled Q-table.
The environment is a one-axis teaching robot, not a manipulation benchmark.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable
import numpy as np

MODEL_PATH = Path(__file__).resolve().parent / 'models' / 'rl_slider.xml'
ACTION_VALUES = (-1, 0, 1)
ERROR_EDGES = np.linspace(-0.55, 0.55, 45)
ACTION_INCREMENT_M = 0.045
INNER_STEPS = 14
MAX_DECISIONS = 36
TRAIN_EPISODES_DEFAULT = 800
EVAL_SEED_OFFSET = 10_000_000
SCHEMA_VERSION = '1.0'


def error_bin(error_m: float) -> int:
    if not np.isfinite(error_m):
        raise ValueError('Position error must be finite')
    return int(np.searchsorted(ERROR_EDGES, error_m, side='right'))


def validate_qtable(table: np.ndarray) -> np.ndarray:
    q = np.asarray(table, dtype=np.float64)
    if q.shape != (len(ERROR_EDGES) + 1, len(ACTION_VALUES)) or not np.isfinite(q).all():
        raise ValueError('Q-table shape or values are invalid')
    return q


def reward_value(error_m, action, success, *, distance_weight=1., success_bonus=5.):
    """Reward shaping changes the objective, never the physical success criterion."""
    if not (np.isfinite(error_m) and 0 <= distance_weight <= 5 and 0 <= success_bonus <= 20):
        raise ValueError('Invalid reward parameters')
    return float(-.03 - distance_weight * abs(error_m) - .01 * (action != 0) + success_bonus * success)


class RailReach:
    """One-axis MuJoCo rail, a low-level position servo and discrete relative actions.

    Actions ±1 shift the desired position by ACTION_INCREMENT_M, and 0 holds
    the latest measured position. The learner sees only target minus carriage
    position (privileged ground truth, no camera). It does not command torques.
    """

    def __init__(self, *, distance_weight=1., success_bonus=5.):
        reward_value(0., 0, False, distance_weight=distance_weight, success_bonus=success_bonus)
        self.distance_weight = distance_weight
        self.success_bonus = success_bonus
        import mujoco
        self.mj = mujoco
        self.model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
        self.data = mujoco.MjData(self.model)
        self.adr = int(self.model.jnt_qposadr[self.model.joint('rail_slide').id])
        self.vel_adr = int(self.model.jnt_dofadr[self.model.joint('rail_slide').id])
        self.target_m = 0.0
        self.steps = 0
        self.on_target_count = 0
        self.done = False
        self.success = False

    def reset(self, seed: int = 0, *, start_m: float | None = None,
              target_m: float | None = None) -> dict:
        if not isinstance(seed, int) or seed < 0:
            raise ValueError('seed must be a nonnegative integer')
        rng = np.random.default_rng(seed)
        start = float(rng.uniform(-0.24, 0.24)) if start_m is None else float(start_m)
        if target_m is None:
            # Keep the task non-trivial but feasible for all random seeds.
            for _ in range(100):
                target = float(rng.uniform(-0.24, 0.24))
                if abs(target - start) >= 0.10:
                    break
            else:
                target = -0.24 if start >= 0 else 0.24
        else:
            target = float(target_m)
        if not (np.isfinite(start) and np.isfinite(target) and
                abs(start) <= 0.25 and abs(target) <= 0.25):
            raise ValueError('start_m and target_m must be finite and within ±0.25 m')
        self.mj.mj_resetData(self.model, self.data)
        self.data.qpos[self.adr] = start
        self.data.ctrl[0] = start
        self.mj.mj_forward(self.model, self.data)
        self.target_m = target
        self.steps = 0
        self.on_target_count = 0
        self.done = False
        self.success = False
        return self.snapshot()

    def snapshot(self) -> dict:
        position = float(self.data.qpos[self.adr])
        velocity = float(self.data.qvel[self.vel_adr])
        return dict(position_m=position, target_m=self.target_m,
                    error_m=self.target_m - position, velocity_m_s=velocity,
                    actuator_target_m=float(self.data.ctrl[0]),
                    time_s=float(self.data.time), decision_steps=self.steps,
                    success=self.success, done=self.done)

    def step(self, action: int) -> tuple[dict, float, bool]:
        if isinstance(action, bool) or not isinstance(action, (int, np.integer)) or action not in ACTION_VALUES:
            raise ValueError('action must be -1, 0 or 1')
        if self.done:
            raise RuntimeError('Episode finished. Call reset first.')
        position = float(self.data.qpos[self.adr])
        self.data.ctrl[0] = float(np.clip(position + action * ACTION_INCREMENT_M, -0.35, 0.35))
        for _ in range(INNER_STEPS):
            self.mj.mj_step(self.model, self.data)
        self.steps += 1
        state = self.snapshot()
        if abs(state['error_m']) <= 0.032 and abs(state['velocity_m_s']) <= 0.16:
            self.on_target_count += 1
        else:
            self.on_target_count = 0
        self.success = self.on_target_count >= 2
        self.done = self.success or self.steps >= MAX_DECISIONS
        # Dense shaping makes tabular learning feasible on a small CPU lab.
        reward = reward_value(state['error_m'], action, self.success,
                              distance_weight=self.distance_weight, success_bonus=self.success_bonus)
        state['success'] = self.success
        state['done'] = self.done
        return state, float(reward), self.done


class QPolicy:
    def __init__(self, qtable: np.ndarray | None = None):
        self.q = (np.zeros((len(ERROR_EDGES) + 1, 3), dtype=np.float64)
                  if qtable is None else validate_qtable(qtable).copy())

    def choose(self, error_m: float, *, rng: np.random.Generator | None = None,
               epsilon: float = 0.0) -> int:
        if not 0 <= epsilon <= 1 or not np.isfinite(epsilon):
            raise ValueError('epsilon must be in [0, 1]')
        state = error_bin(error_m)
        if rng is not None and rng.random() < epsilon:
            return int(ACTION_VALUES[int(rng.integers(3))])
        # Deterministic tie-break: hold the carriage for unknown states.
        row = self.q[state]
        order = (1, 0, 2)
        best_idx = max(order, key=lambda i: (float(row[i]), -order.index(i)))
        return int(ACTION_VALUES[best_idx])

    def update(self, error_m: float, action: int, reward: float, next_error_m: float,
               terminated: bool, *, alpha: float = 0.30, gamma: float = 0.96):
        if action not in ACTION_VALUES or not np.isfinite(reward) or not 0 < alpha <= 1 or not 0 <= gamma <= 1:
            raise ValueError('Invalid Q-learning update arguments')
        old_bin = error_bin(error_m)
        next_bin = error_bin(next_error_m)
        action_index = ACTION_VALUES.index(action)
        target = float(reward) + (0.0 if terminated else gamma * float(np.max(self.q[next_bin])))
        self.q[old_bin, action_index] += alpha * (target - self.q[old_bin, action_index])

    def to_dict(self) -> dict:
        return {'schema_version': SCHEMA_VERSION, 'algorithm': 'q_learning',
                'action_values': list(ACTION_VALUES), 'error_bin_edges_m': ERROR_EDGES.tolist(),
                'qtable': self.q.tolist(), 'action_increment_m': ACTION_INCREMENT_M,
                'observation': 'target_minus_position_m', 'controller': 'MuJoCo position-servo'}

    @classmethod
    def from_dict(cls, payload: dict) -> QPolicy:
        if not isinstance(payload, dict) or payload.get('schema_version') != SCHEMA_VERSION:
            raise ValueError('Unsupported Q-policy checkpoint version')
        if (payload.get('algorithm') != 'q_learning' or payload.get('action_values') != list(ACTION_VALUES)
                or payload.get('error_bin_edges_m') != ERROR_EDGES.tolist()
                or payload.get('action_increment_m') != ACTION_INCREMENT_M
                or payload.get('observation') != 'target_minus_position_m'):
            raise ValueError('Checkpoint does not match the Lab 07 environment/action schema')
        return cls(validate_qtable(np.asarray(payload.get('qtable'), dtype=np.float64)))


def train(episodes: int = TRAIN_EPISODES_DEFAULT, seed: int = 42,
          *, env_factory: Callable[[], RailReach] = RailReach,
          alpha: float = .30, gamma: float = .96, epsilon_initial: float = .9,
          epsilon_floor: float = .06) -> tuple[QPolicy, dict]:
    if isinstance(episodes, bool) or not isinstance(episodes, int) or not 1 <= episodes <= 5000:
        raise ValueError('episodes must be between 1 and 5000')
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= 1_000_000:
        raise ValueError('seed must be between 0 and 1000000')
    if not (0 < alpha <= 1 and 0 <= gamma <= 1 and 0 <= epsilon_floor <= epsilon_initial <= 1):
        raise ValueError('Require 0 < alpha <= 1, gamma in [0,1], and 0 <= epsilon floor <= initial <= 1')
    env = env_factory()
    policy = QPolicy()
    visits = np.zeros_like(policy.q, dtype=np.int64)
    exploration = np.random.default_rng(seed)
    log = []
    all_successes = []
    returns = []
    for i in range(episodes):
        state = env.reset(seed=seed * 100_003 + i)
        cumulative_reward = 0.0
        epsilon = max(epsilon_floor, epsilon_initial * (1.0 - i / max(1, episodes - 1)))
        for _ in range(MAX_DECISIONS):
            act = policy.choose(state['error_m'], rng=exploration, epsilon=epsilon)
            next_state, reward, done = env.step(act)
            visits[error_bin(state['error_m']), ACTION_VALUES.index(act)] += 1
            policy.update(state['error_m'], act, reward, next_state['error_m'], done, alpha=alpha, gamma=gamma)
            cumulative_reward += reward
            state = next_state
            if done:
                break
        all_successes.append(bool(state['success']))
        returns.append(float(cumulative_reward))
        if (i + 1) % max(1, episodes // 20) == 0 or i == episodes - 1:
            window = all_successes[max(0, i + 1 - 100):i + 1]
            log.append({'episode': i + 1,
                        'mean_reward_last_100': round(float(np.mean(returns[-100:])), 4),
                        'success_rate_last_100': round(float(np.mean(window)), 4)})
    return policy, {'training_episodes': episodes, 'training_seed': seed,
                    'success_rate_last_100': float(np.mean(all_successes[-100:])),
                    'learning_curve': log,
                    'reward_definition': '-0.03 - abs(position_error_m) - 0.01*move + 5*success',
                    'alpha': alpha, 'gamma': gamma, 'epsilon_initial': epsilon_initial, 'epsilon_floor': epsilon_floor,
                    'state_action_visits': visits.tolist(), 'visited_fraction': float(np.mean(visits > 0))}


def evaluate(policy: QPolicy, *, seed: int = 42, episodes: int = 24,
             env_factory: Callable[[], RailReach] = RailReach) -> dict:
    if isinstance(episodes, bool) or not isinstance(episodes, int) or not 1 <= episodes <= 100:
        raise ValueError('evaluation episodes must be between 1 and 100')
    if not isinstance(seed, int) or not 0 <= seed <= 1_000_000:
        raise ValueError('invalid evaluation seed')
    # Crucially disjoint from training seeds, and paired across all baselines.
    test_seeds = [EVAL_SEED_OFFSET + (1_000_001 + seed) * 100_003 + i for i in range(episodes)]
    out = {}
    for mode in ('q_learning', 'untrained_random', 'proportional_controller'):
        env = env_factory()
        rng = np.random.default_rng(seed + EVAL_SEED_OFFSET)
        runs = []
        for run_seed in test_seeds:
            state = env.reset(seed=run_seed)
            total_reward = 0.
            for _ in range(MAX_DECISIONS):
                if mode == 'q_learning':
                    action = policy.choose(state['error_m'])
                elif mode == 'proportional_controller':
                    action = 0 if abs(state['error_m']) < 0.028 else (1 if state['error_m'] > 0 else -1)
                else:
                    action = int(ACTION_VALUES[int(rng.integers(3))])
                state, reward, done = env.step(action)
                total_reward += reward
                if done:
                    break
            runs.append({'seed': run_seed, 'success': bool(state['success']),
                         'final_error_m': abs(float(state['error_m'])),
                         'decision_steps': int(state['decision_steps']),
                         'return': round(total_reward, 4)})
        out[mode] = {'success_rate': float(np.mean([r['success'] for r in runs])),
                     'mean_final_error_m': float(np.mean([r['final_error_m'] for r in runs])),
                     'mean_return': float(np.mean([r['return'] for r in runs])), 'episodes': runs}
    return {'evaluation_seed': seed, 'held_out_episode_count': episodes,
            'environment': 'MuJoCo one-axis carriage with position servo',
            'max_decisions': MAX_DECISIONS, 'paired_baselines': out}


def benchmark(episodes: int = TRAIN_EPISODES_DEFAULT, seed: int = 42, evaluation_episodes: int = 24,
              *, distance_weight=1., success_bonus=5., **training_options) -> tuple[QPolicy, dict]:
    reward_value(0., 0, False, distance_weight=distance_weight, success_bonus=success_bonus)
    factory = lambda: RailReach(distance_weight=distance_weight, success_bonus=success_bonus)
    policy, info = train(episodes, seed, env_factory=factory, **training_options)
    metrics = evaluate(policy, seed=seed, episodes=evaluation_episodes, env_factory=factory)
    return policy, {**info, **metrics, 'distance_weight': distance_weight, 'success_bonus': success_bonus,
                    'reward_definition': f'-0.03 - {distance_weight}*abs(error_m) - 0.01*move + {success_bonus}*success'}


def save_checkpoint(policy: QPolicy, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(policy.to_dict(), indent=2), encoding='utf-8')


def compare_rollouts(policy: QPolicy, *, seed: int = 42, start_m: float = -.18,
                     target_m: float = .18, distance_weight=1., success_bonus=5.) -> dict:
    """Paired real-physics traces; hold is an explicit negative control."""
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed <= 1_000_000:
        raise ValueError('Invalid rollout seed')
    if not (np.isfinite(start_m) and np.isfinite(target_m) and
            abs(start_m) <= .25 and abs(target_m) <= .25):
        raise ValueError('Start and target must be finite and within ±0.25 m')
    env = RailReach(distance_weight=distance_weight, success_bonus=success_bonus)
    traces = {}
    for mode in ('q_learning', 'untrained_random', 'proportional_controller', 'hold'):
        rng = np.random.default_rng(seed)
        state = env.reset(seed, start_m=start_m, target_m=target_m)
        rows = [{**state, 'action': None, 'reward': None, 'return': 0.}]
        total = 0.
        for _ in range(MAX_DECISIONS):
            error = state['error_m']
            if mode == 'q_learning':
                action = policy.choose(error)
            elif mode == 'untrained_random':
                action = int(rng.choice(ACTION_VALUES))
            elif mode == 'proportional_controller':
                action = 0 if abs(error) < .028 else (1 if error > 0 else -1)
            else:
                action = 0
            state, reward, done = env.step(action)
            total += reward
            rows.append({**state, 'action': action, 'reward': reward, 'return': total})
            if done:
                break
        traces[mode] = {'rows': rows, 'success': state['success'],
                        'final_error_m': abs(state['error_m']), 'return': total}
    return {'physics_timestep_s': float(env.model.opt.timestep),
            'decision_period_s': float(env.model.opt.timestep) * INNER_STEPS,
            'start_m': start_m, 'target_m': target_m, 'seed': seed, 'traces': traces}


def render_decision(*, start_m, target_m, actions):
    """Replay bounded recorded actions, then render native RGB; no pose injection."""
    from io import BytesIO
    from PIL import Image
    if not isinstance(actions, list) or len(actions) > MAX_DECISIONS:
        raise ValueError('Invalid decision sequence length')
    if any(type(a) is not int or a not in ACTION_VALUES for a in actions):
        raise ValueError('Invalid replay action')
    env = RailReach()
    env.reset(start_m=start_m, target_m=target_m)
    for action in actions:
        if env.done:
            raise ValueError('Action sequence extends past termination')
        env.step(action)
    renderer = env.mj.Renderer(env.model, height=360, width=640)
    try:
        renderer.update_scene(env.data, camera='overview')
        # The goal is a visual annotation only, not a collision geom.
        scene = renderer.scene
        if scene.ngeom < scene.maxgeom:
            env.mj.mjv_initGeom(scene.geoms[scene.ngeom], env.mj.mjtGeom.mjGEOM_SPHERE,
                               np.array([.018, .018, .018]), np.array([target_m, 0., .17]),
                               np.eye(3).ravel(), np.array([1., .35, .1, 1.], dtype=np.float32))
            scene.ngeom += 1
        rgb = renderer.render().copy()
    finally:
        renderer.close()
    output = BytesIO()
    Image.fromarray(rgb).save(output, format='JPEG', quality=85)
    return output.getvalue()
