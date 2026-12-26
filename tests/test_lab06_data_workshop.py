"""Separate schema fixtures, actual physics and opt-in native rendering."""
from copy import deepcopy
from io import BytesIO
import importlib.util
import os

import pytest

from physical_ai_lab import dataset


def fixture_episode():
    # Synthetic schema fixture: never claimed to be a measured episode.
    rows = []
    for index, (stage, steps, elevation, contacts) in enumerate((
        ('settle', 10, 0., [False, False]),
        ('close', 5, .01, [True, True]),
    )):
        rows.append({
            't_s': .02 if index == 0 else .03,
            'simulation_steps': steps, 'stage': stage, 'success': False,
            'observation': {'object_xyz_m': [0., 0., .029 + elevation],
                            'object_elevation_m': elevation, 'gripper_lift_m': 0.,
                            'jaw_closure_m': [0., 0.], 'jaw_contacts': contacts,
                            'jaw_normal_forces_N': [0., 0.]},
            'action': {'lift_target_m': 0., 'jaw_closure_target_m': .052 if index else 0.},
        })
    return {'schema_version': dataset.SCHEMA_VERSION, 'coordinate_frame': dataset.FRAME,
            'units': {'length': 'm', 'time': 's', 'contact_normal_force': 'N'},
            'physics_timestep_s': .002, 'initial_object_x_m': 0.,
            'close_enabled': True, 'lift_enabled': True, 'rows': rows,
            'result': {'success': False, 'final_object_elevation_m': .01}}


def test_inspection_counts_samples_not_continuous_duration():
    report = dataset.inspect_episode(fixture_episode())
    assert report['physics_steps'] == 15
    assert report['duration_s'] == pytest.approx(.03)
    assert report['min_interval_s'] == pytest.approx(.01)
    assert report['max_interval_s'] == pytest.approx(.02)
    assert report['mean_sample_rate_hz'] == pytest.approx(2/.03)
    assert report['bilateral_contact_sample_fraction'] == .5
    assert report['stages']['close']['bilateral_contact_samples'] == 1


@pytest.mark.parametrize('kind,reason', [('timestamp', 'timestamps'), ('units', 'units')])
def test_corruption_rejected_without_mutating_source(kind, reason):
    episode = fixture_episode()
    before = deepcopy(episode)
    with pytest.raises(ValueError, match=reason):
        dataset.inspect_episode(dataset.corruption_control(episode, kind))
    assert episode == before


def test_open_jaw_counterfactual_is_schema_valid_but_preserves_reference():
    episode = fixture_episode()
    altered = dataset.corruption_control(episode, 'open_jaws')
    assert dataset.validate_episode(altered)
    assert not altered['close_enabled']
    assert all(row['action']['jaw_closure_target_m'] == 0 for row in altered['rows'])
    assert altered['rows'][1]['observation'] == episode['rows'][1]['observation']
    assert episode['rows'][1]['action']['jaw_closure_target_m'] == .052


def test_replay_guard_before_physics(monkeypatch):
    episode = fixture_episode()
    monkeypatch.setattr(dataset, 'MAX_REPLAY_STEPS', 14)
    with pytest.raises(ValueError, match='step budget'):
        dataset.replay_episode(episode)


def test_inconsistent_final_elevation_rejected():
    episode = fixture_episode()
    episode['result']['final_object_elevation_m'] = .09
    with pytest.raises(ValueError, match='Final elevation'):
        dataset.inspect_episode(episode)


def test_invalid_tolerance_rejected_before_physics():
    with pytest.raises(ValueError, match='tolerance'):
        dataset.replay_episode(fixture_episode(), position_tolerance_m=float('nan'))


def test_api_fixture_inspection_and_negative_control():
    from fastapi.testclient import TestClient
    from physical_ai_lab.app import app
    client = TestClient(app)
    episode = fixture_episode()
    response = client.post('/api/lab06/inspect', json=episode)
    assert response.status_code == 200, response.text
    assert response.json()['samples'] == 2
    result = client.post('/api/lab06/control?kind=timestamp', json=episode)
    assert result.status_code == 200 and result.json()['rejected']
    assert client.post('/api/lab06/control?kind=unknown', json=episode).status_code == 422
    assert 'id="row-index"' in client.get('/lab06').text


def test_real_physics_replay_alignment_and_negative_control():
    pytest.importorskip('mujoco')
    episode = dataset.collect_episode(stride=50)
    before = deepcopy(episode)
    result = dataset.replay_episode(episode, include_trace=True)
    assert result['within_tolerance'] and result['outcome_agrees']
    assert len(result['trace']) == len(episode['rows'])
    assert [r['t_s'] for r in result['trace']] == [r['t_s'] for r in episode['rows']]
    assert result['first_divergence'] is None
    assert episode['result']['success'], 'Nominal grasp benchmark must succeed'
    negative = dataset.replay_episode(dataset.corruption_control(episode, 'open_jaws'), include_trace=True)
    assert not negative['replayed_success']
    assert negative['first_divergence'] is not None
    assert not negative['outcome_agrees']
    assert episode == before


def test_real_mujoco_native_replay_frame():
    if importlib.util.find_spec('mujoco') is None or os.environ.get('MUJOCO_GL') not in {'osmesa', 'egl'}:
        if os.environ.get('ACADEMY_REAL_RENDER_TESTS') == '1':
            pytest.fail('Native MuJoCo/OSMesa/EGL prerequisites missing')
        pytest.skip('Native frame test requires MuJoCo and OSMesa/EGL/EGL')
    from PIL import Image
    import numpy as np
    episode = dataset.collect_episode(stride=50)
    before = deepcopy(episode)
    first = np.asarray(Image.open(BytesIO(dataset.render_replay_frame(episode, 0))).convert('RGB'))
    last = np.asarray(Image.open(BytesIO(dataset.render_replay_frame(episode, len(episode['rows'])-1))).convert('RGB'))
    assert first.shape == last.shape == (360, 640, 3)
    assert first.std() > 5 and last.std() > 5
    assert np.mean(np.abs(first.astype(float) - last.astype(float))) > .05
    assert episode == before
