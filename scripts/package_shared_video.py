"""Create a portable shared-input tar without AppleDouble, xattrs or machine owners."""
import argparse
import hashlib
import io
from pathlib import Path, PurePosixPath
import tarfile

from shared_video_frames import PROTOCOL, load_shared, require
from vda_assets import digest


def package(folder, expected_manifest_sha256, output, prefix='shared_video_frames', protocol_path=PROTOCOL):
    folder, output = Path(folder), Path(output)
    require(prefix and len(PurePosixPath(prefix).parts) == 1 and prefix not in {'.', '..'}
            and not PurePosixPath(prefix).is_absolute(), 'Prefix must be one directory name')
    frames, manifest = load_shared(folder, expected_manifest_sha256, protocol_path)
    del frames
    expected = {'frame_manifest.json': expected_manifest_sha256,
                'course_protocol.json': manifest['protocol_sha256'],
                'status.json': digest(folder / 'status.json')}
    expected.update({row['png']: row['png_sha256'] for row in manifest['frames']})
    with tarfile.open(output, mode='x', format=tarfile.USTAR_FORMAT) as archive:
        for name, sha in expected.items():
            data = (folder / name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == sha, 'Input changed while packaging')
            entry = tarfile.TarInfo(prefix + '/' + name)
            entry.size, entry.mode = len(data), 0o644
            # TarInfo defaults to zero timestamp/uid/gid and empty owner names.
            archive.addfile(entry, io.BytesIO(data))
    return {'frame_count': manifest['frame_count'], 'member_count': len(expected),
            'input_manifest_sha256': expected_manifest_sha256, 'archive_sha256': digest(output),
            'prefix': prefix, 'format': 'USTAR, regular files only, no xattrs/AppleDouble/machine owners'}


if __name__ == '__main__':
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frames-root', type=Path, required=True)
    parser.add_argument('--expected-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prefix', default='shared_video_frames')
    args = parser.parse_args()
    print(json.dumps(package(args.frames_root, args.expected_manifest_sha256, args.output, args.prefix), indent=2))
