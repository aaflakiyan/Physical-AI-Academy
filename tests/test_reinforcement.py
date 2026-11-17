"""RL mathematical contracts, testable without MuJoCo wheels."""
import numpy as np
import pytest
from physical_ai_lab.reinforcement import (ACTION_VALUES, ERROR_EDGES, QPolicy,
    error_bin, train, evaluate)


def test_error_bin_saturates_and_rejects_nonfinite():
    assert error_bin(-10) == 0
    assert error_bin(10) == len(ERROR_EDGES)
    with pytest.raises(ValueError):
        error_bin(float('nan'))


def test_q_update_and_terminal_bootstrap():
    agent = QPolicy()
    agent.q[error_bin(.08), :] = 3.0
    agent.update(.12, -1, 1.0, .08, False, alpha=.5, gamma=.9)
    assert agent.q[error_bin(.12), 0] == pytest.approx((1+ .9*3)*.5)
    agent.update(.12, 1, 5., .08, True, alpha=1., gamma=.9)
    assert agent.q[error_bin(.12), 2] == pytest.approx(5)


def test_deterministic_greedy_tie_breaking_and_action_contract():
    a = QPolicy()
    assert a.choose(0) == 0
    a.q[error_bin(.1),2] = 2
    assert a.choose(.1) == 1
    with pytest.raises(ValueError):
        a.choose(float('inf'))
    with pytest.raises(ValueError):
        a.update(.1, 4, 0., .3, False)


def test_checkpoint_roundtrip_and_schema_safety():
    agent=QPolicy()
    agent.q[3, 2] = 1.2
    payload = agent.to_dict()
    assert np.array_equal(agent.q, QPolicy.from_dict(payload).q)
    for field, value in [('schema_version', 'unsafe'), ('action_increment_m', .5),
                         ('observation', 'different')]:
        modified = {**payload, field:value}
        with pytest.raises(ValueError):
            QPolicy.from_dict(modified)
    payload['qtable'][1][1] = float('nan')
    with pytest.raises(ValueError):
        QPolicy.from_dict(payload)


class DiscreteRail:
    """Unit-test substitute only: not cited as MuJoCo physics evidence."""
    def reset(self, seed=0, *, start_m=None, target_m=None):
        rng = np.random.default_rng(seed)
        self.p = float(rng.uniform(-.24, .24))
        self.t = next((value for value in (float(rng.uniform(-.24,.24)) for _ in range(100))
                      if abs(value-self.p)>=.1), .24)
        self.n = self.streak = 0
        self.s = False
        return self.snapshot()

    def snapshot(self):
        return {'error_m':self.t-self.p,'success':self.s,'decision_steps':self.n}

    def step(self, action):
        self.p = float(np.clip(self.p + .045*action, -.35, .35))
        self.n += 1
        self.streak = self.streak+1 if abs(self.t-self.p) <=.032 else 0
        self.s = self.streak>=2
        done = self.s or self.n >=36
        return self.snapshot(), -.03-abs(self.t-self.p)-.01*(action!=0)+(5 if self.s else 0), done


def test_training_improves_on_a_separate_discrete_test_double():
    p, meta = train(450, seed=17, env_factory=DiscreteRail)
    results = evaluate(p, seed=17, episodes=24, env_factory=DiscreteRail)
    scores = results['paired_baselines']
    assert meta['learning_curve'][-1]['episode']==450
    assert scores['q_learning']['success_rate'] >= scores['untrained_random']['success_rate']
    assert scores['proportional_controller']['success_rate'] >= 0.9
    trained, _ = train(450, seed=17, env_factory=DiscreteRail)
    assert np.array_equal(p.q, trained.q)
    assert not set(r['seed'] for r in scores['q_learning']['episodes']).intersection(
        set(17*100_003 + i for i in range(450)))


def test_invalid_episode_bounds():
    with pytest.raises(ValueError):
        train(0, env_factory=DiscreteRail)
    with pytest.raises(ValueError):
        evaluate(QPolicy(),episodes=0,env_factory=DiscreteRail)


def test_headless_benchmark_ci_gates():
    from physical_ai_lab.reinforcement_cli import assert_learning_gate
    sample={'paired_baselines': {'q_learning':{'success_rate':.95},
              'untrained_random':{'success_rate':.20}}}
    assert_learning_gate(sample,min_success=.75,min_improvement=.2)
    with pytest.raises(ValueError,match='success'):
        assert_learning_gate(sample,min_success=.99,min_improvement=.2)
    with pytest.raises(ValueError,match='improvement'):
        assert_learning_gate(sample,min_success=.75,min_improvement=.8)
    with pytest.raises(ValueError,match='thresholds'):
        assert_learning_gate(sample,min_success=float('nan'),min_improvement=.2)
