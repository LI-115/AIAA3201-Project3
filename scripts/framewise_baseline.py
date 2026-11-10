"""Official DAV2-S inference with raw outputs and clip-wide visualization."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

import cv2
import numpy as np
from upstream_source import describe_source

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def read_first_frames(path, count, max_res):
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise ValueError(f'Cannot open video: {path}')
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    if not np.isfinite(fps) or fps <= 0:
        raise ValueError('Invalid video FPS')
    frames, original_hw = [], None
    try:
        for index in range(count):
            ok, frame = capture.read()
            if not ok:
                raise ValueError(f'Video ended at frame {index}; requested {count}')
            h, w = frame.shape[:2]
            if original_hw is None:
                original_hw = [h, w]
            elif original_hw != [h, w]:
                raise ValueError('Video resolution changed between frames')
            if max(h, w) > max_res:
                scale = max_res / max(h, w)
                # Match the documented VDA maximum-resolution preparation in shape.
                width, height = round(w * scale), round(h * scale)
                width += width % 2
                height += height % 2
                frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
            frames.append(frame)
    finally:
        capture.release()
    return frames, fps, original_hw


def colorize_fixed(values, low, high):
    if not np.isfinite(values).all():
        raise ValueError('Non-finite depth cannot be visualized as a valid result')
    normalized = np.clip((values - low) / max(high - low, 1e-8), 0, 1)
    return cv2.applyColorMap((normalized * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)


def make_visuals(frames, depths, fps, output):
    import imageio.v2 as imageio
    low, high = float(depths.min()), float(depths.max())
    normalization = {'method': 'min/max over all frames, fixed for entire clip',
                     'min': low, 'max': high, 'colormap': 'OpenCV INFERNO',
                     'output_semantics': 'relative inverse depth; larger means nearer; not meters',
                     'per_frame_normalization': False}
    (output/'normalization.json').write_text(json.dumps(normalization,indent=2)+'\n')
    with imageio.get_writer(output/'rgb_depth.mp4', fps=fps, codec='libx264',
                            macro_block_size=1, ffmpeg_params=['-crf','18']) as writer:
        for i, (frame, depth) in enumerate(zip(frames, depths)):
            colored = colorize_fixed(depth, low, high)
            canvas = np.hstack([frame, colored])
            h, w = canvas.shape[:2]
            canvas = cv2.copyMakeBorder(canvas, 48, h % 2, 0, w % 2, cv2.BORDER_CONSTANT)
            cv2.putText(canvas, f'RGB | frame {i:03d}', (10, 29), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (255,255,255), 1, cv2.LINE_AA)
            cv2.putText(canvas, 'DAV2-S | relative depth, NOT meters', (frame.shape[1]+10, 29),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255,255,255), 1, cv2.LINE_AA)
            writer.append_data(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
            if i in {0, len(frames)//2, len(frames)-1}:
                if not cv2.imwrite(str(output/f'comparison_{i:03d}.png'), canvas):
                    raise IOError('Failed to save comparison image')
    # Decode the encoded output to verify frame count and retained FPS.
    capture = cv2.VideoCapture(str(output/'rgb_depth.mp4'))
    encoded_fps = capture.get(cv2.CAP_PROP_FPS)
    count = 0
    while capture.read()[0]:
        count += 1
    capture.release()
    if count != len(frames) or abs(encoded_fps-fps) > 0.01:
        raise ValueError(f'Encoded video validation failed: {count} frames, {encoded_fps} FPS')
    return normalization


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frames', type=int, choices=[1,70,100], default=100)
    parser.add_argument('--pilot', action='store_true',
                        help='Explicitly mark the 70-frame asset run as provisional, not course-complete')
    parser.add_argument('--input-size', type=int, default=518)
    parser.add_argument('--max-res', type=int, default=640)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.input_size < 14 or args.max_res < 14:
        parser.error('Image sizes must be at least 14')
    if (args.frames == 70) != args.pilot:
        parser.error('The 70-frame trial requires --pilot; --pilot is only valid with --frames 70')
    args.run_kind = 'pilot_70' if args.pilot else 'smoke' if args.frames == 1 else 'course_100'
    return args


def main():
    args = parse_args()
    import torch
    if not torch.cuda.is_available():
        raise SystemExit('CUDA required for this server experiment')
    torch.manual_seed(0)
    torch.backends.cudnn.benchmark = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    upstream = ROOT/'third_party/Depth-Anything-V2'
    source = describe_source(upstream)
    sys.path.insert(0, str(upstream))
    from depth_anything_v2.dpt import DepthAnythingV2
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output/'rgb_frames').mkdir()
    started = datetime.now(timezone.utc).isoformat()
    (output/'status.json').write_text(json.dumps({'complete':False,'started_utc':started,
                                                'run_kind':args.run_kind,'course_clip':False})+'\n')
    video = ROOT/'data/video/davis_rollercoaster.mp4'
    checkpoint = ROOT/'checkpoints/depth_anything_v2_vits.pth'
    frames, fps, original_hw = read_first_frames(video, args.frames, args.max_res)
    manifest = {'source_video_sha256':sha256(video), 'source_video':video.name,
                'fps':fps, 'original_hw':original_hw,'decoded_hw':list(frames[0].shape[:2]),
                'max_res':args.max_res,'decoder':'OpenCV','resize':'INTER_LINEAR before model-specific preprocessing',
                'frame_count':args.frames,'run_kind':args.run_kind,'frames':[]}
    for i, frame in enumerate(frames):
        path = output/'rgb_frames'/f'{i:06d}.png'
        if not cv2.imwrite(str(path), frame):
            raise IOError(f'Cannot save {path}')
        manifest['frames'].append({'index':i,'timestamp_seconds':i/fps,
                                   'path':str(path.relative_to(output)), 'sha256':sha256(path)})
    (output/'frame_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    model = DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384])
    model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True), strict=True)
    model = model.to('cuda').eval()
    tensor, _ = model.image2tensor(frames[0], args.input_size)
    tensor_shape = list(tensor.shape)
    del tensor
    with torch.inference_mode():
        for _ in range(3):
            model.infer_image(frames[0], args.input_size)
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        predictions, durations = [], []
        for i, frame in enumerate(frames):
            torch.cuda.synchronize()
            start = time.perf_counter()
            prediction = model.infer_image(frame,args.input_size)
            torch.cuda.synchronize()
            durations.append(time.perf_counter()-start)
            if prediction.shape != frame.shape[:2] or not np.isfinite(prediction).all():
                raise ValueError(f'Invalid model prediction at frame {i}')
            predictions.append(prediction.astype(np.float32))
            if (i+1)%10 == 0 or args.frames == 1:
                print(f'Processed {i+1}/{args.frames} frames',flush=True)
        allocated, reserved = torch.cuda.max_memory_allocated(), torch.cuda.max_memory_reserved()
    depths = np.stack(predictions)
    np.savez_compressed(output/'depths.npz',depths=depths,frame_indices=np.arange(args.frames),fps=fps)
    make_visuals(frames,depths,fps,output)
    info = {'method':'Depth Anything V2 Small, official infer_image',
            'complete_course_clip':args.frames==100,'frame_count':args.frames,
            'run_kind':args.run_kind,'course_required_frames':100,
            'course_scope_note':('Provisional 70-frame pipeline trial; 100-frame requirement unresolved'
                                 if args.pilot else 'Single-frame validation' if args.frames==1
                                 else 'Required frame count processed; visual acceptance still needed'),
            'precision':'FP32','input_size_argument':args.input_size,
            'actual_network_tensor_nchw':tensor_shape,'decoded_hw':manifest['decoded_hw'],
            'mean_seconds_per_frame':float(np.mean(durations)),
            'std_seconds_per_frame':float(np.std(durations)), 'frame_seconds':durations,
            'timing_scope':'official infer_image: preprocessing, H2D, forward, resize, D2H; synchronized; excludes decode, output and warmup',
            'warmup_frames':3,'gpu_peak_allocated_bytes':allocated,'gpu_peak_reserved_bytes':reserved,
            'memory_scope':'PyTorch process allocator, includes model; not whole shared GPU',
            'gpu':torch.cuda.get_device_name(),'torch':torch.__version__,'cuda_runtime':torch.version.cuda,
            'checkpoint_sha256':sha256(checkpoint), 'script_sha256':sha256(__file__),
            'upstream_commit':source['commit'],'upstream_source':source,
            'command':sys.argv,'started_utc':started,'finished_utc':datetime.now(timezone.utc).isoformat()}
    (output/'metrics.json').write_text(json.dumps(info,indent=2,allow_nan=False)+'\n')
    (output/'pip_freeze.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
    (output/'status.json').write_text(json.dumps({'complete':True,'course_clip':args.frames==100,
                                                'run_kind':args.run_kind,'processed_frames':args.frames})+'\n')
    print(f"RUN_OK: {args.frames} frames, {info['mean_seconds_per_frame']:.4f} s/frame, "
          f"{allocated/1024**3:.2f} GiB peak allocated. Results: {output}",flush=True)
    if args.pilot:
        print('PILOT_OK: 70 unique source frames processed; the course 100-frame requirement remains unresolved.',flush=True)


if __name__ == '__main__':
    main()
