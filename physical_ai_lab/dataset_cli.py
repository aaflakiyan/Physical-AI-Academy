"""Generate JSON trajectories and verify commanded-action replay in MuJoCo."""
import argparse
import json
from pathlib import Path
from .dataset import collect_episode, replay_episode


def main():
    parser = argparse.ArgumentParser(description='Record and replay MuJoCo demonstrations')
    parser.add_argument('--out', type=Path, default=Path('results/lab06.json'))
    parser.add_argument('--stride', type=int, default=10)
    parser.add_argument('--object-x', type=float, default=0.0)
    args = parser.parse_args()
    episode = collect_episode(object_x=args.object_x, stride=args.stride)
    replay = replay_episode(episode)
    result = {'episode': episode, 'replay': replay}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'samples': replay['samples'],
                      'recorded_success': replay['recorded_success'],
                      'replay': replay}, indent=2))
    if not replay['within_tolerance'] or not replay['outcome_agrees']:
        raise SystemExit('FAIL: recorded action sequence does not reproduce observed physics')


if __name__ == '__main__':
    main()
