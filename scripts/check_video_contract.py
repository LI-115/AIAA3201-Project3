"""CPU contract checks: source integrity, real-frame accounting, VDA smoke isolation."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile

import cv2
import numpy as np

from vda_assets import ROOT, digest, pinned, verify_file
from vda_smoke import parse_args
from video_inputs import read_input, window_plan


def rejects(callback):
    try:
        callback()
    except (ValueError, SystemExit):
        return
    raise AssertionError('Invalid input unexpectedly accepted')


def main():
    for count, windows, padding in [(1, 1, 31), (22, 1, 10), (23, 2, 31),
                                     (32, 2, 22), (100, 5, 20)]:
        plan = window_plan(count)
        assert plan['window_count'] == windows and plan['tail_padding_frames'] == padding
        assert plan['real_source_frames'] == plan['output_frames'] == count
        assert all(len(w['source_indices_after_keyframe_reuse']) == 32 for w in plan['windows'])
        assert all(0 <= i < count for w in plan['windows'] for i in w['source_indices_after_keyframe_reuse'])
    plan = window_plan(100)
    first, second = [w['source_indices_after_keyframe_reuse'] for w in plan['windows'][:2]]
    assert second[:10] == [first[i] for i in pinned()['temporal']['keyframes']]
    assert second[10:] == list(range(32, 54))
    rejects(lambda: window_plan(0))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / 'fixture.avi'
        writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*'MJPG'), 25., (80, 60))
        assert writer.isOpened()
        for value in [20, 80, 140, 200]:
            image = np.zeros((60, 80, 3), dtype=np.uint8)
            image[:] = [value, 10, 220]  # Non-grey BGR catches a missed RGB conversion.
            writer.write(image)
        writer.release()
        expected = digest(source)
        frames, fps, manifest = read_input(source, expected, 3, 40)
        assert frames.shape == (3, 30, 40, 3) and fps == 25.
        assert frames[0, 0, 0, 0] > frames[0, 0, 0, 2]  # red > blue after BGR->RGB
        assert manifest['original_hw'] == [60, 80]
        assert [r['source_index_zero_based'] for r in manifest['frames']] == [0, 1, 2]
        for index, row in enumerate(manifest['frames']):
            assert row['model_rgb_sha256'] == hashlib.sha256(frames[index].tobytes()).hexdigest()
        rejects(lambda: read_input(source, '0' * 64, 3, 40))
        rejects(lambda: read_input(source, expected, 100, 40))
        rejects(lambda: read_input(source, 'bad hash', 3, 40))
        verify_file(source, expected, source.stat().st_size)
        rejects(lambda: verify_file(source, expected, 1))
        rejects(lambda: verify_file(source, '0' * 64))
        link = root / 'link.avi'
        link.symlink_to(source)
        rejects(lambda: verify_file(link, expected))
    common = ['--input-video', 'fixture.avi', '--expected-input-sha256', '0' * 64,
              '--output', 'unused']
    assert parse_args(common).frames == 1
    with contextlib.redirect_stderr(io.StringIO()):
        rejects(lambda: parse_args(common + ['--frames', '100']))
        rejects(lambda: parse_args(common + ['--device', 'cpu']))
    assert parse_args(common + ['--device', 'cpu', '--fp32']).fp32
    # Recheck the committed small evidence without downloading weights/raw arrays.
    archived = ROOT / 'results/part2b-video'
    provenance = json.loads((archived / 'archive_provenance.json').read_text())
    for name, record in provenance['files'].items():
        path = (ROOT / name).resolve()
        assert path.is_relative_to(archived.resolve())
        verify_file(path, record['sha256'])
    for count in [1, 23]:
        folder = archived / f'cpu{count}'
        summary = json.loads((folder / 'summary.json').read_text())
        audit = json.loads((folder / 'audit.json').read_text())
        assert summary['frame_count'] == audit['real_frames'] == count
        assert summary['complete_course_clip'] is False and audit['audit'] == 'PASS'
        assert audit['summary_sha256'] == digest(folder / 'summary.json')
        assert summary['input_manifest_sha256'] == digest(folder / 'frame_manifest.json')
        assert summary['assets']['manifest_sha256'] == digest(ROOT / 'assets/vda/manifest.json')
        assert summary['assets']['checkpoint_sha256'] == pinned()['checkpoint']['sha256']
        assert summary['temporal_plan'] == window_plan(count)
    print('VIDEO_CONTRACT_OK: strict video/asset hashes, short-input rejection, RGB/order/FPS, '
          'official padding/keyframe accounting, no course-complete smoke mode, archived smoke evidence')


if __name__ == '__main__':
    main()
