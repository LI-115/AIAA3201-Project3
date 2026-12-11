#!/usr/bin/env python3
"""Diagnose fit623 gains and cross-fit RGB-based rankings by capture scene."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import h5py
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.stats import mannwhitneyu, spearmanr

from moge3_fit_scores import fit_ids
from moge3_nyu_smoke import verify_digest
from nyu_protocol import CROP
from unidepth_assets import NYU_SHA256, sha256 as file_digest

FEATURES = ("mean_luminance", "luminance_std", "rgb_chroma", "fine_gradient_mean",
            "coarse_gradient_p90", "coarse_edge_fraction", "fine_to_coarse_ratio")
BUDGETS = (0.25, 0.50, 0.75)
FOLDS = 5


def read_string(data, key, image_id):
    codes = data[data[key][0, image_id - 1]][:].reshape(-1)
    return codes.astype("<u2").tobytes().decode("utf-16le").rstrip("\x00").strip()


def image_features(raw):
    y0, y1, x0, x1 = CROP
    rgb = raw.transpose(2, 1, 0)[y0:y1, x0:x1].astype(np.float32) / 255
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)

    def gradient(image):
        gy, gx = np.gradient(image)
        return np.hypot(gx, gy)

    fine = gradient(luminance)
    coarse = gradient(gaussian_filter(luminance, 2.0))
    return [luminance.mean(), luminance.std(), np.ptp(rgb, axis=2).mean(), fine.mean(),
            np.quantile(coarse, 0.90), (coarse > 0.03).mean(),
            fine.mean() / max(float(coarse.mean()), 1e-8)]


def correlation(score, gain):
    return float(spearmanr(score, gain).statistic) if np.ptp(score) and np.ptp(gain) else None


def gain_summary(values):
    return dict(images=len(values), improved=int((values > 0).sum()),
                improvement_rate=float((values > 0).mean()), mean_gain=float(values.mean()),
                median_gain=float(np.median(values)))


def describe(features, gains, types, scenes, first, other):
    improved = gains > 0
    contrasts = {}
    for name, values in features.items():
        q25, q75 = np.quantile(values, [0.25, 0.75])
        contrasts[name] = dict(improved_median=float(np.median(values[improved])),
                               other_median=float(np.median(values[~improved])),
                               gain_spearman=correlation(values, gains),
                               bottom_quartile=gain_summary(gains[values <= q25]),
                               top_quartile=gain_summary(gains[values >= q75]))
    type_groups = {str(group): dict(gain_summary(gains[types == group]),
                                   scenes=len(set(scenes[types == group])))
                   for group in sorted(set(types))}
    return dict(characteristics=contrasts, scene_types=type_groups,
                gt_error_diagnostic={
                    "fixed_1_boundary_abs_rel": [float(np.median(first[improved])),
                                                 float(np.median(first[~improved]))],
                    "fixed_1_nonboundary_abs_rel": [float(np.median(other[improved])),
                                                    float(np.median(other[~improved]))]},
                tiny_changes=int((np.abs(gains) <= 1.1e-5).sum()),
                all_cases=gain_summary(gains))


def predict_ridge(x, y, folds):
    out = np.empty(len(y))
    for fold in range(FOLDS):
        train = folds != fold
        offset = x[train].mean(axis=0)
        scale = np.maximum(x[train].std(axis=0), 1e-10)
        standardized = (x - offset) / scale
        train_x = standardized[train]
        train_y = y[train]
        penalty = 0.1 * train.sum() * np.eye(x.shape[1])
        weights = np.linalg.solve(train_x.T @ train_x + penalty, train_x.T @ (train_y - train_y.mean()))
        out[~train] = train_y.mean() + standardized[~train] @ weights
    return out


def scene_intervals(effect, scene_group, scene_draws):
    counts = np.bincount(scene_group)
    sums = np.bincount(scene_group, weights=effect)
    means = sums[scene_draws].sum(axis=1) / counts[scene_draws].sum(axis=1)
    return np.quantile(means, [0.025, 0.975]).tolist()


def evaluate_rank(scores, gains, whole_gains, folds, image_ids, scene_group, scene_draws):
    positive = gains > 0
    aucs, rhos = [], []
    for fold in range(FOLDS):
        mask = folds == fold
        a, b = scores[mask & positive], scores[mask & ~positive]
        aucs.append(float(mannwhitneyu(a, b).statistic / (len(a) * len(b))))
        rhos.append(correlation(scores[mask], gains[mask]))
    budgets, masks = {}, {}
    for budget in BUDGETS:
        fixed = np.zeros(len(scores), dtype=bool)
        random = np.zeros(len(scores))
        for fold in range(FOLDS):
            ids = np.flatnonzero(folds == fold)
            count = int(np.floor(len(ids) * budget + 0.5))
            order = np.lexsort((image_ids[ids], -scores[ids]))
            fixed[ids[order[:count]]] = True
            random[ids] = count / len(ids)
        key = str(budget)
        masks[key] = fixed
        applied = fixed * gains
        excess = (fixed - random) * gains
        budgets[key] = dict(boundary_gain_vs_fixed_1_scene_interval=scene_intervals(applied, scene_group, scene_draws),
                            boundary_gain_vs_random_scene_interval=scene_intervals(excess, scene_group, scene_draws),
                            continued=int(fixed.sum()), hit_rate=float(positive[fixed].mean()),
                            boundary_gain_vs_fixed_1=float(np.mean(applied)),
                            whole_gain_vs_fixed_1=float(np.mean(fixed * whole_gains)),
                            random_boundary_gain=float(np.mean(random * gains)),
                            boundary_gain_vs_random=float(np.mean(excess)))
    return dict(mean_fold_auc=float(np.mean(aucs)), fold_aucs=aucs,
                mean_fold_spearman=float(np.mean(rhos)), budgets=budgets), masks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "manifest", "fit-table", "output"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    ids = fit_ids(args.manifest)
    with args.fit_table.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [int(row["image_id"]) for row in rows] != ids:
        raise ValueError("The frozen table must contain only the registered fit IDs, in order")
    verify_digest(args.data, NYU_SHA256)
    scenes, types, features = [], [], []
    with h5py.File(args.data, "r") as data:
        for image_id in ids:
            scenes.append(read_string(data, "scenes", image_id))
            types.append(read_string(data, "sceneTypes", image_id))
            features.append(image_features(np.asarray(data["images"][image_id - 1])))
    groups = sorted(set(scenes), key=lambda s: (sha256(("AIAA3201-RGB-v1|" + s).encode()).digest(), s))
    if len(groups) != 200:
        raise ValueError("Unexpected number of fit scenes")
    fold_map = {scene: i % FOLDS for i, scene in enumerate(groups)}
    folds = np.array([fold_map[scene] for scene in scenes])
    _, scene_group = np.unique(scenes, return_inverse=True)
    scene_draws = np.random.default_rng(20261210).integers(0, len(groups), size=(2000, len(groups)))

    def column(name):
        return np.array([float(row[name]) for row in rows])

    x = np.array(features)
    score = column("first_step_score")
    first_boundary = column("step_1_boundary_abs_rel")
    gain = first_boundary - column("step_3_boundary_abs_rel")
    whole_gain = column("step_1_abs_rel") - column("step_3_abs_rel")
    inference_features = dict(zip(FEATURES, x.T, strict=True))
    descriptive = describe(dict(first_step_score=score, **inference_features), gain, np.array(types), np.array(scenes),
                           first_boundary, column("step_1_nonboundary_abs_rel"))
    predictions = dict(first_step_score=score, rgb_edge_density=inference_features["coarse_edge_fraction"],
                       rgb_ridge=predict_ridge(x, gain, folds),
                       rgb_plus_first_step_ridge=predict_ridge(np.column_stack((x, score)), gain, folds))
    results, masks = {}, {}
    for label, predicted in predictions.items():
        results[label], masks[label] = evaluate_rank(predicted, gain, whole_gain, folds, np.array(ids), scene_group, scene_draws)
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(date_utc=datetime.now(timezone.utc).isoformat(), images=len(ids), scenes=len(groups),
                  data_sha256=NYU_SHA256, manifest_sha256=file_digest(args.manifest),
                  fit_table_sha256=file_digest(args.fit_table), fold_counts=np.bincount(folds).tolist(),
                  ridge_penalty_per_training_image=0.1, feature_names=FEATURES,
                  scene_bootstrap=dict(draws=2000, seed=20261210, fixed_cross_fit_rankings=True),
                  fixed_1_boundary_abs_rel=float(first_boundary.mean()),
                  fixed_1_abs_rel=float(column("step_1_abs_rel").mean()),
                  description=descriptive, rankings=results)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        keys = [(label, str(budget)) for label in predictions for budget in BUDGETS]
        writer.writerow(["image_id", "fold", "scene_type", "boundary_gain", "whole_gain",
                         *FEATURES, *predictions, *(f"{label}_continue_{p}" for label, p in keys)])
        for i, image_id in enumerate(ids):
            writer.writerow([image_id, folds[i], types[i], gain[i], whole_gain[i], *x[i],
                             *(v[i] for v in predictions.values()),
                             *(int(masks[label][p][i]) for label, p in keys)])


if __name__ == "__main__":
    main()
