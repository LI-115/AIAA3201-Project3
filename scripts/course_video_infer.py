"""Formal DAV2/VDA entry over the same strict, persistent course-selected RGB frames."""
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

from shared_video_frames import PROTOCOL, load_shared, require, write_json
from vda_assets import ROOT, digest, pinned, verify_assets, verify_file
from video_inputs import window_plan


def verify_model_assets(method, root):
    root = Path(root)
    if method == 'vda':
        return verify_assets(root)
    from upstream_source import describe_source
    source = describe_source(root / 'third_party/Depth-Anything-V2')
    checkpoint = json.loads((ROOT / 'assets/framewise_checkpoint.json').read_text())
    verify_file(root / 'checkpoints/depth_anything_v2_vits.pth', checkpoint['sha256'], checkpoint['bytes'])
    return {'source': source, 'checkpoint_sha256': checkpoint['sha256']}


def save_visuals(frames, depths, fps, output, label):
    import imageio.v2 as imageio
    low, high = float(depths.min()), float(depths.max())
    write_json(output / 'normalization.json', {
        'method': 'single min/max over all selected real output frames', 'min': low, 'max': high,
        'per_frame_normalization': False, 'colormap': 'OpenCV INFERNO',
        'semantics': 'relative inverse depth; larger nearer; not meters'})
    with imageio.get_writer(output / 'rgb_depth.mp4', fps=fps, codec='libx264',
                            macro_block_size=1, ffmpeg_params=['-crf', '18']) as writer:
        for i, (rgb, depth) in enumerate(zip(frames, depths)):
            normalized = np.clip((depth - low) / max(high - low, 1e-8), 0, 1)
            colored = cv2.applyColorMap((normalized * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
            canvas = np.hstack([cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), colored])
            canvas = cv2.copyMakeBorder(canvas, 40, canvas.shape[0] % 2, 0, canvas.shape[1] % 2,
                                       cv2.BORDER_CONSTANT)
            cv2.putText(canvas, f'{label} | source frame {i}/{len(frames)-1} | relative, not meters',
                        (6, 25), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1)
            writer.append_data(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
            if i in {0, len(frames) // 2, len(frames) - 1}:
                require(cv2.imwrite(str(output / f'preview_{i:03d}.png'), canvas), 'Preview write failed')
    cap = cv2.VideoCapture(str(output / 'rgb_depth.mp4'))
    encoded_fps, count = cap.get(cv2.CAP_PROP_FPS), 0
    while cap.read()[0]:
        count += 1
    cap.release()
    require(count == len(frames) and abs(encoded_fps - fps) < .01, 'Encoded video count/FPS mismatch')


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=['dav2', 'vda'], required=True)
    parser.add_argument('--frames-root', type=Path, required=True)
    parser.add_argument('--expected-manifest-sha256', required=True)
    parser.add_argument('--asset-root', type=Path, default=ROOT)
    parser.add_argument('--input-size', type=int, default=518)
    parser.add_argument('--warmup-calls', type=int, choices=range(4), default=1)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args(argv)
    if args.input_size < 14:
        parser.error('--input-size must be >=14')
    if not args.validate_only and args.output is None:
        parser.error('Inference requires a new --output directory')
    return args


def infer(args, output, frames, manifest, assets):
    import torch
    import torchvision
    require(torch.cuda.is_available(), 'CUDA unavailable; no CPU fallback for formal inference')
    torch.manual_seed(0)
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    started = datetime.now(timezone.utc).isoformat()
    before = subprocess.check_output(['nvidia-smi'], text=True)
    (output / 'nvidia_smi_before.txt').write_text(before)
    observed, per_frame_times = [], []
    if args.method == 'dav2':
        sys.path.insert(0, str(args.asset_root / 'third_party/Depth-Anything-V2'))
        from depth_anything_v2.dpt import DepthAnythingV2
        model = DepthAnythingV2(encoder='vits', features=64, out_channels=[48, 96, 192, 384])
        checkpoint = args.asset_root / 'checkpoints/depth_anything_v2_vits.pth'
    else:
        sys.path.insert(0, str(args.asset_root / 'third_party/Video-Depth-Anything'))
        from video_depth_anything.video_depth import VideoDepthAnything
        model = VideoDepthAnything(encoder='vits', features=64, out_channels=[48, 96, 192, 384], metric=False)
        checkpoint = args.asset_root / 'checkpoints' / pinned()['checkpoint']['filename']
    model.load_state_dict(torch.load(checkpoint, map_location='cpu', weights_only=True), strict=True)
    model = model.to('cuda').eval()
    bgr_frames = [cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR) for rgb in frames] if args.method == 'dav2' else None
    if args.method == 'vda':
        original_forward = model.forward

        def observed_forward(tensor):
            observed.append({'shape_btchw': list(tensor.shape), 'input_dtype': str(tensor.dtype),
                             'autocast_enabled': torch.is_autocast_enabled('cuda'),
                             'autocast_dtype': str(torch.get_autocast_dtype('cuda'))})
            return original_forward(tensor)

        model.forward = observed_forward
    with torch.inference_mode():
        for _ in range(args.warmup_calls):
            if args.method == 'dav2':
                model.infer_image(bgr_frames[0], args.input_size)
            else:
                model.infer_video_depth(frames[:1], manifest['fps'], input_size=args.input_size,
                                        device='cuda', fp32=False)
        observed.clear()
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        begin = time.perf_counter()
        if args.method == 'dav2':
            predictions = []
            for i, bgr in enumerate(bgr_frames):
                torch.cuda.synchronize()
                frame_start = time.perf_counter()
                prediction = model.infer_image(bgr, args.input_size)
                torch.cuda.synchronize()
                per_frame_times.append(time.perf_counter() - frame_start)
                require(prediction.shape == frames.shape[1:3] and np.isfinite(prediction).all(),
                        f'Invalid DAV2 prediction: {i}')
                predictions.append(prediction.astype(np.float32))
            depths = np.stack(predictions)
        else:
            depths, fps = model.infer_video_depth(frames, manifest['fps'], input_size=args.input_size,
                                                  device='cuda', fp32=False)
            require(fps == manifest['fps'], 'VDA changed FPS')
        torch.cuda.synchronize()
        duration = time.perf_counter() - begin
        allocated, reserved = torch.cuda.max_memory_allocated(), torch.cuda.max_memory_reserved()
    require(depths.shape == frames.shape[:3] and np.isfinite(depths).all(), 'Invalid raw prediction shape/values')
    if args.method == 'vda':
        require(len(observed) == window_plan(len(frames))['window_count'], 'Unexpected VDA window count')
    else:
        tensor, _ = model.image2tensor(bgr_frames[0], args.input_size)
        observed.append({'shape_nchw': list(tensor.shape), 'input_dtype': str(tensor.dtype),
                         'precision': 'FP32; no autocast'})
        del tensor
    depths = depths.astype(np.float32)
    require(np.isfinite(depths).all(), 'Non-finite float32 prediction after conversion')
    np.savez_compressed(output / 'depths.npz', depths=depths,
                        frame_indices=np.arange(len(frames)), fps=manifest['fps'])
    save_visuals(frames, depths, manifest['fps'], output, args.method.upper() + '-S')
    (output / 'pip_freeze.txt').write_text(subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], text=True))
    (output / 'nvidia_smi_after.txt').write_text(subprocess.check_output(['nvidia-smi'], text=True))
    write_json(output / 'summary.json', {
        'complete': True, 'run_kind': 'course_selected_frames', 'method': args.method,
        'course_frame_count_satisfied': True, 'visual_acceptance_completed': False,
        'frame_count': len(frames), 'source_total_frames': manifest['source_total_frames'],
        'selection_rule': manifest['selection_rule'], 'protocol_sha256': manifest['protocol_sha256'],
        'source_video_sha256': manifest['source_video_sha256'],
        'input_manifest_sha256': args.expected_manifest_sha256,
        'input_rgb_sha256': [r['rgb_sha256'] for r in manifest['frames']],
        'assets': assets, 'input_size_argument': args.input_size, 'actual_network_inputs': observed,
        'precision': 'FP32' if args.method == 'dav2' else 'FP16 autocast / FP32 parameters',
        'vda_temporal_plan': window_plan(len(frames)) if args.method == 'vda' else None,
        'raw_depth_shape': list(depths.shape), 'depths_dtype': str(depths.dtype), 'all_finite': True,
        'depth_min': float(depths.min()), 'depth_max': float(depths.max()),
        'inference_seconds': duration, 'amortized_seconds_per_real_frame': duration / len(frames),
        'dav2_frame_seconds': per_frame_times, 'warmup_calls': args.warmup_calls,
        'warmup_scope': 'first real frame via official API; VDA pads it to one 32-frame window',
        'timing_scope': 'synchronized official APIs incl preprocessing/H2D/forward/resize/D2H and VDA stitching; excludes PNG read, model load, warmup, visualization and saving; not pure forward time',
        'comparison_limit': 'DAV2 FP32 vs VDA FP16; shared GPU, no exclusive access established; VDA amortized time is not per-frame latency',
        'gpu': torch.cuda.get_device_name(), 'torch': torch.__version__, 'cuda_runtime': torch.version.cuda,
        'torchvision': torchvision.__version__,
        'python': platform.python_version(), 'platform': platform.platform(),
        'numpy': np.__version__, 'opencv': cv2.__version__,
        'xformers_installed': importlib.util.find_spec('xformers') is not None,
        'peak_allocated_bytes': allocated, 'peak_reserved_bytes': reserved,
        'memory_scope': 'PyTorch process allocator including model, not total GPU usage',
        'predictions_sha256': digest(output / 'depths.npz'),
        'script_sha256': digest(__file__), 'shared_input_script_sha256': digest(ROOT / 'scripts/shared_video_frames.py'),
        'started_utc': started, 'finished_utc': datetime.now(timezone.utc).isoformat(), 'command': sys.argv})


def main():
    args = parse_args()
    if args.validate_only:
        frames, manifest = load_shared(args.frames_root, args.expected_manifest_sha256)
        assets = verify_model_assets(args.method, args.asset_root)
        print(json.dumps({'preflight': 'PASS', 'inference_executed': False,
                          'method': args.method, 'frame_count': len(frames), 'assets': assets}, indent=2))
        return
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'status.json', {'complete': False, 'run_kind': 'course_selected_frames'})
    try:
        frames, manifest = load_shared(args.frames_root, args.expected_manifest_sha256)
        assets = verify_model_assets(args.method, args.asset_root)
        (output / 'input_manifest.json').write_bytes((args.frames_root / 'frame_manifest.json').read_bytes())
        (output / 'course_protocol.json').write_bytes(PROTOCOL.read_bytes())
        infer(args, output, frames, manifest, assets)
    except Exception as exc:
        write_json(output / 'status.json', {'complete': False, 'run_kind': 'course_selected_frames',
                                           'error_type': type(exc).__name__, 'error': str(exc)})
        raise
    write_json(output / 'status.json', {'complete': True, 'run_kind': 'course_selected_frames',
                                       'processed_real_frames': len(frames), 'visual_acceptance_completed': False})
    print(f'COURSE_VIDEO_INFERENCE_OK: {args.method}, {len(frames)} real frames; comparison/visual review still required')


if __name__ == '__main__':
    main()
