"""Lab 06: auditable timestamped trajectories gathered from a real MuJoCo episode.

No learned policy is implied: the demonstrator is a deterministic scripted
controller, and trajectories are observations of MuJoCo, not fabricated poses.
"""
import math

from .grasping import GraspLab, PROTOCOL

SCHEMA_VERSION = '1.0'
FRAME = 'world: x right, y forward, z up (metres); angles radians'
MAX_RECORDS = 100_000


def collect_episode(*, object_x: float = 0.0, stride: int = 10, close: bool = True,
                    lift: bool = True):
    if not isinstance(stride, int) or not 1 <= stride <= 100:
        raise ValueError('stride must be an integer from 1 to 100 simulation steps')
    lab = GraspLab(object_x=object_x)
    rows = []
    for stage_name, lift_target, jaw_target, ticks in PROTOCOL:
        lift_target = lift_target if lift else 0.
        jaw_target = jaw_target if close else 0.
        lab.set_command(lift_m=lift_target, jaw_closure_m=jaw_target)
        for done in range(0, ticks, stride):
            snap = lab.step(min(stride, ticks-done))
            rows.append({
                't_s': snap['time_s'], 'stage': stage_name,
                'observation': {
                    'object_xyz_m': snap['object_xyz_m'],
                    'object_elevation_m': snap['object_elevation_m'],
                    'gripper_lift_m': snap['gripper_lift_m'],
                    'jaw_closure_m': snap['jaw_closure_m'],
                    'jaw_contacts': snap['jaw_contacts'],
                    'jaw_normal_forces_N': snap['jaw_normal_forces_N'],
                },
                'action': {'lift_target_m': float(lift_target),
                           'jaw_closure_target_m': float(jaw_target)},
                'success': snap['success'],
                'simulation_steps': int(min(stride, ticks-done)),
            })
    episode = {
        'schema_version': SCHEMA_VERSION,
        'source': 'MuJoCo/parallel_gripper.xml; scripted controller',
        'units': {'length': 'm', 'time': 's', 'contact_normal_force': 'N'},
        'coordinate_frame': FRAME,
        'physics_timestep_s': float(lab.model.opt.timestep),
        'initial_object_x_m': float(object_x),
        'close_enabled': bool(close), 'lift_enabled': bool(lift),
        'rows': rows,
        'result': {'success': lab.snapshot()['success'],
                   'final_object_elevation_m': lab.snapshot()['object_elevation_m'],
                   'contacts_ever_seen': lab.snapshot()['contacts_ever_seen']},
    }
    validate_episode(episode)
    return episode


def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate_episode(episode):
    """Raise ValueError for common reproducibility and safety-contract errors."""
    if not isinstance(episode, dict) or episode.get('schema_version') != SCHEMA_VERSION:
        raise ValueError('Unsupported episode schema_version')
    if episode.get('coordinate_frame') != FRAME:
        raise ValueError('Missing or unsupported coordinate-frame declaration')
    if episode.get('units') != {'length': 'm', 'time': 's', 'contact_normal_force': 'N'}:
        raise ValueError('Wrong or missing units')
    initial_x = episode.get('initial_object_x_m')
    if not _finite_number(initial_x) or not -.25 <= initial_x <= .25:
        raise ValueError('Invalid initial object position')
    if not isinstance(episode.get('close_enabled'), bool) or not isinstance(episode.get('lift_enabled'), bool):
        raise ValueError('Missing protocol flags')
    dt = episode.get('physics_timestep_s')
    if not _finite_number(dt) or dt <= 0 or dt > 0.1:
        raise ValueError('Invalid physics time step')
    rows = episode.get('rows')
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_RECORDS:
        raise ValueError('Invalid or empty trajectory')
    last_time = 0.0
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f'row {index}: must be an object')
        t = row.get('t_s')
        steps = row.get('simulation_steps')
        if not _finite_number(t) or t <= last_time:
            raise ValueError(f'row {index}: timestamps must increase')
        if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= 100:
            raise ValueError(f'row {index}: invalid step count')
        if abs((t-last_time) - steps*dt) > 0.000011:
            raise ValueError(f'row {index}: timestamp/sample-rate mismatch')
        last_time = t
        obs, act = row.get('observation'), row.get('action')
        if not isinstance(obs, dict) or not isinstance(act, dict):
            raise ValueError(f'row {index}: missing action or observation')
        if row.get('stage') not in {'settle', 'close', 'lift', 'hold'}:
            raise ValueError(f'row {index}: unknown stage')
        if not isinstance(row.get('success'), bool):
            raise ValueError(f'row {index}: invalid outcome flag')
        for k, lower, upper in (('lift_target_m', 0, .18),
                                ('jaw_closure_target_m', 0, .057)):
            val = act.get(k)
            if not _finite_number(val) or not lower <= val <= upper:
                raise ValueError(f'row {index}: invalid {k}')
        for k, length in (('object_xyz_m', 3), ('jaw_closure_m', 2),
                          ('jaw_normal_forces_N', 2), ('jaw_contacts', 2)):
            vec = obs.get(k)
            if not isinstance(vec, list) or len(vec) != length:
                raise ValueError(f'row {index}: invalid {k}')
            if k == 'jaw_contacts':
                if any(not isinstance(x, bool) for x in vec):
                    raise ValueError(f'row {index}: jaw_contacts must be booleans')
            elif any(not _finite_number(x) for x in vec):
                raise ValueError(f'row {index}: nonfinite {k}')
        for k in ('object_elevation_m', 'gripper_lift_m'):
            if not _finite_number(obs.get(k)):
                raise ValueError(f'row {index}: invalid {k}')
    if not isinstance(episode.get('result'), dict) or not isinstance(episode['result'].get('success'), bool):
        raise ValueError('Missing final result')
    if episode['result']['success'] != rows[-1]['success']:
        raise ValueError('Final result disagrees with last sampled state')
    return True


def replay_episode(episode, *, position_tolerance_m: float = .002):
    """Repeat recorded actions in a fresh simulator, and compare observations.

    Replays the *commands*, not the recorded object positions. Different MuJoCo
    builds may lead to small numerical differences; tolerance is explicit.
    """
    validate_episode(episode)
    lab = GraspLab(object_x=episode['initial_object_x_m'])
    diffs = []
    for row in episode['rows']:
        a = row['action']
        lab.set_command(lift_m=a['lift_target_m'],
                        jaw_closure_m=a['jaw_closure_target_m'])
        s = lab.step(row['simulation_steps'])
        diffs.extend(abs(x-y) for x, y in zip(s['object_xyz_m'],row['observation']['object_xyz_m']))
    max_error = max(diffs)
    return {'max_position_error_m': max_error,
            'within_tolerance': max_error <= position_tolerance_m,
            'replayed_success': lab.snapshot()['success'],
            'recorded_success': episode['result']['success'],
            'outcome_agrees': lab.snapshot()['success'] == episode['result']['success'],
            'samples': len(episode['rows'])}
