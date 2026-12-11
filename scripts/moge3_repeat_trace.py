#!/usr/bin/env python3
"""Trace the source of fixed-step variation on registered NYU development image 497."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

import h5py
import torch
from moge.model import v3

from moge3_nyu_smoke import SOURCE, WEIGHT, open_sample, verify_digest, verify_source
from unidepth_assets import NYU_SHA256


def differences(reference, other):
    delta = (reference.double() - other.double()).abs()
    return dict(shape=list(delta.shape), different=int(torch.count_nonzero(delta)),
                max_abs=float(delta.max()), mean_abs=float(delta.mean()))


def capture_refinement(model, image):
    trace = []
    voxelize = model._voxelize

    def save_voxels(point_coord):
        features, coords, shape, logz = voxelize(point_coord)
        trace.append(dict(features=features.detach().clone(), coords=coords.detach().clone(),
                          input_logz=logz.detach().clone(), shape=shape))
        return features, coords, shape, logz

    def save_refiner(module, inputs, output):
        trace[-1]["encoder"] = inputs[3].detach().clone()
        trace[-1]["refiner_output"] = output.detach().clone()

    hook = model.refiner.register_forward_hook(save_refiner)
    try:
        with patch.object(model, "_voxelize", side_effect=save_voxels):
            result = model.infer(image, refine_steps=3, return_per_step=True, apply_mask=False)
    finally:
        hook.remove()
    return trace, result["depth_per_step"]


def replay(refiner, stage):
    args = (stage["features"], stage["coords"], stage["shape"], stage["encoder"])
    layers = {}
    hooks = []

    def save(name):
        def hook(module, inputs, output):
            tensors = (output,) if isinstance(output, torch.Tensor) else output
            layers[name] = [x.detach().cpu() for x in tensors if isinstance(x, torch.Tensor)]
        return hook

    # Inspect the first convolution stage and subsequent pooling in execution order.
    for name in ("input_proj", "down_stages.0.0", "downsample_blocks.0",
                 "down_stages.1.0", "downsample_blocks.1", "out_proj"):
        if name in dict(refiner.named_modules()):
            hooks.append(refiner.get_submodule(name).register_forward_hook(save(name)))
    try:
        output = refiner(*args)
    finally:
        for hook in hooks:
            hook.remove()
    return output, layers


@torch.inference_mode()
def investigate(model, image):
    reference, depths = capture_refinement(model, image)
    comparisons = []
    for _ in range(4):
        stages, output = capture_refinement(model, image)
        comparisons.append(dict(
            stages=[{key: differences(before[key], after[key]) for key in
                     ("input_logz", "coords", "encoder", "refiner_output")}
                    for before, after in zip(reference, stages, strict=True)],
            depth=[differences(before, after) for before, after in zip(depths, output, strict=True)]))
    replays = []
    for stage in reference:
        base, base_layers = replay(model.refiner, stage)
        trials = []
        for _ in range(3):
            output, layers = replay(model.refiner, stage)
            trials.append(dict(output=differences(base, output),
                               layers={name: [differences(x, y) for x, y in zip(
                                   base_layers[name], layers[name], strict=True)]
                                   for name in base_layers if all(
                                       x.shape == y.shape for x, y in zip(
                                           base_layers[name], layers[name], strict=True))}))
        replays.append(trials)
    return dict(image_id=497, source=SOURCE, checkpoint_sha256=WEIGHT,
                torch=torch.__version__, cuda=torch.version.cuda,
                device=torch.cuda.get_device_name(0), full_passes=comparisons,
                frozen_refiner_inputs=replays)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "source", "checkpoint", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(args.checkpoint, WEIGHT)
    verify_source(args.source)
    if not Path(v3.__file__).resolve().is_relative_to(args.source.resolve() / "moge"):
        raise ValueError("MoGe import does not match the fixed checkout")
    with h5py.File(args.data, "r") as dataset:
        rgb, _ = open_sample(dataset, 497)
    model = v3.MoGeModel.from_pretrained(args.checkpoint).cuda().eval()
    image = torch.from_numpy(rgb).cuda().permute(2, 0, 1).contiguous().float().div_(255)
    report = investigate(model, image)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(f"Saved {args.output.name}")


if __name__ == "__main__":
    main()
