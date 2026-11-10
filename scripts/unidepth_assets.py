"""Identify the pinned UniDepth assets and uploaded NYU inputs."""

import argparse
import hashlib
import json
from pathlib import Path

SOURCE_COMMIT = '8d8cfe4c7ee15297099983607febf0d4f32eb3d6'
MODEL_COMMIT = '038c238f06c87b6c2f5b3749fd51fbf442b1f218'
NYU_SHA256 = '2d724b0c0ab358aa1ce5df855e5bd14a2279ab7202efe22f32a30d612dcb86aa'
SPLITS_SHA256 = '6e081404491a8bfba2f066beaa9713ef6046f9007aa5f799f2a350506a580cee'
CHECKPOINT_SHA256 = '93705cb3295dd7476b44911b8a55f5215bf74e8d5eccd27cecdb1b338270a648'
CONFIG_SHA256 = 'ecc1f898690debe387d10329cca5d9d66a0a447ce83c3a2a7ae3673c7ce43cfe'


def sha256(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def verify_source(root):
    source = Path(root)/'third_party/UniDepth'
    metadata = json.loads((source/'.project3_source.json').read_text())
    if metadata['commit'] != SOURCE_COMMIT:
        raise ValueError('UniDepth source revision mismatch')
    for name, expected in metadata['files_sha256'].items():
        if sha256(source/name) != expected:
            raise ValueError(f'UniDepth source changed: {name}')
    expected_python = {name for name in metadata['files_sha256'] if name.endswith('.py')}
    actual_python = {str(path.relative_to(source)) for path in source.rglob('*.py')}
    if actual_python != expected_python:
        raise ValueError('Extra or missing UniDepth Python files')
    return metadata


def verify_bundle(root, include_data=True):
    root = Path(root)
    manifest = json.loads((root/'.unidepth_bundle_manifest.json').read_text())
    for name, expected in manifest['files_sha256'].items():
        if sha256(root/name) != expected:
            raise ValueError(f'UniDepth bundle file mismatch: {name}')
    verify_source(root)
    if sha256(root/'checkpoints/unidepth-v2-vits14/model.safetensors') != CHECKPOINT_SHA256:
        raise ValueError('UniDepth official checkpoint mismatch')
    if include_data:
        for name, expected in [('nyu_depth_v2_labeled_redownload.mat', NYU_SHA256),
                               ('splits.mat', SPLITS_SHA256)]:
            if sha256(root/'data/nyu'/name) != expected:
                raise ValueError(f'Uploaded NYU file mismatch: {name}')
    print(f'UNIDEPTH_ASSETS_OK: {len(manifest["files_sha256"])} bundle files verified; '
          f'uploaded NYU checked={include_data}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--skip-data', action='store_true')
    args = parser.parse_args()
    verify_bundle(args.root, include_data=not args.skip_data)
