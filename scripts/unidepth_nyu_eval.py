#!/usr/bin/env python3
"""Run the official UniDepthV2 RGB-only inference and NYU evaluation protocol."""

import argparse
from datetime import datetime, timezone
import csv
import json
import os
from pathlib import Path
import platform
import sys
import time

import h5py
import numpy as np
import torch
import torch.nn.functional as F

from nyu_protocol import (CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN,
                          evaluate_depth, load_split)
from unidepth_assets import (CHECKPOINT_SHA256, CONFIG_SHA256, MODEL_COMMIT, NYU_SHA256,
                             SOURCE_COMMIT, SPLITS_SHA256, sha256, verify_source)

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = 'lpiccinelli/unidepth-v2-vits14'


def save_preview(output, position, source_index, rgb, gt, pred):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    axes[0].imshow(rgb)
    axes[0].set_title(f'RGB - NYU {source_index + 1}')
    for ax, depth, title in [(axes[1], gt, 'Ground truth (m)'),
                              (axes[2], pred, 'UniDepthV2 (m)')]:
        shown = ax.imshow(depth, cmap='viridis', vmin=0, vmax=10)
        ax.set_title(title)
        fig.colorbar(shown, ax=ax, fraction=0.04, pad=0.02)
    for ax in axes:
        ax.axis('off')
    fig.savefig(output/f'preview_{position:03d}_nyu_{source_index + 1:04d}.png', dpi=140)
    plt.close(fig)


def make_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT/'data/nyu/nyu_depth_v2_labeled_redownload.mat')
    parser.add_argument('--splits', type=Path, default=ROOT/'data/nyu/splits.mat')
    parser.add_argument('--checkpoint', type=Path, default=ROOT/'checkpoints/unidepth-v2-vits14')
    parser.add_argument('--split', choices=['smoke', 'dev', 'test'], default='smoke')
    parser.add_argument('--limit', type=int, default=None,
                        help='Optional leading subset for validation; omit for the full chosen split')
    parser.add_argument('--warmup', type=int, default=3)
    parser.add_argument('--output', type=Path, required=True)
    return parser


def main():
    args = make_parser().parse_args()
    if args.warmup < 0 or (args.limit is not None and args.limit < 1):
        raise SystemExit('--warmup must be nonnegative and --limit must be positive')
    if not args.data.is_file() or not args.splits.is_file():
        raise SystemExit(f'Missing NYU input: data={args.data}, splits={args.splits}')
    if not args.checkpoint.is_dir():
        raise SystemExit(f'Missing local model checkpoint directory: {args.checkpoint}')
    if not torch.cuda.is_available():
        raise SystemExit('CUDA is required for this experiment')

    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['WANDB_MODE'] = 'disabled'
    source_root = ROOT/'third_party/UniDepth'
    verify_source(ROOT)
    sys.path.insert(0, str(source_root))
    from unidepth.models import UniDepthV2

    if args.split == 'smoke':
        all_indices = load_split(args.splits, 'dev')
        indices = all_indices[:1]
    else:
        indices = load_split(args.splits, args.split)
    if args.limit is not None:
        indices = indices[:args.limit]
    if len(indices) == 0:
        raise ValueError('The selected split has no samples')

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source_file = args.data.resolve()
    split_file = args.splits.resolve()
    checkpoint_file = args.checkpoint/'model.safetensors'
    config_file = args.checkpoint/'config.json'
    for path in [checkpoint_file, config_file]:
        if not path.is_file():
            raise SystemExit(f'Missing local model file: {path}')
    asset_hashes = {name: sha256(path) for name, path in [
        ('data_sha256', source_file), ('splits_sha256', split_file),
        ('checkpoint_sha256', checkpoint_file), ('config_sha256', config_file)]}
    for key, expected in [('data_sha256', NYU_SHA256), ('splits_sha256', SPLITS_SHA256),
                           ('checkpoint_sha256', CHECKPOINT_SHA256),
                           ('config_sha256', CONFIG_SHA256)]:
        if asset_hashes[key] != expected:
            raise ValueError(f'Experiment input hash mismatch: {key}')

    started = datetime.now(timezone.utc).isoformat()
    model = UniDepthV2.from_pretrained(str(args.checkpoint.resolve()), local_files_only=True,
                                     strict=True).to('cuda').eval()
    torch.manual_seed(13)
    np.random.seed(13)
    torch.backends.cudnn.benchmark = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    network_input_shapes = set()
    def observe_input(module, inputs):
        network_input_shapes.add(tuple(inputs[0].shape))
    input_hook = model.pixel_encoder.register_forward_pre_hook(observe_input)
    with h5py.File(source_file, 'r') as dataset:
        if dataset['images'].shape != (1449, 3, 640, 480):
            raise ValueError(f"Unexpected RGB array shape: {dataset['images'].shape}")
        if dataset['depths'].shape != (1449, 640, 480):
            raise ValueError(f"Unexpected depth array shape: {dataset['depths'].shape}")
        first_rgb = np.asarray(dataset['images'][int(indices[0])]).transpose(2, 1, 0).copy()
        first_rgb_tensor = torch.from_numpy(first_rgb).permute(2, 0, 1).contiguous().to('cuda')

        with torch.inference_mode():
            for _ in range(args.warmup):
                model.infer(first_rgb_tensor)
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()

            predictions = np.lib.format.open_memmap(
                output/'pred_depths.npy', mode='w+', dtype=np.float32,
                shape=(len(indices), 480, 640))
            per_image = []
            durations = []
            for position, source_index in enumerate(indices):
                source_index = int(source_index)
                if position == 0:
                    rgb = first_rgb
                    rgb_tensor = first_rgb_tensor
                else:
                    rgb = np.asarray(dataset['images'][source_index]).transpose(2, 1, 0).copy()
                    rgb_tensor = torch.from_numpy(rgb).permute(2, 0, 1).contiguous().to('cuda')
                gt = np.asarray(dataset['depths'][source_index]).T.astype(np.float32, copy=False)
                if rgb.shape != (480, 640, 3) or gt.shape != (480, 640):
                    raise ValueError(f'Invalid sample dimensions at NYU index {source_index + 1}')

                torch.cuda.synchronize()
                tic = time.perf_counter()
                result = model.infer(rgb_tensor)
                torch.cuda.synchronize()
                durations.append(time.perf_counter() - tic)
                predicted = result['depth']
                if predicted.ndim != 4 or predicted.shape[:2] != (1, 1):
                    raise ValueError(f'Unexpected model depth shape: {tuple(predicted.shape)}')
                if predicted.shape[-2:] != gt.shape:
                    predicted = F.interpolate(predicted, size=gt.shape, mode='bilinear', align_corners=False)
                pred = predicted[0, 0].float().cpu().numpy()
                if not np.isfinite(pred).all():
                    raise ValueError(f'Non-finite prediction at NYU index {source_index + 1}')
                predictions[position] = pred

                per_image.append({
                    'position': position,
                    'index_zero_based': source_index,
                    'index_matlab_one_based': source_index + 1,
                    **evaluate_depth(pred, gt),
                })
                if position < 3:
                    save_preview(output, position, source_index, rgb, gt, pred)
                # Release auxiliary outputs before the next infer() allocation.
                del result, predicted
                if (position + 1) % 50 == 0 or position + 1 == len(indices):
                    print(f'Processed {position + 1}/{len(indices)} NYU samples', flush=True)

    predictions.flush()
    del predictions
    input_hook.remove()
    allocated = int(torch.cuda.max_memory_allocated())
    reserved = int(torch.cuda.max_memory_reserved())
    with (output/'per_image_metrics.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(per_image[0]))
        writer.writeheader()
        writer.writerows(per_image)
    summary = {
        'method': 'UniDepthV2 ViT-S, official RGB-only infer(rgb)',
        'model_id': MODEL_ID,
        'model_revision': MODEL_COMMIT,
        'source_revision': SOURCE_COMMIT,
        'split': args.split,
        'smoke_source_split': 'dev' if args.split == 'smoke' else None,
        'course_complete_split': (args.split == 'test' and len(indices) == 654),
        'complete': True,
        'sample_count': len(indices),
        'indices_matlab_one_based': [entry['index_matlab_one_based'] for entry in per_image],
        'metrics': {key: float(np.mean([entry[key] for entry in per_image]))
                    for key in ['abs_rel', 'rmse_m', 'delta1']},
        'aggregation': 'Compute each image metric independently, then equal mean across images',
        'protocol': {'prediction_size': [480, 640], 'crop_python': list(CROP),
                     'ground_truth_range_m': [DEPTH_METERS_MIN, DEPTH_METERS_MAX],
                     'prediction_clipped_to_same_range': True,
                     'scale_alignment': False, 'ground_truth': 'NYU filled depths, meters'},
        'timing': {'mean_seconds_per_image': float(np.mean(durations)),
                   'median_seconds_per_image': float(np.median(durations)),
                   'all_seconds': durations, 'warmup_images': args.warmup,
                   'scope': 'Synchronized UniDepth infer call; excludes data I/O, model load, and metric calculation'},
        'gpu_peak_allocated_bytes': allocated,
        'gpu_peak_reserved_bytes': reserved,
        'gpu': torch.cuda.get_device_name(0),
        'precision': 'FP32 parameters; official infer() uses CUDA FP16 autocast',
        'attention_backend': 'Official PyTorch scaled_dot_product_attention fallback; xformers absent',
        'actual_network_tensor_nchw': [list(shape) for shape in sorted(network_input_shapes)],
        'resolution_level': getattr(model, 'resolution_level', None),
        'shape_constraints': model.shape_constraints,
        'tf32_enabled': False,
        'seed': 13,
        'python': sys.version,
        'platform': platform.platform(),
        'torch': torch.__version__,
        'torchvision': __import__('torchvision').__version__,
        'numpy': np.__version__,
        **asset_hashes,
        'script_sha256': sha256(Path(__file__)),
        'protocol_script_sha256': sha256(ROOT/'scripts/nyu_protocol.py'),
        'started_utc': started,
        'finished_utc': datetime.now(timezone.utc).isoformat(),
        'prediction_file': 'pred_depths.npy',
        'prediction_semantics': 'Raw model metric depth in meters; not clipped in saved predictions',
    }
    (output/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
    print(json.dumps({key: summary[key] for key in ['split', 'sample_count', 'metrics',
                                                    'gpu_peak_allocated_bytes', 'gpu']},
                     indent=2), flush=True)
    print(f'NYU_RUN_OK: {output}', flush=True)


if __name__ == '__main__':
    main()
