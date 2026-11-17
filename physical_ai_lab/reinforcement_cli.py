"""Headless Lab 07 benchmark. Prints actual MuJoCo evaluation measurements."""
import argparse
import json
from pathlib import Path
from .reinforcement import benchmark, save_checkpoint


def main():
    parser = argparse.ArgumentParser(description='Train and test tabular Q-learning in MuJoCo')
    parser.add_argument('--episodes', type=int, default=800)
    parser.add_argument('--eval-episodes', type=int, default=24)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--out', type=Path, default=Path('results/lab07.json'))
    parser.add_argument('--checkpoint', type=Path, default=Path('results/lab07-policy.json'))
    args = parser.parse_args()
    policy, result = benchmark(args.episodes, args.seed, args.eval_episodes)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    save_checkpoint(policy, args.checkpoint)
    print(json.dumps({
        'training_episodes': args.episodes,
        'training_success_rate_last_100': result['success_rate_last_100'],
        'held_out_test_episodes': args.eval_episodes,
        'success_by_method': {k: v['success_rate'] for k, v in result['paired_baselines'].items()},
        'results': str(args.out), 'checkpoint': str(args.checkpoint),
    }, indent=2))


if __name__ == '__main__':
    main()
