"""Headless Lab 10 baseline and optional real MuJoCo camera capture."""
import argparse
import json
from pathlib import Path
from .embodiment import CameraReaching, reference_rollout


def main():
    p = argparse.ArgumentParser(description='Lab 10 multi-joint action and RGB camera fixture')
    p.add_argument('--steps', type=int, default=250)
    p.add_argument('--out', default='results/lab10.json')
    p.add_argument('--image', default=None, help='Optional real MuJoCo camera PNG (requires full mujoco/OpenGL)')
    args = p.parse_args()
    result = reference_rollout(steps=args.steps)
    if args.image:
        from PIL import Image
        env = CameraReaching(render=True)
        try:
            image = env.image_rgb()
            dest = Path(args.image)
            dest.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(image).save(dest)
            result['rendered_image'] = str(dest)
        finally:
            env.close()
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=2))
    print(json.dumps({k:v for k,v in result.items() if k != 'trace'}, indent=2))
    if not result['success']:
        raise SystemExit('Reference control did not reach the target')


if __name__ == '__main__':
    main()
