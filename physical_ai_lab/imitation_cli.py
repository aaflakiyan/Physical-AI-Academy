"""Lab 04 CLI: train offline and test student and teacher in the real MuJoCo loop."""
import argparse
import json
from pathlib import Path
import numpy as np

from .imitation import train_and_evaluate
from .engine import ReachingLab


def rollout(mode, model, steps=2000, *, target=(0.45, 0.35), record=False):
    from .kinematics import reachable
    if mode not in ('teacher', 'student', 'zero'):
        raise ValueError('Unknown controller')
    if not isinstance(steps, int) or not 1 <= steps <= 4000:
        raise ValueError('steps must be 1..4000')
    if not reachable(target):
        raise ValueError('Target must lie in the reachable annulus')
    lab = ReachingLab(target=target)
    trace = []
    if record:
        trace.append(lab.snapshot())
    # The same MuJoCo dynamics; only the controller changes.
    dt = float(lab.model.opt.timestep)
    for t in range(steps):
        if t % 5 == 0:
            q = lab.data.qpos[:2].copy()
            if mode == 'student':
                dq = model.predict(q, lab.target)
            elif mode == 'zero':
                dq = np.zeros(2)
            else:
                from .kinematics import dls_velocity
                dq = dls_velocity(q, lab.target, gain=lab.gain)
            lab.data.ctrl[:2] = np.clip(q + 5*dt*dq, -3.12, 3.12)
        lab.mujoco.mj_step(lab.model, lab.data)
        if record and ((t + 1) % 20 == 0 or t + 1 == steps):
            trace.append(lab.snapshot())
    snap = lab.snapshot()
    report = {'success': snap['success'], 'final_error_m': snap['error_m'],
              'time_s': snap['time_s'], 'controller': mode,
              'control_period_s': 5 * dt}
    if record:
        report['trace'] = trace
        report['initial_error_m'] = trace[0]['error_m']
    return report


def compare_rollouts(model, steps=2000, *, target=(0.45, 0.35)):
    """Independent fresh MuJoCo instances, identical reset and target."""
    return {name: rollout(name, model, steps, target=target, record=True)
            for name in ('teacher', 'student', 'zero')}


def main():
    p = argparse.ArgumentParser(description='Behaviour cloning from DLS demonstrations')
    p.add_argument('--samples', type=int, default=5000)
    p.add_argument('--steps', type=int, default=2000)
    p.add_argument('--out', type=Path, default=Path('results/lab04.json'))
    args = p.parse_args()
    model, evaluation = train_and_evaluate(n=args.samples)
    results = {'offline': evaluation,
               'rollouts': {name: rollout(name, model, args.steps)
                            for name in ('teacher', 'student', 'zero')}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2))
    if not evaluation['improves_on_zero_action']:
        raise SystemExit('FAIL: the student does not beat the zero-action baseline')
    if not results['rollouts']['teacher']['success'] or not results['rollouts']['student']['success']:
        raise SystemExit('FAIL: a teacher or student failed the default MuJoCo reaching benchmark')


if __name__ == '__main__':
    main()
