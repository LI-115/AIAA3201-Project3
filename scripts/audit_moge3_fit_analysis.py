#!/usr/bin/env python3
"""Independently audit fit623 aggregate statistics from its portable per-image table."""
import argparse
import csv
from itertools import groupby
import json
from math import isclose
from pathlib import Path
from statistics import correlation, mean

from moge3_fit_scores import fit_ids

METRICS = ("abs_rel", "boundary_abs_rel", "nonboundary_abs_rel", "rmse_m", "delta1")
QUANTILES = (0.25, 0.50, 0.75)


def rank(values):
    ordered = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    start = 0
    for _, entries in groupby(ordered, key=lambda pair: pair[1]):
        group = list(entries)
        average_rank = start + (len(group) + 1) / 2
        for index, _ in group:
            ranks[index] = average_rank
        start += len(group)
    return ranks


def linear_quantile(values, probability):
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    index = int(position)
    return ordered[index] + (position - index) * (ordered[index + 1] - ordered[index])


def require_close(actual, expected):
    if expected is None:
        if actual is not None:
            raise ValueError(f"Unexpected statistic: {actual}")
    elif not isclose(actual, expected, rel_tol=0, abs_tol=1e-12):
        raise ValueError(f"Statistic mismatch: {actual} vs {expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--analysis", required=True, type=Path)
    args = parser.parse_args()
    ids = fit_ids(args.manifest)
    report = json.loads((args.analysis / "summary.json").read_text())
    with (args.analysis / "per_image.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [int(r["image_id"]) for r in rows] != ids or report["image_count"] != len(ids):
        raise ValueError("Fit coverage or order differs")
    score = [float(r["first_step_score"]) for r in rows]
    first = {m: [float(r[f"step_1_{m}"]) for r in rows] for m in METRICS}
    third = {m: [float(r[f"step_3_{m}"]) for r in rows] for m in METRICS}
    for metric in METRICS:
        require_close(mean(first[metric]), report["fixed_1"][metric])
        require_close(mean(third[metric]), report["fixed_3"][metric])
    for metric in METRICS[:3]:
        gain = [a - b for a, b in zip(first[metric], third[metric], strict=True)]
        positive = [s for s, g in zip(score, gain, strict=True) if g > 0]
        negative = [s for s, g in zip(score, gain, strict=True) if g <= 0]
        expected = report["signal"][metric]
        if (len(positive), gain.count(0)) != (expected["images_helped_by_three"], expected["images_tied"]):
            raise ValueError(f"Gain counts differ for {metric}")
        rho = correlation(rank(score), rank(gain)) if len(set(score)) > 1 and len(set(gain)) > 1 else None
        require_close(rho, expected["spearman"])
        auc = (sum((a > b) + 0.5 * (a == b) for a in positive for b in negative) /
               (len(positive) * len(negative))) if positive and negative else None
        require_close(auc, expected["auc"])

    oracle_indices = sorted(range(len(ids)), key=lambda i: (
        third["boundary_abs_rel"][i] - first["boundary_abs_rel"][i], ids[i]))
    eligible = []
    for q, entry in zip(QUANTILES, report["candidates"], strict=True):
        require_close(q, entry["quantile"])
        cutoff = linear_quantile(score, q)
        use_three = {i for i, value in enumerate(score) if value > cutoff}
        share = len(use_three) / len(ids)
        require_close(cutoff, entry["threshold"])
        require_close(share, entry["fraction"])
        require_close(1 + 2 * share, entry["mean_steps"])
        if len(use_three) != entry["continued"]:
            raise ValueError("Budget differs")
        oracle = set(oracle_indices[:len(use_three)])
        chosen, random_means = {}, {}
        for metric in METRICS:
            a, b = first[metric], third[metric]
            chosen[metric] = mean(b[i] if i in use_three else a[i] for i in range(len(ids)))
            random_means[metric] = (1 - share) * mean(a) + share * mean(b)
            require_close(chosen[metric], entry["selected"][metric])
            require_close(random_means[metric], entry["matched_random"][metric])
            require_close(chosen[metric] - random_means[metric], entry["selected_minus_random"][metric])
            require_close(mean(b[i] if i in oracle else a[i] for i in range(len(ids))),
                          entry["boundary_oracle"][metric])
        primary, boundary = METRICS[:2]
        changes = {m: (chosen[m] - mean(third[m])) / mean(third[m]) for m in (primary, boundary)}
        require_close(changes[primary], entry["relative_abs_rel_change_vs_fixed_3"])
        require_close(changes[boundary], entry["relative_boundary_change_vs_fixed_3"])
        passed = (bool(use_three) and all(x <= 0.01 for x in changes.values())
                  and chosen[boundary] < random_means[boundary])
        fixed_one_dominates = all(mean(first[m]) <= chosen[m] for m in (primary, boundary))
        if fixed_one_dominates != entry["fixed_1_dominates_both_errors"]:
            raise ValueError("Fixed-one comparison differs")
        if passed != entry["meets_fit_rule"]:
            raise ValueError("Fitting decision differs")
        if passed:
            eligible.append((len(use_three), chosen[primary], -cutoff, q))
    selected = report["selected_on_fit"]
    expected_q = min(eligible)[3] if eligible else None
    require_close(expected_q, selected["quantile"] if selected else None)
    print("PASS: fit coverage, fixed-step means, gain ranking, matched budgets, oracle and threshold choice")


if __name__ == "__main__":
    main()
