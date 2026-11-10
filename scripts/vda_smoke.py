"""Strict pinned offline VDA-S smoke only; this entry cannot certify course completion."""
import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

import cv2
import numpy as np

from vda_assets import ROOT, digest, verify_assets, pinned
from video_inputs import read_input, window_plan


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-video', type=Path, required=True)
    parser.add_argument('--expected-input-sha256', required=True)
    parser.add_argument('--frames', type=int, choices=[1, 23, 32], default=1)
    parser.add_argument('--input-size', type=int, default=518)
    parser.add_argument('--max-res', type=int, default=640)
    parser.add_argument('--device', choices=['cuda', 'cpu'], default='cuda')
    parser.add_argument('--fp32', action='store_true')
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.input_size < 14 or args.max_res < 14 or args.threads < 1:
        parser.error('Sizes must be >=14 and threads >=1')
    if args.device == 'cpu' and not args.fp32:
        parser.error('CPU validation requires --fp32; it cannot validate CUDA FP16')
    return args


def run(args, output):
    started = datetime.now(timezone.utc).isoformat()
    assets = verify_assets(ROOT)
    frames, fps, manifest = read_input(args.input_video, args.expected_input_sha256,
                                       args.frames, args.max_res)
    write_json(output / 'frame_manifest.json', manifest)
    plan = window_plan(args.frames)
    write_json(output / 'window_plan.json', plan)
    import torch
    import torchvision
    if args.device == 'cuda' and not torch.cuda.is_available():
        raise RuntimeError('CUDA unavailable; no automatic device fallback')
    torch.set_num_threads(args.threads)
    torch.manual_seed(0)
    if args.device == 'cuda':
        torch.backends.cudnn.benchmark = False
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
    sys.path.insert(0, str(ROOT / 'third_party/Video-Depth-Anything'))
    from video_depth_anything.video_depth import VideoDepthAnything
    model = VideoDepthAnything(encoder='vits', features=64, out_channels=[48, 96, 192, 384],
                               metric=False)
    checkpoint = ROOT / 'checkpoints' / pinned()['checkpoint']['filename']
    model.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True), strict=True)
    model = model.to(args.device).eval()
    observed = []
    original_forward = model.forward

    def observed_forward(tensor):
        observed.append({'shape_btchw': list(tensor.shape), 'input_dtype': str(tensor.dtype),
                         'autocast_enabled': torch.is_autocast_enabled(args.device),
                         'autocast_dtype': str(torch.get_autocast_dtype(args.device))})
        return original_forward(tensor)

    model.forward = observed_forward
    gpu_before = None
    if args.device == 'cuda':
        gpu_before = subprocess.check_output(['nvidia-smi'], text=True)
        (output / 'nvidia_smi_before.txt').write_text(gpu_before)
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    begin = time.perf_counter()
    with torch.inference_mode():
        depths, result_fps = model.infer_video_depth(
            frames, fps, input_size=args.input_size, device=args.device, fp32=args.fp32)
    if args.device == 'cuda':
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - begin
    if depths.shape != frames.shape[:3] or not np.isfinite(depths).all() or result_fps != fps:
        raise ValueError('Invalid output shape, non-finite prediction or changed FPS')
    if len(observed) != plan['window_count'] or any(x['shape_btchw'][:3] != [1, 32, 3] for x in observed):
        raise ValueError('Observed model windows differ from pinned temporal plan')
    depths = depths.astype(np.float32)
    np.savez_compressed(output / 'depths.npz', depths=depths,
                        frame_indices=np.arange(args.frames), fps=fps)
    low, high = float(depths.min()), float(depths.max())
    normalization = {'method': 'single min/max over all real output frames', 'min': low, 'max': high,
                     'colormap': 'OpenCV INFERNO', 'per_frame_normalization': False,
                     'semantics': 'relative inverse depth; larger nearer; not meters'}
    write_json(output / 'normalization.json', normalization)
    import imageio.v2 as imageio
    with imageio.get_writer(output / 'rgb_depth.mp4', fps=fps, codec='libx264',
                            macro_block_size=1, ffmpeg_params=['-crf', '18']) as writer:
        for index, (rgb, depth) in enumerate(zip(frames, depths)):
            values = np.clip((depth - low) / max(high - low, 1e-8), 0, 1)
            colored = cv2.applyColorMap((values * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
            canvas = np.hstack([cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), colored])
            canvas = cv2.copyMakeBorder(canvas, 40, 0, 0, 0, cv2.BORDER_CONSTANT)
            cv2.putText(canvas, f'VDA-S SMOKE | real frame {index}',
                        (4, 24), cv2.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1)
            writer.append_data(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
            if index in {0, args.frames // 2, args.frames - 1}:
                if not cv2.imwrite(str(output / f'preview_{index:03d}.png'), canvas):
                    raise IOError('Preview write failed')
    capture = cv2.VideoCapture(str(output / 'rgb_depth.mp4'))
    count, encoded_fps = 0, capture.get(cv2.CAP_PROP_FPS)
    while capture.read()[0]:
        count += 1
    capture.release()
    if count != args.frames or abs(encoded_fps - fps) > .01:
        raise ValueError('Encoded video count/FPS mismatch')
    (output / 'pip_freeze.txt').write_text(subprocess.check_output(
        [sys.executable, '-m', 'pip', 'freeze'], text=True))
    summary = {'complete': True, 'run_kind': 'smoke', 'complete_course_clip': False,
               'method': 'official relative offline VDA-S infer_video_depth, unmodified source',
               'assets': assets, 'frame_count': args.frames, 'depth_shape': list(depths.shape),
               'all_finite': True, 'depth_min': low, 'depth_max': high,
               'input_size_argument': args.input_size, 'max_res': args.max_res,
               'observed_model_windows': observed, 'temporal_plan': plan,
               'precision': 'FP32' if args.fp32 else 'FP16 autocast / FP32 parameters',
               'device': args.device, 'platform': platform.platform(),
               'python': platform.python_version(), 'torch': torch.__version__,
               'torchvision': torchvision.__version__, 'numpy': np.__version__,
               'cuda_runtime': torch.version.cuda,
               'xformers_installed': importlib.util.find_spec('xformers') is not None,
               'cpu_threads': torch.get_num_threads(), 'warmup_calls': 0,
               'elapsed_seconds': elapsed,
               'timing_scope': 'cold official infer_video_depth incl preprocessing, copies, windows, alignment; excludes asset/model load, decode, output; smoke only, not benchmark',
               'gpu': torch.cuda.get_device_name() if args.device == 'cuda' else None,
               'peak_allocated_bytes': torch.cuda.max_memory_allocated() if args.device == 'cuda' else None,
               'peak_reserved_bytes': torch.cuda.max_memory_reserved() if args.device == 'cuda' else None,
               'gpu_concurrency': 'snapshot saved; exclusive access not established' if gpu_before else 'not applicable',
               'output_video_checked': {'frames': count, 'fps': encoded_fps},
               'input_manifest_sha256': digest(output / 'frame_manifest.json'),
               'predictions_sha256': digest(output / 'depths.npz'),
               'script_sha256': digest(__file__), 'video_inputs_sha256': digest(ROOT / 'scripts/video_inputs.py'),
               'vda_assets_script_sha256': digest(ROOT / 'scripts/vda_assets.py'),
               'requirements_sha256': digest(ROOT / 'requirements-video.txt'),
               'command': sys.argv, 'started_utc': started,
               'finished_utc': datetime.now(timezone.utc).isoformat()}
    write_json(output / 'summary.json', summary)


def main():
    args = parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'status.json', {'complete': False, 'run_kind': 'smoke', 'course_clip': False})
    try:
        run(args, output)
    except Exception as exc:
        write_json(output / 'status.json', {'complete': False, 'run_kind': 'smoke', 'course_clip': False,
                                           'error_type': type(exc).__name__, 'error': str(exc)})
        raise
    write_json(output / 'status.json', {'complete': True, 'run_kind': 'smoke', 'course_clip': False,
                                       'real_frames': args.frames})
    print(f'VDA_SMOKE_OK: {args.frames} real frames; course 100-frame task remains incomplete')


if __name__ == '__main__':
    main()
