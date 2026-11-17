import pytest
pytest.importorskip('mujoco')
from physical_ai_lab.imitation import train_and_evaluate
from physical_ai_lab.imitation_cli import rollout


def test_cloned_policy_reaches_default_target_without_teacher_fallback():
    student, _ = train_and_evaluate(1800, seed=42)
    teacher = rollout('teacher', student, steps=2000)
    cloned = rollout('student', student, steps=2000)
    assert teacher['success'], teacher
    assert cloned['success'], cloned
    assert cloned['final_error_m'] < 0.025
