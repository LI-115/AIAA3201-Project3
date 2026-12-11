#!/usr/bin/env python3
"""Run the pinned MoGe-3 fixed-step comparison on the registered NYU smoke set."""

import argparse
from datetime import datetime, timezone
import json
import os
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import h5py
import numpy as np

from diagnose_nyu_dev import metrics, region_masks
from nyu_protocol import CROP, DEPTH_METERS_MAX, DEPTH_METERS_MIN, evaluate_depth, load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

SOURCE = "74fbce054ebed49800de42d0ad0e83495065719a"
WEIGHT = "9b41b7b9f65ad80aab7ad686f5e9cc0d1fd33f1964022618dfbcd52fc1fb7925"
MANIFEST = "63c26cb9a647eca9b0615cb32876d540624c4b78bbe0878a36095802b262abb4"
STEPS = (1, 3)
BOUNDARY = {"boundary_jump_m": 0.10, "boundary_band_radius_pixels": 3, "depth_bin_edges_m": []}


def verify_digest(path, expected):
    actual = sha256(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {actual}")


def verify_source(path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()

    if git("rev-parse", "HEAD") != SOURCE or git(
        "status", "--porcelain", "--untracked-files=all"
    ):
        raise ValueError("MoGe checkout must be the pinned revision with an unmodified source tree")


def open_sample(dataset, image_id):
    index = image_id - 1
    rgb = np.asarray(dataset["images"][index]).transpose(2, 1, 0).copy()
    gt = np.asarray(dataset["depths"][index]).T.copy()
    if rgb.shape != (480, 640, 3) or rgb.dtype != np.uint8 or gt.shape != (480, 640):
        raise ValueError(f"Unexpected NYU data at ID {image_id}")
    return rgb, gt


def evaluate(prediction, gt):
    whole = evaluate_depth(prediction, gt)
    y0, y1, x0, x1 = CROP
    target = gt[y0:y1, x0:x1].astype(np.float64)
    estimate = np.clip(prediction[y0:y1, x0:x1].astype(np.float64),
                       DEPTH_METERS_MIN, DEPTH_METERS_MAX)
    masks = region_masks(target, BOUNDARY)
    return dict(whole,
                boundary=metrics(estimate, target, masks["gt_boundary_band"]),
                nonboundary=metrics(estimate, target, masks["gt_nonboundary"]))


def run_cuda(args, dataset, ids):
    verify_source(args.source)
    verify_digest(args.checkpoint, WEIGHT)

    import torch
    from moge.model import v3

    if not Path(v3.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("Import MoGe from the verified checkout using an editable install")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable in this environment")

    device = torch.device("cuda:0")
    model = v3.MoGeModel.from_pretrained(args.checkpoint).to(device).eval()
    kwargs = dict(resolution_level=9, apply_mask=False, fov_x=None, use_fp16=args.fp16)

    def predict(rgb, steps, all_steps=False):
        image = torch.from_numpy(rgb).to(device=device, dtype=torch.float32)
        image = image.permute(2, 0, 1).contiguous().div_(255)
        result = model.infer(image, refine_steps=steps, return_per_step=all_steps, **kwargs)
        depths = result["depth_per_step"] if all_steps else [result["depth"]]
        return [depth.float().cpu().numpy() for depth in depths]

    def measure(rgb, steps):
        torch.cuda.synchronize(device)
        start = perf_counter()
        prediction, = predict(rgb, steps)
        torch.cuda.synchronize(device)
        return prediction, 1000 * (perf_counter() - start)

    args.output.mkdir(parents=True, exist_ok=False)
    for i in range(min(10, len(ids))):
        rgb, _ = open_sample(dataset, ids[i])
        for steps in STEPS:
            predict(rgb, steps)

    rows = []
    peak_bytes = {}
    repeat_checks = []
    for position, image_id in enumerate(ids):
        rgb, gt = open_sample(dataset, image_id)
        if args.warmup_per_image:
            for steps in STEPS:
                predict(rgb, steps)
        timed = {steps: [] for steps in STEPS}
        fixed = {steps: [] for steps in STEPS}
        for repeat in range(3):
            order = STEPS if (repeat + position) % 2 == 0 else STEPS[::-1]
            for steps in order:
                torch.cuda.reset_peak_memory_stats(device)
                pred, elapsed = measure(rgb, steps)
                peak_bytes[steps] = max(peak_bytes.get(steps, 0), torch.cuda.max_memory_allocated(device))
                evaluate_depth(pred, gt)
                timed[steps].append(elapsed)
                fixed[steps].append(pred)
        individual = predict(rgb, 3, all_steps=True)
        if len(individual) != 4:
            raise ValueError("Expected initial depth and three updates")
        for pred in individual:
            evaluate_depth(pred, gt)
        for steps, predictions in fixed.items():
            pred = predictions[0]
            comparisons = [("repeat_2", predictions[1]), ("repeat_3", predictions[2]),
                           ("per_step_export", individual[steps])]
            for label, other in comparisons:
                delta = np.abs(other - pred)
                close = np.isclose(other, pred, rtol=1e-4, atol=1e-4)
                other_metrics = evaluate(other, gt)
                repeat_checks.append(dict(image_id=image_id, steps=steps, comparison=label,
                                          allclose=bool(close.all()),
                                          pixels_outside_tolerance=int((~close).sum()),
                                          max_abs_diff_m=float(delta.max()),
                                          mean_abs_diff_m=float(delta.mean()),
                                          abs_rel=other_metrics["abs_rel"],
                                          boundary_abs_rel=other_metrics["boundary"].get("abs_rel"),
                                          nonboundary_abs_rel=other_metrics["nonboundary"].get("abs_rel")))
            rows.append(dict(image_id=image_id, steps=steps, latency_ms=timed[steps],
                             **evaluate(pred, gt)))
        np.savez(args.output / f"nyu_{image_id:04}.npz",
                 step_1=np.stack(fixed[1]), step_3=np.stack(fixed[3]),
                 per_step=np.stack(individual))
        print(f"Completed NYU {image_id} at both step counts", flush=True)

    means = {}
    for steps in STEPS:
        matching = [row for row in rows if row["steps"] == steps]
        means[steps] = {name: float(np.mean([row[name] for row in matching]))
                        for name in ("abs_rel", "rmse_m", "delta1", "latency_ms")}
        for region in ("boundary", "nonboundary"):
            values = [row[region]["abs_rel"] for row in matching if row[region]["valid_pixels"]]
            means[steps][f"{region}_abs_rel"] = float(np.mean(values)) if values else None
    summary = dict(utc=datetime.now(timezone.utc).isoformat(), source=SOURCE,
                   checkpoint_sha256=WEIGHT, data_sha256=NYU_SHA256, split_sha256=SPLITS_SHA256,
                   manifest_sha256=MANIFEST, resolution_level=9, fp16=args.fp16,
                   device=torch.cuda.get_device_name(device), torch=torch.__version__,
                   cuda=torch.version.cuda, triton=version("triton"), flex_gemm=version("flex-gemm"),
                   python=sys.version, peak_allocated_bytes=peak_bytes, means=means, rows=rows,
                   warmup_per_image=args.warmup_per_image,
                   flex_gemm_env={name: os.environ.get(name) for name in
                                  ("FLEX_GEMM_AUTOTUNE_MODE", "FLEX_GEMM_USE_AUTOTUNE_CACHE",
                                   "FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE")},
                   all_comparisons_pass=all(row["allclose"] for row in repeat_checks),
                   comparison_tolerance=dict(rtol=1e-4, atol_m=1e-4), comparisons=repeat_checks)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    return summary["all_comparisons_pass"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "splits", "manifest"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("source", "checkpoint", "output"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--count", type=int, choices=(1, 20), default=1)
    parser.add_argument("--warmup-per-image", action="store_true")
    parser.add_argument("--fp16", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    if not args.preflight and not all((args.source, args.checkpoint, args.output)):
        parser.error("CUDA run requires --source, --checkpoint and --output")

    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.splits, SPLITS_SHA256)
    verify_digest(args.manifest, MANIFEST)
    ids = json.loads(args.manifest.read_text())["smoke_ids"][:args.count]
    if len(set(ids)) != args.count or not set(ids) <= set(load_split(args.splits, "dev") + 1):
        raise ValueError("Smoke IDs must be distinct and belong to the official development split")
    with h5py.File(args.data, "r") as dataset:
        if args.preflight:
            for image_id in ids:
                _, gt = open_sample(dataset, image_id)
                checked = evaluate(gt, gt)
                if checked["abs_rel"] != 0 or checked["boundary"].get("abs_rel") != 0:
                    raise ValueError(f"NYU self-evaluation failed at ID {image_id}")
            print(f"Input preflight passed for {len(ids)} development images: {ids}")
        else:
            if not run_cuda(args, dataset, ids):
                sys.exit("Prediction equivalence failed. See summary.json for differences.")


if __name__ == "__main__":
    main()
