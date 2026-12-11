#!/usr/bin/env python3
"""Score saved H+ predictions with +inf capped at the existing 10 m depth limit."""

import argparse
import csv
import json
from pathlib import Path

import h5py
import numpy as np

from evaluate_depthpro2h_nyu import (
    DRAWS, METHODS, METRICS, MOGE_CSV, SEED, official_inputs, paired_stats,
    read_string, sha256, summarize_depth, verify_digest, write_record,
)
from nyu_protocol import DEPTH_METERS_MAX

STRICT_OUTCOME = "6c0dc9e423799852db1e54578078be3f022623c75fc681698539598cf03ec6b0"
EXPORT_AUDIT = "b87e686753448f870a555e451130e54269f5e3212ea0f5bb20e166985ef8f36a"


def capped_depth(raw):
    if raw.shape != (480, 640) or raw.dtype != np.float32:
        raise ValueError("Expected native 480x640 float32 depth")
    positive_inf = np.isposinf(raw)
    if np.any(~np.isfinite(raw) & ~positive_inf):
        raise ValueError("NaN and negative infinity remain protocol failures")
    count = int(positive_inf.sum())
    return np.where(positive_inf, np.float32(DEPTH_METERS_MAX), raw) if count else raw, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("data", "splits", "run", "moge-csv", "strict-outcome", "export-audit", "output"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    ids = official_inputs(args, "test")
    for path, digest in ((args.moge_csv, MOGE_CSV), (args.strict_outcome, STRICT_OUTCOME),
                         (args.export_audit, EXPORT_AUDIT)):
        verify_digest(path, digest)
    strict = json.loads(args.strict_outcome.read_text())
    audit = json.loads(args.export_audit.read_text())
    export = json.loads((args.run / "completed.json").read_text())
    if (export != strict["new_export"] or export["ids"] != ids or audit["official_ids"] != ids
            or set(audit["hashes"]) != set(map(str, ids))):
        raise ValueError("Saved export does not match the strict test or its audit")
    with args.moge_csv.open() as stream:
        archived = list(csv.DictReader(stream))
    if [int(row["image_id"]) for row in archived] != ids:
        raise ValueError("MoGe-3 IDs or order differ from the official split")

    scores, scenes, changed = [], [], {}
    with h5py.File(args.data, "r") as dataset:
        for image_id in ids:
            path = args.run / f"nyu_{image_id:04d}.npy"
            verify_digest(path, audit["hashes"][str(image_id)])
            raw = np.load(path, allow_pickle=False)
            depth, count = capped_depth(raw)
            if count:
                changed[str(image_id)] = count
            target = np.asarray(dataset["depths"][image_id - 1]).T
            scores.append(summarize_depth(depth, target))
            scenes.append(read_string(dataset, "scenes", image_id))
    if changed != export["invalid_images"]:
        raise ValueError("Replacement counts differ from the registered strict failure")
    labels, groups = np.unique(scenes, return_inverse=True)
    if len(labels) != strict["scenes"]:
        raise ValueError("Scene coverage differs from the strict test")
    values = {method: {k: np.array([float(row[f"{method}_{k}"]) for row in archived])
                       for k in METRICS} for method in METHODS[1:]}
    values[METHODS[0]] = {k: np.array([row[k] for row in scores]) for k in METRICS}
    if any(not np.isfinite(a).all() for columns in values.values() for a in columns.values()):
        raise ValueError("Non-finite per-image metric")
    means = {method: {k: float(a.mean()) for k, a in columns.items()}
             for method, columns in values.items()}
    if any(abs(means[m][k] - strict["means"][m][k]) > 1e-12 for m in METHODS[1:] for k in METRICS):
        raise ValueError("Archived MoGe-3 means differ from the frozen results")

    summary = dict(
        evaluation="supplementary, Depth Pro 2 H+ positive infinity mapped to 10 m",
        images=len(ids), scenes=len(labels), cap_m=DEPTH_METERS_MAX,
        replaced_by_image=changed, replaced_pixels=sum(changed.values()),
        replaced_pixels_on_valid_gt=audit["total_on_valid_gt"],
        strict_outcome_sha256=STRICT_OUTCOME, export_audit_sha256=EXPORT_AUDIT,
        moge_csv_sha256=MOGE_CSV, runner_sha256=sha256(__file__),
        means=means, paired=paired_stats(values, groups), bootstrap=dict(draws=DRAWS, seed=SEED),
    )
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "scene", *(f"{m}_{k}" for m in METHODS for k in METRICS)])
        for i, image_id in enumerate(ids):
            writer.writerow([image_id, scenes[i], *(values[m][k][i] for m in METHODS for k in METRICS)])
    write_record(args.output / "summary.json", summary)
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
