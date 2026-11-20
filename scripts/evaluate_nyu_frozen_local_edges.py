"""Evaluate the locked Direction C variant and matched control on the full NYU test split."""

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

from evaluate_nyu_local_edges import ROOT, edge_strength, gated, group_absrel
from diagnose_nyu_dev import PLAN, region_masks, require, write_csv, write_json
from nyu_protocol import CROP, evaluate_depth, load_split
from pilot_nyu_edge_refinement import METRICS, PILOT, REGIONS, refine, summarize
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

FREEZE = ROOT / 'assets/diagnostics/nyu_local_edge_freeze_20261120.json'
TEST_AUDIT = ROOT / 'results/part2a-nyu/test_numeric_audit.json'
VARIANTS = ('original', 'local_unguided', 'local_guided')


def evaluate(run, data, splits, output):
    require(not output.exists(), 'Output must be new')
    record = json.loads(FREEZE.read_text())
    for name, expected in record['bound_files_sha256'].items():
        require(sha256(ROOT / name) == expected, f'Frozen file differs: {name}')
    threshold = record['prediction_jump_threshold_m']
    radius = record['prediction_mask_radius_px']
    filter_config = json.loads(PILOT.read_text())
    filter_args = (filter_config['radius_pixels'], filter_config['epsilon_on_unit_luminance_squared'],
                   filter_config['blend_weight'])
    weights = np.asarray(filter_config['luminance_weights_rgb'], dtype=np.float64) / 255
    summary = json.loads((run / 'summary.json').read_text())
    require(summary['split'] == 'test' and summary['sample_count'] == 654,
            'Only the complete frozen test654 baseline is accepted')
    data_hash, split_hash = sha256(data), sha256(splits)
    require(data_hash == NYU_SHA256 and split_hash == SPLITS_SHA256, 'NYU asset hash mismatch')
    expected = next(row for row in json.loads(TEST_AUDIT.read_text())['runs'] if row['split'] == 'test')
    baseline_hashes = {}
    for name in ('summary.json', 'per_image_metrics.csv', 'pred_depths.npy'):
        baseline_hashes[name] = sha256(run / name)
        require(baseline_hashes[name] == expected['downloaded_files_sha256'][name], f'Frozen baseline differs: {name}')
    indices = load_split(splits, 'test')
    require(np.array_equal(np.asarray(summary['indices_matlab_one_based']) - 1, indices), 'Invalid test order')
    predictions = np.load(run / 'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (654, 480, 640) and predictions.dtype == np.float32, 'Unexpected predictions')
    with (run / 'per_image_metrics.csv').open(newline='') as stream:
        baseline_rows = list(csv.DictReader(stream))
    require(len(baseline_rows) == len(indices), 'Invalid baseline CSV row count')
    plan = json.loads(PLAN.read_text())
    crop = np.s_[CROP[0]:CROP[1], CROP[2]:CROP[3]]
    output.mkdir(parents=True, exist_ok=False)
    (output / 'freeze.json').write_bytes(FREEZE.read_bytes())
    write_json(output / 'status.json', {'complete': False, 'split': 'test'})
    started = datetime.now(timezone.utc).isoformat()
    rows = []
    max_delta = 0.0
    with h5py.File(data, 'r') as dataset:
        require(dataset['depths'].shape == (1449, 640, 480) and dataset['images'].shape == (1449, 3, 640, 480),
                'NYU HDF5 axes differ')
        for position, source in enumerate(indices):
            depth = predictions[position].astype(np.float64)
            target = np.asarray(dataset['depths'][int(source)]).T
            rgb = np.asarray(dataset['images'][int(source)]).transpose(2, 1, 0)
            base = evaluate_depth(depth, target)
            baseline = baseline_rows[position]
            require(int(baseline['position']) == position and int(baseline['index_zero_based']) == source
                    and int(baseline['valid_pixels']) == base['valid_pixels'], 'Frozen baseline support differs')
            max_delta = max(max_delta, *(abs(base[key] - float(baseline[key])) for key in METRICS))
            require(max_delta <= 1e-12, 'Frozen baseline metrics differ')
            target_crop = target[crop].astype(np.float64)
            masks = region_masks(target_crop, plan)
            require(all(masks[region].any() for region in REGIONS), 'Empty diagnostic region')
            start = perf_counter()
            mask = edge_strength(depth, radius) >= threshold
            mask_ms = 1000 * (perf_counter() - start)
            identity = {'position': position, 'index_matlab_one_based': int(source) + 1}
            coverage = float(mask[crop][masks['all']].mean())
            for variant in VARIANTS:
                elapsed = 0.0
                if variant == 'original':
                    output_depth, result = depth, base
                else:
                    start = perf_counter()
                    guide = np.einsum('ijk,k->ij', rgb, weights) if variant == 'local_guided' else None
                    output_depth = gated(depth, refine(depth, guide, *filter_args), mask)
                    elapsed = mask_ms + 1000 * (perf_counter() - start)
                    result = evaluate_depth(output_depth, target)
                require(result['valid_pixels'] == base['valid_pixels'], 'Changed valid support')
                rows.append({**identity, 'variant': variant, **result,
                             **group_absrel(output_depth[crop], target_crop, masks),
                             'postprocess_cpu_ms': elapsed, 'mask_valid_fraction': coverage})
            if (position + 1) % 200 == 0:
                print(f'FROZEN_LOCAL_EDGE_TEST_PROGRESS: {position + 1}/{len(indices)}', flush=True)
    table = summarize(rows, VARIANTS)
    report = {'split': 'test', 'sample_count': len(indices), 'start_utc': started,
              'end_utc': datetime.now(timezone.utc).isoformat(), 'freeze_sha256': sha256(FREEZE),
              'input_hashes': {'nyu_data': data_hash, 'nyu_splits': split_hash, 'baseline': baseline_hashes,
                               'baseline_audit': sha256(TEST_AUDIT)},
              'versions': {'python': platform.python_version(), 'cpu_arch': platform.machine(),
                           'platform': platform.system(), 'numpy': np.__version__, 'scipy': scipy.__version__,
                           'h5py': h5py.__version__},
              'timing_scope': 'CPU mask + full-frame filter/guide + output blend; excludes reads and evaluation',
              'baseline_per_image_max_delta': max_delta, 'variants': table,
              'mask_valid_fraction_image_equal': float(np.mean([row['mask_valid_fraction'] for row in rows
                                                                 if row['variant'] == 'local_guided']))}
    write_csv(output / 'per_image.csv', rows)
    write_json(output / 'summary.json', report)
    write_json(output / 'status.json', {'complete': True, 'split': 'test', 'sample_count': len(indices)})
    print(f'FROZEN_LOCAL_EDGE_TEST_OK: {len(rows)} rows, baseline_max_delta={max_delta}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('test-run', 'data', 'splits', 'output'):
        parser.add_argument(f'--{argument}', required=True, type=Path)
    args = parser.parse_args()
    evaluate(args.test_run, args.data, args.splits, args.output)
