"""Install and identify the pinned official source without requiring a Git clone."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile

COMMIT = 'a561b849ebae10a6f5ef49e26c83cbbcd36c71bf'
ARCHIVE_NAME = 'depth-anything-v2-a561b849.tar.gz'
ARCHIVE_SHA256 = 'b2669539dd6d9d1bfe1b28ee50989525c1c13d44226d59d7574a618b4fe2f798'
ARCHIVE_URL = f'https://codeload.github.com/DepthAnything/Depth-Anything-V2/tar.gz/{COMMIT}'
MARKER = '.project3_source.json'


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def describe_source(repo):
    repo = Path(repo)
    if (repo/'.git').exists():
        revision = subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
        dirty = subprocess.check_output(['git','-C',str(repo),'status','--porcelain'],text=True).strip()
        if revision != COMMIT or dirty:
            raise ValueError('Existing checkout is modified or uses a different commit; inspect before using it')
        return {'commit':revision,'installation':'git checkout','verified_clean':True}
    metadata = json.loads((repo/MARKER).read_text())
    if metadata.get('commit') != COMMIT or metadata.get('archive_sha256') != ARCHIVE_SHA256:
        raise ValueError('Source metadata does not match the pinned official archive')
    for name, expected in metadata['files_sha256'].items():
        path = repo/name
        if path.is_symlink() or not path.is_file() or digest(path) != expected:
            raise ValueError(f'Pinned source changed or missing: {name}')
    actual = {str(p.relative_to(repo)) for p in repo.rglob('*')
              if p.is_file() and p.suffix == '.py' and '__pycache__' not in p.parts}
    expected = {name for name in metadata['files_sha256'] if name.endswith('.py')}
    if actual != expected:
        raise ValueError('Extra or missing Python files in official source')
    return {'commit':COMMIT,'installation':'official GitHub source archive',
            'archive_sha256':ARCHIVE_SHA256,'verified_source_files':len(metadata['files_sha256'])}


def extract_source(archive_path, destination):
    """Validate paths and copy regular files; never execute or extract archive links."""
    destination = Path(destination)
    hashes = {}
    prefix = 'Depth-Anything-V2-' + COMMIT
    with tarfile.open(archive_path,'r:gz') as archive:
        for member in archive.getmembers():
            relative = PurePosixPath(member.name)
            if relative.is_absolute() or '..' in relative.parts or not relative.parts or relative.parts[0] != prefix:
                raise ValueError('Unexpected archive path')
            if member.isdir():
                continue
            if not member.isfile() or len(relative.parts) < 2:
                raise ValueError('Unexpected archive entry type')
            target = destination.joinpath(*relative.parts[1:])
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(member) as source, target.open('wb') as output:
                shutil.copyfileobj(source,output)
            hashes[str(target.relative_to(destination))] = digest(target)
    for name in ['depth_anything_v2/dpt.py','LICENSE','README.md']:
        if name not in hashes:
            raise ValueError(f'Missing required official file: {name}')
    (destination/MARKER).write_text(json.dumps({'commit':COMMIT,'archive_sha256':ARCHIVE_SHA256,
                                              'source_url':ARCHIVE_URL,'files_sha256':hashes},indent=2)+'\n')


def prepare(root):
    root = Path(root)
    parent = root/'third_party'
    parent.mkdir(parents=True,exist_ok=True)
    repo = parent/'Depth-Anything-V2'
    incomplete = False
    if repo.exists():
        if (repo/MARKER).is_file():
            print(json.dumps(describe_source(repo),indent=2))
            return
        if (repo/'.git').exists():
            probe = subprocess.run(['git','-C',str(repo),'rev-parse','--verify','HEAD'],
                                   capture_output=True,text=True)
            if probe.returncode == 0:
                print(json.dumps(describe_source(repo),indent=2))
                return
            incomplete = True
        elif not any(repo.iterdir()):
            incomplete = True
        else:
            raise ValueError(f'Unrecognized nonempty source directory; inspect before replacement: {repo}')
    archives = root/'downloads'
    archives.mkdir(exist_ok=True)
    source = archives/ARCHIVE_NAME
    if not source.is_file():
        partial = source.with_suffix('.gz.partial')
        # Explicit retries cover interrupted TLS transfers on older curl versions too.
        for attempt in range(1,4):
            result = subprocess.run(['curl','--fail','--location','--http1.1','--connect-timeout','30',
                                     '--max-time','600','--output',str(partial),ARCHIVE_URL])
            if result.returncode == 0 and digest(partial) == ARCHIVE_SHA256:
                partial.replace(source)
                break
            print(f'Source download attempt {attempt}/3 failed',flush=True)
        else:
            raise RuntimeError('Source download failed; upload the prepared archive from the Mac')
    if digest(source) != ARCHIVE_SHA256:
        raise ValueError('Official source archive checksum mismatch')
    with tempfile.TemporaryDirectory(prefix='.dav2-install-',dir=parent) as temporary:
        staged = Path(temporary)/'source'
        staged.mkdir()
        extract_source(source,staged)
        describe_source(staged)
        if incomplete:
            suffix = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            backup = parent/f'Depth-Anything-V2.incomplete-{suffix}'
            repo.rename(backup)
            print('Preserved incomplete checkout:',backup,flush=True)
        staged.rename(repo)
    print('SOURCE_OK:',json.dumps(describe_source(repo)),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    prepare(parser.parse_args().root)
