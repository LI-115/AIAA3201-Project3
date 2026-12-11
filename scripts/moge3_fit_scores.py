#!/usr/bin/env python3
"""Measure the registered first-step score and fixed-step errors on NYU fit623."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
from unittest.mock import patch

import h5py
import numpy as np

from moge3_nyu_smoke import MANIFEST, SOURCE, WEIGHT, evaluate, open_sample, verify_digest, verify_source
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256


def fit_ids(manifest):
    verify_digest(manifest, MANIFEST)
    split = json.loads(manifest.read_text())
    ids = split["fit_ids"]
    if len(ids) != 623 or sorted(set(ids)) != ids or set(ids) & set(split["confirm_ids"]):
        raise ValueError("Invalid registered fit623 IDs")
    return ids


def write_record(path, record):
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(record, allow_nan=False, indent=2) + "\n")
    partial.replace(path)


def summarize_depth(prediction, gt):
    scores = evaluate(prediction, gt)
    return dict(abs_rel=scores["abs_rel"], rmse_m=scores["rmse_m"], delta1=scores["delta1"],
                boundary_abs_rel=scores["boundary"]["abs_rel"],
                nonboundary_abs_rel=scores["nonboundary"]["abs_rel"])


def collect(args, ids):
    import torch
    from moge.model import v3

    verify_source(args.source)
    verify_digest(args.checkpoint, WEIGHT)
    if not Path(v3.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("MoGe import does not match the pinned editable checkout")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    device = torch.device("cuda:0")
    config = dict(resolution_level=9, apply_mask=False, fov_x=None, use_fp16=False)
    flex_env = {name: os.environ.get(name) for name in (
        "FLEX_GEMM_AUTOTUNE_MODE", "FLEX_GEMM_USE_AUTOTUNE_CACHE", "FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE"
    )}
    if tuple(flex_env.values()) != ("never", "0", "0"):
        raise ValueError("Use the measured smoke20 FlexGEMM settings: never, 0, 0")
    provenance = dict(data=NYU_SHA256, split=SPLITS_SHA256, manifest=MANIFEST, source=SOURCE,
                      checkpoint=WEIGHT, runner=sha256(Path(__file__)),
                      smoke_helpers=sha256(Path(__file__).with_name("moge3_nyu_smoke.py")),
                      device=torch.cuda.get_device_name(device), torch=torch.__version__,
                      cuda=torch.version.cuda, triton=version("triton"), flex_gemm=version("flex-gemm"),
                      inference=config, flex_env=flex_env, count=len(ids))
    args.output.mkdir(parents=True, exist_ok=True)
    metadata = args.output / "provenance.json"
    if metadata.exists():
        if json.loads(metadata.read_text()) != provenance:
            raise ValueError("Existing data, source, code or configuration differs")
    else:
        if any(args.output.iterdir()):
            raise ValueError("Unrecognized output directory with existing contents")
        write_record(metadata, provenance)
    expected = {f"nyu_{i:04}.json": i for i in ids}
    completed = set()
    for path in args.output.glob("nyu_*.json"):
        if json.loads(path.read_text())["image_id"] != expected.get(path.name):
            raise ValueError(f"Unexpected cached sample: {path.name}")
        completed.add(path.name)

    model = v3.MoGeModel.from_pretrained(args.checkpoint).to(device).eval()
    refine = model._refine_logz
    with h5py.File(args.data, "r") as dataset:
        for position, image_id in enumerate(ids, start=1):
            path = args.output / f"nyu_{image_id:04}.json"
            if path.name in completed:
                continue
            rgb, gt = open_sample(dataset, image_id)
            image = torch.from_numpy(rgb).to(device=device, dtype=torch.float32)
            image = image.permute(2, 0, 1).contiguous().div_(255)
            scores = []

            def score_first(point_coord, encoder_feature):
                refined = refine(point_coord, encoder_feature)
                delta = (refined - point_coord[..., 2]).flatten()
                centered_change = (delta - torch.quantile(delta, 0.5)).abs()
                scores.append(float(torch.quantile(centered_change, 0.9).item()))
                return refined

            with patch.object(model, "_refine_logz", side_effect=score_first):
                first = model.infer(image, refine_steps=1, **config)["depth"].cpu().numpy()
            if len(scores) != 1 or not np.isfinite(scores[0]):
                raise RuntimeError(f"Invalid first-step score for NYU {image_id}")
            third = model.infer(image, refine_steps=3, **config)["depth"].cpu().numpy()
            write_record(path, dict(image_id=image_id, score=scores[0],
                                    step_1=summarize_depth(first, gt),
                                    step_3=summarize_depth(third, gt)))
            if position == 1 or position % 20 == 0 or position == len(ids):
                print(f"{position}/{len(ids)} complete, latest NYU ID {image_id}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "splits", "manifest"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    for name in ("source", "checkpoint", "output"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.splits, SPLITS_SHA256)
    ids = fit_ids(args.manifest)
    if not set(ids) <= set(load_split(args.splits, "dev") + 1):
        raise ValueError("Fit IDs must all belong to the official NYU development set")
    if args.preflight:
        with h5py.File(args.data, "r") as dataset:
            for image_id in ids:
                open_sample(dataset, image_id)
        print(f"Verified {len(ids)} registered fit inputs and pinned data and split hashes.")
        return
    if not all((args.source, args.checkpoint, args.output)):
        parser.error("GPU collection requires --source, --checkpoint and --output")
    collect(args, ids)


if __name__ == "__main__":
    main()
