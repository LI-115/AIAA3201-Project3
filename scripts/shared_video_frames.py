"""Build once and load strictly: shared lossless RGB for the clarified course rule."""
import argparse
import hashlib
import json
from pathlib import Path
import platform

import cv2
import numpy as np

from vda_assets import ROOT, digest, verify_file

PROTOCOL = ROOT / 'assets/video/course_protocol_20261111.json'


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def selected_count(total, maximum=100):
    require(type(total) is int and total > 0, 'No real source frames')
    require(type(maximum) is int and maximum > 0, 'Invalid maximum frame count')
    return min(total, maximum)


def rgb_digest(rgb):
    return hashlib.sha256(np.ascontiguousarray(rgb).tobytes()).hexdigest()


def prepare(video, expected_video_sha256, output, max_res=640, protocol_path=PROTOCOL):
    video, output, protocol_path = Path(video), Path(output), Path(protocol_path)
    protocol = json.loads(protocol_path.read_text())
    source = protocol['source']
    require(max_res >= 14, 'Maximum resolution must be >=14')
    require(expected_video_sha256 == source['sha256'], 'Source not approved by supplied protocol')
    verify_file(video, expected_video_sha256, source['bytes'])
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'status.json', {'complete': False, 'stage': 'shared_input_preparation'})
    cap = cv2.VideoCapture(str(video))
    try:
        require(cap.isOpened(), 'Cannot decode source video')
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        require(np.isfinite(fps) and fps > 0, 'Invalid source FPS')
        backend = cap.getBackendName()
        header_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        (output / 'frames').mkdir()
        rows, total, original, prepared_hw = [], 0, None, None
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            hw = list(bgr.shape[:2])
            if original is None:
                original = hw
            require(hw == original, 'Source dimensions changed')
            if total < protocol['maximum_frames']:
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                original_hash = rgb_digest(rgb)
                h, w = hw
                if max(h, w) > max_res:
                    scale = max_res / max(h, w)
                    width, height = round(w * scale), round(h * scale)
                    width += width % 2
                    height += height % 2
                    require(min(width, height) > 0, 'Invalid resized dimensions')
                    rgb = cv2.resize(rgb, (width, height), interpolation=cv2.INTER_LINEAR)
                prepared_hw = list(rgb.shape[:2])
                name = f'frames/{total:06d}.png'
                require(cv2.imwrite(str(output / name), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)),
                        'Failed to write shared PNG')
                rows.append({'source_index_zero_based': total,
                             'nominal_timestamp_seconds': total / fps,
                             'source_rgb_sha256': original_hash,
                             'rgb_sha256': rgb_digest(rgb), 'png': name,
                             'png_sha256': digest(output / name)})
            total += 1
        count = selected_count(total, protocol['maximum_frames'])
        require(total == source['expected_total_frames'], 'Full source frame count differs from protocol')
        require(count == source['expected_selected_frames'] == len(rows), 'Selected frame count differs')
        require(header_count <= 0 or header_count == total, 'Decoder header/full scan count mismatch')
        (output / 'course_protocol.json').write_bytes(protocol_path.read_bytes())
        manifest = {'schema': 'project3-shared-rgb-v1', 'protocol_id': protocol['protocol_id'],
                    'protocol_sha256': digest(protocol_path), 'selection_rule': protocol['selection_rule'],
                    'source_video': video.name, 'source_video_sha256': expected_video_sha256,
                    'source_video_bytes': video.stat().st_size, 'source_total_frames': total,
                    'full_source_scan_to_eof': True, 'frame_count': count, 'fps': fps,
                    'original_hw': original, 'prepared_hw': prepared_hw, 'max_res': max_res,
                    'resize': 'INTER_LINEAR, round dimensions and ensure even; before model-specific transforms',
                    'color_order': 'RGB uint8 byte hashes; PNG files encode identical RGB',
                    'decoder': {'opencv': cv2.__version__, 'backend': backend, 'platform': platform.platform()},
                    'frames': rows}
        write_json(output / 'frame_manifest.json', manifest)
        write_json(output / 'status.json', {'complete': True, 'stage': 'shared_input_preparation',
                                           'source_frames': total, 'selected_frames': count,
                                           'inference_executed': False})
        return manifest
    except Exception as exc:
        write_json(output / 'status.json', {'complete': False, 'stage': 'shared_input_preparation',
                                           'error_type': type(exc).__name__, 'error': str(exc)})
        raise
    finally:
        cap.release()


def load_shared(folder, expected_manifest_sha256, protocol_path=PROTOCOL):
    folder, protocol_path = Path(folder), Path(protocol_path)
    verify_file(folder / 'frame_manifest.json', expected_manifest_sha256)
    protocol = json.loads(protocol_path.read_text())
    verify_file(folder / 'course_protocol.json', digest(protocol_path))
    m = json.loads((folder / 'frame_manifest.json').read_text())
    status = json.loads((folder / 'status.json').read_text())
    require(status.get('complete') is True, 'Shared inputs are incomplete')
    require(m['schema'] == 'project3-shared-rgb-v1', 'Unknown manifest schema')
    require(m['protocol_sha256'] == digest(protocol_path) and m['protocol_id'] == protocol['protocol_id'],
            'Course protocol mismatch')
    source = protocol['source']
    require(m['source_video_sha256'] == source['sha256'] and m['source_video_bytes'] == source['bytes'],
            'Source identity mismatch')
    require(m['source_total_frames'] == source['expected_total_frames'] and m['full_source_scan_to_eof'] is True,
            'Source count/scan mismatch')
    count = selected_count(m['source_total_frames'], protocol['maximum_frames'])
    require(count == m['frame_count'] == source['expected_selected_frames'] == len(m['frames']),
            'Course frame selection mismatch')
    require(status['selected_frames'] == count and status['source_frames'] == m['source_total_frames'],
            'Input status counts mismatch')
    require(np.isfinite(m['fps']) and m['fps'] > 0, 'Invalid manifest FPS')
    expected_paths = {f'frames/{i:06d}.png' for i in range(count)}
    actual_paths = {p.relative_to(folder).as_posix() for p in (folder / 'frames').rglob('*.png')}
    require(actual_paths == expected_paths, 'Extra or missing shared PNGs')
    frames = []
    for i, row in enumerate(m['frames']):
        require(row['source_index_zero_based'] == i and row['png'] == f'frames/{i:06d}.png',
                'Nonconsecutive source indices or unexpected PNG path')
        require(abs(row['nominal_timestamp_seconds'] - i / m['fps']) < 1e-12, 'Timestamp mismatch')
        path = folder / row['png']
        verify_file(path, row['png_sha256'])
        bgr = cv2.imread(str(path), cv2.IMREAD_COLOR)
        require(bgr is not None, 'Unreadable shared PNG')
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        require(list(rgb.shape[:2]) == m['prepared_hw'] and rgb.dtype == np.uint8, 'Shared image shape/type mismatch')
        require(rgb_digest(rgb) == row['rgb_sha256'], 'Shared RGB byte hash mismatch')
        frames.append(rgb)
    return np.stack(frames), m


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path)
    parser.add_argument('--expected-video-sha256')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--max-res', type=int, default=640)
    parser.add_argument('--verify', type=Path)
    parser.add_argument('--expected-manifest-sha256')
    args = parser.parse_args()
    if args.verify:
        if not args.expected_manifest_sha256:
            parser.error('--verify requires --expected-manifest-sha256')
        frames, manifest = load_shared(args.verify, args.expected_manifest_sha256)
        print(f"SHARED_INPUTS_VERIFIED: {len(frames)} frames; no model inference")
    else:
        if not all([args.video, args.expected_video_sha256, args.output]):
            parser.error('Preparation requires --video, --expected-video-sha256 and --output')
        manifest = prepare(args.video, args.expected_video_sha256, args.output, args.max_res)
        print(f"SHARED_INPUTS_READY: {manifest['frame_count']}/{manifest['source_total_frames']} real frames; "
              f"manifest SHA256={digest(args.output / 'frame_manifest.json')}; no inference")
