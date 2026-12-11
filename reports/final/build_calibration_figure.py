#!/usr/bin/env python3
"""Render the three highest-error fit images from distinct scene types."""
import argparse
import json
from pathlib import Path
import sys

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from moge3_nyu_smoke import verify_digest
from nyu_protocol import CROP, evaluate_depth
from unidepth_assets import NYU_SHA256

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", required=True, type=Path)
parser.add_argument("--run", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
args = parser.parse_args()
verify_digest(args.data, NYU_SHA256)
diagnostics = ROOT / "assets" / "diagnostics"
freeze = json.loads((diagnostics / "moge3_calibration_freeze_20261210.json").read_text())
fit_ids = set(json.loads((diagnostics / "moge3_dev_scene_split_20261203.json").read_text())["fit_ids"])
residuals = ROOT / "results/part3-improvement/moge3_fixed1_residuals_20261210/summary.json"
cases = {}
for case in json.loads(residuals.read_text())["top_12_cases"]:
    cases.setdefault(case["scene_type"], case["image_id"])
    if len(cases) == 3:
        break
if len(cases) != 3 or not set(cases.values()) <= fit_ids:
    raise ValueError("Report cases must be drawn from registered fitting data")
scale = freeze["parameters"]["single_scale"]["scale"]
y0, y1, x0, x1 = CROP
crop = np.s_[y0:y1, x0:x1]
figure, axes = plt.subplots(3, 4, figsize=(10.2, 6.05), gridspec_kw={"wspace": .07, "hspace": .23})
figure.subplots_adjust(left=.015, right=.92, top=.94, bottom=.045)
depth_norm = Normalize(vmin=0, vmax=10)
title = ("RGB", "Filled reference", "MoGe-3, one step", "Frozen multiplier")
with h5py.File(args.data, "r") as data:
    for row, (scene, image_id) in enumerate(cases.items()):
        path = args.run / f"nyu_{image_id:04}.npy"
        verify_digest(path, freeze["fit_depth_sha256_by_id"][str(image_id)])
        rgb = data["images"][image_id - 1].transpose(2, 1, 0)
        gt = data["depths"][image_id - 1].T
        raw = np.load(path, allow_pickle=False)
        calibrated = np.clip(np.clip(raw.astype(np.float64), .001, 10) * scale, .001, 10)
        originals = (rgb, gt, raw, calibrated)
        labels = (f"NYU {image_id} | {scene.replace('_', ' ')}", "",
                  f"AbsRel {evaluate_depth(raw, gt)['abs_rel']:.3f}",
                  f"AbsRel {evaluate_depth(calibrated, gt)['abs_rel']:.3f}")
        for col, (axis, image, label) in enumerate(zip(axes[row], originals, labels, strict=True)):
            if col == 0:
                axis.imshow(image[crop])
            else:
                axis.imshow(image[crop], cmap="viridis", norm=depth_norm)
            if row == 0:
                axis.set_title(title[col], fontsize=13, pad=5, weight="medium")
            axis.set_axis_off()
            axis.text(.5, -.06, label, transform=axis.transAxes, ha="center", va="top", fontsize=11)
        print(scene, image_id, labels[2], labels[3])
cax = figure.add_axes([.942, .25, .011, .53])
bar = figure.colorbar(plt.cm.ScalarMappable(norm=depth_norm, cmap="viridis"), cax=cax, ticks=[0, 5, 10])
bar.set_label("Depth (m)", fontsize=11)
bar.ax.tick_params(labelsize=10)
figure.savefig(args.output, dpi=220, facecolor="white")
