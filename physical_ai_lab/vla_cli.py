"""Lab 08 command line contract/physics benchmark and optional local policy service."""
import argparse
import json
from pathlib import Path
from .vla_bridge import compare, rollout, external_rollout


def main():
    parser = argparse.ArgumentParser(description='Lab 08 validated action gateway; no pretrained VLA bundled')
    parser.add_argument('--mode', choices=('reference', 'hold', 'compare', 'local-http'), default='compare')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--episodes', type=int, default=8)
    parser.add_argument('--endpoint', default='http://127.0.0.1:8765/predict')
    parser.add_argument('--min-reference-success', type=float, default=0.0)
    parser.add_argument('--out', type=Path, default=Path('results/lab08.json'))
    args = parser.parse_args()
    if args.mode == 'compare':
        result = compare(seed=args.seed, episodes=args.episodes)
        if result['comparisons']['reference']['success_rate'] < args.min_reference_success:
            raise RuntimeError('Scripted reference did not meet the regression success threshold')
    elif args.mode == 'local-http':
        result = external_rollout(endpoint=args.endpoint, seed=args.seed)
    else:
        result = rollout(mode=args.mode, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps({'result': str(args.out), 'summary': {k: v for k, v in result.items() if k != 'trace'}}, indent=2))


if __name__ == '__main__':
    main()
