#!/usr/bin/env python3
"""Run the pinned official MoGe-2 ViT-L on the registered NYU fit623 images."""
import argparse
import json
from pathlib import Path

import h5py
import numpy as np

from moge3_fit_scores import fit_ids, summarize_depth, write_record
from moge3_nyu_smoke import MANIFEST, SOURCE, open_sample, verify_digest, verify_source
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256, SPLITS_SHA256, sha256

REPO = "Ruicheng/moge-2-vitl"
REVISION = "39c4d5e957afe587e04eec59dc2bcc3be5ecd968"
WEIGHT = "3eefd4abb2102f38f12b2d1992e5ff15e4923e5431c67dd494afe157e0111cd5"


def collect(args, ids):
    import torch
    from moge.model import v2

    verify_source(args.source)
    verify_digest(args.checkpoint, WEIGHT)
    if not Path(v2.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("MoGe import does not match the pinned editable checkout")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    device = torch.device("cuda:0")
    config = dict(resolution_level=9, apply_mask=False, fov_x=None, use_fp16=False)
    model = v2.MoGeModel.from_pretrained(args.checkpoint).to(device).eval()
    if not hasattr(model, "scale_head"):
        raise ValueError("Checkpoint has no metric-scale head")
    provenance = dict(model_repo=REPO, model_revision=REVISION, checkpoint=WEIGHT, source=SOURCE,
                      data=NYU_SHA256, split=SPLITS_SHA256, manifest=MANIFEST,
                      count=len(ids), sample_ids=ids, config=config,
                      num_tokens=int(model.num_tokens_range[1]), dtype=str(model.dtype),
                      torch=torch.__version__, cuda=torch.version.cuda,
                      device=torch.cuda.get_device_name(device), runner=sha256(Path(__file__)))
    args.output.mkdir(parents=True, exist_ok=True)
    provenance_path = args.output / "provenance.json"
    if provenance_path.exists():
        if json.loads(provenance_path.read_text()) != provenance:
            raise ValueError("Run provenance mismatch")
    elif any(args.output.iterdir()):
        raise ValueError("Unrecognized output directory with existing contents")
    else:
        write_record(provenance_path, provenance)
    expected = {f"nyu_{i:04}" for i in ids}
    if any(path.stem not in expected for path in args.output.glob("nyu_*.json")):
        raise ValueError("Unexpected sample records")
    print(f"MoGe-2 token count at level 9: {provenance['num_tokens']}", flush=True)
    with h5py.File(args.data, "r") as dataset:
        for position, image_id in enumerate(ids, start=1):
            stem = args.output / f"nyu_{image_id:04}"
            record = stem.with_suffix(".json")
            array = stem.with_suffix(".npy")
            if record.exists():
                stored = json.loads(record.read_text())
                if stored["image_id"] != image_id or stored["depth_sha256"] != sha256(array):
                    raise ValueError(f"Invalid cached output: {image_id}")
                continue
            rgb, gt = open_sample(dataset, image_id)
            image = torch.from_numpy(rgb).to(device=device, dtype=torch.float32)
            image = image.permute(2, 0, 1).contiguous().div_(255)
            depth = model.infer(image, **config)["depth"].float().cpu().numpy()
            metrics = summarize_depth(depth, gt)
            partial = stem.with_suffix(".partial")
            with partial.open("wb") as stream:
                np.save(stream, depth, allow_pickle=False)
            partial.replace(array)
            write_record(record, dict(image_id=image_id, depth_sha256=sha256(array), **metrics))
            if position == 1 or position % 25 == 0 or position == len(ids):
                print(f"{position}/{len(ids)} complete, latest NYU ID {image_id}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "splits", "manifest", "source", "checkpoint", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true", help="Run only registered fit image 497")
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.splits, SPLITS_SHA256)
    ids = fit_ids(args.manifest)
    if not set(ids) <= set(load_split(args.splits, "dev") + 1):
        raise ValueError("Unexpected images outside the official development set")
    if args.smoke:
        if 497 not in ids:
            raise ValueError("Smoke image must be in fit623")
        ids = [497]
    collect(args, ids)


if __name__ == "__main__":
    main()
