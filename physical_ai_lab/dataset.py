"""Lab 06: auditable timestamped trajectories gathered from a real MuJoCo episode.

No learned policy is implied: the demonstrator is a deterministic scripted
controller, and trajectories are observations of MuJoCo, not fabricated poses.
"""
import math
from copy import deepcopy

from .grasping import GraspLab, PROTOCOL

SCHEMA_VERSION = '1.0'
FRAME = 'world: x right, y forward, z up (metres); angles radians'
MAX_RECORDS = 100_000
MAX_REPLAY_STEPS = 12_500  # bounded CPU teaching workload


def collect_episode(*, object_x: float = 0.0, stride: int = 10, close: bool = True,
                    lift: bool = True):
    if not isinstance(stride, int) or isinstance(stride, bool) or not 1 <= stride <= 100:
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
    elevation = episode['result'].get('final_object_elevation_m')
    if not _finite_number(elevation) or abs(elevation - rows[-1]['observation']['object_elevation_m']) > .000011:
        raise ValueError('Final elevation disagrees with last sampled state')
    return True


def inspect_episode(episode):
    """Summarise validated samples; never infer unobserved contact events."""
    validate_episode(episode)
    rows = episode['rows']
    dt = episode['physics_timestep_s']
    gaps = [row['simulation_steps'] * dt for row in rows]
    stages = {}
    for row in rows:
        entry = stages.setdefault(row['stage'], {'samples': 0, 'bilateral_contact_samples': 0})
        entry['samples'] += 1
        entry['bilateral_contact_samples'] += int(all(row['observation']['jaw_contacts']))
    return {'samples': len(rows), 'physics_steps': sum(row['simulation_steps'] for row in rows),
            'duration_s': rows[-1]['t_s'], 'min_interval_s': min(gaps), 'max_interval_s': max(gaps),
            'mean_sample_rate_hz': len(rows) / rows[-1]['t_s'],
            'max_sampled_elevation_m': max(row['observation']['object_elevation_m'] for row in rows),
            'bilateral_contact_sample_fraction': sum(all(row['observation']['jaw_contacts']) for row in rows) / len(rows),
            'stages': stages, 'recorded_success': episode['result']['success']}


def corruption_control(episode, kind):
    """Work on a copy: distinguish malformed data from valid changed commands."""
    validate_episode(episode)
    altered = deepcopy(episode)
    if kind == 'timestamp':
        altered['rows'][0]['t_s'] = 0.0
    elif kind == 'units':
        altered['units']['length'] = 'mm'
    elif kind == 'open_jaws':
        for row in altered['rows']:
            row['action']['jaw_closure_target_m'] = 0.0
        altered['close_enabled'] = False
    else:
        raise ValueError('Unknown corruption control')
    return altered


def _replay_lab(episode):
    validate_episode(episode)
    if sum(row['simulation_steps'] for row in episode['rows']) > MAX_REPLAY_STEPS:
        raise ValueError('Episode exceeds the bounded replay step budget')
    lab = GraspLab(object_x=episode['initial_object_x_m'])
    if not math.isclose(float(lab.model.opt.timestep), episode['physics_timestep_s'], rel_tol=0, abs_tol=1e-10):
        raise ValueError('Recorded physics timestep does not match the replay model')
    return lab


def _apply_row(lab, row):
    action = row['action']
    lab.set_command(lift_m=action['lift_target_m'], jaw_closure_m=action['jaw_closure_target_m'])
    return lab.step(row['simulation_steps'])


def replay_episode(episode, *, position_tolerance_m: float = .002, include_trace=False):
    """Repeat recorded actions in a fresh simulator, and compare observations.

    Replays the *commands*, not the recorded object positions. Different MuJoCo
    builds may lead to small numerical differences; tolerance is explicit.
    """
    if not _finite_number(position_tolerance_m) or position_tolerance_m <= 0:
        raise ValueError('Position tolerance must be finite and positive')
    lab = _replay_lab(episode)
    trace = []
    max_error = 0.0
    first_divergence = None
    for index, row in enumerate(episode['rows']):
        state = _apply_row(lab, row)
        if abs(state['time_s'] - row['t_s']) > .000011:
            raise ValueError(f'row {index}: replay timestamp differs from recording')
        if len(state['object_xyz_m']) != 3 or not all(_finite_number(x) for x in state['object_xyz_m']):
            raise RuntimeError('Replay produced a nonfinite or invalid object position')
        error = max(abs(x-y) for x, y in zip(state['object_xyz_m'], row['observation']['object_xyz_m']))
        max_error = max(max_error, error)
        if first_divergence is None and error > position_tolerance_m:
            first_divergence = {'index': index, 't_s': state['time_s'], 'error_m': error}
        if include_trace:
            trace.append({'t_s': state['time_s'], 'observation': {
                key: state[key] for key in row['observation'] if key in (
                    'object_xyz_m', 'object_elevation_m', 'gripper_lift_m',
                    'jaw_closure_m', 'jaw_contacts', 'jaw_normal_forces_N')
            }, 'max_coordinate_error_m': error, 'success': state['success']})
    final = lab.snapshot()
    result = {'max_position_error_m': max_error,
              'within_tolerance': max_error <= position_tolerance_m,
              'replayed_success': final['success'],
              'recorded_success': episode['result']['success'],
              'outcome_agrees': final['success'] == episode['result']['success'],
              'samples': len(episode['rows']), 'first_divergence': first_divergence}
    if include_trace:
        result['trace'] = trace
    return result


def render_replay_frame(episode, index):
    """Recompute through the selected row and render the actual MJCF scene.

    Caller must use the app's dedicated GL thread. No recorded pose is applied.
    """
    from io import BytesIO
    from PIL import Image
    lab = _replay_lab(episode)
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(episode['rows']):
        raise ValueError('Frame index outside episode')
    for row in episode['rows'][:index + 1]:
        _apply_row(lab, row)
    renderer = lab.mj.Renderer(lab.model, height=360, width=640)
    try:
        renderer.update_scene(lab.data, camera='overview')
        rgb = renderer.render().copy()
    finally:
        renderer.close()
    output = BytesIO()
    Image.fromarray(rgb).save(output, format='JPEG', quality=85)
    return output.getvalue()
