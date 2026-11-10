"""Prepare and strictly verify pinned VDA assets without changing existing files."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'assets/vda/manifest.json'


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def pinned():
    return json.loads(MANIFEST.read_text())


def verify_file(path, expected, size=None):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Missing or symlink asset: {path.name}')
    if size is not None and path.stat().st_size != size:
        raise ValueError(f'Asset size mismatch: {path.name}')
    if digest(path) != expected:
        raise ValueError(f'Asset SHA256 mismatch: {path.name}')


def verify_source(folder):
    folder = Path(folder)
    if folder.is_symlink():
        raise ValueError('Source directory must not be a symlink')
    expected = pinned()['source']['files_sha256']
    for name, sha in expected.items():
        verify_file(folder / name, sha)
    # Python can import unexpected extra files: reject them, including symlinks.
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob('*.py')
              if '__pycache__' not in p.parts}
    if actual != {n for n in expected if n.endswith('.py')}:
        raise ValueError('Extra or missing Python source files')
    return {'commit': pinned()['source']['commit'], 'verified_files': len(expected)}


def verify_assets(root):
    root = Path(root)
    source = verify_source(root / 'third_party/Video-Depth-Anything')
    checkpoint = pinned()['checkpoint']
    verify_file(root / 'checkpoints' / checkpoint['filename'], checkpoint['sha256'],
                checkpoint['size_bytes'])
    return {'source': source, 'checkpoint_sha256': checkpoint['sha256'],
            'manifest_sha256': digest(MANIFEST)}


def download(url, target, expected, size=None):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() or target.is_symlink():
        verify_file(target, expected, size)
        return
    with tempfile.TemporaryDirectory(prefix='.vda-download-', dir=target.parent) as tmp:
        partial = Path(tmp) / 'asset'
        subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error',
                        '--retry', '2', '--connect-timeout', '30', '--max-time', '600',
                        '--output', str(partial), url], check=True)
        verify_file(partial, expected, size)
        # Hard-link creation refuses to overwrite a concurrently created asset.
        target.hardlink_to(partial)


def extract_source(archive_path, destination):
    source = pinned()['source']
    verify_file(archive_path, source['archive_sha256'])
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    expected = source['files_sha256']
    seen = set()
    prefix = 'Video-Depth-Anything-' + source['commit']
    with tarfile.open(archive_path, 'r:gz') as archive:
        for member in archive.getmembers():
            name = PurePosixPath(member.name)
            if name.is_absolute() or '..' in name.parts or not name.parts or name.parts[0] != prefix:
                raise ValueError('Unexpected archive path')
            if member.isdir():
                continue
            relative = PurePosixPath(*name.parts[1:]).as_posix()
            if not member.isfile() or relative not in expected or relative in seen:
                raise ValueError('Unexpected archive member')
            seen.add(relative)
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as stream, target.open('xb') as output:
                shutil.copyfileobj(stream, output)
    if seen != set(expected):
        raise ValueError('Incomplete source archive')
    verify_source(destination)


def prepare(root):
    root = Path(root).resolve()
    source, checkpoint = pinned()['source'], pinned()['checkpoint']
    destination = root / 'third_party/Video-Depth-Anything'
    if destination.exists() or destination.is_symlink():
        verify_source(destination)
    else:
        archive = root / 'downloads/vda-4f5ae231.tar.gz'
        download(source['archive_url'], archive, source['archive_sha256'])
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.vda-source-', dir=destination.parent) as tmp:
            staged = Path(tmp) / 'source'
            extract_source(archive, staged)
            staged.rename(destination)
    url = ('https://huggingface.co/' + checkpoint['repository'] + '/resolve/' +
           checkpoint['revision'] + '/' + checkpoint['filename'])
    download(url, root / 'checkpoints' / checkpoint['filename'], checkpoint['sha256'],
             checkpoint['size_bytes'])
    return verify_assets(root)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    print(json.dumps(verify_assets(args.root) if args.verify_only else prepare(args.root), indent=2))
