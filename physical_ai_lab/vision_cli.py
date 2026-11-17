"""Reproducible comparison of clean, noisy, miscalibrated and occluded sensing."""
import argparse
import json
from pathlib import Path
from .vision_engine import VisionReachingLab

CONDITIONS = {
    'clean_camera': {},
    'camera_jitter_4px': {'jitter_px': 4.0},
    'calibration_shift_12px': {'calibration_bias_px': 12.0},
    'occlusion_75pct': {'occlusion': 0.75},
    'fully_occluded': {'occlusion': 1.0},
    'oracle_coordinates': {'vision_enabled': False},
}


def main():
    parser = argparse.ArgumentParser(description='Run Lab 02 MuJoCo camera-sensing experiments')
    parser.add_argument('--steps', type=int, default=1000)
    parser.add_argument('--out', default='results/lab02.json')
    args = parser.parse_args()
    if not 1 <= args.steps <= 20000:
        parser.error('--steps must be between 1 and 20000')
    lab = VisionReachingLab(seed=42)
    trials = []
    for name, settings in CONDITIONS.items():
        options = {'vision_enabled': True, 'occlusion': 0, 'jitter_px': 0,
                   'calibration_bias_px': 0}
        options.update(settings)
        lab.configure_vision(**options)
        lab.reset(seed=42)
        for k in range(0, args.steps, 10):
            lab.step(min(10, args.steps - k))
        state = lab.snapshot()
        trials.append({'condition': name,
                       'final_tip_error_m': state['error_m'],
                       'reached': state['success'],
                       'detection_rate': state['vision']['detection_rate'],
                       'last_localisation_error_m': state['vision']['localisation_error_m']})
    report = {'engine': 'MuJoCo', 'camera': 'synthetic RGB projection from MuJoCo target site',
              'steps_per_trial': args.steps, 'seed': 42, 'trials': trials}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
