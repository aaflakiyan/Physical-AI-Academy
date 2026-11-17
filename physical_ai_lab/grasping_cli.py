"""Reproducible physics benchmark for Lab 05."""
import argparse
import json
from pathlib import Path
from .grasping import run_protocol


def evaluate():
    return {
        'grasp': run_protocol(object_x=0),
        'miss': run_protocol(object_x=.18),
        'open_jaws': run_protocol(object_x=0, close=False),
        'no_lift': run_protocol(object_x=0, lift=False),
    }


def main():
    parser = argparse.ArgumentParser(description='Physical AI Academy grasping benchmark')
    parser.add_argument('--out', type=Path, default=Path('results/lab05.json'))
    args = parser.parse_args()
    results = evaluate()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2) + '\n')
    summary = {key: {'success': val['final']['success'],
                     'elevation_m': val['final']['object_elevation_m'],
                     'jaw_contacts': val['final']['jaw_contacts']} for key, val in results.items()}
    print(json.dumps(summary, indent=2))
    if not summary['grasp']['success']:
        raise SystemExit('FAIL: free object was not securely lifted by both jaws')
    if any(summary[k]['success'] for k in ('miss', 'open_jaws', 'no_lift')):
        raise SystemExit('FAIL: negative control was incorrectly marked successful')


if __name__ == '__main__':
    main()
