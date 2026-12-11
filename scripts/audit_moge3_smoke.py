#!/usr/bin/env python3
"""Recompute MoGe-3 smoke metrics and repeat differences from saved float maps."""
import argparse
import json
from pathlib import Path

import h5py
import numpy as np

from moge3_nyu_smoke import MANIFEST, STEPS, evaluate, verify_digest
from unidepth_assets import NYU_SHA256, sha256


def verify_metric(actual, expected):
    if expected is None:
        if actual is not None:
            raise ValueError(f"Expected an empty region but measured {actual}")
    else:
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "manifest", "run"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.manifest, MANIFEST)
    report = json.loads((args.run / "summary.json").read_bytes())
    rows = {(row["image_id"], row["steps"]): row for row in report["rows"]}
    ids = json.loads(args.manifest.read_bytes())["smoke_ids"]
    if len(rows) not in (2, 40) or list(rows) != [
        (image_id, steps) for image_id in ids[:len(rows) // 2] for steps in STEPS
    ]:
        raise ValueError("Unexpected sample or method coverage")
    checks = {(row["image_id"], row["steps"], row["comparison"]): row
              for row in report["comparisons"]}
    if len(checks) != 3 * len(rows):
        raise ValueError("Missing or duplicate repeat comparisons")
    for steps in STEPS:
        selected = [row for (_, k), row in rows.items() if k == steps]
        for metric in ("abs_rel", "rmse_m", "delta1", "latency_ms"):
            verify_metric(np.mean([row[metric] for row in selected]),
                          report["means"][str(steps)][metric])
        for region in ("boundary", "nonboundary"):
            values = [row[region]["abs_rel"] for row in selected if row[region]["valid_pixels"]]
            verify_metric(np.mean(values) if values else None,
                          report["means"][str(steps)][f"{region}_abs_rel"])
    tolerance = report["comparison_tolerance"]
    files = {}
    with h5py.File(args.data, "r") as dataset:
        for image_id in ids[:len(rows) // 2]:
            file = args.run / f"nyu_{image_id:04}.npz"
            files[file.name] = sha256(file)
            gt = np.asarray(dataset["depths"][image_id - 1]).T
            with np.load(file) as maps:
                for steps in STEPS:
                    reference, second, third = maps[f"step_{steps}"]
                    metrics = evaluate(reference, gt)
                    row = rows[image_id, steps]
                    for key in ("abs_rel", "rmse_m", "delta1", "valid_pixels"):
                        verify_metric(metrics[key], row[key])
                    for region in ("boundary", "nonboundary"):
                        verify_metric(metrics[region].get("abs_rel"), row[region].get("abs_rel"))
                    for label, depth in (("repeat_2", second), ("repeat_3", third),
                                         ("per_step_export", maps["per_step"][steps])):
                        c = checks[image_id, steps, label]
                        other = evaluate(depth, gt)
                        diff = np.abs(depth - reference)
                        close = np.isclose(depth, reference, atol=tolerance["atol_m"],
                                           rtol=tolerance["rtol"])
                        verify_metric(diff.max(), c["max_abs_diff_m"])
                        np.testing.assert_allclose(diff.mean(), c["mean_abs_diff_m"], rtol=5e-7, atol=1e-12)
                        verify_metric((~close).sum(), c["pixels_outside_tolerance"])
                        verify_metric(close.all(), c["allclose"])
                        verify_metric(other["abs_rel"], c["abs_rel"])
                        for region in ("boundary", "nonboundary"):
                            key = f"{region}_abs_rel"
                            if key in c:
                                verify_metric(other[region].get("abs_rel"), c[key])
    print(json.dumps({"samples_audited": len(files), "predictions_sha256": files}, indent=2))


if __name__ == "__main__":
    main()
