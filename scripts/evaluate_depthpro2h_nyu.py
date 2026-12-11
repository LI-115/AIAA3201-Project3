#!/usr/bin/env python3
"""Export Depth Pro 2 H+ depth and pair its NYU test654 scores with archived MoGe-3."""

import argparse
import csv
from importlib.metadata import version
from itertools import combinations
import json
import math
from pathlib import Path
import sys
from time import perf_counter

import h5py
import numpy as np

from analyze_moge3_fit_characteristics import read_string
from moge3_fit_scores import summarize_depth, write_record
from moge3_nyu_smoke import verify_digest
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

SOURCE = "aa389cbb0b74341664ed663a0966c859905cd6c0"
WEIGHTS = "cfc532336019abd2128b04be2c2967175522e46de69222ef72b87c6675ee3b17"
CONFIG = "8714dd43218f8f850e19334ca80494bef619d2abecead783c854e045f27cc8b6"
FOCAL = "8f567d1c97ff916137288668f6bd306ce2094da2e2b852b0e4539dbb139c8c86"
MOGE_CSV = "c8e648c4cab2d2bd18b59b5c17721324209efde978280f2239b923123be97615"
SMOKE_ID = 497
METHODS = ("depthpro2_hplus", "original", "single_scale")
METRICS = ("abs_rel", "nonboundary_abs_rel", "boundary_abs_rel", "rmse_m", "delta1")
DRAWS = 2000
SEED = 20261210


def official_inputs(args, split):
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.splits, SPLITS_SHA256)
    return (load_split(args.splits, split) + 1).tolist()


def save_prediction(directory, image_id, depth, focal, elapsed, peak):
    path = directory / f"nyu_{image_id:04d}.npy"
    partial = path.with_suffix(".partial")
    with partial.open("wb") as stream:
        np.save(stream, depth, allow_pickle=False)
    partial.replace(path)
    finite = np.isfinite(depth)
    record = dict(image_id=image_id, depth_sha256=sha256(path), focal_px=focal,
                  raw_depth_shape=list(depth.shape), raw_depth_dtype=str(depth.dtype),
                  nonfinite=int(depth.size - finite.sum()), nonpositive=int((depth[finite] <= 0).sum()),
                  minimum_finite_m=float(depth[finite].min()) if finite.any() else None,
                  maximum_finite_m=float(depth[finite].max()) if finite.any() else None,
                  synchronized_ms=elapsed * 1000, peak_allocated_bytes=peak)
    write_record(path.with_suffix(".json"), record)
    return record


def export(args):
    import torch
    from safetensors.torch import load_file

    split = "dev" if args.mode == "smoke" else "test"
    eligible = official_inputs(args, split)
    if args.mode == "smoke" and SMOKE_ID not in eligible:
        raise ValueError("Registered smoke image is not in the development split")
    ids = [SMOKE_ID] if args.mode == "smoke" else eligible
    verify_digest(args.weights / "model.safetensors", WEIGHTS)
    verify_digest(args.focal, FOCAL)
    verify_digest(args.weights / "config.json", CONFIG)
    source_files = sorted((args.source / "src" / "depth_pro_2").rglob("*.py"))
    if not source_files:
        raise ValueError("Pinned Apple source is missing")
    sys.path.insert(0, str(args.source / "src"))
    from depth_pro_2.model import DepthPro2, to_normalized_tensor
    from depth_pro_2.network.fov import FOVEstimator

    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("CUDA with BF16 support is required for the official setting")
    device = torch.device("cuda:0")
    identity = dict(
        source=SOURCE, source_file_hashes={str(p.relative_to(args.source)): sha256(p) for p in source_files},
        depth_weights=WEIGHTS, focal_weights=FOCAL, config=CONFIG,
        runner=sha256(__file__), data=NYU_SHA256, splits=SPLITS_SHA256,
        inference="DepthPro2.infer single 480x640 RGB, estimated focal length, BF16 autocast",
        gpu=torch.cuda.get_device_name(device), cuda=torch.version.cuda,
        packages={name: version(name) for name in ("torch", "timm", "huggingface-hub", "safetensors")},
    )
    if args.mode == "test-export":
        smoke = json.loads(args.smoke.read_text())
        if (smoke["identity"] != identity or smoke["ids"] != [SMOKE_ID]
                or not smoke.get("smoke_passed")):
            raise ValueError("Identical configuration must pass the registered smoke first")
    args.output.mkdir(parents=True, exist_ok=True)
    provenance = args.output / "provenance.json"
    manifest = dict(identity=identity, ids=ids)
    if provenance.exists():
        if json.loads(provenance.read_text()) != manifest:
            raise ValueError("Output belongs to a different run")
    elif any(args.output.iterdir()):
        raise ValueError("Output directory contains unregistered files")
    else:
        write_record(provenance, manifest)

    model = DepthPro2.from_pretrained(str(args.weights), precision=torch.bfloat16)
    model.fov = FOVEstimator(torch.bfloat16)
    model.fov.load_state_dict(load_file(args.focal), strict=True)
    model = model.to(device).eval()
    records = []
    with h5py.File(args.data, "r") as data:
        for count, image_id in enumerate(ids, 1):
            item = args.output / f"nyu_{image_id:04d}.json"
            if item.exists():
                record = json.loads(item.read_text())
                verify_digest(item.with_suffix(".npy"), record["depth_sha256"])
                if record["image_id"] != image_id:
                    raise ValueError(f"Cached frame ID mismatch for {image_id}")
            else:
                rgb = np.asarray(data["images"][image_id - 1]).transpose(2, 1, 0)
                if rgb.shape != (480, 640, 3) or rgb.dtype != np.uint8:
                    raise ValueError(f"Invalid RGB image {image_id}")
                torch.cuda.synchronize()
                torch.cuda.reset_peak_memory_stats(device)
                start = perf_counter()
                result = model.infer(to_normalized_tensor(rgb, device), f_px=None)
                depth = result["depth"].detach().float().cpu().numpy()
                focal = float(result["focallength_px"].item())
                torch.cuda.synchronize()
                if depth.shape != (480, 640) or not math.isfinite(focal) or focal <= 0:
                    raise ValueError(f"Invalid shape or estimated focal length for {image_id}")
                record = save_prediction(args.output, image_id, depth, focal, perf_counter() - start,
                                         torch.cuda.max_memory_allocated(device))
            records.append(record)
            if record["nonfinite"]:
                print(f"ID {image_id}: {record['nonfinite']} non-finite pixels", flush=True)
            if count == len(ids) or count % 20 == 0:
                print(f"Exported {count}/{len(ids)} (latest ID {image_id})", flush=True)
        if args.mode == "smoke":
            depth = np.load(args.output / f"nyu_{SMOKE_ID:04d}.npy", allow_pickle=False)
            record = records[0]
            passed = not (record["nonfinite"] or record["nonpositive"])
            if passed:
                manifest["metrics"] = summarize_depth(depth, np.asarray(data["depths"][SMOKE_ID - 1]).T)
            manifest.update(smoke_passed=passed, prediction=record)
            write_record(args.output / "completed.json", manifest)
            print(json.dumps(manifest["prediction"], indent=2))
            if not passed:
                raise ValueError("Development depth did not pass the finite positive metric output check")
        else:
            manifest["invalid_images"] = {r["image_id"]: r["nonfinite"] for r in records if r["nonfinite"]}
            write_record(args.output / "completed.json", manifest)


def paired_stats(values, groups):
    sizes = np.bincount(groups)
    draws = np.random.default_rng(SEED).integers(0, len(sizes), (DRAWS, len(sizes)))
    resampled_sizes = sizes[draws].sum(axis=1)
    comparisons = {}
    for first, second in combinations(METHODS, 2):
        pair = {}
        for metric in METRICS:
            delta = values[second][metric] - values[first][metric]
            sums = np.bincount(groups, weights=delta)
            samples = sums[draws].sum(axis=1) / resampled_sizes
            pair[metric] = dict(mean_second_minus_first=float(delta.mean()),
                                interval_95=np.quantile(samples, [0.025, 0.975]).tolist(),
                                second_better=int(np.count_nonzero(delta > 0 if metric == "delta1" else delta < 0)))
        comparisons[f"{second}_minus_{first}"] = pair
    return comparisons


def evaluate(args):
    ids = official_inputs(args, "test")
    verify_digest(args.moge_csv, MOGE_CSV)
    manifest = json.loads((args.run / "completed.json").read_text())
    identity = manifest["identity"]
    if (manifest["ids"] != ids or identity["runner"] != sha256(__file__) or identity["source"] != SOURCE
            or identity["depth_weights"] != WEIGHTS or identity["focal_weights"] != FOCAL):
        raise ValueError("Incomplete or unexpected test export")
    with args.moge_csv.open() as stream:
        archived = list(csv.DictReader(stream))
    if [int(row["image_id"]) for row in archived] != ids:
        raise ValueError("Archived MoGe-3 official IDs or ordering differ")
    if manifest["invalid_images"]:
        raise ValueError(f"No course-compliant full score: non-finite predictions {manifest['invalid_images']}")

    scores, scenes, hashes = [], [], {}
    with h5py.File(args.data, "r") as dataset:
        for image_id in ids:
            path = args.run / f"nyu_{image_id:04d}.npy"
            record = json.loads(path.with_suffix(".json").read_text())
            verify_digest(path, record["depth_sha256"])
            if record["image_id"] != image_id:
                raise ValueError(f"Prediction mismatch for {image_id}")
            raw = np.load(path, allow_pickle=False)
            if raw.dtype != np.float32:
                raise ValueError(f"Unexpected float depth dtype at {image_id}")
            target = np.asarray(dataset["depths"][image_id - 1]).T
            scores.append(summarize_depth(raw, target))
            scenes.append(read_string(dataset, "scenes", image_id))
            hashes[str(image_id)] = record["depth_sha256"]
    _, groups = np.unique(scenes, return_inverse=True)
    if len(set(groups)) != 215:
        raise ValueError("Unexpected scene coverage")
    values = {method: {} for method in METHODS}
    for metric in METRICS:
        values[METHODS[0]][metric] = np.array([row[metric] for row in scores], dtype=np.float64)
        for method in METHODS[1:]:
            values[method][metric] = np.array([float(row[f"{method}_{metric}"]) for row in archived])
    if any(not np.isfinite(a).all() for columns in values.values() for a in columns.values()):
        raise ValueError("Unexpected non-finite per-image metric")
    means = {method: {name: float(a.mean()) for name, a in columns.items()}
             for method, columns in values.items()}
    summary = dict(images=len(ids), scenes=215, means=means, paired=paired_stats(values, groups),
                   bootstrap=dict(seed=SEED, draws=DRAWS), moge_csv_sha256=MOGE_CSV,
                   export=manifest, weight_revisions=dict(depth="68426c789f75a7c760273e857222625b4fe69576",
                                                         focal="622659d44a2002cf9ae4333f2569afa938290d9a"),
                   depth_sha256_by_id=hashes)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "scene", *(f"{m}_{k}" for m in METHODS for k in METRICS)])
        for i, image_id in enumerate(ids):
            writer.writerow([image_id, scenes[i], *(values[m][k][i] for m in METHODS for k in METRICS)])
    write_record(args.output / "summary.json", summary)
    print(json.dumps(dict(means=means, paired=summary["paired"]), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="mode", required=True)
    for mode, inputs in (("smoke", ("source", "weights", "focal")),
                         ("test-export", ("source", "weights", "focal", "smoke")),
                         ("evaluate", ("run", "moge-csv"))):
        subparser = subparsers.add_parser(mode)
        for arg in ("data", "splits", "output", *inputs):
            subparser.add_argument(f"--{arg}", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "evaluate":
        evaluate(args)
    else:
        export(args)


if __name__ == "__main__":
    main()
