"""Audit a formal model run against the pinned shared PNG inputs; no video re-decode."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from shared_video_frames import PROTOCOL, load_shared, require
from vda_assets import digest


def audit(output, frames_root, expected_manifest_sha256, protocol_path=PROTOCOL):
    output = Path(output)
    frames, manifest = load_shared(frames_root, expected_manifest_sha256, protocol_path)
    summary = json.loads((output / 'summary.json').read_text())
    status = json.loads((output / 'status.json').read_text())
    count = len(frames)
    require(status['complete'] is True and summary['complete'] is True, 'Run incomplete')
    require(status['run_kind'] == summary['run_kind'] == 'course_selected_frames', 'Not a formal selected-frame run')
    require(summary['input_manifest_sha256'] == expected_manifest_sha256 == digest(output / 'input_manifest.json'),
            'Input manifest identity mismatch')
    require(digest(output / 'course_protocol.json') == summary['protocol_sha256'] == digest(protocol_path),
            'Protocol mismatch')
    require(status['processed_real_frames'] == summary['frame_count'] == count, 'Output count mismatch')
    require(summary['source_total_frames'] == manifest['source_total_frames'] and
            summary['course_frame_count_satisfied'] is True, 'Source count/protocol status mismatch')
    require(summary['input_rgb_sha256'] == [r['rgb_sha256'] for r in manifest['frames']], 'RGB input list differs')
    require(summary['source_video_sha256'] == manifest['source_video_sha256'], 'Source video hash differs')
    require(digest(output / 'depths.npz') == summary['predictions_sha256'], 'Prediction file hash mismatch')
    with np.load(output / 'depths.npz', allow_pickle=False) as values:
        depths = values['depths']
        require(depths.dtype == np.float32 and depths.shape == frames.shape[:3], 'Prediction shape/type mismatch')
        require(np.isfinite(depths).all(), 'Non-finite raw prediction')
        require(np.array_equal(values['frame_indices'], np.arange(count)), 'Prediction order mismatch')
        require(float(values['fps']) == manifest['fps'], 'Prediction FPS mismatch')
    require(list(depths.shape) == summary['raw_depth_shape'] and summary['all_finite'] is True,
            'Summary prediction status differs')
    require(float(depths.min()) == summary['depth_min'] and float(depths.max()) == summary['depth_max'],
            'Summary prediction range differs')
    normal = json.loads((output / 'normalization.json').read_text())
    require(normal['min'] == float(depths.min()) and normal['max'] == float(depths.max()) and
            normal['per_frame_normalization'] is False, 'Fixed display range differs')
    cap = cv2.VideoCapture(str(output / 'rgb_depth.mp4'))
    require(cap.isOpened(), 'Cannot decode output video')
    fps, encoded = cap.get(cv2.CAP_PROP_FPS), 0
    while cap.read()[0]:
        encoded += 1
    cap.release()
    require(encoded == count and abs(fps - manifest['fps']) < .01, 'Video count/FPS differs')
    return {'audit': 'PASS', 'scope': 'shared PNG/file/RGB hashes, raw float array shape/finite/order/range, fixed display and output video I/O; no independent model inference or quality metric',
            'method': summary['method'], 'real_source_frames': manifest['source_total_frames'],
            'selected_output_frames': count, 'input_manifest_sha256': expected_manifest_sha256,
            'predictions_sha256': summary['predictions_sha256'], 'summary_sha256': digest(output / 'summary.json'),
            'encoded_frames': encoded, 'encoded_fps': fps, 'visual_acceptance_completed': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--frames-root', type=Path, required=True)
    parser.add_argument('--expected-manifest-sha256', required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.output, args.frames_root, args.expected_manifest_sha256), indent=2))
