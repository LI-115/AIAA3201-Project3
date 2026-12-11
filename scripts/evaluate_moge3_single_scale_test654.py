#!/usr/bin/env python3
"""Export once and evaluate fixed-step-one vs frozen single scale on official test654."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np

from calibrate_moge3_fixed1_fit623 import METRICS, aggregate, calibrate, calibration_input, load_data
from confirm_moge3_calibration import code_hashes
from export_moge3_fixed1_fit623 import collect, expected_provenance
from moge3_fit_scores import summarize_depth
from moge3_nyu_smoke import verify_digest
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

FREEZE_HASH = "b2fac6a83af58ca9652303e018f33956c481fa286c51cee58b357abfb9d229e0"
METHOD = "single_scale"


def frozen_inputs(args):
    verify_digest(args.freeze, FREEZE_HASH)
    record = json.loads(args.freeze.read_text())
    if record["code_sha256"] != code_hashes():
        raise ValueError("Frozen calibration inputs differ from their registered code")
    params = record["parameters"][METHOD]
    if params["exponent"] != 1 or not np.isclose(params["scale"], 1.055786745, rtol=0, atol=5e-10):
        raise ValueError("Unexpected frozen single-scale parameters")
    verify_digest(args.splits, SPLITS_SHA256)
    verify_digest(args.data, NYU_SHA256)
    ids = (load_split(args.splits, "test") + 1).tolist()
    if len(ids) != 654 or set(ids) & set(map(int, record["fit_depth_sha256_by_id"])):
        raise ValueError("Unexpected test coverage or fitting overlap")
    return ids, params


def evaluate(args, ids, params):
    datasets, _, original, hashes, scenes, _ = load_data(args.data, args.run, ids)
    calibrated = []
    for path, target in datasets:
        depth = np.load(path, allow_pickle=False)
        output = calibrate(calibration_input(depth), params["log_scale"], 1.0)
        calibrated.append(summarize_depth(output, target))
    _, group = np.unique(scenes, return_inverse=True)
    scene_count = len(set(group))
    draws = np.random.default_rng(20261210).integers(0, scene_count, (2000, scene_count))
    sizes = np.bincount(group)[draws].sum(axis=1)
    means = dict(original=aggregate(original), single_scale=aggregate(calibrated))
    paired = {}
    for metric in METRICS[:3]:
        differences = np.array([b[metric] - a[metric] for a, b in zip(original, calibrated, strict=True)])
        sampled = np.bincount(group, weights=differences)[draws].sum(axis=1) / sizes
        paired[metric] = dict(
            calibrated_minus_original=float(differences.mean()),
            relative_reduction=float(-differences.mean() / means["original"][metric]),
            images_improved=int((differences < 0).sum()), images_tied=int((differences == 0).sum()),
            scene_interval=np.quantile(sampled, [0.025, 0.975]).tolist())
    result = dict(utc=datetime.now(timezone.utc).isoformat(), images=len(ids), scenes=scene_count,
                  freeze_sha256=FREEZE_HASH, selected_method=METHOD, parameters=params, means=means,
                  paired_differences=paired, bootstrap=dict(draws=2000, seed=20261210),
                  provenance=expected_provenance(ids), observed_run_provenance=json.loads(
                      (args.run / "provenance.json").read_text()), test_runner_sha256=sha256(Path(__file__)),
                  depth_sha256_by_id=hashes)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", *(f"{n}_{m}" for n in ("original", METHOD) for m in METRICS)])
        for image_id, a, b in zip(ids, original, calibrated, strict=True):
            writer.writerow([image_id, *(row[m] for row in (a, b) for m in METRICS)])
    (args.output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(means=means, paired_differences=paired), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for mode, extra in (("export", ("source", "checkpoint")), ("evaluate", ("run",))):
        child = commands.add_parser(mode)
        for name in ("data", "splits", "freeze", "output", *extra):
            child.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.mode == "evaluate" and args.output.exists():
        parser.error("Final evaluation output already exists")
    ids, params = frozen_inputs(args)
    if args.mode == "export":
        collect(args, ids)
    else:
        evaluate(args, ids, params)


if __name__ == "__main__":
    main()
