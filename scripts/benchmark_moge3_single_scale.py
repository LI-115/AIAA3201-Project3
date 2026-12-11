#!/usr/bin/env python3
"""Measure fixed-step-one and frozen scaling on a paired, development-only GPU run."""
import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
from time import perf_counter

import h5py
import numpy as np

from evaluate_moge3_single_scale_test654 import FREEZE_HASH
from export_moge3_fixed1_fit623 import FLEX_ENV, INFERENCE
from moge3_fit_scores import fit_ids
from moge3_nyu_smoke import MANIFEST, SOURCE, WEIGHT, verify_digest, verify_source
from nyu_protocol import DEPTH_METERS_MAX as MAX_DEPTH, DEPTH_METERS_MIN as MIN_DEPTH
from unidepth_assets import NYU_SHA256, sha256

PAIRS_PER_IMAGE = 6
CUDA_BLOCKS = 15
OPS_PER_BLOCK = 100


def scale_depth(depth, multiplier):
    return depth.clamp(MIN_DEPTH, MAX_DEPTH).mul_(multiplier).clamp_(MIN_DEPTH, MAX_DEPTH)


def summarize(rows):
    timings = {name: [r[f"{name}_ms"] for r in rows] for name in ("original", "calibrated")}
    output = {name: dict(mean_ms=float(np.mean(times)), p50_ms=float(np.median(times)),
                         p95_ms=float(np.quantile(times, 0.95)),
                         peak_allocated_bytes=max(r[f"{name}_peak_bytes"] for r in rows))
              for name, times in timings.items()}
    ids = list(dict.fromkeys(row["image_id"] for row in rows))
    deltas = np.array([np.mean([r["calibrated_ms"] - r["original_ms"]
                               for r in rows if r["image_id"] == image_id]) for image_id in ids])
    rng = np.random.default_rng(20261211)
    samples = deltas[rng.integers(0, len(ids), size=(2000, len(ids)))].mean(axis=1)
    output["paired"] = dict(mean_delta_ms=float(deltas.mean()),
                            relative_delta=float(deltas.mean() / output["original"]["mean_ms"]),
                            image_bootstrap_interval_ms=np.quantile(samples, [.025, .975]).tolist(),
                            peak_delta_bytes=output["calibrated"]["peak_allocated_bytes"]
                            - output["original"]["peak_allocated_bytes"])
    return output


def benchmark(args, ids, scale):
    import torch
    from moge.model import v3

    if {key: os.environ.get(key) for key in FLEX_ENV} != FLEX_ENV:
        raise ValueError("Use the registered FlexGEMM settings")
    if not Path(v3.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("MoGe import does not match the pinned checkout")
    device = torch.device("cuda:0")
    model = v3.MoGeModel.from_pretrained(args.checkpoint).to(device).eval()

    def predict(rgb, apply_scale):
        image = torch.from_numpy(rgb).to(device=device, dtype=torch.float32)
        image = image.permute(2, 0, 1).contiguous().div_(255)
        depth = model.infer(image, **INFERENCE)["depth"]
        if apply_scale:
            depth = scale_depth(depth, scale)
        return depth.cpu().numpy()

    @torch.inference_mode()
    def measure(rgb, apply_scale):
        torch.cuda.synchronize(device)
        torch.cuda.reset_peak_memory_stats(device)
        start = perf_counter()
        output = predict(rgb, apply_scale)
        torch.cuda.synchronize(device)
        elapsed = (perf_counter() - start) * 1000
        if output.shape != (480, 640) or not np.isfinite(output).all():
            raise ValueError("Invalid benchmark depth")
        return elapsed, torch.cuda.max_memory_allocated(device)

    rows = []
    with h5py.File(args.data, "r") as data:
        images = [np.asarray(data["images"][i - 1]).transpose(2, 1, 0).copy() for i in ids]
    for index, (image_id, rgb) in enumerate(zip(ids, images, strict=True)):
        for method in (False, True):
            measure(rgb, method)
        for pair in range(PAIRS_PER_IMAGE):
            order = (False, True) if (pair + index) % 2 == 0 else (True, False)
            row = dict(image_id=image_id, pair=pair, run_first="calibrated" if order[0] else "original")
            for method in order:
                label = "calibrated" if method else "original"
                row[f"{label}_ms"], row[f"{label}_peak_bytes"] = measure(rgb, method)
            rows.append(row)
        print(f"{index + 1}/{len(ids)} paired comparisons complete", flush=True)

    with torch.inference_mode():
        sample = torch.from_numpy(predict(images[0], False)).to(device)
        expected = np.clip(np.clip(sample.cpu().numpy().astype(np.float64), MIN_DEPTH, MAX_DEPTH)
                           * scale, MIN_DEPTH, MAX_DEPTH)
        actual = scale_depth(sample, scale).cpu().numpy()
        max_difference = float(np.max(np.abs(actual - expected)))
        np.testing.assert_allclose(actual, expected, atol=2e-6, rtol=1e-6)
        for _ in range(20):
            scale_depth(sample, scale)
        torch.cuda.synchronize(device)
        allocated = torch.cuda.memory_allocated(device)
        torch.cuda.reset_peak_memory_stats(device)
        scaled = scale_depth(sample, scale)
        peak_extra = torch.cuda.max_memory_allocated(device) - allocated
        del scaled
        micros = []
        for _ in range(CUDA_BLOCKS):
            start, end = [torch.cuda.Event(enable_timing=True) for _ in range(2)]
            start.record()
            for _ in range(OPS_PER_BLOCK):
                scale_depth(sample, scale)
            end.record()
            end.synchronize()
            micros.append(start.elapsed_time(end) * 1000 / OPS_PER_BLOCK)
    return dict(utc=datetime.now(timezone.utc).isoformat(), ids=ids, pairs_per_image=PAIRS_PER_IMAGE,
                device=torch.cuda.get_device_name(device), torch=torch.__version__,
                cuda=torch.version.cuda, triton=version("triton"), flex_gemm=version("flex-gemm"),
                inference=INFERENCE, flex_env=FLEX_ENV, tokens=model.num_tokens_range[1],
                data_sha256=NYU_SHA256, manifest_sha256=MANIFEST, freeze_sha256=FREEZE_HASH,
                checkpoint_sha256=WEIGHT, model_source=SOURCE, scale=scale,
                code_sha256=sha256(Path(__file__)), measurements=rows, summary=summarize(rows),
                isolated_calibration=dict(device_event_us_per_image=micros,
                                          median_us=float(np.median(micros)),
                                          ops_per_block=OPS_PER_BLOCK, peak_extra_bytes=peak_extra,
                                          max_abs_error_vs_frozen_float64_m=max_difference))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "manifest", "source", "checkpoint", "freeze", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("--output must be new")
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.checkpoint, WEIGHT)
    verify_digest(args.freeze, FREEZE_HASH)
    verify_source(args.source)
    registered = fit_ids(args.manifest)
    ids = json.loads(args.manifest.read_text())["smoke_ids"]
    if len(set(ids)) != 20 or not set(ids) <= set(registered):
        raise ValueError("Expected 20 registered fitting images")
    scale = json.loads(args.freeze.read_text())["parameters"]["single_scale"]["scale"]
    evidence = benchmark(args, ids, scale)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(evidence, allow_nan=False, indent=2) + "\n")
    print(json.dumps(evidence["summary"], indent=2))


if __name__ == "__main__":
    main()
