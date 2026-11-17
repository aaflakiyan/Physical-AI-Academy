import pytest
pytest.importorskip('mujoco')
from physical_ai_lab.planning_engine import PlanningLab


def test_plan_model_has_collidable_obstacle():
    lab = PlanningLab()
    assert lab.model.ngeom >= 4
    assert lab.snapshot()['obstacle']['radius'] > 0
    state = lab.create_plan('astar')
    assert state['planning']['success']
    assert len(state['planning']['path_q_rad']) >= 2


def test_astar_reaches_without_entering_planning_collision():
    lab = PlanningLab()
    lab.create_plan('astar')
    for i in range(30):
        state = lab.step(100)
        if state['completed'] and state['success']:
            break
    assert state['completed'], state
    assert state['error_m'] < 0.025, state
    assert state['collision_steps'] == 0, state
    assert state['mujoco_contacts'] == 0, state
