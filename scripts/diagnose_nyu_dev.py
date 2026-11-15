"""Describe frozen dev795 predictions on CPU; never infer, tune, or evaluate test."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import platform

import h5py
import numpy as np
from scipy.ndimage import maximum_filter

from nyu_protocol import CROP, evaluate_depth, load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'assets/diagnostics/dev795_20261115.json'
AUDIT = ROOT / 'results/part2a-nyu/development_numeric_audit.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def validate_summary(summary, indices):
    require(summary['split'] == 'dev' and summary['sample_count'] == 795,
            'Only the complete frozen dev795 run is accepted')
    require(np.array_equal(np.asarray(summary['indices_matlab_one_based']) - 1, indices),
            'Development indices or order differ')
    require(summary['protocol'] == {
        'prediction_size': [480, 640], 'crop_python': [45, 471, 41, 601],
        'ground_truth_range_m': [0.001, 10.0],
        'prediction_clipped_to_same_range': True, 'scale_alignment': False,
        'ground_truth': 'NYU filled depths, meters'}, 'Frozen NYU protocol differs')


def region_masks(gt, plan):
    valid = np.isfinite(gt) & (gt >= .001) & (gt <= 10)
    edge = np.zeros(gt.shape, dtype=bool)
    jump = plan['boundary_jump_m']
    horizontal = valid[:, :-1] & valid[:, 1:] & (np.abs(gt[:, 1:] - gt[:, :-1]) >= jump)
    vertical = valid[:-1] & valid[1:] & (np.abs(gt[1:] - gt[:-1]) >= jump)
    edge[:, :-1] |= horizontal; edge[:, 1:] |= horizontal
    edge[:-1] |= vertical; edge[1:] |= vertical
    width = 2 * plan['boundary_band_radius_pixels'] + 1
    boundary = maximum_filter(edge.astype(np.uint8), size=width, mode='constant', cval=0).astype(bool) & valid
    masks = {'all': valid, 'gt_boundary_band': boundary, 'gt_nonboundary': valid & ~boundary}
    bins = plan['depth_bin_edges_m']
    for i, (low, high) in enumerate(zip(bins[:-1], bins[1:])):
        upper = gt <= high if i == len(bins) - 2 else gt < high
        masks[f'depth_{low:g}_{high:g}m'] = valid & (gt >= low) & upper
    return masks


def metrics(pred, gt, mask):
    count = int(mask.sum())
    if not count:
        return {'valid_pixels': 0}
    target, estimate = gt[mask], pred[mask]
    error = estimate - target
    return {'valid_pixels': count, 'abs_rel': float(np.mean(np.abs(error) / target)),
            'rmse_m': float(np.sqrt(np.mean(error ** 2))),
            'delta1': float(np.mean(np.maximum(target / estimate, estimate / target) < 1.25)),
            'mae_m': float(np.mean(np.abs(error))),
            'signed_relative_error': float(np.mean(error / target)),
            'mean_gt_m': float(target.mean()), 'mean_prediction_m': float(estimate.mean())}


def aggregate(rows, group):
    selected = [r for r in rows if r['group'] == group and r['valid_pixels'] > 0]
    result = {'group': group, 'images_present': len(selected),
              'total_valid_pixels': sum(r['valid_pixels'] for r in selected)}
    keys = ['abs_rel', 'rmse_m', 'delta1', 'mae_m', 'signed_relative_error', 'mean_gt_m', 'mean_prediction_m']
    result.update({key: float(np.mean([r[key] for r in selected])) if selected else None for key in keys})
    return result


def choose_cases(rows, minimum_pixels):
    errors = np.array([r['abs_rel'] for r in rows])
    choices = [(i, 'worst_absrel') for i in sorted(range(len(rows)), key=lambda i: (-errors[i], i))[:3]]
    choices += [(int(np.argmin(np.abs(errors - np.median(errors)))), 'nearest_median_absrel'),
                (int(np.argmin(errors)), 'best_absrel')]
    eligible = [i for i, r in enumerate(rows) if r['boundary_pixels'] >= minimum_pixels and r['nonboundary_pixels'] >= minimum_pixels]
    if eligible:
        choices.append((min(eligible, key=lambda i: (-rows[i]['boundary_minus_nonboundary_abs_rel'], i)), 'largest_boundary_gap'))
    unique = {}
    for position, reason in choices:
        unique.setdefault(position, []).append(reason)
    return [{'position': i, 'index_matlab_one_based': rows[i]['index_matlab_one_based'],
             'selection_reasons': reasons, 'abs_rel': rows[i]['abs_rel']} for i, reasons in unique.items()]


def write_csv(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(rows)


def render(output, dataset, predictions, indices, image_rows, regions, spatial_mean, cases, plan):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    y0, y1, x0, x1 = CROP
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    values = [r['abs_rel'] for r in image_rows]
    axes[0, 0].hist(values, bins=30, color='#3a6ea5', edgecolor='white')
    axes[0, 0].axvline(np.mean(values), color='#c44e52', label='Image-equal mean')
    axes[0, 0].set(xlabel='Per-image AbsRel', ylabel='Development images', title='A. Heterogeneity across 795 images')
    axes[0, 0].legend()
    depth = [r for r in regions if r['group'].startswith('depth_')]
    axes[0, 1].bar(range(len(depth)), [r['abs_rel'] or 0 for r in depth], color='#4c9f70')
    axes[0, 1].set_xticks(range(len(depth)), [r['group'].removeprefix('depth_').removesuffix('m').replace('_', '-') for r in depth])
    axes[0, 1].set(xlabel='GT depth interval (m)', ylabel='Image-equal conditional AbsRel', title='B. Depth bands (different image support)')
    for i, r in enumerate(depth): axes[0, 1].text(i, r['abs_rel'] or 0, f" n={r['images_present']}", ha='center', va='bottom', fontsize=8)
    boundary = [r for r in regions if r['group'] in ['gt_boundary_band', 'gt_nonboundary']]
    axes[1, 0].bar(['GT boundary band', 'Other valid pixels'], [r['abs_rel'] or 0 for r in boundary], color=['#cc6677', '#4477aa'])
    axes[1, 0].set(ylabel='Image-equal conditional AbsRel', title='C. Fixed GT discontinuity proxy')
    image = axes[1, 1].imshow(np.ma.masked_invalid(spatial_mean), vmin=0, vmax=plan['error_display_max_abs_rel'], cmap='magma')
    axes[1, 1].set(title='D. Mean AbsRel at crop coordinates', xlabel='Crop x', ylabel='Crop y')
    fig.colorbar(image, ax=axes[1, 1], label='AbsRel (display saturates at 0.5)')
    fig.suptitle('UniDepthV2 dev795 baseline diagnosis | descriptive, no model changes')
    fig.savefig(output / 'diagnostic_overview.png', dpi=170)
    fig.savefig(output / 'diagnostic_overview.svg'); plt.close(fig)
    for case in cases:
        i = case['position']; source = int(indices[i])
        rgb = np.asarray(dataset['images'][source]).transpose(2, 1, 0)
        gt = np.asarray(dataset['depths'][source]).T.astype(np.float64)
        pred = np.clip(predictions[i].astype(np.float64), .001, 10)
        valid = np.zeros((480, 640), dtype=bool)
        valid[y0:y1, x0:x1] = region_masks(gt[y0:y1, x0:x1], plan)['all']
        error = np.zeros_like(gt); error[valid] = np.abs(pred[valid] - gt[valid]) / gt[valid]
        fig, ax = plt.subplots(1, 4, figsize=(16, 4.5), constrained_layout=True)
        ax[0].imshow(rgb); ax[0].add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fill=False, edgecolor='yellow', linewidth=1))
        ax[0].set_title(f"RGB | NYU {source+1:04d}")
        for j, arr, title in [(1, gt, 'Filled GT (m)'), (2, pred, 'Frozen prediction, clipped (m)')]:
            cmap = plt.get_cmap('viridis').copy(); cmap.set_bad('#bbbbbb')
            image = ax[j].imshow(np.ma.array(arr, mask=~valid), vmin=0, vmax=10, cmap=cmap)
            ax[j].set_title(title); fig.colorbar(image, ax=ax[j], shrink=.7)
        cmap = plt.get_cmap('magma').copy(); cmap.set_bad('#bbbbbb')
        image = ax[3].imshow(np.ma.array(error, mask=~valid), vmin=0, vmax=plan['error_display_max_abs_rel'], cmap=cmap)
        ax[3].set_title(f"AbsRel | image={case['abs_rel']:.3f}"); fig.colorbar(image, ax=ax[3], shrink=.7)
        for a in ax: a.axis('off')
        fig.suptitle(f"dev position {i} | {', '.join(case['selection_reasons'])} | display cap AbsRel 0.5, no GT scale alignment", fontsize=10)
        case['figure'] = f'case_pos_{i:03d}_nyu_{source+1:04d}.png'
        fig.savefig(output / case['figure'], dpi=120); plt.close(fig)


def diagnose(run, data, splits, output):
    require(not output.exists(), 'Output must be new; preserve prior diagnostic artifacts')
    plan = json.loads(PLAN.read_text())
    summary = json.loads((run / 'summary.json').read_text())
    # Reject test/incomplete runs before opening predictions or the HDF5 data.
    require(summary['split'] == 'dev' and summary['sample_count'] == 795, 'Only frozen dev795 accepted')
    indices = load_split(splits, 'dev')  # official split metadata only; no test RGB/GT/predictions
    validate_summary(summary, indices)
    expected = json.loads(AUDIT.read_text())['runs'][0]
    hashes = {'data': sha256(data), 'splits': sha256(splits),
              'predictions': sha256(run / 'pred_depths.npy'), 'run_summary': sha256(run / 'summary.json'),
              'run_csv': sha256(run / 'per_image_metrics.csv'), 'plan': sha256(PLAN)}
    require(hashes['data'] == NYU_SHA256 and hashes['splits'] == SPLITS_SHA256, 'Dataset/split SHA mismatch')
    for name, key in [('pred_depths.npy', 'predictions'), ('summary.json', 'run_summary'), ('per_image_metrics.csv', 'run_csv')]:
        require(hashes[key] == expected['downloaded_files_sha256'][name], f'Frozen development file differs: {name}')
    predictions = np.load(run / 'pred_depths.npy', mmap_mode='r', allow_pickle=False)
    require(predictions.shape == (795, 480, 640) and predictions.dtype == np.float32, 'Prediction array contract differs')
    saved_rows = list(csv.DictReader((run / 'per_image_metrics.csv').open()))
    require(len(saved_rows) == 795, 'Saved row count differs')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'diagnostic_plan.json').write_bytes(PLAN.read_bytes())
    write_json(output / 'status.json', {'complete': False, 'stage': 'development_diagnosis'})
    started = datetime.now(timezone.utc).isoformat()
    image_rows, regional_rows, max_difference = [], [], 0.
    y0, y1, x0, x1 = CROP
    spatial_sum = np.zeros((y1-y0, x1-x0)); spatial_count = np.zeros(spatial_sum.shape, dtype=np.int64)
    try:
        with h5py.File(data, 'r') as dataset:
            require(dataset['depths'].shape == (1449, 640, 480) and dataset['images'].shape == (1449, 3, 640, 480), 'NYU HDF5 axes differ')
            for position, index in enumerate(indices):
                prediction = predictions[position]
                gt = np.asarray(dataset['depths'][int(index)]).T
                base = evaluate_depth(prediction, gt)
                saved = saved_rows[position]
                require(int(saved['index_zero_based']) == index and int(saved['position']) == position, 'Saved CSV order differs')
                for key in ['abs_rel', 'rmse_m', 'delta1']:
                    max_difference = max(max_difference, abs(base[key] - float(saved[key])))
                require(base['valid_pixels'] == int(saved['valid_pixels']), 'Valid pixel count differs')
                target = gt[y0:y1, x0:x1].astype(np.float64)
                pred = np.clip(prediction[y0:y1, x0:x1].astype(np.float64), .001, 10)
                masks = region_masks(target, plan)
                row = {'position': position, 'index_zero_based': int(index), 'index_matlab_one_based': int(index)+1, **base}
                local = {}
                for group, mask in masks.items():
                    local[group] = metrics(pred, target, mask)
                    regional_rows.append({'position': position, 'index_matlab_one_based': int(index)+1, 'group': group, **local[group]})
                row.update({k: local['all'][k] for k in ['mae_m', 'signed_relative_error', 'mean_gt_m', 'mean_prediction_m']})
                row.update(boundary_pixels=local['gt_boundary_band']['valid_pixels'], nonboundary_pixels=local['gt_nonboundary']['valid_pixels'])
                for name in ['gt_boundary_band', 'gt_nonboundary']:
                    row[name+'_abs_rel'] = local[name].get('abs_rel')
                row['boundary_minus_nonboundary_abs_rel'] = (local['gt_boundary_band']['abs_rel'] - local['gt_nonboundary']['abs_rel']) if row['boundary_pixels'] and row['nonboundary_pixels'] else None
                image_rows.append(row)
                error = np.zeros_like(target); valid = masks['all']
                error[valid] = np.abs(pred[valid] - target[valid]) / target[valid]
                spatial_sum += error; spatial_count += valid
                if (position+1) % 100 == 0: print(f'DIAGNOSIS_PROGRESS {position+1}/795', flush=True)
            averages = {k: float(np.mean([r[k] for r in image_rows])) for k in ['abs_rel', 'rmse_m', 'delta1']}
            max_summary_difference = max(abs(averages[k] - summary['metrics'][k]) for k in averages)
            require(max(max_difference, max_summary_difference) < 1e-12, 'Diagnostic support differs from frozen evaluation')
            regions = [aggregate(regional_rows, name) for name in masks]
            cases = choose_cases(image_rows, plan['case_edge_min_pixels_per_region'])
            spatial_mean = np.divide(spatial_sum, spatial_count, out=np.full_like(spatial_sum, np.nan), where=spatial_count > 0)
            render(output, dataset, predictions, indices, image_rows, regions, spatial_mean, cases, plan)
        write_csv(output / 'per_image.csv', image_rows)
        write_csv(output / 'regional_per_image.csv', regional_rows)
        write_csv(output / 'regions.csv', regions)
        write_json(output / 'cases.json', cases)
        np.savez_compressed(output / 'spatial_statistics.npz', mean_absrel=spatial_mean, images_per_pixel=spatial_count)
        values = np.asarray([r['abs_rel'] for r in image_rows]); gaps = [r['boundary_minus_nonboundary_abs_rel'] for r in image_rows if r['boundary_minus_nonboundary_abs_rel'] is not None]
        result = {'complete': True, 'stage': 'T04_descriptive_diagnosis_only', 'split': 'dev', 'sample_count': 795,
                  'input_sha256': hashes, 'script_sha256': sha256(Path(__file__)), 'protocol_script_sha256': sha256(ROOT / 'scripts/nyu_protocol.py'),
                  'protocol_metrics_crosscheck': averages, 'max_abs_difference_vs_saved_csv': max_difference, 'max_abs_difference_vs_saved_summary': max_summary_difference,
                  'per_image_absrel_quantiles': {str(q): float(np.percentile(values, q)) for q in [0,25,50,75,90,95,100]},
                  'regions': regions, 'paired_boundary_gap': {'image_count': len(gaps), 'mean_absrel_difference': float(np.mean(gaps)), 'median_absrel_difference': float(np.median(gaps)), 'fraction_boundary_greater': float(np.mean(np.asarray(gaps) > 0))},
                  'cases': cases, 'GT_RGB_access': 'only dev indices; RGB only selected dev cases; full shared HDF5 bytes hashed for integrity, split metadata checked for disjointness',
                  'test_predictions_opened': False, 'test_GT_RGB_rows_read': False, 'model_inference_run': False, 'parameters_fitted_or_searched': False,
                  'improvement_or_ablation_run': False, 'stop_after_diagnosis': True,
                  'aggregation': plan['within_group_aggregation'], 'diagnostic_limitations': 'different depth-band image support; GT discontinuities are a filled-depth proxy, not semantic edges or thin/reflective-object labels; observational associations, no causal proof, no new benchmark claim',
                  'python': platform.python_version(), 'numpy': np.__version__, 'started_utc': started, 'finished_utc': datetime.now(timezone.utc).isoformat()}
        write_json(output / 'summary.json', result); write_json(output / 'status.json', {'complete': True, 'stop_after_diagnosis': True})
        print('DEV795_DIAGNOSIS_OK', averages, flush=True)
        return result
    except Exception as exc:
        write_json(output / 'status.json', {'complete': False, 'error_type': type(exc).__name__, 'error': str(exc)})
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dev-run', type=Path, required=True)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--splits', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    diagnose(args.dev_run, args.data, args.splits, args.output)
