"""Capture an *authentic* MuJoCo camera image of the Academy robot.

Requires optional full rendering dependencies and an OpenGL context:
    pip install -e '.[render]'
    MUJOCO_GL=osmesa python scripts/render_mujoco.py --lab lab03
On Linux software GL may also require OS package libosmesa6.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--lab', choices=['lab01','lab03'], default='lab03')
    parser.add_argument('--out', type=Path, default=Path('assets/mujoco-lab03.png'))
    args = parser.parse_args()
    import mujoco
    from physical_ai_lab.engine import ReachingLab
    from physical_ai_lab.planning_engine import PlanningLab
    lab = PlanningLab() if args.lab == 'lab03' else ReachingLab()
    if args.lab == 'lab03':
        lab.create_plan('astar')
        lab.step(100)
    renderer = mujoco.Renderer(lab.model, width=800, height=600)
    try:
        renderer.update_scene(lab.data, camera='top')
        pixels = renderer.render()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(pixels).save(args.out)
    finally:
        renderer.close()
    print(f'Actual MuJoCo RGB render saved: {args.out}')

if __name__ == '__main__':
    main()
