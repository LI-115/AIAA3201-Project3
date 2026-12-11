#!/usr/bin/env python3
"""Export official MoGe-3 fixed-step-one float32 depth for NYU fit623 only."""
import argparse
import json
import os
from pathlib import Path

import h5py
import numpy as np

from moge3_fit_scores import fit_ids, summarize_depth, write_record
from moge3_nyu_smoke import MANIFEST, SOURCE, WEIGHT, open_sample, verify_digest, verify_source
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

INFERENCE = dict(resolution_level=9, apply_mask=False, fov_x=None, use_fp16=False, refine_steps=1)
FLEX_ENV = {"FLEX_GEMM_AUTOTUNE_MODE": "never", "FLEX_GEMM_USE_AUTOTUNE_CACHE": "0",
            "FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE": "0"}


def expected_provenance(ids):
    return dict(source=SOURCE, checkpoint=WEIGHT, data=NYU_SHA256,
                splits=SPLITS_SHA256, manifest=MANIFEST, sample_ids=ids,
                inference=INFERENCE, flex_env=FLEX_ENV)


def collect(args, ids):
    import torch
    from moge.model import v3

    verify_source(args.source)
    verify_digest(args.checkpoint, WEIGHT)
    if not Path(v3.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("MoGe import does not match the pinned editable checkout")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    if {key: os.environ.get(key) for key in FLEX_ENV} != FLEX_ENV:
        raise ValueError(f"Expected the registered FlexGEMM settings: {FLEX_ENV}")
    device = torch.device("cuda:0")
    model = v3.MoGeModel.from_pretrained(args.checkpoint).to(device).eval()
    metadata = dict(expected_provenance(ids), runner=sha256(Path(__file__)),
                    torch=torch.__version__, cuda=torch.version.cuda,
                    device=torch.cuda.get_device_name(device),
                    num_tokens=int(model.num_tokens_range[1]), dtype=str(model.dtype))
    args.output.mkdir(parents=True, exist_ok=True)
    provenance = args.output / "provenance.json"
    if provenance.exists():
        if json.loads(provenance.read_text()) != metadata:
            raise ValueError("Cannot resume with changed data, model, code, or runtime")
    elif any(args.output.iterdir()):
        raise ValueError("Unrecognized export directory")
    else:
        write_record(provenance, metadata)
    expected = {f"nyu_{i:04}" for i in ids}
    if any(p.stem not in expected for pattern in ("nyu_*.json", "nyu_*.npy")
           for p in args.output.glob(pattern)):
        raise ValueError("Unexpected samples in export directory")

    with h5py.File(args.data, "r") as dataset:
        for position, image_id in enumerate(ids, 1):
            stem = args.output / f"nyu_{image_id:04}"
            record, array = stem.with_suffix(".json"), stem.with_suffix(".npy")
            if record.exists():
                metadata_row = json.loads(record.read_text())
                if metadata_row["image_id"] != image_id:
                    raise ValueError(f"Unexpected cached ID: {image_id}")
                verify_digest(array, metadata_row["depth_sha256"])
                continue
            rgb, gt = open_sample(dataset, image_id)
            image = torch.from_numpy(rgb).to(device=device, dtype=torch.float32)
            image = image.permute(2, 0, 1).contiguous().div_(255)
            depth = model.infer(image, **INFERENCE)["depth"].float().cpu().numpy()
            metrics = summarize_depth(depth, gt)
            partial = stem.with_suffix(".partial")
            with partial.open("wb") as stream:
                np.save(stream, depth, allow_pickle=False)
            partial.replace(array)
            write_record(record, dict(image_id=image_id, depth_sha256=sha256(array), **metrics))
            if position == 1 or position % 25 == 0 or position == len(ids):
                print(f"{position}/{len(ids)} exported, latest NYU ID {image_id}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "splits", "manifest", "source", "checkpoint", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.splits, SPLITS_SHA256)
    ids = fit_ids(args.manifest)
    if not set(ids) <= set(load_split(args.splits, "dev") + 1):
        raise ValueError("Unexpected images outside the official development set")
    collect(args, ids)


if __name__ == "__main__":
    main()
