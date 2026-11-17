"""Lab 04: reproducible behaviour cloning of a *teacher velocity policy*.

Supervised student: weighted k-nearest-neighbour regression, trained only on
recorded state-action demonstrations. The teacher is a DLS controller; this is
not reinforcement learning, a VLA, or an independently learned world model.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from .kinematics import forward, dls_velocity


def observation(q, target):
    """Robot state plus task target, never a hidden demonstration action."""
    q, t = np.asarray(q, float), np.asarray(target, float)
    if q.shape != (2,) or t.shape != (2,) or not np.all(np.isfinite(q)) or not np.all(np.isfinite(t)):
        raise ValueError('q and target must contain finite 2D coordinates')
    dx = (t - forward(q)) / 0.7
    return np.array([np.sin(q[0]), np.cos(q[0]), np.sin(q[1]), np.cos(q[1]),
                     dx[0], dx[1], t[0] / 0.7, t[1] / 0.7], float)


def demonstrations(n=1200, seed=42):
    """Generate teacher labels from sampled reachable configurations (SI units)."""
    if not 30 <= n <= 100000:
        raise ValueError('sample count must be 30..100000')
    rng = np.random.default_rng(seed)
    x, y = np.empty((n, 8)), np.empty((n, 2))
    for i in range(n):
        q = np.array([rng.uniform(-1.5, 1.5), rng.uniform(0.15, 2.4)])
        if i % 2 == 0:
            goal_q = np.array([rng.uniform(-1.5, 1.5), rng.uniform(0.15, 2.4)])
        else:
            goal_q = q + rng.normal(0, 0.28, size=2)
        target = forward(goal_q)
        x[i] = observation(q, target)
        y[i] = dls_velocity(q, target, gain=2.5)
    return x, y


@dataclass
class NearestNeighbourPolicy:
    """Simple interpretable BC baseline, not a neural network."""
    features: np.ndarray
    actions: np.ndarray
    k: int = 5

    def __post_init__(self):
        self.features = np.asarray(self.features, float)
        self.actions = np.asarray(self.actions, float)
        if (self.features.ndim != 2 or self.features.shape[1] != 8 or
            self.actions.shape != (len(self.features), 2) or
            not 1 <= self.k <= len(self.features) or
            not np.all(np.isfinite(self.features)) or not np.all(np.isfinite(self.actions))):
            raise ValueError('invalid demonstration arrays or neighbour count')

    def raw_predict_features(self, obs):
        obs = np.asarray(obs, float)
        if obs.shape != (8,) or not np.all(np.isfinite(obs)):
            raise ValueError('expected one finite eight-element observation')
        dist2 = np.sum((self.features - obs) ** 2, axis=1)
        idx = np.argpartition(dist2, self.k-1)[:self.k]
        # Exact memorised examples should reproduce their own action.
        exact = idx[dist2[idx] < 1e-18]
        if exact.size:
            return self.actions[exact[0]].copy()
        weight = 1 / (dist2[idx] + 1e-8)
        return np.sum(self.actions[idx] * weight[:, None], axis=0) / np.sum(weight)

    def predict_features(self, obs):
        """Bias-correct cloning: subtract student output at zero task error.

        Both terms come from the same trained student (no teacher calls at
        inference). This enforces the physically sensible condition dq=0 at
        the goal, countering nearest-neighbour averaging bias near zero.
        """
        obs = np.asarray(obs, float)
        if obs.shape != (8,) or not np.all(np.isfinite(obs)):
            raise ValueError('expected one finite eight-element observation')
        q = np.array([np.arctan2(obs[0], obs[1]),
                      np.arctan2(obs[2], obs[3])])
        zero_obs = observation(q, forward(q))
        return self.raw_predict_features(obs) - self.raw_predict_features(zero_obs)

    def predict(self, q, target):
        return np.clip(self.predict_features(observation(q, target)), -2, 2)


def train_and_evaluate(n=1200, seed=42, k=5):
    """Held-out, seeded evaluation. No train/test overlap."""
    x, y = demonstrations(n=n, seed=seed)
    rng = np.random.default_rng(seed + 1)
    indices = rng.permutation(n)
    cut = int(0.8 * n)
    tr, te = indices[:cut], indices[cut:]
    model = NearestNeighbourPolicy(x[tr], y[tr], k)
    predictions = np.vstack([model.predict_features(obs) for obs in x[te]])
    student_error = float(np.mean(np.linalg.norm(predictions - y[te], axis=1)))
    zero_error = float(np.mean(np.linalg.norm(y[te], axis=1)))
    return model, {
        'method': 'weighted k-nearest-neighbour behaviour cloning',
        'teacher': 'damped least-squares Cartesian reaching',
        'seed': seed, 'training_samples': int(len(tr)),
        'held_out_samples': int(len(te)), 'k': k,
        'held_out_action_mae_rad_s': round(student_error, 6),
        'zero_action_baseline_mae_rad_s': round(zero_error, 6),
        'improves_on_zero_action': bool(student_error < zero_error),
        'limitations': 'Offline action regression; closed-loop transfer requires separate testing.',
    }
