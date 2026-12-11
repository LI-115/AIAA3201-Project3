#!/usr/bin/env python3
"""Partition MoGe-3 fixed-step-one errors on fit623 and inspect saved fit20 depths."""
import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np

from analyze_moge3_fit_characteristics import read_string
from diagnose_nyu_dev import region_masks
from moge3_fit_scores import fit_ids
from moge3_nyu_smoke import BOUNDARY, evaluate, verify_digest
from nyu_protocol import CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN
from unidepth_assets import NYU_SHA256, sha256

PREFIX = "moge3_fixed_1_"
BINS = (0.001, 2.0, 4.0, 6.0, 10.0)


def read_table(path, ids):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [int(row["image_id"]) for row in rows] != ids:
        raise ValueError("Archived table must match the fit IDs and order")
    return rows


def region_record(row, data, image_id):
    y0, y1, x0, x1 = CROP
    gt = np.asarray(data["depths"][image_id - 1]).T[y0:y1, x0:x1].astype(np.float64)
    masks = region_masks(gt, BOUNDARY)
    n = int(masks["all"].sum())
    band = int(masks["gt_boundary_band"].sum())
    if not 0 < band < n:
        raise ValueError(f"Unexpected empty NYU region at {image_id}")
    fraction = band / n
    full = float(row[PREFIX + "abs_rel"])
    boundary = float(row[PREFIX + "boundary_abs_rel"])
    outside = float(row[PREFIX + "nonboundary_abs_rel"])
    band_mass, outside_mass = fraction * boundary, (1 - fraction) * outside
    np.testing.assert_allclose(band_mass + outside_mass, full, rtol=0, atol=1e-12)
    return dict(image_id=image_id, scene_type=read_string(data, "sceneTypes", image_id),
                abs_rel=full, boundary_abs_rel=boundary, nonboundary_abs_rel=outside,
                valid_pixels=n, boundary_pixels=band, band_fraction=fraction,
                boundary_contribution=band_mass, nonboundary_contribution=outside_mass,
                gt_median_m=float(np.median(gt[masks["all"]])),
                moge2_abs_rel=float(row["moge2_vitl_abs_rel"]),
                moge2_boundary_abs_rel=float(row["moge2_vitl_boundary_abs_rel"]))


def group_records(records, scenes):
    total = sum(row["abs_rel"] for row in records)
    groups = {}
    for name in sorted({row["scene_type"] for row in records}):
        indices = [i for i, row in enumerate(records) if row["scene_type"] == name]
        rows = [records[i] for i in indices]
        groups[name] = dict(images=len(rows), scenes=len({scenes[i] for i in indices}),
                            error_share=sum(row["abs_rel"] for row in rows) / total)
        for key in ("abs_rel", "boundary_abs_rel", "nonboundary_abs_rel", "band_fraction",
                    "boundary_contribution", "nonboundary_contribution", "moge2_abs_rel"):
            groups[name][key] = float(np.mean([row[key] for row in rows]))
    return groups


def smoke_depth_records(data, path, summary, ids):
    archived_rows = {r["image_id"]: r for r in summary["rows"] if r["steps"] == 1}
    if set(archived_rows) != set(ids):
        raise ValueError("Smoke artifact IDs differ from the registered smoke set")
    rows, scale_records = [], []
    y0, y1, x0, x1 = CROP
    for image_id in ids:
        file = path / f"nyu_{image_id:04}.npz"
        verify_digest(file, summary["local_audit"]["predictions_sha256"][file.name])
        with np.load(file, allow_pickle=False) as maps:
            prediction = maps["step_1"][0]
        gt_full = np.asarray(data["depths"][image_id - 1]).T
        value = evaluate(prediction, gt_full)
        np.testing.assert_allclose(value["abs_rel"], archived_rows[image_id]["abs_rel"], rtol=0, atol=1e-12)
        gt = gt_full[y0:y1, x0:x1].astype(np.float64)
        pred_raw = prediction[y0:y1, x0:x1].astype(np.float64)
        masks = region_masks(gt, BOUNDARY)
        valid = masks["all"]
        pred = np.clip(pred_raw, DEPTH_METERS_MIN, DEPTH_METERS_MAX)
        # GT-derived diagnostic scale, estimated on the same image; never a deployable rule.
        ratio = gt[valid] / pred[valid]
        scale = float(np.median(ratio))
        oracle = np.clip(pred * scale, DEPTH_METERS_MIN, DEPTH_METERS_MAX)
        scale_records.append(dict(image_id=image_id, scale=scale,
                                  abs_rel=value["abs_rel"],
                                  gt_scale_diagnostic_abs_rel=float(np.mean(
                                      np.abs((oracle[valid] - gt[valid]) / gt[valid])))))
        for lo, hi in zip(BINS[:-1], BINS[1:], strict=True):
            interval = (gt >= lo) & ((gt <= hi) if hi == BINS[-1] else (gt < hi))
            for name in ("all", "gt_boundary_band", "gt_nonboundary"):
                mask = masks[name] & interval
                if mask.sum() < 100:
                    continue
                error = (pred[mask] - gt[mask]) / gt[mask]
                rows.append(dict(image_id=image_id, low_m=lo, high_m=hi, region=name,
                                 support=int(mask.sum()), signed_rel=float(error.mean()),
                                 abs_rel=float(np.abs(error).mean()),
                                 signed_rel_after_gt_scale=float(np.mean(
                                     (oracle[mask] - gt[mask]) / gt[mask]))))
    grouped = []
    for lo, hi in zip(BINS[:-1], BINS[1:], strict=True):
        for region in ("all", "gt_boundary_band", "gt_nonboundary"):
            matched = [r for r in rows if r["low_m"] == lo and r["region"] == region]
            if matched:
                grouped.append(dict(low_m=lo, high_m=hi, region=region, images=len(matched),
                                    **{k: float(np.mean([r[k] for r in matched])) for k in
                                       ("signed_rel", "abs_rel", "signed_rel_after_gt_scale")}))
    return dict(images=len(ids), minimum_pixels_per_image_region_bin=100, groups=grouped,
                scale_records=scale_records, per_image_bins=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "manifest", "comparison", "smoke-summary", "smoke-run", "output"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    ids = fit_ids(args.manifest)
    manifest = json.loads(args.manifest.read_text())
    rows = read_table(args.comparison, ids)
    verify_digest(args.data, NYU_SHA256)
    summary = json.loads(args.smoke_summary.read_text())
    with h5py.File(args.data, "r") as data:
        records = [region_record(row, data, image_id) for row, image_id in zip(rows, ids, strict=True)]
        scenes = [read_string(data, "scenes", image_id) for image_id in ids]
        pixel_diagnostic = smoke_depth_records(data, args.smoke_run, summary, manifest["smoke_ids"])
    if len(set(scenes)) != 200:
        raise ValueError("Unexpected fit scene grouping")
    boundary_mass = sum(row["boundary_contribution"] for row in records)
    outside_mass = sum(row["nonboundary_contribution"] for row in records)
    total = sum(row["abs_rel"] for row in records)
    by_error = sorted(records, key=lambda row: (-row["abs_rel"], row["image_id"]))
    scale_records = pixel_diagnostic["scale_records"]
    pixel_diagnostic["mean_abs_rel"] = float(np.mean([r["abs_rel"] for r in scale_records]))
    pixel_diagnostic["mean_gt_scale_diagnostic_abs_rel"] = float(np.mean(
        [r["gt_scale_diagnostic_abs_rel"] for r in scale_records]))
    report = dict(images=len(ids), scenes=len(set(scenes)), comparison_sha256=sha256(args.comparison),
                  manifest_sha256=sha256(args.manifest), data_sha256=NYU_SHA256,
                  decomposition=dict(whole_abs_rel=total / len(ids),
                                     mean_image_boundary_fraction=float(np.mean([r["band_fraction"] for r in records])),
                                     mean_boundary_abs_rel=float(np.mean([r["boundary_abs_rel"] for r in records])),
                                     mean_nonboundary_abs_rel=float(np.mean([r["nonboundary_abs_rel"] for r in records])),
                                     boundary_share=boundary_mass / total, nonboundary_share=outside_mass / total,
                                     max_decomposition_residual=max(abs(
                                         row["boundary_contribution"] + row["nonboundary_contribution"] - row["abs_rel"]
                                     ) for row in records)),
                  image_percentiles=dict(zip(["p10", "p50", "p90", "p95", "p99"],
                                             np.percentile([r["abs_rel"] for r in records],
                                                           [10, 50, 90, 95, 99]).tolist(), strict=True)),
                  top_63_error_share=sum(r["abs_rel"] for r in by_error[:63]) / total,
                  top_12_cases=by_error[:12], scene_types=group_records(records, scenes),
                  pixel_diagnostic=pixel_diagnostic)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main()
