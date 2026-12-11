#!/usr/bin/env python3
"""Compare registered score thresholds with fixed steps and matched random budget."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, spearmanr

from moge3_fit_scores import fit_ids
from moge3_nyu_smoke import MANIFEST, SOURCE, WEIGHT
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

METRICS = ("abs_rel", "boundary_abs_rel", "nonboundary_abs_rel", "rmse_m", "delta1")
BOUNDARY = METRICS.index("boundary_abs_rel")
QUANTILES = (0.25, 0.50, 0.75)


def as_metrics(values):
    return dict(zip(METRICS, map(float, values), strict=True))


def analyze(scores, first, third, image_ids):
    gain = first - third
    first_mean, third_mean = first.mean(axis=0), third.mean(axis=0)
    signal = {}
    for col, name in enumerate(METRICS[:3]):
        difference = gain[:, col]
        positive = difference > 0
        baseline = spearmanr(scores, difference).statistic if (
            np.ptp(scores) > 0 and np.ptp(difference) > 0) else None
        auc = None
        if positive.any() and (~positive).any():
            auc = mannwhitneyu(scores[positive], scores[~positive]).statistic / (
                int(positive.sum()) * int((~positive).sum()))
        signal[name] = dict(spearman=float(baseline) if baseline is not None else None,
                            auc=float(auc) if auc is not None else None,
                            images_helped_by_three=int(positive.sum()),
                            images_tied=int((difference == 0).sum()))
    oracle_order = np.lexsort((image_ids, -gain[:, BOUNDARY]))
    candidates = []
    for fraction in QUANTILES:
        threshold = float(np.quantile(scores, fraction))
        go = scores > threshold
        n = int(go.sum())
        p = n / len(go)
        selected = np.where(go[:, None], third, first).mean(axis=0)
        random = first_mean * (1 - p) + third_mean * p
        oracle = first_mean - gain[oracle_order[:n]].sum(axis=0) / len(go)
        relative = (selected[:2] - third_mean[:2]) / third_mean[:2]
        candidates.append(dict(
            quantile=fraction, threshold=threshold, continued=n, fraction=p,
            mean_steps=1 + 2 * p, selected=as_metrics(selected),
            matched_random=as_metrics(random), boundary_oracle=as_metrics(oracle),
            selected_minus_random=as_metrics(selected - random),
            relative_abs_rel_change_vs_fixed_3=float(relative[0]),
            relative_boundary_change_vs_fixed_3=float(relative[1]),
            meets_fit_rule=bool(n > 0 and np.all(relative <= 0.01) and selected[BOUNDARY] < random[BOUNDARY]),
            fixed_1_dominates_both_errors=bool(np.all(first_mean[:2] <= selected[:2]))))
    winner = min((x for x in candidates if x["meets_fit_rule"]),
                 key=lambda x: (x["continued"], x["selected"]["abs_rel"], -x["threshold"]),
                 default=None)
    return dict(image_count=len(scores), fixed_1=as_metrics(first_mean),
                fixed_3=as_metrics(third_mean), signal=signal, candidates=candidates,
                selected_on_fit=winner)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "run", "output"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    ids = fit_ids(args.manifest)
    provenance = json.loads((args.run / "provenance.json").read_text())
    expected = dict(data=NYU_SHA256, split=SPLITS_SHA256, manifest=MANIFEST, source=SOURCE,
                    checkpoint=WEIGHT, count=len(ids))
    if any(provenance.get(key) != value for key, value in expected.items()):
        raise ValueError("Input provenance does not match the registered study")
    if {p.name for p in args.run.glob("nyu_*.json")} != {f"nyu_{i:04}.json" for i in ids}:
        raise ValueError("Analysis requires precisely the complete fit623 collection")
    records = [json.loads((args.run / f"nyu_{i:04}.json").read_text()) for i in ids]
    if [r["image_id"] for r in records] != ids:
        raise ValueError("Sample IDs do not match filenames")
    scores = np.array([r["score"] for r in records])
    first, third = (np.array([[r[key][metric] for metric in METRICS] for r in records])
                    for key in ("step_1", "step_3"))
    if not all(np.isfinite(x).all() for x in (scores, first, third)) or (scores < 0).any():
        raise ValueError("Invalid scores or metrics")
    if (third[:, :2].mean(axis=0) <= 0).any():
        raise ValueError("Three-step error reference must be positive")
    summary = analyze(scores, first, third, np.array(ids))
    summary.update(provenance=provenance, analysis_sha256=sha256(Path(__file__)))
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "first_step_score"] +
                        [f"{prefix}_{key}" for prefix in ("step_1", "step_3") for key in METRICS])
        for image_id, score, a, b in zip(ids, scores, first, third, strict=True):
            writer.writerow([image_id, score, *a, *b])
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
