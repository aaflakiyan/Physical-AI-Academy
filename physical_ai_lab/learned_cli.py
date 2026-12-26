"""Train or load a Lab 07 checkpoint and test it through the HTTP action gateway."""
import argparse
import json
from pathlib import Path
from .learned_adapter import benchmark, load_policy, paired_benchmark
from .reinforcement import save_checkpoint

def main():
    p=argparse.ArgumentParser(description='Real MuJoCo learned-policy HTTP benchmark; not pretrained VLA')
    p.add_argument('--checkpoint',type=Path)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--transport',choices=('direct','http','paired'),default='http',
                   help='HTTP policy service (default) or in-process reference comparison')
    p.add_argument('--episodes',type=int,default=8)
    p.add_argument('--train-episodes',type=int,default=800)
    p.add_argument('--min-success',type=float,default=0.0)
    p.add_argument('--out',type=Path,default=Path('results/lab09.json'))
    a=p.parse_args()
    if not 0 <= a.min_success <= 1:
        p.error('min-success must be within [0,1]')
    policy=load_policy(a.checkpoint) if a.checkpoint else None
    if a.transport == 'paired':
        policy,result=paired_benchmark(seed=a.seed, episodes=a.episodes,
                                       training_episodes=a.train_episodes, policy=policy)
    else:
        policy,result=benchmark(seed=a.seed,episodes=a.episodes,
                            training_episodes=a.train_episodes,policy=policy,transport=a.transport)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
    if not a.checkpoint:
        save_checkpoint(policy,a.out.with_name('lab09-trained-policy.json'))
    if a.transport == 'paired':
        print(json.dumps({k: {m: v for m,v in x.items() if m != 'results'} for k,x in result['comparisons'].items()},indent=2))
        if min(result['comparisons'][k]['success_rate'] for k in ('direct','http')) < a.min_success:
            raise RuntimeError('Learned policy success below requested threshold')
        return
    if result['success_rate'] < a.min_success:
        raise RuntimeError(f"Success {result['success_rate']:.3f} below {a.min_success:.3f}")
    print(json.dumps({k:result[k] for k in ('model_type','episodes','success_rate','mean_final_error_m')},indent=2))
if __name__=='__main__':
    main()
