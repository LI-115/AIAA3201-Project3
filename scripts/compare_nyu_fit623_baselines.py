#!/usr/bin/env python3
"""Build an exact same-image UniDepthV2 / MoGe-3 / MoGe-2 comparison."""
import argparse
import csv
from itertools import combinations
import json
from pathlib import Path

import h5py
import numpy as np

from analyze_moge3_fit_characteristics import read_string
from moge2_fit623 import REPO, REVISION, WEIGHT
from moge3_fit_scores import fit_ids, summarize_depth
from moge3_nyu_smoke import MANIFEST, SOURCE, verify_digest
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

METRICS = ("abs_rel", "boundary_abs_rel", "nonboundary_abs_rel", "rmse_m", "delta1")
ROOT = Path(__file__).resolve().parents[1]


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def index_rows(rows, key):
    index = {key(row): row for row in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicate archived rows")
    return index


def archived_models(ids, unidepth, regions, moge3):
    key = "index_matlab_one_based"
    uni = index_rows(read_rows(unidepth), lambda row: int(row[key]))
    regional = index_rows(read_rows(regions), lambda row: (int(row[key]), row["group"]))
    m3 = read_rows(moge3)
    if [int(row["image_id"]) for row in m3] != ids:
        raise ValueError("MoGe-3 fit table does not match the registered IDs")
    unidepth_metrics = []
    for image_id in ids:
        row = uni[image_id]
        whole = regional[image_id, "all"]
        if int(row["index_zero_based"]) != image_id - 1:
            raise ValueError("UniDepth index convention mismatch")
        for metric in ("valid_pixels", "abs_rel", "rmse_m", "delta1"):
            if float(row[metric]) != float(whole[metric]):
                raise ValueError(f"UniDepth archives disagree for {image_id}: {metric}")
        band = regional[image_id, "gt_boundary_band"]
        outside = regional[image_id, "gt_nonboundary"]
        if int(band["valid_pixels"]) + int(outside["valid_pixels"]) != int(row["valid_pixels"]):
            raise ValueError(f"UniDepth region coverage differs for {image_id}")
        unidepth_metrics.append(dict(
            abs_rel=float(row["abs_rel"]), rmse_m=float(row["rmse_m"]), delta1=float(row["delta1"]),
            boundary_abs_rel=float(band["abs_rel"]), nonboundary_abs_rel=float(outside["abs_rel"])))
    return {"unidepthv2_vits": unidepth_metrics,
            "moge3_fixed_1": [{m: float(row[f"step_1_{m}"]) for m in METRICS} for row in m3]}


def verified_moge2(run, data, ids):
    metadata = json.loads((run / "provenance.json").read_text())
    expected = dict(model_repo=REPO, model_revision=REVISION, checkpoint=WEIGHT, source=SOURCE,
                    data=NYU_SHA256, split=SPLITS_SHA256, manifest=MANIFEST,
                    count=len(ids), sample_ids=ids,
                    config=dict(resolution_level=9, apply_mask=False, fov_x=None, use_fp16=False))
    if any(metadata.get(key) != value for key, value in expected.items()):
        raise ValueError("MoGe-2 run does not use the registered data and model configuration")
    if {p.name for p in run.glob("nyu_*.json")} != {f"nyu_{i:04}.json" for i in ids} or (
        {p.name for p in run.glob("nyu_*.npy")} != {f"nyu_{i:04}.npy" for i in ids}
    ):
        raise ValueError("MoGe-2 files must cover exactly fit623")
    verify_digest(data, NYU_SHA256)
    rows, hashes, scenes = [], {}, []
    with h5py.File(data, "r") as dataset:
        for image_id in ids:
            stem = run / f"nyu_{image_id:04}"
            record = json.loads(stem.with_suffix(".json").read_text())
            if record["image_id"] != image_id:
                raise ValueError(f"Unexpected MoGe-2 record ID: {image_id}")
            path = stem.with_suffix(".npy")
            verify_digest(path, record["depth_sha256"])
            depth = np.load(path, allow_pickle=False)
            if depth.dtype != np.float32:
                raise ValueError(f"Unexpected MoGe-2 output dtype at {image_id}")
            gt = np.asarray(dataset["depths"][image_id - 1]).T
            recalculated = summarize_depth(depth, gt)
            np.testing.assert_allclose([recalculated[m] for m in METRICS],
                                       [record[m] for m in METRICS], atol=1e-12, rtol=0)
            rows.append(recalculated)
            hashes[str(image_id)] = record["depth_sha256"]
            scenes.append(read_string(dataset, "scenes", image_id))
    return rows, dict(provenance=metadata, predictions_verified=len(rows), sha256_by_id=hashes), scenes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--moge2-run", type=Path)
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    if bool(args.moge2_run) != bool(args.data):
        parser.error("Supply --moge2-run and --data together for independent raw prediction audit")
    ids = fit_ids(args.manifest)
    uni = ROOT / "results/part2a-nyu/dev795/per_image_metrics.csv"
    regions = ROOT / "results/part3-diagnostics/dev795_20261115/regional_per_image.csv"
    m3 = ROOT / "results/part3-improvement/moge3_fit623_20261210/per_image.csv"
    models = archived_models(ids, uni, regions, m3)
    report = dict(sample_count=len(ids), manifest_sha256=MANIFEST,
                  archive_sha256={str(p.relative_to(ROOT)): sha256(p) for p in (uni, regions, m3)})
    if args.moge2_run:
        models["moge2_vitl"], report["moge2_audit"], scenes = verified_moge2(args.moge2_run, args.data, ids)
        unique, scene_ids = np.unique(scenes, return_inverse=True)
        if len(unique) != 200:
            raise ValueError("Unexpected scene grouping")
        draws = np.random.default_rng(20261210).integers(0, len(unique), (2000, len(unique)))
        group_sizes = np.bincount(scene_ids)[draws].sum(axis=1)
        report["paired_scene_bootstrap"] = dict(scenes=len(unique), draws=len(draws), seed=20261210)
    values = {name: np.array([[row[m] for m in METRICS] for row in rows])
              for name, rows in models.items()}
    if not all(np.isfinite(v).all() for v in values.values()):
        raise ValueError("Non-finite archived metric")
    report["means"] = {name: dict(zip(METRICS, matrix.mean(axis=0).tolist(), strict=True))
                       for name, matrix in values.items()}
    comparisons = []
    for a, b in combinations(values, 2):
        delta = values[b] - values[a]
        entry = dict(reference=a, compared=b,
                                compared_minus_reference=dict(zip(
                                    METRICS, delta.mean(axis=0).tolist(), strict=True)),
                                compared_better_images=dict(zip(
                                    METRICS, (delta * [-1, -1, -1, -1, 1] > 0).sum(axis=0).tolist(),
                                    strict=True)))
        if args.moge2_run:
            entry["compared_minus_reference_scene_interval"] = {}
            for col, metric in enumerate(METRICS[:2]):
                scene_sums = np.bincount(scene_ids, weights=delta[:, col])
                means = scene_sums[draws].sum(axis=1) / group_sizes
                entry["compared_minus_reference_scene_interval"][metric] = (
                    np.quantile(means, [0.025, 0.975]).tolist())
        comparisons.append(entry)
    report["paired_comparisons"] = comparisons
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", *(f"{name}_{m}" for name in models for m in METRICS)])
        for position, image_id in enumerate(ids):
            writer.writerow([image_id, *(v for matrix in values.values() for v in matrix[position])])
    (args.output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report["means"], indent=2))


if __name__ == "__main__":
    main()
