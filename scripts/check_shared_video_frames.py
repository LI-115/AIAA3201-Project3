"""CPU-only checks of min(N,100), exact persistent RGB, strict rejection and outputs."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import tarfile
import shutil

import cv2
import numpy as np

from shared_video_frames import PROTOCOL, load_shared, prepare, require, selected_count, write_json
from course_video_infer import parse_args, save_visuals
from audit_course_video import audit
from package_shared_video import package
from compare_course_video import compare
from watch_gpu_idle import idle
from vda_assets import digest


def rejects(callback):
    try:
        callback()
    except (ValueError, FileExistsError, SystemExit):
        return
    raise AssertionError('Invalid/ambiguous input accepted')


def fixture(root, count):
    video = root / f'fixture_{count}.avi'
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'MJPG'), 25., (80, 60))
    require(writer.isOpened(), 'Fixture codec unavailable')
    for i in range(count):
        bgr = np.zeros((60, 80, 3), dtype=np.uint8)
        bgr[:] = [i % 200, 10, 220]
        writer.write(bgr)
    writer.release()
    protocol = json.loads(PROTOCOL.read_text())
    protocol['protocol_id'] = 'synthetic-test-fixture-only'
    protocol['source'].update({'sha256': digest(video), 'bytes': video.stat().st_size,
                               'expected_total_frames': count, 'expected_selected_frames': min(count, 100)})
    policy = root / f'fixture_policy_{count}.json'
    write_json(policy, protocol)
    return video, policy


def main():
    assert [selected_count(n) for n in [1, 23, 70, 100, 101, 150]] == [1, 23, 70, 100, 100, 100]
    rejects(lambda: selected_count(0))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for count in [3, 70, 100, 101]:
            video, policy = fixture(root, count)
            output = root / f'shared_{count}'
            m = prepare(video, digest(video), output, max_res=40, protocol_path=policy)
            expected = digest(output / 'frame_manifest.json')
            frames, loaded = load_shared(output, expected, policy)
            assert loaded == m and len(frames) == min(count, 100)
            assert m['source_total_frames'] == count and m['prepared_hw'] == [30, 40]
            assert frames[0, 0, 0, 0] > frames[0, 0, 0, 2]  # Actual RGB, not BGR.
            assert [r['source_index_zero_based'] for r in m['frames']] == list(range(min(count, 100)))
            rejects(lambda: prepare(video, digest(video), output, protocol_path=policy))
            rejects(lambda: load_shared(output, '0' * 64, policy))
            # One-pixel modification must fail file and RGB checks.
            png = output / 'frames/000000.png'
            original = png.read_bytes()
            changed = cv2.imread(str(png)); changed[0, 0, 0] ^= 1
            assert cv2.imwrite(str(png), changed)
            rejects(lambda: load_shared(output, expected, policy))
            png.write_bytes(original)
            extra = output / 'frames/999999.png'; extra.write_bytes(original)
            rejects(lambda: load_shared(output, expected, policy)); extra.unlink()
            png.unlink(); rejects(lambda: load_shared(output, expected, policy)); png.write_bytes(original)
            # Even a newly supplied manifest hash cannot legitimize repeated source indices.
            bad = dict(m); bad['frames'] = [dict(r) for r in m['frames']]
            bad['frames'][1]['source_index_zero_based'] = 0
            write_json(output / 'frame_manifest.json', bad)
            rejects(lambda: load_shared(output, digest(output / 'frame_manifest.json'), policy))
            write_json(output / 'frame_manifest.json', m)
            wrong_policy = json.loads(policy.read_text()); wrong_policy['source']['expected_total_frames'] += 1
            incorrect = root / f'bad_policy_{count}.json'; write_json(incorrect, wrong_policy)
            rejects(lambda: prepare(video, digest(video), root / f'rejected_{count}', protocol_path=incorrect))
            rejects(lambda: prepare(video, '0' * 64, root / f'wrong_hash_{count}', protocol_path=policy))
            if count == 3:
                vis = root / 'synthetic_visual_fixture'; vis.mkdir()
                depths = np.stack([np.full(frames.shape[1:3], i, dtype=np.float32) for i in range(3)])
                save_visuals(frames, depths, 25., vis, 'SYNTHETIC TEST FIXTURE')
                norm = json.loads((vis / 'normalization.json').read_text())
                assert norm['min'] == 0 and norm['max'] == 2 and norm['per_frame_normalization'] is False
                # Synthetic arrays test only the auditor, never recorded as model evidence.
                (vis / 'input_manifest.json').write_bytes((output / 'frame_manifest.json').read_bytes())
                (vis / 'course_protocol.json').write_bytes(policy.read_bytes())
                np.savez_compressed(vis / 'depths.npz', depths=depths, frame_indices=np.arange(3), fps=25.)
                write_json(vis / 'status.json', {'complete': True, 'run_kind': 'course_selected_frames',
                                                'processed_real_frames': 3})
                summary = {'complete': True, 'run_kind': 'course_selected_frames', 'method': 'SYNTHETIC TEST',
                           'input_manifest_sha256': expected, 'protocol_sha256': digest(policy),
                           'frame_count': 3, 'source_total_frames': 3, 'course_frame_count_satisfied': True,
                           'input_rgb_sha256': [r['rgb_sha256'] for r in m['frames']],
                           'source_video_sha256': digest(video), 'predictions_sha256': digest(vis / 'depths.npz'),
                           'raw_depth_shape': list(depths.shape), 'all_finite': True,
                           'depth_min': 0., 'depth_max': 2.}
                write_json(vis / 'summary.json', summary)
                assert audit(vis, output, expected, policy)['audit'] == 'PASS'
                packed = root / 'portable.tar'
                packed_again = root / 'portable_again.tar'
                pack_info = package(output, expected, packed, 'portable', policy)
                package(output, expected, packed_again, 'portable', policy)
                assert digest(packed) == digest(packed_again) == pack_info['archive_sha256']
                with tarfile.open(packed) as archive:
                    members = archive.getmembers()
                    assert len(members) == 6 and all(m.isfile() for m in members)
                    assert all(not m.pax_headers and m.uname == m.gname == '' for m in members)
                    assert all('/._' not in m.name and m.name.startswith('portable/') for m in members)
                rejects(lambda: package(output, expected, root / 'bad.tar', '../escape', policy))
                methods = {}
                for method in ['dav2', 'vda']:
                    folder = root / f'synthetic_{method}'
                    shutil.copytree(vis, folder)
                    synthetic = dict(summary, method=method, precision='synthetic fixture; no model inference')
                    write_json(folder / 'summary.json', synthetic)
                    methods[method] = folder
                compared = compare(methods['dav2'], methods['vda'], output, expected, root / 'pair_fixture', policy)
                assert compared['frame_count'] == 3 and compared['contact_sheets'] == 1
                assert compared['quality_metrics_computed'] is False and compared['visual_review_completed'] is False
                rejects(lambda: compare(methods['vda'], methods['dav2'], output, expected, root / 'swapped', policy))
                depths[0, 0, 0] = np.nan
                np.savez_compressed(vis / 'depths.npz', depths=depths, frame_indices=np.arange(3), fps=25.)
                summary['predictions_sha256'] = digest(vis / 'depths.npz')
                write_json(vis / 'summary.json', summary)
                rejects(lambda: audit(vis, output, expected, policy))
    common = ['--method', 'vda', '--frames-root', 'unused', '--expected-manifest-sha256', '0' * 64]
    with contextlib.redirect_stderr(io.StringIO()):
        rejects(lambda: parse_args(common))  # Missing output; cannot silently run.
    assert parse_args(common + ['--validate-only']).validate_only
    assert parse_args(common + ['--output', 'unused']).warmup_calls == 1
    base = {'utilization_percent': 0, 'memory_used_mib': 478, 'processes': [{'pid': 1, 'memory_mib': 470}]}
    assert idle(base, {1})
    assert not idle(dict(base, utilization_percent=100), {1})
    assert not idle(dict(base, processes=[*base['processes'], {'pid': 2, 'memory_mib': 1000}]), {1})
    assert not idle(dict(base, memory_used_mib=3000), {1})
    # Small real-input evidence is checked in CI without downloading PNGs or models.
    from vda_assets import ROOT
    folder = ROOT / 'results/video-inputs/rollercoaster70'
    real = json.loads((folder / 'frame_manifest.json').read_text())
    prep = json.loads((folder / 'preparation.json').read_text())
    provenance = json.loads((folder / 'archive_provenance.json').read_text())
    assert real['protocol_sha256'] == digest(PROTOCOL)
    assert real['source_total_frames'] == real['frame_count'] == len(real['frames']) == 70
    assert [r['source_index_zero_based'] for r in real['frames']] == list(range(70))
    assert prep['manifest_sha256'] == provenance['frame_manifest_sha256'] == digest(folder / 'frame_manifest.json')
    assert provenance['status_sha256'] == digest(folder / 'input_status.json')
    assert prep['inference_executed'] is False and prep['gpu_entry_exercised'] is False
    assert all(v['preflight'] == 'PASS' and v['inference_executed'] is False
               for v in prep['model_asset_preflights'].values())
    print('SHARED_VIDEO_CONTRACT_OK: short/full/over-100 real sources, exact RGB PNGs, hashes, missing/extra/tampered frames, no duplicated indices, fixed visualization; no model inference')


if __name__ == '__main__':
    main()
