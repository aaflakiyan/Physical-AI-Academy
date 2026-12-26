import copy
import pytest
from physical_ai_lab.dataset import FRAME, validate_episode, SCHEMA_VERSION


def example():
    return {'schema_version': SCHEMA_VERSION, 'source': 'test',
            'units': {'length': 'm', 'time': 's', 'contact_normal_force': 'N'},
            'coordinate_frame': FRAME, 'physics_timestep_s': 0.002,
            'initial_object_x_m': 0.0, 'close_enabled': True, 'lift_enabled': True,
            'rows': [
                {'t_s': .02, 'simulation_steps': 10, 'stage': 'settle',
                 'observation': {'object_xyz_m': [0, 0, .029],
                                 'object_elevation_m': 0.0, 'gripper_lift_m': 0.0,
                                 'jaw_closure_m': [0, 0], 'jaw_contacts': [False, False],
                                 'jaw_normal_forces_N': [0, 0]},
                 'action': {'lift_target_m': 0., 'jaw_closure_target_m': 0.}, 'success': False},
                {'t_s': .04, 'simulation_steps': 10, 'stage': 'close',
                 'observation': {'object_xyz_m': [0, 0, .029],
                                 'object_elevation_m': 0., 'gripper_lift_m': 0.,
                                 'jaw_closure_m': [.02, .02], 'jaw_contacts': [False, False],
                                 'jaw_normal_forces_N': [0, 0]},
                 'action': {'lift_target_m': 0., 'jaw_closure_target_m': .02}, 'success': False},
            ], 'result': {'success': False, 'final_object_elevation_m': 0.0}}


def test_valid_episode():
    assert validate_episode(example())


@pytest.mark.parametrize('change', [
    lambda e: e.update(schema_version='bad'),
    lambda e: e['units'].update(length='mm'),
    lambda e: e.update(coordinate_frame='camera'),
    lambda e: e.update(initial_object_x_m=float('nan')),
    lambda e: e.pop('lift_enabled'),
    lambda e: e['rows'][1].update(t_s=.02),
    lambda e: e['rows'][1].update(t_s=.05),
    lambda e: e['rows'][0]['action'].update(jaw_closure_target_m=1.),
    lambda e: e['rows'][0]['observation'].update(object_xyz_m=[float('nan'), 0, 0]),
    lambda e: e['rows'][0]['observation'].update(jaw_contacts=[1, 0]),
    lambda e: e['rows'][0].update(success=1),
    lambda e: e['result'].update(success=True),
])
def test_corrupt_episode_rejected(change):
    episode = example()
    change(episode)
    with pytest.raises(ValueError):
        validate_episode(episode)
