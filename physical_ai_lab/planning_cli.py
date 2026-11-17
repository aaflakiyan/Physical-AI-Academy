"""Run reproducible Lab 03 A* and unplanned baseline rollouts."""
import argparse
import json
from pathlib import Path
from .planning_engine import PlanningLab


def evaluate(mode, steps):
    lab = PlanningLab()
    initial = lab.create_plan(mode)
    if not initial['planning'].get('success'):
        return {'mode': mode, 'planning': initial['planning']}
    for i in range(0, steps, 100):
        final = lab.step(min(100, steps-i))
        if final['completed'] and final['success']:
            break
    return {
        'mode': mode, 'success': final['success'],
        'completed': final['completed'], 'error_m': final['error_m'],
        'physics_contacts': final['mujoco_contacts'],
        'collision_steps': final['collision_steps'],
        'minimum_clearance_m': final['minimum_clearance_m'],
        'time_s': final['time_s'], 'planning': final['planning'],
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--steps', type=int, default=1800)
    p.add_argument('--out', type=Path, default=Path('results/lab03.json'))
    args = p.parse_args()
    if not 1 <= args.steps <= 100000:
        p.error('--steps must be between 1 and 100000')
    results = {mode: evaluate(mode, args.steps) for mode in ('astar', 'direct')}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2))
    if not results['astar']['success'] or results['astar']['collision_steps']:
        raise SystemExit('FAIL: planned rollout did not reach safely')


if __name__ == '__main__':
    main()
