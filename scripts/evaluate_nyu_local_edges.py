"""Evaluate prediction-gated depth refinement and a matched unguided control on dev795."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
from time import perf_counter

import h5py
import numpy as np
import scipy
from scipy.ndimage import maximum_filter

from diagnose_nyu_dev import AUDIT, PLAN, region_masks, require, validate_summary, write_csv, write_json
from nyu_protocol import CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN, evaluate_depth, load_split
from pilot_nyu_edge_refinement import METRICS, PILOT, REGIONS, refine, summarize
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

ROOT = Path(__file__).resolve().parents[1]
CONFIG = PLAN.with_name('dev795_local_edge_20261120.json')


def prediction_jumps(depth):
    jumps = np.zeros_like(depth)
    horizontal = np.abs(np.diff(depth, axis=1))
    vertical = np.abs(np.diff(depth, axis=0))
    np.maximum(jumps[:, :-1], horizontal, out=jumps[:, :-1])
    np.maximum(jumps[:, 1:], horizontal, out=jumps[:, 1:])
    np.maximum(jumps[:-1], vertical, out=jumps[:-1])
    np.maximum(jumps[1:], vertical, out=jumps[1:])
    return jumps


def edge_strength(depth, radius):
    return maximum_filter(prediction_jumps(depth), size=2 * radius + 1, mode='constant', cval=0)


def gated(depth, filtered, mask):
    return np.where(mask, filtered, depth)


def group_absrel(prediction, target, masks):
    valid = masks['all']
    clipped = np.clip(prediction, DEPTH_METERS_MIN, DEPTH_METERS_MAX)
    error = np.zeros_like(target)
    error[valid] = np.abs(clipped[valid] - target[valid]) / target[valid]
    return {f'{region}_abs_rel': float(error[masks[region]].mean()) for region in REGIONS}


def show_case(output, source, rgb, target, depth, refined, mask):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(2, 3, figsize=(12, 7.1), layout='constrained')
    axes[0, 0].imshow(rgb)
    axes[0, 0].set_title('RGB')
    depth_panels = [(axes[0, 1], target, 'NYU filled depth'), (axes[0, 2], depth, 'Original depth'),
                    (axes[1, 1], refined, 'Local RGB-guided depth')]
    for axis, pixels, title in depth_panels:
        image = axis.imshow(pixels, cmap='viridis', vmin=0, vmax=10)
        axis.set_title(title)
    figure.colorbar(image, ax=[item[0] for item in depth_panels], label='m', shrink=.65)
    axes[1, 0].imshow(mask, cmap='gray', vmin=0, vmax=1)
    axes[1, 0].set_title('Mask from predicted depth (white: enabled)')
    difference = axes[1, 2].imshow(refined - depth, cmap='RdBu_r', vmin=-.2, vmax=.2)
    axes[1, 2].set_title('Change from original (color clipped at ±0.2 m)')
    figure.colorbar(difference, ax=axes[1, 2], label='m', shrink=.65)
    for axis in axes.flat:
        axis.axis('off')
    figure.suptitle(f'NYU dev image {source:04d} | fixed evaluation crop')
    name = f'nyu_{source:04d}.png'
    figure.savefig(output / name, dpi=120)
    plt.close(figure)
    return name


def evaluate(run, data, splits, output):
    require(not output.exists(), 'Output must be new')
    spec, pilot, plan = (json.loads(path.read_text()) for path in (CONFIG, PILOT, PLAN))
    base_summary = json.loads((run / 'summary.json').read_text())
    require(base_summary['split'] == 'dev' and base_summary['sample_count'] == 795,
            'Only the complete frozen dev795 run is accepted')
    audit = next(row for row in json.loads(AUDIT.read_text())['runs'] if row['split'] == 'dev')
    inputs = {'nyu_data': data, 'nyu_splits': splits, 'config': CONFIG, 'pilot_config': PILOT,
              'diagnostic_plan': PLAN, 'development_audit': AUDIT, 'runner': Path(__file__),
              'nyu_protocol': ROOT / 'scripts/nyu_protocol.py',
              'diagnostic_helper': ROOT / 'scripts/diagnose_nyu_dev.py',
              'pilot_helper': ROOT / 'scripts/pilot_nyu_edge_refinement.py'}
    hashes = {name: sha256(path) for name, path in inputs.items()}
    require(hashes['nyu_data'] == NYU_SHA256 and hashes['nyu_splits'] == SPLITS_SHA256, 'NYU asset hash mismatch')
    for name in ('pred_depths.npy', 'summary.json', 'per_image_metrics.csv'):
        hashes[name] = sha256(run / name)
        require(hashes[name] == audit['downloaded_files_sha256'][name], f'Frozen file differs: {name}')
    indices = load_split(splits, 'dev')
    validate_summary(base_summary, indices)
    predictions = np.load(run / 'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (795, 480, 640) and predictions.dtype == np.float32, 'Unexpected predictions')
    with (run / 'per_image_metrics.csv').open(newline='') as stream:
        saved = list(csv.DictReader(stream))
    require(len(saved) == len(indices), 'Unexpected baseline CSV count')
    thresholds = spec['prediction_jump_thresholds_m']
    radius = spec['prediction_mask_radius_px']
    filter_args = (pilot['radius_pixels'], pilot['epsilon_on_unit_luminance_squared'], pilot['blend_weight'])
    weights = np.asarray(pilot['luminance_weights_rgb'], dtype=np.float64) / 255
    groups = {threshold: (f'unguided_{threshold:.2f}m', f'guided_{threshold:.2f}m') for threshold in thresholds}
    variants = ['original', *(name for pair in groups.values() for name in pair)]
    rows, mask_rows, max_delta = [], [], 0.0
    crop = np.s_[CROP[0]:CROP[1], CROP[2]:CROP[3]]
    preview_ids = spec['preview_cases_matlab_one_based']
    previews = {}
    output.mkdir(parents=True, exist_ok=False)
    (output / 'config.json').write_bytes(CONFIG.read_bytes())
    write_json(output / 'status.json', {'complete': False, 'split': 'dev'})
    started = datetime.now(timezone.utc).isoformat()
    with h5py.File(data, 'r') as dataset:
        require(dataset['depths'].shape == (1449, 640, 480) and dataset['images'].shape == (1449, 3, 640, 480),
                'NYU HDF5 axes differ')
        for position, source in enumerate(indices):
            depth = predictions[position].astype(np.float64)
            gt = np.asarray(dataset['depths'][int(source)]).T
            rgb = np.asarray(dataset['images'][int(source)]).transpose(2, 1, 0)
            base = evaluate_depth(depth, gt)
            record = saved[position]
            require(int(record['position']) == position and int(record['index_zero_based']) == source
                    and int(record['valid_pixels']) == base['valid_pixels'], 'Baseline support differs')
            max_delta = max(max_delta, *(abs(base[key] - float(record[key])) for key in METRICS))
            require(max_delta <= 1e-12, 'Frozen baseline metrics differ')
            target = gt[crop].astype(np.float64)
            masks = region_masks(target, plan)
            require(all(masks[region].any() for region in REGIONS), 'Empty primary region in dev795')
            identity = {'position': position, 'index_matlab_one_based': int(source) + 1}
            rows.append({**identity, 'variant': 'original', **base, **group_absrel(depth[crop], target, masks),
                         'postprocess_cpu_ms': 0.0})

            start = perf_counter()
            strength = edge_strength(depth, radius)
            strength_ms = 1000 * (perf_counter() - start)
            start = perf_counter()
            unguided = refine(depth, None, *filter_args)
            unguided_ms = 1000 * (perf_counter() - start)
            start = perf_counter()
            guide = np.einsum('ijk,k->ij', rgb, weights)
            guided = refine(depth, guide, *filter_args)
            guided_ms = 1000 * (perf_counter() - start)
            if int(source) + 1 in preview_ids:
                previews[int(source) + 1] = (rgb[crop].copy(), target.copy(), depth[crop].copy(),
                                             guided[crop].copy(), strength[crop].copy())
            for threshold, pair in groups.items():
                start = perf_counter()
                mask = strength >= threshold
                mask_ms = 1000 * (perf_counter() - start)
                mask_crop = mask[crop]
                mask_rows.append({**identity, 'threshold_m': threshold,
                                  'mask_valid_fraction': float(mask_crop[masks['all']].mean()),
                                  'mask_gt_band_fraction': float(mask_crop[masks[REGIONS[0]]].mean()),
                                  'mask_gt_nonboundary_fraction': float(mask_crop[masks[REGIONS[1]]].mean())})
                for name, filtered, filter_ms in zip(pair, (unguided, guided), (unguided_ms, guided_ms)):
                    start = perf_counter()
                    adjusted = gated(depth, filtered, mask)
                    elapsed = 1000 * (perf_counter() - start) + strength_ms + mask_ms + filter_ms
                    quality = evaluate_depth(adjusted, gt)
                    require(quality['valid_pixels'] == base['valid_pixels'], 'Changed valid support')
                    rows.append({**identity, 'variant': name, **quality,
                                 **group_absrel(adjusted[crop], target, masks), 'postprocess_cpu_ms': elapsed})
            if (position + 1) % 200 == 0:
                print(f'DEV_LOCAL_EDGE_PROGRESS: {position + 1}/{len(indices)}', flush=True)

    table = summarize(rows, variants)
    original = table['original']
    boundary, outside = (f'{region}_abs_rel' for region in REGIONS)
    decisions = []
    for threshold, (control_name, guided_name) in groups.items():
        control, result = table[control_name], table[guided_name]
        checks = {'whole_lower_than_original': result['abs_rel'] < original['abs_rel'],
                  'boundary_lower_than_original': result[boundary] < original[boundary],
                  'boundary_lower_than_matched_control': result[boundary] < control[boundary],
                  'nonboundary_not_worse': result[outside] <= original[outside]}
        masks_at_threshold = [row for row in mask_rows if row['threshold_m'] == threshold]
        decisions.append({'threshold_m': threshold, 'guided_variant': guided_name, 'matched_control': control_name,
                          'criteria': checks, 'passes': all(checks.values()),
                          'mask_coverage_image_equal': {key: float(np.mean([row[key] for row in masks_at_threshold]))
                                                        for key in ('mask_valid_fraction', 'mask_gt_band_fraction',
                                                                    'mask_gt_nonboundary_fraction')}})
    passing = [row for row in decisions if row['passes']]
    selected = min(passing or decisions, key=lambda row: (table[row['guided_variant']]['abs_rel'], -row['threshold_m']))
    artifacts = []
    for source in preview_ids:
        rgb, target, depth, filtered, strength = previews[source]
        mask = strength >= selected['threshold_m']
        artifacts.append(show_case(output, source, rgb, target, depth, gated(depth, filtered, mask), mask))
    report = {'split': 'dev', 'sample_count': len(indices), 'start_utc': started,
              'end_utc': datetime.now(timezone.utc).isoformat(), 'input_hashes': hashes,
              'versions': {'python': platform.python_version(), 'cpu_arch': platform.machine(),
                           'platform': platform.system(), 'numpy': np.__version__, 'scipy': scipy.__version__,
                           'h5py': h5py.__version__},
              'timing_scope': 'CPU mask construction + full-frame filter/guide + output blend; reused computations assigned in full to each variant',
              'baseline_per_image_max_delta': max_delta, 'variants': table, 'threshold_decisions': decisions,
              'selected_for_review': selected['guided_variant'], 'eligible_for_freeze': bool(passing),
              'method_frozen': False, 'test_evaluated': False, 'local_preview_files': artifacts}
    write_csv(output / 'per_image.csv', rows)
    write_csv(output / 'mask_coverage.csv', mask_rows)
    write_json(output / 'summary.json', report)
    write_json(output / 'status.json', {'complete': True, 'split': 'dev', 'sample_count': len(indices)})
    print(f'DEV_LOCAL_EDGE_OK: {len(rows)} metric rows, {len(mask_rows)} mask rows, '
          f'{report["selected_for_review"]}, eligible_for_freeze={bool(passing)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('dev-run', 'data', 'splits', 'output'):
        parser.add_argument(f'--{argument}', required=True, type=Path)
    args = parser.parse_args()
    evaluate(args.dev_run, args.data, args.splits, args.output)
