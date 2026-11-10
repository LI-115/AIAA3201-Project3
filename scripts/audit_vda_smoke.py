"""Independently reopen smoke arrays/video and decode the real input; no model execution."""
import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from vda_assets import digest


def audit(output, video):
    output, video = Path(output), Path(video)
    summary = json.loads((output / 'summary.json').read_text())
    manifest = json.loads((output / 'frame_manifest.json').read_text())
    status = json.loads((output / 'status.json').read_text())
    count = manifest['frame_count']
    assert status['complete'] and status['course_clip'] is False
    assert summary['complete_course_clip'] is False and summary['run_kind'] == 'smoke'
    assert digest(video) == manifest['source_video_sha256']
    assert digest(output / 'depths.npz') == summary['predictions_sha256']
    assert digest(output / 'frame_manifest.json') == summary['input_manifest_sha256']
    with np.load(output / 'depths.npz', allow_pickle=False) as arrays:
        depths = arrays['depths']
        assert depths.dtype == np.float32
        assert list(depths.shape) == [count, *manifest['decoded_hw']] == summary['depth_shape']
        assert np.isfinite(depths).all()
        np.testing.assert_array_equal(arrays['frame_indices'], np.arange(count))
        assert float(arrays['fps']) == manifest['fps']
    assert float(depths.min()) == summary['depth_min']
    assert float(depths.max()) == summary['depth_max']
    normal = json.loads((output / 'normalization.json').read_text())
    assert normal['min'] == float(depths.min()) and normal['max'] == float(depths.max())
    assert normal['per_frame_normalization'] is False
    cap = cv2.VideoCapture(str(video))
    try:
        assert cap.isOpened() and abs(cap.get(cv2.CAP_PROP_FPS) - manifest['fps']) < .01
        for i, row in enumerate(manifest['frames']):
            ok, bgr = cap.read()
            assert ok and row['source_index_zero_based'] == i
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            assert list(rgb.shape[:2]) == manifest['original_hw']
            assert hashlib.sha256(rgb.tobytes()).hexdigest() == row['source_rgb_sha256']
            if list(rgb.shape[:2]) != manifest['decoded_hw']:
                rgb = cv2.resize(rgb, tuple(manifest['decoded_hw'][::-1]), interpolation=cv2.INTER_LINEAR)
            assert hashlib.sha256(rgb.tobytes()).hexdigest() == row['model_rgb_sha256']
    finally:
        cap.release()
    cap = cv2.VideoCapture(str(output / 'rgb_depth.mp4'))
    encoded_count, fps = 0, cap.get(cv2.CAP_PROP_FPS)
    while cap.read()[0]:
        encoded_count += 1
    cap.release()
    assert encoded_count == count and abs(fps - manifest['fps']) < .01
    return {'run': output.name, 'audit': 'PASS', 'real_frames': count,
            'depth_shape': list(depths.shape), 'finite_float32': True,
            'source_frames_redecoded_and_rgb_hashes_matched': count,
            'encoded_video_frames': encoded_count, 'encoded_video_fps': fps,
            'predictions_sha256': summary['predictions_sha256'],
            'summary_sha256': digest(output / 'summary.json'),
            'scope': 'array/hash/input frame order/shape/color/clip-wide range and video I/O audit; no independent model inference or quality metric'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--input-video', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.output, args.input_video), indent=2))
