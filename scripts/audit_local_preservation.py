"""Read-only inventory of existing local results before any server cleanup.

Hashes files against frozen provenance; never runs models, evaluates GT, deletes
files, or declares the current remote copy backed up without a remote inventory.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit(legacy, data, splits):
    roots = {'legacy_outputs': legacy / 'outputs', 'course_outputs': ROOT / 'outputs',
             'legacy_reports': legacy / 'reports', 'repository': ROOT,
             'nyu_data': data.parent, 'nyu_splits': splits.parent}
    records, checks, skipped = {}, [], []

    def inspect(label, relative, expected=None):
        key = f'{label}/{relative}'
        path = roots[label] / relative
        if key not in records:
            before = path.stat()
            value = hashlib.sha256()
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
                    value.update(chunk)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                raise RuntimeError(f'File changed during read: {key}')
            records[key] = {'bytes': after.st_size, 'sha256': value.hexdigest()}
        if expected is not None:
            if records[key]['sha256'] != expected:
                raise ValueError(f'Frozen hash mismatch: {key}')
            checks.append({'file': key, 'expected_sha256': expected, 'match': True})

    for label in ['legacy_outputs', 'course_outputs', 'legacy_reports']:
        if not roots[label].is_dir():
            raise FileNotFoundError(f'Missing local root: {label}')
        for path in sorted(roots[label].rglob('*')):
            relative = path.relative_to(roots[label]).as_posix()
            if path.is_symlink():
                skipped.append(f'{label}/{relative}')
            elif path.is_file() and path.name != '.DS_Store':
                inspect(label, relative)

    baseline = json.loads((ROOT / 'results/part2a-nyu/completed_baseline.json').read_text())
    for run in baseline['runs'].values():
        relative = Path(run['path']).relative_to('outputs')
        for name, expected in run['files_sha256'].items():
            inspect('legacy_outputs', (relative / name).as_posix(), expected)

    for method, part in [('dav2', 'part1b-framewise'), ('vda', 'part2b-video')]:
        provenance = json.loads((ROOT / f'results/{part}/formal70_20261112/archive_provenance.json').read_text())
        for item in provenance['files'].values():
            relative = Path(item['source']).relative_to('outputs').as_posix()
            inspect('course_outputs', relative, item['source_sha256'])
        summary = json.loads((ROOT / f'outputs/course_{method}_70_20261112/summary.json').read_text())
        inspect('course_outputs', f'course_{method}_70_20261112/depths.npz', summary['predictions_sha256'])

    shared = 'course_shared_rollercoaster70_20261111'
    inspect('course_outputs', f'{shared}/frame_manifest.json',
            '7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300')
    manifest = json.loads((ROOT / f'outputs/{shared}/frame_manifest.json').read_text())
    if len(manifest['frames']) != 70:
        raise ValueError('Expected all 70 shared PNGs')
    for frame in manifest['frames']:
        inspect('course_outputs', f"{shared}/{frame['png']}", frame['png_sha256'])
    comparison = json.loads((ROOT / 'results/video-comparison70/summary.json').read_text())
    inspect('course_outputs', 'course_video_comparison_20261112/rgb_dav2_vda.mp4', comparison['video_sha256'])
    review = json.loads((ROOT / 'results/video-comparison70/static_review.json').read_text())
    for group in ['source_contact_sha256', 'source_full_size_sha256']:
        for name, expected in review[group].items():
            inspect('course_outputs', f'course_video_comparison_20261112/{name}', expected)

    frozen = baseline['frozen_model_and_protocol']
    inspect('nyu_data', data.name, frozen['data_sha256'])
    inspect('nyu_splits', splits.name, frozen['splits_sha256'])
    inspect('repository', 'checkpoints/unidepth-v2-vits14/model.safetensors', frozen['checkpoint_sha256'])
    dav2 = json.loads((ROOT / 'assets/framewise_checkpoint.json').read_text())
    vda = json.loads((ROOT / 'assets/vda/manifest.json').read_text())
    inspect('repository', 'checkpoints/depth_anything_v2_vits.pth', dav2['sha256'])
    inspect('repository', f"checkpoints/{vda['checkpoint']['filename']}", vda['checkpoint']['sha256'])
    stereo = sorted((legacy / 'outputs/stereo_baseline_v1').glob('*/predictions.npz'))
    if len(stereo) != 15:
        raise ValueError('Missing one or more of the 15 stereo prediction files')
    totals = {label: sum(v['bytes'] for k, v in records.items() if k.startswith(label + '/')) for label in roots}
    return {'audit': 'PASS', 'created_utc': datetime.now(timezone.utc).isoformat(),
            'scope': 'existing local files, frozen-byte matches and stereo file count; no GT evaluation, remote inventory, copy or deletion',
            'remote_inventory_verified': False, 'new_remote_backup_created': False,
            'file_count': len(records), 'bytes_by_logical_root': totals,
            'frozen_hash_checks': checks, 'stereo_prediction_files': len(stereo),
            'symlinks_not_traversed_by_inventory': skipped, 'files': records}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--legacy-root', type=Path, required=True)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--splits', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Use a new output file; preserve previous inventories')
    result = audit(args.legacy_root, args.data, args.splits)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(f"LOCAL_PRESERVATION_OK: {result['file_count']} files; {len(result['frozen_hash_checks'])} frozen hash matches; remote inventory still required")
