#!/usr/bin/env python3
"""Freeze fit623 calibration, then export and evaluate only the registered confirm172."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np

from calibrate_moge3_fixed1_fit623 import (
    EXPONENT_BOUNDS, METRICS, METHODS, PIXELS_PER_IMAGE, aggregate, calibrate,
    calibration_input, comparisons, fit_parameters, load_data,
)
from export_moge3_fixed1_fit623 import collect, expected_provenance
from moge3_fit_scores import fit_ids
from moge3_nyu_smoke import MANIFEST, verify_digest
from moge3_fit_scores import summarize_depth
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

SOURCE_FILES = ("confirm_moge3_calibration.py", "calibrate_moge3_fixed1_fit623.py",
                "export_moge3_fixed1_fit623.py", "moge3_fit_scores.py", "moge3_nyu_smoke.py",
                "diagnose_nyu_dev.py", "nyu_protocol.py", "unidepth_assets.py",
                "analyze_moge3_fit_characteristics.py")
RULE = ("Full-image and nonboundary AbsRel strictly lower than original, "
        "boundary-band AbsRel no higher. Compare power to single scale separately.")


def code_hashes():
    return {name: sha256(Path(__file__).with_name(name)) for name in SOURCE_FILES}


def confirm_ids(manifest):
    fit = fit_ids(manifest)
    ids = json.loads(manifest.read_text())["confirm_ids"]
    if len(ids) != 172 or sorted(set(ids)) != ids or set(fit) & set(ids):
        raise ValueError("Invalid registered confirmation IDs")
    return ids


def freeze(args):
    ids = fit_ids(args.manifest)
    verify_digest(args.data, NYU_SHA256)
    _, samples, _, hashes, scenes, _ = load_data(args.data, args.fit_run, ids)
    if len(set(scenes)) != 200:
        raise ValueError("Expected 200 fitting scenes")
    params = {name: dict(log_scale=a, scale=float(np.exp(a)), exponent=b)
              for name, (a, b) in fit_parameters(samples).items()}
    record = dict(utc=datetime.now(timezone.utc).isoformat(), fit_images=len(ids),
                  fit_scenes=len(set(scenes)), training_pixels_per_image=PIXELS_PER_IMAGE,
                  training_objective="sampled image-equal AbsRel", scale_bounds=[0.5, 2.0],
                  exponent_bounds=EXPONENT_BOUNDS, manifest_sha256=MANIFEST,
                  fit_provenance_sha256=sha256(args.fit_run / "provenance.json"),
                  fit_depth_sha256_by_id=hashes, parameters=params, code_sha256=code_hashes(),
                  confirm_expected=expected_provenance(confirm_ids(args.manifest)),
                  primary_rule=RULE, scope="confirm172 only")
    args.freeze.parent.mkdir(parents=True, exist_ok=True)
    with args.freeze.open("x") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(params, indent=2))
    print(f"Freeze SHA-256: {sha256(args.freeze)}")


def validate_freeze(args):
    ids = confirm_ids(args.manifest)
    record = json.loads(args.freeze.read_text())
    if (record["manifest_sha256"] != MANIFEST or record["scope"] != "confirm172 only"
            or record["fit_images"] != 623 or record["fit_scenes"] != 200
            or set(record["fit_depth_sha256_by_id"]) != set(map(str, fit_ids(args.manifest)))
            or record["confirm_expected"] != expected_provenance(ids)
            or record["code_sha256"] != code_hashes() or record["primary_rule"] != RULE):
        raise ValueError("Frozen calibration protocol mismatch")
    for name in METHODS[1:]:
        params = record["parameters"][name]
        a, b = params["log_scale"], params["exponent"]
        if not np.isfinite([a, b]).all() or not 0.5 <= np.exp(a) <= 2.0 or not 0.5 <= b <= 1.5:
            raise ValueError("Invalid frozen calibration parameters")
        if name == "single_scale" and b != 1.0:
            raise ValueError("The frozen single scale must use exponent 1")
    verify_digest(args.data, NYU_SHA256)
    return record, ids


def evaluate(args, record, ids):
    datasets, _, original, hashes, scenes, types = load_data(args.data, args.run, ids)
    if len(set(scenes)) != 49:
        raise ValueError("Expected 49 confirmation scenes")
    values = dict(original=original, single_scale=[], monotonic_power=[])
    for path, target in datasets:
        log_depth = calibration_input(np.load(path, allow_pickle=False))
        for name in METHODS[1:]:
            p = record["parameters"][name]
            values[name].append(summarize_depth(calibrate(log_depth, p["log_scale"], p["exponent"]), target))
    means = {name: aggregate(rows) for name, rows in values.items()}
    paired = comparisons(values, scenes)
    scorecard = {name: dict(
        global_improves=means[name]["abs_rel"] < means["original"]["abs_rel"],
        nonboundary_improves=means[name]["nonboundary_abs_rel"] < means["original"]["nonboundary_abs_rel"],
        boundary_no_degradation=means[name]["boundary_abs_rel"] <= means["original"]["boundary_abs_rel"])
        for name in METHODS[1:]}
    report = dict(images=len(ids), scenes=len(set(scenes)), freeze_sha256=sha256(args.freeze),
                  frozen_parameters=record["parameters"], provenance=json.loads(
                      (args.run / "provenance.json").read_text()),
                  means=means, paired_differences=paired, scorecard=scorecard,
                  scene_intervals=dict(draws=2000, seed=20261210, fixed_parameters=True),
                  depth_sha256_by_id=hashes)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "per_image.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["image_id", "scene_type", *(f"{name}_{m}" for name in METHODS for m in METRICS)])
        for i, image_id in enumerate(ids):
            writer.writerow([image_id, types[i], *(values[name][i][m] for name in METHODS for m in METRICS)])
    (args.output / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(means=means, scorecard=scorecard), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, extra in (("freeze", ("fit-run",)), ("export", ("splits", "source", "checkpoint", "output")),
                        ("evaluate", ("run", "output"))):
        child = commands.add_parser(name)
        for option in ("manifest", "data", "freeze", *extra):
            child.add_argument(f"--{option}", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "freeze":
        freeze(args)
        return
    record, ids = validate_freeze(args)
    if args.command == "export":
        verify_digest(args.splits, SPLITS_SHA256)
        if not set(ids) <= set(load_split(args.splits, "dev") + 1):
            sys.exit("Confirmation IDs must remain inside official NYU development split")
        collect(args, ids)
    else:
        evaluate(args, record, ids)


if __name__ == "__main__":
    main()
