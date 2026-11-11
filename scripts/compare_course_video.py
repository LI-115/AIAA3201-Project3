"""Audit both methods, then make synchronized fixed-range qualitative comparisons."""
import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

from audit_course_video import audit
from shared_video_frames import PROTOCOL, load_shared, require, write_json
from vda_assets import digest


def colored(depth, low, high):
    values = np.clip((depth - low) / max(high - low, 1e-8), 0, 1)
    return cv2.applyColorMap((values * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)


def compare(dav2, vda, frames_root, expected_manifest_sha256, output, protocol_path=PROTOCOL):
    import imageio.v2 as imageio
    dav2, vda, output = Path(dav2), Path(vda), Path(output)
    # All inputs and raw results must pass before creating a comparison directory.
    audits = {method: audit(folder, frames_root, expected_manifest_sha256, protocol_path)
              for method, folder in [('dav2', dav2), ('vda', vda)]}
    require(audits['dav2']['method'] == 'dav2' and audits['vda']['method'] == 'vda',
            'Expected DAV2 and VDA runs in that order')
    frames, manifest = load_shared(frames_root, expected_manifest_sha256, protocol_path)
    summaries = {k: json.loads((p / 'summary.json').read_text()) for k, p in [('dav2', dav2), ('vda', vda)]}
    arrays, normal = {}, {}
    for name, folder in [('dav2', dav2), ('vda', vda)]:
        with np.load(folder / 'depths.npz', allow_pickle=False) as values:
            arrays[name] = values['depths'].copy()
        normal[name] = json.loads((folder / 'normalization.json').read_text())
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'status.json', {'complete': False, 'stage': 'qualitative_comparison'})
    write_json(output / 'dav2_audit.json', audits['dav2'])
    write_json(output / 'vda_audit.json', audits['vda'])
    (output / 'input_manifest.json').write_bytes((Path(frames_root) / 'frame_manifest.json').read_bytes())
    write_json(output / 'normalizations.json', normal)
    selected = {0, len(frames) // 2, len(frames) - 1}
    contact_rows, page, rows_per_page = [], 0, 5
    video = output / 'rgb_dav2_vda.mp4'
    try:
        with imageio.get_writer(video, fps=manifest['fps'], codec='libx264', macro_block_size=1,
                                ffmpeg_params=['-crf', '18']) as writer:
            for i, rgb in enumerate(frames):
                panels = [cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)]
                for name in ['dav2', 'vda']:
                    panels.append(colored(arrays[name][i], normal[name]['min'], normal[name]['max']))
                canvas = np.hstack(panels)
                canvas = cv2.copyMakeBorder(canvas, 40, canvas.shape[0] % 2, 0, canvas.shape[1] % 2,
                                           cv2.BORDER_CONSTANT)
                width = rgb.shape[1]
                for x, label in [(0, 'RGB'), (width, 'DAV2-S FP32'), (2 * width, 'VDA-S FP16 autocast')]:
                    cv2.putText(canvas, f'{label} | source {i:03d}', (x + 6, 25),
                                cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1)
                writer.append_data(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
                if i in selected:
                    require(cv2.imwrite(str(output / f'comparison_{i:03d}.png'), canvas), 'Comparison PNG failed')
                # All real frames appear once in compact contact sheets for review.
                reduced = cv2.resize(canvas, (canvas.shape[1] // 2, canvas.shape[0] // 2), interpolation=cv2.INTER_AREA)
                contact_rows.append(reduced)
                if len(contact_rows) == rows_per_page or i == len(frames) - 1:
                    require(cv2.imwrite(str(output / f'contact_{page:02d}.png'), np.vstack(contact_rows)),
                            'Contact sheet write failed')
                    page += 1; contact_rows = []
        capture = cv2.VideoCapture(str(video))
        fps, count = capture.get(cv2.CAP_PROP_FPS), 0
        while capture.read()[0]:
            count += 1
        capture.release()
        require(count == len(frames) and abs(fps - manifest['fps']) < .01, 'Comparison video validation failed')
        # Descriptors for case selection, never a temporal error/quality metric.
        rows = []
        for i in range(len(frames)):
            row = {'source_index': i, 'timestamp_seconds': i / manifest['fps']}
            for method in ['dav2', 'vda']:
                values = arrays[method][i]
                for key, value in [('mean', float(values.mean())),
                                   *[(f'p{q:02d}', float(np.percentile(values, q))) for q in [5, 50, 95]]]:
                    row[f'{method}_{key}'] = value
            rows.append(row)
        with (output / 'frame_descriptors.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        result = {'complete': True, 'stage': 'qualitative_comparison', 'frame_count': count, 'fps': fps,
                  'input_manifest_sha256': expected_manifest_sha256,
                  'same_source_and_prepared_rgb': True,
                  'raw_prediction_sha256': {k: v['predictions_sha256'] for k, v in audits.items()},
                  'run_summary_sha256': {k: digest(p / 'summary.json') for k, p in [('dav2', dav2), ('vda', vda)]},
                  'normalization': 'per-method fixed min/max over full clip; no per-frame normalization or GT alignment',
                  'precisions': {k: s['precision'] for k, s in summaries.items()},
                  'contact_sheets': page, 'all_frames_in_contact_sheets': True,
                  'video_sha256': digest(video), 'script_sha256': digest(__file__),
                  'descriptor_scope': 'raw prediction distribution per frame, descriptive only; motion and differing relative scales confound temporal interpretation',
                  'quality_metrics_computed': False, 'visual_review_completed': False,
                  'limitations': 'no video GT, no optical-flow warping/occlusion masks, no scalar stability ranking; timing/precision/environment differences remain'}
        write_json(output / 'summary.json', result)
        write_json(output / 'status.json', {'complete': True, 'visual_review_completed': False})
        return result
    except Exception as exc:
        write_json(output / 'status.json', {'complete': False, 'error_type': type(exc).__name__, 'error': str(exc)})
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dav2-run', type=Path, required=True)
    parser.add_argument('--vda-run', type=Path, required=True)
    parser.add_argument('--frames-root', type=Path, required=True)
    parser.add_argument('--expected-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    info = compare(args.dav2_run, args.vda_run, args.frames_root, args.expected_manifest_sha256, args.output)
    print(f"COMPARISON_IO_OK: {info['frame_count']} frames; qualitative review still required")
