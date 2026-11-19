"""Compare a fixed luminance-guided filter with its unguided control on dev795."""

import argparse
import csv
import json
from pathlib import Path
import platform
from time import perf_counter

import h5py
import numpy as np
import scipy
from scipy.ndimage import uniform_filter

from diagnose_nyu_dev import AUDIT, PLAN, metrics, region_masks, require, validate_summary, write_csv, write_json
from nyu_protocol import CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN, evaluate_depth, load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

PILOT = PLAN.with_name('dev795_edge_pilot_20261119.json')
METRICS = ('abs_rel', 'rmse_m', 'delta1')
REGIONS = ('gt_boundary_band', 'gt_nonboundary')


def refine(depth, guide, radius, epsilon, blend):
    def mean(values):
        return uniform_filter(values, size=2 * radius + 1, mode='reflect')

    mean_depth = mean(depth)
    if guide is None:
        filtered = mean(mean_depth)
    else:
        mean_guide = mean(guide)
        variance = np.maximum(mean(guide * guide) - mean_guide ** 2, 0)
        covariance = mean(guide * depth) - mean_guide * mean_depth
        slope = covariance / (variance + epsilon)
        filtered = mean(slope) * guide + mean(mean_depth - slope * mean_guide)
    return depth + blend * (filtered - depth)


def summarize(rows, variants):
    by_variant = {name: [row for row in rows if row['variant'] == name] for name in variants}
    original = by_variant['original']
    measure_keys = [*METRICS, *(f'{region}_abs_rel' for region in REGIONS)]
    table = {}
    for name, records in by_variant.items():
        summary = {key: float(np.mean([row[key] for row in records])) for key in measure_keys}
        changes = np.asarray([row['abs_rel'] - base['abs_rel'] for row, base in zip(records, original)])
        summary.update({'abs_rel_change_mean': float(changes.mean()),
                        'abs_rel_change_median': float(np.median(changes)),
                        'images_improved_abs_rel': int(np.count_nonzero(changes < -1e-12)),
                        'images_worsened_abs_rel': int(np.count_nonzero(changes > 1e-12)),
                        'images_tied_abs_rel': int(np.count_nonzero(np.abs(changes) <= 1e-12)),
                        'postprocess_cpu_ms_median': float(np.median([r['postprocess_cpu_ms'] for r in records]))})
        table[name] = summary
    return table


def pilot(run, data, splits, output):
    require(not output.exists(), 'Output must be new')
    spec = json.loads(PILOT.read_text())
    region_plan = json.loads(PLAN.read_text())
    baseline_summary = json.loads((run / 'summary.json').read_text())
    require(baseline_summary['split'] == 'dev' and baseline_summary['sample_count'] == 795,
            'Only the complete frozen dev795 run is accepted')
    expected = next(record for record in json.loads(AUDIT.read_text())['runs'] if record['split'] == 'dev')
    hashes = {'data': sha256(data), 'splits': sha256(splits), 'config': sha256(PILOT),
              'region_plan': sha256(PLAN), 'protocol': sha256(PLAN.parents[2] / 'scripts/nyu_protocol.py'),
              'runner': sha256(Path(__file__))}
    require(hashes['data'] == NYU_SHA256 and hashes['splits'] == SPLITS_SHA256, 'NYU asset hash mismatch')
    for name in ('pred_depths.npy', 'summary.json', 'per_image_metrics.csv'):
        hashes[name] = sha256(run / name)
        require(hashes[name] == expected['downloaded_files_sha256'][name], f'Frozen file differs: {name}')
    indices = load_split(splits, 'dev')
    validate_summary(baseline_summary, indices)
    predictions = np.load(run / 'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (795, 480, 640) and predictions.dtype == np.float32, 'Unexpected predictions')
    with (run / 'per_image_metrics.csv').open(newline='') as stream:
        saved = list(csv.DictReader(stream))
    require(len(saved) == len(indices), 'Unexpected baseline CSV count')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'config.json').write_bytes(PILOT.read_bytes())
    write_json(output / 'status.json', {'complete': False, 'split': 'dev'})
    rows, baseline_max_delta = [], 0.0
    y0, y1, x0, x1 = CROP
    crop = np.s_[y0:y1, x0:x1]
    radius, epsilon, blend = (spec[k] for k in ('radius_pixels', 'epsilon_on_unit_luminance_squared', 'blend_weight'))
    rgb_weights = np.asarray(spec['luminance_weights_rgb'], dtype=np.float64) / 255
    with h5py.File(data, 'r') as dataset:
        require(dataset['depths'].shape == (1449, 640, 480) and dataset['images'].shape == (1449, 3, 640, 480),
                'NYU HDF5 axes differ')
        for position, source in enumerate(indices):
            depth = predictions[position]
            gt = np.asarray(dataset['depths'][int(source)]).T
            rgb = np.asarray(dataset['images'][int(source)]).transpose(2, 1, 0)
            baseline = evaluate_depth(depth, gt)
            record = saved[position]
            require(int(record['position']) == position and int(record['index_zero_based']) == source
                    and int(record['valid_pixels']) == baseline['valid_pixels'], 'Baseline CSV support differs')
            baseline_max_delta = max(baseline_max_delta, *(abs(baseline[k] - float(record[k])) for k in METRICS))
            require(baseline_max_delta <= 1e-12, 'Baseline metrics differ')
            depth64 = depth.astype(np.float64)
            target = gt[crop].astype(np.float64)
            masks = region_masks(target, region_plan)
            for name in spec['variants']:
                elapsed = 0.0
                if name == 'original':
                    raw, quality = depth64, baseline
                else:
                    start = perf_counter()
                    guide = np.einsum('ijk,k->ij', rgb, rgb_weights) if name == 'luminance_guided' else None
                    raw = refine(depth64, guide, radius, epsilon, blend)
                    elapsed = (perf_counter() - start) * 1000
                    quality = evaluate_depth(raw, gt)
                clipped = np.clip(raw[crop], DEPTH_METERS_MIN, DEPTH_METERS_MAX)
                require(all(masks[region].any() for region in REGIONS), 'Empty primary region in dev795')
                regional_absrel = {f'{region}_abs_rel': metrics(clipped, target, masks[region])['abs_rel']
                                   for region in REGIONS}
                rows.append({'position': position, 'index_matlab_one_based': int(source) + 1, 'variant': name,
                             **quality, **regional_absrel, 'postprocess_cpu_ms': elapsed})
    table = summarize(rows, spec['variants'])
    raw, control, guided = (table[name] for name in spec['variants'])
    boundary_key, rest_key = (f'{name}_abs_rel' for name in REGIONS)
    gate = {'boundary_better_than_original': guided[boundary_key] < raw[boundary_key],
            'boundary_better_than_unguided': guided[boundary_key] < control[boundary_key],
            'whole_image_not_worse_than_original': guided['abs_rel'] <= raw['abs_rel'],
            'nonboundary_not_worse_than_original': guided[rest_key] <= raw[rest_key]}
    cases = json.loads((PLAN.parents[2] / 'results/part3-diagnostics/dev795_20261115/cases.json').read_text())
    case_ids = {case['index_matlab_one_based'] for case in cases}
    case_rows = [row for row in rows if row['index_matlab_one_based'] in case_ids]
    report = {'split': 'dev', 'sample_count': len(indices), 'scope': 'fixed-config pilot; no inference or test evaluation',
              'input_hashes': hashes, 'versions': {'python': platform.python_version(), 'platform': platform.system(),
                                                   'cpu_arch': platform.machine(), 'numpy': np.__version__,
                                                   'scipy': scipy.__version__, 'h5py': h5py.__version__},
              'timing_scope': 'CPU filter and guide construction; excludes reads, prediction conversion and evaluation',
              'baseline_per_image_max_delta': baseline_max_delta, 'variants': table, 'hypothesis_checks': gate,
              'passes_pilot_gate': all(gate.values())}
    write_csv(output / 'per_image.csv', rows)
    write_csv(output / 'fixed_cases.csv', case_rows)
    write_json(output / 'summary.json', report)
    write_json(output / 'status.json', {'complete': True, 'split': 'dev', 'sample_count': len(indices)})
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('dev-run', 'data', 'splits', 'output'):
        parser.add_argument(f'--{arg}', required=True, type=Path)
    args = parser.parse_args()
    pilot(args.dev_run, args.data, args.splits, args.output)
