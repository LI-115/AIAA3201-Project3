"""Export lossless source/model RGB only when bytes match an existing run manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import platform

import cv2
import numpy as np

from vda_assets import digest


def export(run_output, video, destination):
    manifest_path = Path(run_output) / 'frame_manifest.json'
    manifest = json.loads(manifest_path.read_text())
    assert digest(video) == manifest['source_video_sha256']
    assert len(manifest['frames']) == manifest['frame_count'] > 0
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    for name in ['source_rgb', 'model_rgb']:
        (destination / name).mkdir()
    cap = cv2.VideoCapture(str(video))
    files = {}
    try:
        assert cap.isOpened() and abs(cap.get(cv2.CAP_PROP_FPS) - manifest['fps']) < .01
        backend = cap.getBackendName()
        for i, row in enumerate(manifest['frames']):
            ok, bgr = cap.read()
            assert ok and row['source_index_zero_based'] == i
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            assert list(rgb.shape[:2]) == manifest['original_hw']
            assert hashlib.sha256(rgb.tobytes()).hexdigest() == row['source_rgb_sha256']
            if list(rgb.shape[:2]) != manifest['decoded_hw']:
                scaled = cv2.resize(rgb, tuple(manifest['decoded_hw'][::-1]), interpolation=cv2.INTER_LINEAR)
            else:
                scaled = rgb
            assert hashlib.sha256(scaled.tobytes()).hexdigest() == row['model_rgb_sha256']
            for name, image in [('source_rgb', rgb), ('model_rgb', scaled)]:
                path = destination / name / f'{i:06d}.png'
                assert cv2.imwrite(str(path), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
                restored = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
                np.testing.assert_array_equal(restored, image)
                files[path.relative_to(destination).as_posix()] = digest(path)
    finally:
        cap.release()
    result = {'complete': True, 'real_frames': manifest['frame_count'],
              'source_video_sha256': manifest['source_video_sha256'],
              'original_manifest_sha256': digest(manifest_path),
              'all_original_source_and_model_byte_hashes_matched': True,
              'decoder_backend': backend, 'opencv': cv2.__version__,
              'platform': platform.platform(), 'files_sha256': files,
              'scope': 'redecoded in original environment and matched original inference hashes; lossless PNGs, no model rerun'}
    (destination / 'export_summary.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-output', type=Path, required=True)
    parser.add_argument('--input-video', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    result = export(args.run_output, args.input_video, args.destination)
    print(f"AUDIT_INPUT_EXPORT_OK: {result['real_frames']} exact source/model PNG pairs")
