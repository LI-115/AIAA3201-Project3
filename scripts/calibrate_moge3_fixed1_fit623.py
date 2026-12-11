#!/usr/bin/env python3
"""Fit scene-held-out linear-scale and power calibrations on registered NYU fit623."""
import argparse
import csv
import json
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np
from scipy.optimize import minimize, minimize_scalar

from analyze_moge3_fit_characteristics import read_string
from export_moge3_fixed1_fit623 import expected_provenance
from moge3_fit_scores import fit_ids, summarize_depth
from moge3_nyu_smoke import verify_digest
from nyu_protocol import CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN
from unidepth_assets import NYU_SHA256, sha256 as file_digest

FOLDS = 5
PIXELS_PER_IMAGE = 4096
LOG_SCALE_BOUNDS = (float(np.log(0.5)), float(np.log(2.0)))
EXPONENT_BOUNDS = (0.5, 1.5)
METRICS = ("abs_rel", "nonboundary_abs_rel", "boundary_abs_rel", "rmse_m", "delta1")
METHODS = ("original", "single_scale", "monotonic_power")


def calibration_input(prediction):
    return np.log(np.clip(prediction.astype(np.float64), DEPTH_METERS_MIN, DEPTH_METERS_MAX))


def calibrate(log_depth, log_scale, exponent):
    return np.clip(np.exp(log_scale + exponent * log_depth), DEPTH_METERS_MIN, DEPTH_METERS_MAX)


def scene_folds(scenes):
    groups = sorted(set(scenes), key=lambda s: (sha256(("AIAA3201-RGB-v1|" + s).encode()).digest(), s))
    fold_map = {scene: i % FOLDS for i, scene in enumerate(groups)}
    return np.array([fold_map[scene] for scene in scenes])


def image_sample(depth, ground_truth):
    y0, y1, x0, x1 = CROP
    pred = depth[y0:y1, x0:x1].reshape(-1)
    gt = ground_truth[y0:y1, x0:x1].reshape(-1)
    valid = np.flatnonzero(np.isfinite(gt) & (gt >= DEPTH_METERS_MIN) & (gt <= DEPTH_METERS_MAX))
    if not len(valid):
        raise ValueError("No valid target pixels")
    n = min(PIXELS_PER_IMAGE, len(valid))
    offsets = (np.arange(n, dtype=np.int64) * 2 + 1) * len(valid) // (2 * n)
    selected = valid[offsets]
    return calibration_input(pred[selected]), 1.0 / gt[selected].astype(np.float64), np.full(n, 1 / n)


def fit_parameters(samples):
    log_depth, inverse_gt, weights = (np.concatenate(items) for items in zip(*samples, strict=True))
    # The sample weights sum to one for every training image.
    def objective(log_scale, exponent):
        errors = np.abs(calibrate(log_depth, log_scale, exponent) * inverse_gt - 1)
        return float(np.sum(weights * errors) / len(samples))

    scalar = minimize_scalar(lambda a: objective(a, 1), method="bounded", bounds=LOG_SCALE_BOUNDS,
                             options={"xatol": 1e-7})
    if not scalar.success:
        raise RuntimeError(f"Scalar optimization failed: {scalar.message}")
    a1 = min((float(scalar.x), 0.0), key=lambda a: objective(a, 1))
    power = minimize(lambda x: objective(*x), [a1, 1.0], method="Powell",
                     bounds=(LOG_SCALE_BOUNDS, EXPONENT_BOUNDS),
                     options={"xtol": 1e-6, "ftol": 1e-8})
    if not power.success:
        raise RuntimeError(f"Power optimization failed: {power.message}")
    a2, b2 = min((tuple(map(float, power.x)), (a1, 1.0)), key=lambda x: objective(*x))
    return {"single_scale": (a1, 1.0), "monotonic_power": (a2, b2)}


def load_data(data, run, ids):
    provenance = json.loads((run / "provenance.json").read_text())
    if any(provenance.get(k) != v for k, v in expected_provenance(ids).items()):
        raise ValueError("Float predictions do not match the registered fixed-step-one export")
    expected = {f"nyu_{i:04}" for i in ids}
    for suffix in (".npy", ".json"):
        if {p.stem for p in run.glob(f"nyu_*{suffix}")} != expected:
            raise ValueError(f"Missing or extra {suffix} files")
    datasets, samples, original, hashes, scenes, types = [], [], [], {}, [], []
    with h5py.File(data, "r") as dataset:
        for image_id in ids:
            stem = run / f"nyu_{image_id:04}"
            array = stem.with_suffix(".npy")
            record = json.loads(stem.with_suffix(".json").read_text())
            if record["image_id"] != image_id:
                raise ValueError(f"Incorrect stored sample ID: {image_id}")
            verify_digest(array, record["depth_sha256"])
            depth = np.load(array, allow_pickle=False, mmap_mode="r")
            if depth.dtype != np.float32:
                raise ValueError(f"Unexpected depth dtype at {image_id}")
            gt = np.asarray(dataset["depths"][image_id - 1]).T.copy()
            metrics = summarize_depth(depth, gt)
            np.testing.assert_allclose([metrics[k] for k in METRICS], [record[k] for k in METRICS],
                                       atol=1e-12, rtol=0)
            original.append(metrics)
            datasets.append((array, gt))
            samples.append(image_sample(depth, gt))
            scenes.append(read_string(dataset, "scenes", image_id))
            types.append(read_string(dataset, "sceneTypes", image_id))
            hashes[str(image_id)] = record["depth_sha256"]
    return datasets, samples, original, hashes, scenes, types


def run_folds(samples, datasets, original, folds):
    predictions = {name: [None] * len(folds) for name in METHODS[1:]}
    parameters = []
    for fold in range(FOLDS):
        train = folds != fold
        params = fit_parameters([sample for sample, keep in zip(samples, train, strict=True) if keep])
        parameters.append(dict(fold=fold, training_images=int(train.sum()),
                               validation_images=int((~train).sum()),
                               parameters={key: dict(scale=float(np.exp(a)), exponent=b)
                                           for key, (a, b) in params.items()}))
        for i in np.flatnonzero(~train):
            path, gt = datasets[i]
            log_depth = calibration_input(np.load(path, allow_pickle=False))
            for name, (a, b) in params.items():
                predictions[name][i] = summarize_depth(calibrate(log_depth, a, b), gt)
        print(f"Fold {fold + 1}/{FOLDS} complete: {parameters[-1]}", flush=True)
    return dict(original=original, **predictions), parameters


def aggregate(rows):
    return {key: float(np.mean([r[key] for r in rows])) for key in METRICS}


def comparisons(values, scenes):
    _, ids = np.unique(scenes, return_inverse=True)
    count = len(set(ids))
    draws = np.random.default_rng(20261210).integers(0, count, size=(2000, count))
    sizes = np.bincount(ids)[draws].sum(axis=1)
    pairs = {}
    for name, reference in (("single_scale", "original"), ("monotonic_power", "original"),
                            ("monotonic_power", "single_scale")):
        metrics = {}
        for key in METRICS[:3]:
            delta = np.array([a[key] - b[key] for a, b in zip(values[name], values[reference], strict=True)])
            means = np.bincount(ids, weights=delta)[draws].sum(axis=1) / sizes
            metrics[key] = dict(delta=float(delta.mean()),
                                scene_interval=np.quantile(means, [0.025, 0.975]).tolist())
        pairs[f"{name}_minus_{reference}"] = metrics
    return pairs


def report_results(output, ids, provenance, hashes, scenes, types, folds, values, parameters):
    means = {name: aggregate(rows) for name, rows in values.items()}
    fold_means = [{name: aggregate([row for row, f in zip(rows, folds, strict=True) if f == fold])
                   for name, rows in values.items()} for fold in range(FOLDS)]
    group_means = {}
    for kind in ("bedroom", "living_room", "bathroom"):
        indices = [i for i, scene_type in enumerate(types) if scene_type == kind]
        group_means[kind] = dict(images=len(indices), means={
            name: aggregate([rows[i] for i in indices]) for name, rows in values.items()})
    pairs = comparisons(values, scenes)

    def passes(name, reference):
        a, b = means[name], means[reference]
        return (a["abs_rel"] < b["abs_rel"] and a["nonboundary_abs_rel"] < b["nonboundary_abs_rel"]
                and a["boundary_abs_rel"] <= b["boundary_abs_rel"])

    scalar_pass = passes("single_scale", "original")
    power_pass = passes("monotonic_power", "original") and all(
        means["monotonic_power"][m] < means["single_scale"][m] for m in METRICS[:2])
    report = dict(images=len(ids), scenes=len(set(scenes)), folds=parameters,
                  feature="clipped predicted depth in meters", training_pixels_per_image=PIXELS_PER_IMAGE,
                  training_scale_bounds=[0.5, 2.0], training_exponent_bounds=EXPONENT_BOUNDS,
                  utc=datetime.now(timezone.utc).isoformat(), provenance=provenance,
                  means=means, fold_means=fold_means, scene_type_means=group_means,
                  paired_differences=pairs, screen=dict(single_scale_pass=scalar_pass,
                                                       monotonic_power_pass=power_pass),
                  depth_sha256_by_id=hashes)
    output.mkdir(parents=True, exist_ok=False)
    with (output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "fold", "scene_type", *(f"{name}_{m}" for name in METHODS for m in METRICS)])
        for i, image_id in enumerate(ids):
            writer.writerow([image_id, folds[i], types[i], *(values[name][i][m] for name in METHODS for m in METRICS)])
    (output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(means, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "manifest", "run", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("--output must be new")
    ids = fit_ids(args.manifest)
    verify_digest(args.data, NYU_SHA256)
    datasets, samples, original, hashes, scenes, types = load_data(args.data, args.run, ids)
    if len(set(scenes)) != 200:
        raise ValueError("Unexpected number of fit scenes")
    folds = scene_folds(scenes)
    values, parameters = run_folds(samples, datasets, original, folds)
    provenance = json.loads((args.run / "provenance.json").read_text())
    report_results(args.output, ids, provenance, hashes, scenes, types, folds, values, parameters)


if __name__ == "__main__":
    main()
