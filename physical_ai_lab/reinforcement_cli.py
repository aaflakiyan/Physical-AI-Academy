"""Headless Lab 07 benchmark. Prints actual MuJoCo evaluation measurements."""
import argparse
import json
from pathlib import Path
from .reinforcement import benchmark, save_checkpoint


def assert_learning_gate(result: dict, *, min_success: float, min_improvement: float) -> None:
    """Fail CI when physics rollout quality falls below an explicitly chosen bar."""
    import math
    if (not math.isfinite(min_success) or not 0 <= min_success <= 1 or
        not math.isfinite(min_improvement) or not 0 <= min_improvement <= 1):
        raise ValueError('gate thresholds must be finite in [0, 1]')
    rates = result['paired_baselines']
    trained = float(rates['q_learning']['success_rate'])
    random = float(rates['untrained_random']['success_rate'])
    if trained < min_success:
        raise ValueError(f'Q-learning success {trained:.3f} is below {min_success:.3f}')
    if trained - random < min_improvement:
        raise ValueError(f'Q-learning improvement over random {trained - random:.3f} is below {min_improvement:.3f}')


def main():
    parser = argparse.ArgumentParser(description='Train and test tabular Q-learning in MuJoCo')
    parser.add_argument('--episodes', type=int, default=800)
    parser.add_argument('--eval-episodes', type=int, default=24)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--min-success', type=float, default=0.0, help='minimum held-out success rate (CI gate)')
    parser.add_argument('--min-improvement', type=float, default=0.0, help='minimum success-rate advantage over random (CI gate)')
    parser.add_argument('--out', type=Path, default=Path('results/lab07.json'))
    parser.add_argument('--checkpoint', type=Path, default=Path('results/lab07-policy.json'))
    args = parser.parse_args()
    policy, result = benchmark(args.episodes, args.seed, args.eval_episodes)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    save_checkpoint(policy, args.checkpoint)
    assert_learning_gate(result, min_success=args.min_success, min_improvement=args.min_improvement)
    print(json.dumps({
        'training_episodes': args.episodes,
        'training_success_rate_last_100': result['success_rate_last_100'],
        'held_out_test_episodes': args.eval_episodes,
        'success_by_method': {k: v['success_rate'] for k, v in result['paired_baselines'].items()},
        'results': str(args.out), 'checkpoint': str(args.checkpoint),
    }, indent=2))


if __name__ == '__main__':
    main()
