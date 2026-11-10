"""Explicit hashed real-frame inputs and an audit of VDA's official padding."""
import hashlib
from pathlib import Path
import re

import cv2
import numpy as np

from vda_assets import digest, pinned


def window_plan(count):
    if count < 1:
        raise ValueError('At least one real source frame required')
    temporal = pinned()['temporal']
    length, step, overlap = temporal['infer_len'], temporal['step'], temporal['overlap']
    padding = (step - count % step) % step + overlap
    indices = list(range(count)) + [count - 1] * padding
    windows, previous = [], None
    for start in range(0, count, step):
        current = indices[start:start + length]
        if previous is not None:
            current[:overlap] = [previous[k] for k in temporal['keyframes']]
        windows.append({'start': start, 'source_indices_after_keyframe_reuse': current})
        previous = current
    return {**temporal, 'real_source_frames': count, 'tail_padding_frames': padding,
            'window_count': len(windows), 'model_frame_evaluations': len(windows) * length,
            'output_frames': count, 'windows': windows,
            'note': 'Official tail padding/keyframe reuse; never additional real source frames'}


def read_input(video, expected_sha256, count, max_res):
    video = Path(video)
    if not re.fullmatch('[0-9a-f]{64}', expected_sha256):
        raise ValueError('Expected source SHA256 must be 64 lowercase hex characters')
    if count < 1 or max_res < 14:
        raise ValueError('Invalid count or maximum resolution')
    actual = digest(video)
    if actual != expected_sha256:
        raise ValueError('Source video SHA256 mismatch; no frames accepted')
    capture = cv2.VideoCapture(str(video))
    frames, records, original = [], [], None
    try:
        if not capture.isOpened():
            raise ValueError('Cannot decode source video')
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        if not np.isfinite(fps) or fps <= 0:
            raise ValueError('Invalid source FPS')
        for index in range(count):
            ok, bgr = capture.read()
            if not ok:
                raise ValueError(f'Short input: ended at {index}, requested {count} real frames')
            h, w = bgr.shape[:2]
            if original is None:
                original = [h, w]
            if original != [h, w]:
                raise ValueError('Source dimensions changed')
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            source_hash = hashlib.sha256(rgb.tobytes()).hexdigest()
            if max(h, w) > max_res:
                scale = max_res / max(h, w)
                width, height = round(w * scale), round(h * scale)
                width += width % 2
                height += height % 2
                rgb = cv2.resize(rgb, (width, height), interpolation=cv2.INTER_LINEAR)
            frames.append(rgb)
            records.append({'source_index_zero_based': index,
                            'nominal_timestamp_seconds': index / fps,
                            'source_rgb_sha256': source_hash,
                            'model_rgb_sha256': hashlib.sha256(rgb.tobytes()).hexdigest()})
    finally:
        capture.release()
    return np.stack(frames), fps, {
        'source_video': video.name, 'source_video_sha256': actual, 'frame_count': count,
        'original_hw': original, 'decoded_hw': list(frames[0].shape[:2]), 'fps': fps,
        'decoder': 'OpenCV', 'opencv_version': cv2.__version__,
        'color_order': 'RGB uint8, C-contiguous byte hashes', 'max_res': max_res,
        'resize': 'INTER_LINEAR; round dimensions and ensure even, matching DAV2 wrapper',
        'sampling': 'first N consecutive real frames, no resampling', 'frames': records}
