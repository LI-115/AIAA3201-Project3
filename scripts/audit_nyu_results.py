#!/usr/bin/env python3
"""Audit downloaded NYU predictions against local ground truth without a GPU."""

import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np

from nyu_protocol import evaluate_depth, load_split
from unidepth_assets import (CHECKPOINT_SHA256, CONFIG_SHA256, MODEL_COMMIT,
                             NYU_SHA256, SOURCE_COMMIT, SPLITS_SHA256, sha256)

ROOT = Path(__file__).resolve().parents[1]
METRICS = ['abs_rel', 'rmse_m', 'delta1']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def independent_metrics(pred, gt):
    """Separate calculation to cross-check the shared evaluation function."""
    target = gt[45:471, 41:601].astype(np.float64)
    estimate = np.clip(pred[45:471, 41:601].astype(np.float64), 0.001, 10)
    mask = np.isfinite(target) & (target >= 0.001) & (target <= 10)
    target, estimate = target[mask], estimate[mask]
    errors = estimate - target
    return {'abs_rel': float((np.abs(errors) / target).mean()),
            'rmse_m': float(np.linalg.norm(errors) / np.sqrt(errors.size)),
            'delta1': float(((estimate / target < 1.25) &
                             (target / estimate < 1.25)).mean()),
            'valid_pixels': int(errors.size)}


def audit_run(run, dataset, splits, bundle_manifest):
    summary = json.loads((run/'summary.json').read_text())
    require(summary['complete'] is True, f'Incomplete run: {run}')
    for key, expected in {
        'data_sha256': NYU_SHA256, 'splits_sha256': SPLITS_SHA256,
        'checkpoint_sha256': CHECKPOINT_SHA256, 'config_sha256': CONFIG_SHA256,
        'source_revision': SOURCE_COMMIT, 'model_revision': MODEL_COMMIT,
        'script_sha256': bundle_manifest['files_sha256']['scripts/unidepth_nyu_eval.py'],
        'protocol_script_sha256': bundle_manifest['files_sha256']['scripts/nyu_protocol.py'],
    }.items():
        require(summary[key] == expected, f'{run.name}: mismatched {key}')
    require(summary['protocol'] == {
        'prediction_size': [480, 640], 'crop_python': [45, 471, 41, 601],
        'ground_truth_range_m': [0.001, 10.0],
        'prediction_clipped_to_same_range': True, 'scale_alignment': False,
        'ground_truth': 'NYU filled depths, meters'}, f'{run.name}: protocol differs')

    split = 'dev' if summary['split'] == 'smoke' else summary['split']
    if summary['split'] == 'smoke':
        require(summary['smoke_source_split'] == 'dev', 'Smoke must use development data')
    count = int(summary['sample_count'])
    expected_indices = load_split(splits, split)[:count]
    indices = np.asarray(summary['indices_matlab_one_based'], dtype=np.int64) - 1
    require(count > 0 and np.array_equal(indices, expected_indices),
            f'{run.name}: unexpected sample count/order/indices')
    if split == 'dev':
        require(not np.isin(indices, load_split(splits, 'test')).any(),
                'Development run includes test samples')
    require(summary['course_complete_split'] == (split == 'test' and count == 654),
            f'{run.name}: incorrect full test completion flag')

    predictions = np.load(run/'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (count, 480, 640), 'Prediction array dimensions differ')
    require(predictions.dtype == np.float32, 'Prediction dtype differs')
    with (run/'per_image_metrics.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == count, 'Per-image row count differs')
    recalculated = []
    independent_max_difference = 0.0
    csv_max_difference = 0.0
    depth_min, depth_max = float('inf'), -float('inf')
    for position, source_index in enumerate(indices):
        prediction = predictions[position]
        require(np.isfinite(prediction).all(), 'Non-finite saved prediction')
        require((prediction > 0).all(), 'Non-positive saved metric depth')
        depth_min = min(depth_min, float(prediction.min()))
        depth_max = max(depth_max, float(prediction.max()))
        gt = np.asarray(dataset['depths'][int(source_index)]).T
        shared = evaluate_depth(prediction, gt)
        independent = independent_metrics(prediction, gt)
        row = rows[position]
        require(int(row['position']) == position and
                int(row['index_zero_based']) == source_index and
                int(row['index_matlab_one_based']) == source_index + 1,
                'CSV sample order differs')
        require(int(row['valid_pixels']) == shared['valid_pixels'] == independent['valid_pixels'],
                'Valid-pixel counts differ')
        for key in METRICS:
            independent_max_difference = max(independent_max_difference,
                                             abs(shared[key] - independent[key]))
            csv_max_difference = max(csv_max_difference, abs(shared[key] - float(row[key])))
        recalculated.append(shared)
    averages = {key: float(np.mean([row[key] for row in recalculated])) for key in METRICS}
    summary_max_difference = max(abs(averages[key] - summary['metrics'][key]) for key in METRICS)
    require(max(independent_max_difference, csv_max_difference, summary_max_difference) < 1e-12,
            'Metric recalculation mismatch')

    durations = np.asarray(summary['timing']['all_seconds'], dtype=np.float64)
    require(durations.shape == (count,) and np.isfinite(durations).all()
            and np.all(durations > 0), 'Invalid recorded inference durations')
    require(abs(durations.mean() - summary['timing']['mean_seconds_per_image']) < 1e-12,
            'Recorded timing mean mismatch')
    require(abs(np.median(durations) - summary['timing']['median_seconds_per_image']) < 1e-12,
            'Recorded timing median mismatch')
    previews = sorted(run.glob('preview_*.png'))
    require(len(previews) == min(3, count), 'Preview count mismatch')
    return {
        'run': str(run), 'passed': True, 'split': summary['split'], 'sample_count': count,
        'indices_matlab_one_based': (indices + 1).tolist(),
        'recalculated_metrics': averages,
        'max_difference_vs_saved_csv': csv_max_difference,
        'max_difference_vs_saved_summary': summary_max_difference,
        'max_difference_vs_independent_formulas': independent_max_difference,
        'prediction_shape': list(predictions.shape), 'prediction_dtype': str(predictions.dtype),
        'all_predictions_finite_and_positive': True, 'prediction_range_m': [depth_min, depth_max],
        'actual_network_tensor_nchw': summary['actual_network_tensor_nchw'],
        'gpu': summary['gpu'], 'precision': summary['precision'],
        'recorded_mean_inference_seconds': float(durations.mean()),
        'recorded_peak_allocated_gib': summary['gpu_peak_allocated_bytes'] / 2**30,
        'recorded_peak_reserved_gib': summary['gpu_peak_reserved_bytes'] / 2**30,
        'performance_note': 'Recorded server infer timing; not end-to-end. Concurrent GPU use not independently checked.',
        'downloaded_files_sha256': {path.name: sha256(path) for path in sorted(run.iterdir())
                                    if path.is_file()},
        'preview_files': [str(path) for path in previews],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', nargs='+', type=Path, required=True)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--splits', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    require(not args.report.exists(), 'Use a new audit report path')
    data_digest, splits_digest = sha256(args.data), sha256(args.splits)
    require(data_digest == NYU_SHA256 and splits_digest == SPLITS_SHA256,
            'Local NYU ground-truth hashes differ from verified data')
    bundle = json.loads((ROOT/'.unidepth_bundle_manifest.json').read_text())
    with h5py.File(args.data, 'r') as dataset:
        results = [audit_run(run.resolve(), dataset, args.splits, bundle) for run in args.runs]
    smoke_runs = [result for result in results if result['split'] == 'smoke']
    dev_runs = [result for result in results if result['split'] == 'dev']
    consistency = []
    for smoke in smoke_runs:
        for dev in dev_runs:
            first = np.load(Path(smoke['run'])/'pred_depths.npy', mmap_mode='r')
            second = np.load(Path(dev['run'])/'pred_depths.npy', mmap_mode='r')
            require(smoke['indices_matlab_one_based'][0] == dev['indices_matlab_one_based'][0],
                    'Compared first images differ')
            consistency.append({'smoke': smoke['run'], 'development': dev['run'],
                                'same_first_image_prediction_exactly': bool(np.array_equal(first[0], second[0])),
                                'max_absolute_depth_difference_m': float(np.max(np.abs(first[0] - second[0])))})
    report = {'all_numeric_checks_passed': True, 'local_data_sha256': data_digest,
              'local_splits_sha256': splits_digest, 'runs': results,
              'smoke_development_consistency': consistency,
              'visual_review': 'Inspect preview images separately; numerical audit does not establish visual quality'}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    for result in results:
        print('NYU_AUDIT_OK:', Path(result['run']).name, result['sample_count'],
              result['recalculated_metrics'], flush=True)
    print('Audit saved:', args.report, flush=True)


if __name__ == '__main__':
    main()
