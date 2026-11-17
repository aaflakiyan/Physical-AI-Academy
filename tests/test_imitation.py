import numpy as np
import pytest
from physical_ai_lab.imitation import (demonstrations, observation,
  NearestNeighbourPolicy, train_and_evaluate)
from physical_ai_lab.kinematics import forward


def test_dataset_reproducibility_and_shapes():
    x, y = demonstrations(60, seed=2)
    xx, yy = demonstrations(60, seed=2)
    assert x.shape == (60,8) and y.shape == (60,2)
    np.testing.assert_array_equal(x, xx)
    np.testing.assert_array_equal(y, yy)


def test_invalid_training_inputs():
    with pytest.raises(ValueError):
        demonstrations(3)
    with pytest.raises(ValueError):
        observation([float('nan'),0],[0.4,0.3])
    with pytest.raises(ValueError):
        NearestNeighbourPolicy(np.zeros((5,6)), np.zeros((5,2)))


def test_student_reproduces_memorised_demo():
    x, y = demonstrations(40)
    student = NearestNeighbourPolicy(x,y,k=1)
    np.testing.assert_allclose(student.raw_predict_features(x[12]), y[12], atol=1e-12)


def test_student_beats_zero_action_on_held_out_set():
    _, metrics = train_and_evaluate(900, seed=42)
    assert metrics['held_out_samples'] == 180
    assert metrics['improves_on_zero_action'], metrics


def test_metrics_reproducible_without_hidden_leakage():
    _, first = train_and_evaluate(120, seed=2)
    _, second = train_and_evaluate(120, seed=2)
    assert first == second


def test_zero_target_error_produces_exact_zero_student_action():
    x, y = demonstrations(120)
    student = NearestNeighbourPolicy(x, y, k=5)
    q = np.array([-0.3, 1.2])
    np.testing.assert_allclose(student.predict(q, forward(q)), [0.0, 0.0], atol=1e-12)
