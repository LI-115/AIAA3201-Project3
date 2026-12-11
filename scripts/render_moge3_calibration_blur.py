#!/usr/bin/env python3
"""Render the three registered development scenes with identical blur settings."""
import argparse
import json
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from depth_application import CONFIG, focus_distance, render_blur
from evaluate_moge3_single_scale_test654 import FREEZE_HASH
from moge3_nyu_smoke import MANIFEST, verify_digest
from nyu_protocol import DEPTH_METERS_MAX, DEPTH_METERS_MIN
from unidepth_assets import NYU_SHA256, sha256

ROOT = Path(__file__).resolve().parents[1]
CONFIRM = ROOT / "results/part3-improvement/moge3_calibration_confirm172_20261210/summary.json"
MANIFEST_PATH = ROOT / "assets/diagnostics/moge3_dev_scene_split_20261203.json"
FREEZE = ROOT / "assets/diagnostics/moge3_calibration_freeze_20261210.json"


def render_case(rgb, depth, case, settings, scale):
    depth = np.clip(depth.astype(np.float64), DEPTH_METERS_MIN, DEPTH_METERS_MAX)
    after = np.clip(depth * scale, DEPTH_METERS_MIN, DEPTH_METERS_MAX)
    focus = focus_distance(depth, case["focus_xy"], settings["focus_patch_radius_px"])
    colors = rgb.astype(np.float64)
    sigma = settings["max_blur_sigma_px"]
    blurred = gaussian_filter(colors, sigma=(sigma, sigma, 0), mode="reflect")
    settings_pair = (focus, settings["sharp_margin_m"], settings["blur_ramp_width_m"])
    raw, calibrated = [render_blur(colors, blurred, d, *settings_pair) for d in (depth, after)]
    difference = np.abs(raw.astype(np.int16) - calibrated.astype(np.int16))
    changed = difference.max(axis=2) >= settings["display_change_threshold_dn"]
    x0, y0, x1, y1 = case["roi_xyxy"]
    roi = np.s_[y0:y1, x0:x1]
    return raw, calibrated, dict(shared_focus_m=focus, changed_fraction=float(changed.mean()),
                                 crop_changed_fraction=float(changed[roi].mean()),
                                 mean_absolute_rgb_dn=float(difference.mean()),
                                 max_absolute_rgb_dn=int(difference.max()))


def report_panel(cases, output):
    figure, axes = plt.subplots(len(cases), 5, figsize=(12.4, 6.2), layout="constrained")
    titles = ("Input RGB", "Blur: original", "Blur: calibrated", "Original crop", "Calibrated crop")
    for row, (case, rgb, raw, calibrated) in enumerate(cases):
        x0, y0, x1, y1 = case["roi_xyxy"]
        roi = np.s_[y0:y1, x0:x1]
        panels = (rgb, raw, calibrated, raw[roi], calibrated[roi])
        for col, (axis, panel) in enumerate(zip(axes[row], panels, strict=True)):
            axis.imshow(panel, interpolation="nearest")
            if col == 0:
                axis.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                                         ec="#ffd166", lw=1.1))
                axis.scatter(*case["focus_xy"], s=40, c="#ffd166", marker="+", linewidths=1.4)
                axis.text(.5, -.05, f'{case["label"]} · {case["shared_focus_m"]:.2f} m',
                          transform=axis.transAxes, ha="center", va="top", fontsize=10)
            if row == 0:
                axis.set_title(titles[col], fontsize=13, weight="medium")
            axis.axis("off")
    figure.savefig(output, dpi=190, facecolor="white")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "fit-run", "confirm-run", "output"):
        parser.add_argument(f"--{arg}", type=Path, required=True)
    args = parser.parse_args()
    verify_digest(args.data, NYU_SHA256)
    verify_digest(FREEZE, FREEZE_HASH)
    verify_digest(MANIFEST_PATH, MANIFEST)
    split = json.loads(MANIFEST_PATH.read_text())
    settings = json.loads(CONFIG.read_text())
    freeze = json.loads(FREEZE.read_text())
    confirm = json.loads(CONFIRM.read_text())
    if confirm["freeze_sha256"] != FREEZE_HASH:
        raise ValueError("Unexpected confirm prediction provenance")
    scale = freeze["parameters"]["single_scale"]["scale"]
    args.output.mkdir(parents=True, exist_ok=False)
    cases = []
    with h5py.File(args.data, "r") as data:
        for case in settings["cases"]:
            image_id = case["index_matlab_one_based"]
            if image_id in split["fit_ids"]:
                root, key, expected = args.fit_run, "fit623", freeze["fit_depth_sha256_by_id"][str(image_id)]
            elif image_id in split["confirm_ids"]:
                root, key, expected = args.confirm_run, "confirm172", confirm["depth_sha256_by_id"][str(image_id)]
            else:
                raise ValueError(f"Unexpected image outside registered development sets: {image_id}")
            path = root / f"nyu_{image_id:04}.npy"
            verify_digest(path, expected)
            depth = np.load(path, allow_pickle=False)
            rgb = np.asarray(data["images"][image_id - 1]).transpose(2, 1, 0)
            if depth.shape != (480, 640) or depth.dtype != np.float32 or not np.isfinite(depth).all():
                raise ValueError(f"Invalid saved MoGe-3 depth: {image_id}")
            original, calibrated, stats = render_case(rgb, depth, case, settings, scale)
            files = {}
            for tag, image in (("rgb", rgb), ("original_blur", original), ("calibrated_blur", calibrated)):
                file = args.output / f"nyu_{image_id:04}_{tag}.png"
                Image.fromarray(image).save(file)
                files[file.name] = sha256(file)
            cases.append((dict(case, split=key, depth_sha256=expected, files_sha256=files, **stats),
                          rgb, original, calibrated))
    panel = args.output / "moge3_calibration_blur_development.png"
    report_panel(cases, panel)
    summary = dict(scope="Three registered NYU development image pairs; RGB rendering only",
                   data_sha256=NYU_SHA256, freeze_sha256=FREEZE_HASH, scale=scale,
                   rendering_settings=settings, panel_sha256=sha256(panel),
                   cases=[case for case, *_ in cases])
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print(json.dumps(summary["cases"], indent=2))


if __name__ == "__main__":
    main()
