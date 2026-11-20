"""Render a fixed-focus blur comparison on preselected NYU development images."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform

import h5py
import numpy as np
import scipy
from scipy.ndimage import gaussian_filter

from diagnose_nyu_dev import AUDIT, require, validate_summary, write_json
from evaluate_nyu_frozen_local_edges import FREEZE
from evaluate_nyu_local_edges import ROOT, edge_strength, gated
from nyu_protocol import load_split
from pilot_nyu_edge_refinement import PILOT, refine
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

CONFIG = ROOT / 'assets/diagnostics/dev_background_blur_20261120.json'


def focus_distance(depth, focus_xy, radius):
    x_coord, y_coord = focus_xy
    require(radius <= x_coord < depth.shape[1] - radius and radius <= y_coord < depth.shape[0] - radius,
            'Focus patch is outside the image')
    distance = float(np.median(depth[y_coord - radius:y_coord + radius + 1, x_coord - radius:x_coord + radius + 1]))
    require(np.isfinite(distance) and distance > 0, 'Invalid baseline focus distance')
    return distance


def render_blur(rgb, blurred_rgb, depth, focus_m, margin_m, ramp_m):
    require(np.isfinite(depth).all(), 'Non-finite depth')
    weight = np.clip((depth - focus_m - margin_m) / ramp_m, 0, 1)
    weight = weight ** 2 * (3 - 2 * weight)
    rendered = rgb + weight[..., None] * (blurred_rgb - rgb)
    return np.rint(rendered).clip(0, 255).astype(np.uint8)


def plot_comparison(output, case, rgb, original, refined, difference, focus_m, settings):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    source = case['index_matlab_one_based']
    x0, y0, x1, y1 = case['roi_xyxy']
    figure, axes = plt.subplots(2, 3, figsize=(13, 7.3), layout='constrained')
    for axis, frame, title in zip(axes[0], (rgb, original, refined),
                                  ('Input RGB', 'Blur from original depth', 'Blur from refined depth')):
        axis.imshow(frame)
        axis.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec='#ffd166', lw=1.1))
        axis.set_title(title)
    axes[0, 0].scatter(*case['focus_xy'], s=80, c='#ffd166', marker='+', linewidths=1.8)
    roi = np.s_[y0:y1, x0:x1]
    for axis, frame, title in zip(axes[1, :2], (original, refined), ('Original · same crop', 'Refined · same crop')):
        axis.imshow(frame[roi], interpolation='nearest')
        axis.set_title(title)
    shown = axes[1, 2].imshow(difference[roi], cmap='magma', vmin=0, vmax=settings['difference_color_max_dn'],
                             interpolation='nearest')
    axes[1, 2].set_title('Absolute RGB change · same crop')
    figure.colorbar(shown, ax=axes[1, 2], shrink=.7, label='Max channel change (0–255 levels)')
    for axis in axes.flat:
        axis.axis('off')
    figure.suptitle(f"NYU dev {source:04d} · {case['label']}   |   Shared focus {focus_m:.2f} m   |   "
                    f"Gaussian σ = {settings['max_blur_sigma_px']:g} px", fontsize=15)
    name = f'nyu_{source:04d}_comparison.png'
    figure.savefig(output / name, dpi=125, facecolor='white')
    plt.close(figure)
    return name


def compare(run, data, splits, output):
    from PIL import Image

    require(not output.exists(), 'Output must be new')
    settings, freeze, pilot = (json.loads(path.read_text()) for path in (CONFIG, FREEZE, PILOT))
    require(settings['split'] == 'dev', 'This demonstration accepts only development cases')
    summary = json.loads((run / 'summary.json').read_text())
    require(summary['split'] == 'dev' and summary['sample_count'] == 795, 'Expected the full frozen dev795 run')
    for name, expected in freeze['bound_files_sha256'].items():
        require(sha256(ROOT / name) == expected, f'Frozen file differs: {name}')
    hashes = {'config': sha256(CONFIG), 'runner': sha256(Path(__file__)), 'freeze': sha256(FREEZE),
              'data': sha256(data), 'splits': sha256(splits), 'development_audit': sha256(AUDIT),
              'baseline_summary': sha256(run / 'summary.json'), 'predictions': sha256(run / 'pred_depths.npy')}
    require(hashes['data'] == NYU_SHA256 and hashes['splits'] == SPLITS_SHA256, 'NYU asset hash mismatch')
    audit = next(row for row in json.loads(AUDIT.read_text())['runs'] if row['split'] == 'dev')['downloaded_files_sha256']
    require(hashes['predictions'] == audit['pred_depths.npy'] and hashes['baseline_summary'] == audit['summary.json'],
            'Frozen development run differs')
    indices = load_split(splits, 'dev')
    validate_summary(summary, indices)
    positions = {int(index) + 1: position for position, index in enumerate(indices)}
    sources = [case['index_matlab_one_based'] for case in settings['cases']]
    require(len(set(sources)) == len(sources) and all(source in positions for source in sources), 'Invalid dev cases')
    predictions = np.load(run / 'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (795, 480, 640) and predictions.dtype == np.float32, 'Unexpected predictions')
    args = (pilot['radius_pixels'], pilot['epsilon_on_unit_luminance_squared'], pilot['blend_weight'])
    weights = np.asarray(pilot['luminance_weights_rgb'], dtype=np.float64) / 255
    margin, ramp = settings['sharp_margin_m'], settings['blur_ramp_width_m']
    sigma = settings['max_blur_sigma_px']
    require(margin >= 0 and ramp > 0 and sigma > 0, 'Invalid blur parameters')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'config.json').write_bytes(CONFIG.read_bytes())
    write_json(output / 'status.json', {'complete': False, 'split': 'dev'})
    started = datetime.now(timezone.utc).isoformat()
    records = []
    with h5py.File(data, 'r') as dataset:
        require(dataset['images'].shape == (1449, 3, 640, 480) and dataset['images'].dtype == np.uint8,
                'Unexpected NYU RGB axes or dtype')
        for case in settings['cases']:
            source = case['index_matlab_one_based']
            position = positions[source]
            rgb = np.asarray(dataset['images'][source - 1]).transpose(2, 1, 0)
            depth = predictions[position].astype(np.float64)
            require(np.isfinite(depth).all(), 'Non-finite prediction')
            mask = edge_strength(depth, freeze['prediction_mask_radius_px']) >= freeze['prediction_jump_threshold_m']
            guide = np.einsum('ijk,k->ij', rgb, weights)
            adjusted = gated(depth, refine(depth, guide, *args), mask)
            focus = focus_distance(depth, case['focus_xy'], settings['focus_patch_radius_px'])
            color = rgb.astype(np.float64)
            blurred = gaussian_filter(color, sigma=(sigma, sigma, 0), mode='reflect')
            original = render_blur(color, blurred, depth, focus, margin, ramp)
            refined = render_blur(color, blurred, adjusted, focus, margin, ramp)
            require(np.array_equal(original[~mask], refined[~mask]), 'Blur changed outside the refinement mask')
            absolute = np.abs(refined.astype(np.int16) - original.astype(np.int16))
            difference = absolute.max(axis=2)
            x0, y0, x1, y1 = case['roi_xyxy']
            require(0 <= x0 < x1 <= depth.shape[1] and 0 <= y0 < y1 <= depth.shape[0], 'Invalid crop')
            roi = np.s_[y0:y1, x0:x1]
            threshold = settings['display_change_threshold_dn']
            files = {}
            for name, pixels in [('rgb', rgb), ('original_blur', original), ('refined_blur', refined)]:
                filename = f'nyu_{source:04d}_{name}.png'
                Image.fromarray(pixels).save(output / filename)
                files[filename] = sha256(output / filename)
            comparison = plot_comparison(output, case, rgb, original, refined, difference, focus, settings)
            files[comparison] = sha256(output / comparison)
            records.append({**case, 'position_in_dev795': position, 'shared_focus_m': focus,
                            'rgb_array_sha256': hashlib.sha256(rgb.tobytes()).hexdigest(),
                            'prediction_mask_fraction': float(mask.mean()),
                            'depth_changed_fraction': float(np.mean(depth != adjusted)),
                            'render_changed_fraction': float(np.mean(difference > 0)),
                            'render_change_at_least_threshold_fraction': float(np.mean(difference >= threshold)),
                            'crop_change_at_least_threshold_fraction': float(np.mean(difference[roi] >= threshold)),
                            'render_mean_absolute_rgb_dn': float(absolute.mean()),
                            'render_max_absolute_rgb_dn': int(difference.max()),
                            'files_sha256': files})
    report = {'split': 'dev', 'scene_count': len(records), 'start_utc': started,
              'end_utc': datetime.now(timezone.utc).isoformat(), 'input_hashes': hashes,
              'versions': {'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__,
                           'h5py': h5py.__version__}, 'shared_settings': settings,
              'scope': 'Paired RGB rendering, qualitative; no GT depth read, no test data, no model inference',
              'cases': records}
    write_json(output / 'summary.json', report)
    write_json(output / 'status.json', {'complete': True, 'split': 'dev', 'scene_count': len(records)})
    print(f'BACKGROUND_BLUR_OK: {len(records)} paired development cases')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('dev-run', 'data', 'splits', 'output'):
        parser.add_argument(f'--{argument}', required=True, type=Path)
    args = parser.parse_args()
    compare(args.dev_run, args.data, args.splits, args.output)
