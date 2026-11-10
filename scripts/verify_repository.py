#!/usr/bin/env python3
"""Check portable docs, frozen provenance and compact result consistency (no GPU/data)."""

import csv
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
HEAVY_ROOTS = {"data", "checkpoints", "third_party", "envs", "outputs", "logs", "downloads", ".venv"}
HEAVY_SUFFIXES = {".npy", ".npz", ".mat", ".h5", ".pth", ".safetensors", ".zip", ".gz"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(name):
    return json.loads((ROOT / name).read_text())


def candidate_files():
    result = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                            cwd=ROOT, capture_output=True, check=True)
    return sorted({ROOT / name for name in result.stdout.decode().split("\0") if name})


def check_files_and_links(paths):
    links = 0
    for path in paths:
        relative = path.relative_to(ROOT)
        require(relative.parts[0] not in HEAVY_ROOTS, f"Runtime directory entered Git: {relative}")
        require(relative.name not in {"LOCAL_CONTEXT.md", ".env", ".unidepth_bundle_manifest.json"}
                and not relative.name.startswith(".env."), f"Local context entered Git: {relative}")
        require(path.suffix not in HEAVY_SUFFIXES, f"Heavy asset entered Git: {relative}")
        require(path.is_file() and not path.is_symlink(), f"Unsupported candidate file: {relative}")
        require(path.stat().st_size <= 10 * 1024**2, f"Oversized candidate file: {relative}")
        if path.suffix not in {".md", ".json", ".py", ".sh", ".yml", ".yaml", ".txt", ".csv"}:
            continue
        content = path.read_text()
        require(not re.search(r"/(?:Users|data/disk\d+|home)/[\w.-]+/", content),
                f"Machine-specific absolute path: {relative}")
        require(not re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}:\d{2,5}\b", content),
                f"Server endpoint in candidate text: {relative}")
        require(not re.search(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|-----BEGIN [A-Z ]*PRIVATE KEY-----", content),
                f"Credential-like text: {relative}")
        if path.suffix != ".md":
            continue
        prose = re.sub(r"^\s*(`{3,}|~{3,}).*?^\s*\1\s*$", "", content, flags=re.M | re.S)
        for match in re.finditer(r"!?\[[^\]\n]*\]\((<[^>]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\)", prose):
            target = match.group(1).strip("<>")
            if target.startswith("#") or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target):
                continue
            resolved = (path.parent / unquote(target.split("#", 1)[0])).resolve()
            require(resolved.is_relative_to(ROOT) and resolved.exists(),
                    f"Broken/absolute Markdown link in {relative}: {target}")
            links += 1
    return links


def check_provenance():
    provenance = read_json("assets/export_provenance.json")
    for name, record in provenance["code_files"].items():
        require(digest(ROOT / name) == record["sha256"], f"Frozen baseline script changed: {name}")
    for name, record in provenance["evidence_files"].items():
        require(digest(ROOT / name) == record["repository_sha256"], f"Archived evidence changed: {name}")
    return len(provenance["code_files"]), len(provenance["evidence_files"])


def near(actual, expected, label, tolerance=1e-12):
    require(math.isfinite(actual) and abs(actual - expected) <= tolerance, f"Metric mismatch: {label}")


def read_rows(name):
    with (ROOT / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_results():
    stereo = read_json("results/part1a-stereo/summary.json")
    rows = read_rows("results/part1a-stereo/metrics.csv")
    require(len(rows) == stereo["scene_count"] == 15, "Stereo scene count differs")
    require(len({row["scene"] for row in rows}) == 15, "Duplicate stereo scene")
    for column, key in [("mae_px", "scene_equal_mean_mae_px"),
                        ("valid_fraction", "scene_equal_mean_valid_fraction"),
                        ("matcher_seconds_mean", "scene_equal_mean_matcher_seconds")]:
        near(sum(float(r[column]) for r in rows) / 15, stereo[key], key)
    for split, count in [("dev795", 795), ("test654", 654)]:
        base = f"results/part2a-nyu/{split}"
        summary = read_json(base + "/summary.json")
        rows = read_rows(base + "/per_image_metrics.csv")
        require(len(rows) == summary["sample_count"] == count and summary["complete"], f"Count/status: {split}")
        indices = [int(r["index_matlab_one_based"]) for r in rows]
        require(indices == summary["indices_matlab_one_based"] and len(set(indices)) == count,
                f"NYU indices differ: {split}")
        require([int(r["position"]) for r in rows] == list(range(count)), f"NYU order differs: {split}")
        for r in rows:
            require(int(r["index_zero_based"]) == int(r["index_matlab_one_based"]) - 1,
                    f"NYU indexing mismatch: {split}")
        for metric in ["abs_rel", "rmse_m", "delta1"]:
            near(sum(float(r[metric]) for r in rows) / count, summary["metrics"][metric], f"{split}/{metric}")
        for field, script in [("script_sha256", "unidepth_nyu_eval.py"),
                              ("protocol_script_sha256", "nyu_protocol.py")]:
            require(summary[field] == digest(ROOT / "scripts" / script), f"NYU script differs: {split}")
        require(summary["protocol"]["crop_python"] == [45, 471, 41, 601]
                and summary["protocol"]["scale_alignment"] is False, f"NYU protocol differs: {split}")
    development = set(read_json("results/part2a-nyu/dev795/summary.json")["indices_matlab_one_based"])
    test = set(read_json("results/part2a-nyu/test654/summary.json")["indices_matlab_one_based"])
    require(not development & test and development | test == set(range(1, 1450)), "NYU split coverage differs")


if __name__ == "__main__":
    paths = candidate_files()
    links = check_files_and_links(paths)
    code, evidence = check_provenance()
    check_results()
    print(f"REPOSITORY_OK: {len(paths)} files, {links} local links, {code} frozen scripts, "
          f"{evidence} evidence hashes; stereo and NYU compact tables consistent.")
    print("Scope: archived evidence consistency only; no full datasets, predictions or GPU inference were read.")
