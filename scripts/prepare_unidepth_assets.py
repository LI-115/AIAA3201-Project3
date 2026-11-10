#!/usr/bin/env python3
"""Restore pinned UniDepth assets without changing the frozen inference scripts."""

import argparse
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile
from urllib.parse import quote

from unidepth_assets import SOURCE_COMMIT, MODEL_COMMIT, sha256, verify_bundle

ROOT = Path(__file__).resolve().parents[1]


def target_path(base, name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"Unsafe manifest path: {name}")
    target = base.joinpath(*relative.parts)
    if not target.resolve().is_relative_to(base.resolve()):
        raise ValueError(f"Manifest target escapes directory: {name}")
    return target


def existing_matches(target, expected):
    if target.is_symlink() and not target.exists():
        raise ValueError(f"Dangling target symlink: {target}")
    if not target.exists():
        return False
    if not target.is_file() or sha256(target) != expected:
        raise ValueError(f"Existing asset differs; inspect without overwriting: {target}")
    return True


def install_verified(source, target, expected):
    if sha256(source) != expected:
        raise ValueError(f"Input asset SHA-256 mismatch: {source}")
    if existing_matches(target, expected):
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".partial", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        shutil.copyfile(source, temporary)
        if sha256(temporary) != expected:
            raise ValueError(f"Copy SHA-256 mismatch: {target}")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def download(url, target):
    subprocess.run([
        "curl", "--fail", "--location", "--http1.1", "--retry", "2",
        "--connect-timeout", "20", "--max-time", "1800", "--output", str(target), url,
    ], check=True)


def prepare(local_project=None):
    source = json.loads((ROOT / "assets/unidepth/source_manifest.json").read_text())
    checkpoint = json.loads((ROOT / "assets/unidepth/checkpoint_manifest.json").read_text())
    if source["commit"] != SOURCE_COMMIT or checkpoint["revision"] != MODEL_COMMIT:
        raise ValueError("Pinned asset manifest revision mismatch")
    source_root = ROOT / "third_party/UniDepth"
    model_root = ROOT / "checkpoints/unidepth-v2-vits14"
    missing_source = [
        name for name, expected in source["files_sha256"].items()
        if not existing_matches(target_path(source_root, name), expected)
    ]
    # Preflight existing destinations before any copies/downloads.
    for name, record in checkpoint["assets"].items():
        existing_matches(target_path(model_root, name), record["sha256"])
    downloads = ROOT / "downloads"
    downloads.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="unidepth-", dir=downloads) as folder:
        temporary = Path(folder)
        if local_project is not None:
            local_project = local_project.resolve(strict=True)
            for name in missing_source:
                install_verified(
                    target_path(local_project / "third_party/UniDepth", name),
                    target_path(source_root, name), source["files_sha256"][name],
                )
        elif missing_source:
            archive = temporary / "source.tar.gz"
            download(f"https://codeload.github.com/lpiccinelli-eth/UniDepth/tar.gz/{SOURCE_COMMIT}", archive)
            # Never extract the archive wholesale; only read manifest-listed regular files.
            with tarfile.open(archive, "r:gz") as bundle:
                members = {}
                for member in bundle.getmembers():
                    parts = PurePosixPath(member.name).parts
                    if len(parts) > 1:
                        members["/".join(parts[1:])] = member
                for name in missing_source:
                    member = members.get(name)
                    if member is None or not member.isfile():
                        raise ValueError(f"Pinned archive missing regular source file: {name}")
                    extracted = bundle.extractfile(member)
                    if extracted is None:
                        raise ValueError(f"Cannot read source file: {name}")
                    content = temporary / "source-file"
                    with extracted, content.open("wb") as stream:
                        shutil.copyfileobj(extracted, stream)
                    install_verified(content, target_path(source_root, name), source["files_sha256"][name])

        for name, record in checkpoint["assets"].items():
            target = target_path(model_root, name)
            if existing_matches(target, record["sha256"]):
                continue
            if local_project is not None:
                model_file = target_path(local_project / "checkpoints/unidepth-v2-vits14", name)
            else:
                model_file = temporary / name
                expected_prefix = f"https://huggingface.co/{checkpoint['model_id']}/resolve/{MODEL_COMMIT}/"
                expected_url = expected_prefix + quote(name) + "?download=true"
                if record["url"] != expected_url:
                    raise ValueError(f"Unexpected pinned model URL: {name}")
                download(expected_url, model_file)
            if model_file.stat().st_size != record["size"]:
                raise ValueError(f"Model asset size mismatch: {name}")
            install_verified(model_file, target, record["sha256"])

    source_root.mkdir(parents=True, exist_ok=True)
    marker = source_root / ".project3_source.json"
    if marker.exists() and json.loads(marker.read_text()) != source:
        raise ValueError("Existing source metadata differs; inspect it before continuing")
    marker.write_text(json.dumps(source, indent=2) + "\n")
    provenance = json.loads((ROOT / "assets/export_provenance.json").read_text())
    files = {}
    for name, record in provenance["code_files"].items():
        if sha256(ROOT / name) != record["sha256"]:
            raise ValueError(f"Frozen baseline code changed: {name}")
        files[name] = record["sha256"]
    for path in [marker, *model_root.iterdir(), ROOT / "requirements-unidepth-runtime.txt",
                 ROOT / "constraints-unidepth-server.txt"]:
        if path.is_file() and path.name in {
            ".project3_source.json", *checkpoint["assets"],
            "requirements-unidepth-runtime.txt", "constraints-unidepth-server.txt",
        }:
            files[path.relative_to(ROOT).as_posix()] = sha256(path)
    manifest = {"purpose": "Prepared pinned assets; not an experiment result",
                "source_commit": SOURCE_COMMIT, "model_revision": MODEL_COMMIT,
                "files_sha256": files}
    (ROOT / ".unidepth_bundle_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    verify_bundle(ROOT, include_data=False)
    print("ASSETS_READY: NYU data, CUDA environment and GPU inference are separate steps.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-project", type=Path, help="Verified existing project to import assets from")
    args = parser.parse_args()
    prepare(args.local_project)
