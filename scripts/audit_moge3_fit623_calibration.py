#!/usr/bin/env python3
"""Check coverage, fold counts, raw baseline and all reported calibration averages."""
import argparse
import csv
import json
from math import isclose
from pathlib import Path
from statistics import mean

import h5py

from analyze_moge3_fit_characteristics import read_string
from calibrate_moge3_fixed1_fit623 import METRICS, METHODS, scene_folds
from moge3_fit_scores import fit_ids


def near(actual, target):
    if not isclose(actual, target, rel_tol=0, abs_tol=1e-12):
        raise ValueError(f"Mismatch: {actual} vs {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "data", "run", "analysis"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    ids = fit_ids(args.manifest)
    with (args.analysis / "per_image.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    summary = json.loads((args.analysis / "summary.json").read_text())
    if [int(r["image_id"]) for r in rows] != ids or summary["images"] != len(ids):
        raise ValueError("Unexpected calibration sample coverage")
    with h5py.File(args.data, "r") as dataset:
        scenes = [read_string(dataset, "scenes", image_id) for image_id in ids]
    if len(set(scenes)) != summary["scenes"]:
        raise ValueError("Unexpected calibration scene coverage")
    folds = scene_folds(scenes).tolist()
    if folds != [int(r["fold"]) for r in rows]:
        raise ValueError("Scene assignments differ")
    for fold in summary["folds"]:
        n = folds.count(fold["fold"])
        if (fold["validation_images"], fold["training_images"]) != (n, len(ids) - n):
            raise ValueError("Fold size differs")
    for row, image_id in zip(rows, ids, strict=True):
        raw = json.loads((args.run / f"nyu_{image_id:04}.json").read_text())
        if image_id != raw["image_id"] or raw["depth_sha256"] != summary["depth_sha256_by_id"][str(image_id)]:
            raise ValueError(f"Incorrect original prediction record for {image_id}")
        for m in METRICS:
            near(float(row[f"original_{m}"]), raw[m])
    for method in METHODS:
        for m in METRICS:
            column = f"{method}_{m}"
            near(mean(float(row[column]) for row in rows), summary["means"][method][m])
            for fold, value in enumerate(summary["fold_means"]):
                near(mean(float(row[column]) for row, f in zip(rows, folds, strict=True) if f == fold),
                     value[method][m])
    for pair, metrics in summary["paired_differences"].items():
        a, b = pair.split("_minus_", maxsplit=1)
        for m, report in metrics.items():
            near(mean(float(row[f"{a}_{m}"]) - float(row[f"{b}_{m}"]) for row in rows), report["delta"])
    print("PASS: exact fit coverage, scene-grouped folds, original raw metric linkage and all aggregates")


if __name__ == "__main__":
    main()
