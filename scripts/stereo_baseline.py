"""Course Part 1-A: SGBM, metric conversion, validity-aware evaluation, figures."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import platform
from pathlib import Path
import sys
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def read_pfm(path):
    with Path(path).open("rb") as stream:
        def header():
            while True:
                line = stream.readline()
                if not line:
                    raise ValueError(f"Truncated PFM header: {path}")
                line = line.strip()
                if line and not line.startswith(b"#"):
                    return line
        if header() != b"Pf":
            raise ValueError("Expected a single-channel PFM")
        width, height = map(int, header().split())
        scale = float(header())
        if not np.isfinite(scale) or scale == 0:
            raise ValueError("Invalid PFM scale")
        values = np.frombuffer(stream.read(), dtype="<f4" if scale < 0 else ">f4")
    if values.size != width * height:
        raise ValueError(f"Incorrect PFM payload: {path}")
    # Match Middlebury SDK 1.6, ImageIO.cpp::ReadFilePFM: only the sign
    # of the header scale controls endianness. Payload values are pixel disparities;
    # multiplying by the header magnitude (often 0.003922) corrupts their units.
    return np.flipud(values.reshape(height, width)).astype(np.float32)


def read_calibration(path):
    entries = {}
    for line in Path(path).read_text().splitlines():
        if "=" in line:
            name, value = line.split("=", 1)
            entries[name.strip()] = value.strip()
    matrix = np.fromstring(entries["cam0"].strip("[]").replace(";", " "), sep=" ").reshape(3, 3)
    return {"focal_px": float(matrix[0, 0]), "baseline_mm": float(entries["baseline"]),
            "doffs": float(entries["doffs"]), "width": int(entries["width"]),
            "height": int(entries["height"]), "ndisp": int(entries["ndisp"])}


def depth_from_disparity(disparity, valid, focal_px, baseline_mm, doffs):
    denominator = disparity + doffs
    depth_valid = valid & np.isfinite(denominator) & (denominator > 0)
    depth = np.full(disparity.shape, np.nan, dtype=np.float32)
    depth[depth_valid] = focal_px * baseline_mm / denominator[depth_valid] / 1000.0
    return depth, depth_valid


def disparity_metrics(prediction, truth, prediction_valid):
    if prediction.shape != truth.shape or prediction_valid.shape != truth.shape:
        raise ValueError("Prediction, truth and validity must have matching shapes")
    gt_valid = np.isfinite(truth) & (truth > 0)
    evaluated = gt_valid & prediction_valid & np.isfinite(prediction)
    if not gt_valid.any() or not evaluated.any():
        raise ValueError("No valid ground truth or no evaluable predictions")
    absolute_error = np.abs(prediction[evaluated].astype(np.float64) - truth[evaluated])
    return {"mae_px": float(absolute_error.mean()),
            "valid_fraction": float(evaluated.sum() / gt_valid.sum()),
            "gt_valid_pixels": int(gt_valid.sum()), "evaluated_pixels": int(evaluated.sum()),
            "absolute_error_sum_px": float(absolute_error.sum())}


def colorize(values, valid, lower, upper):
    scaled = np.zeros(values.shape, dtype=np.uint8)
    scaled[valid] = np.clip((values[valid] - lower) / max(upper - lower, 1e-6) * 255, 0, 255)
    rgb = cv2.cvtColor(cv2.applyColorMap(scaled, cv2.COLORMAP_TURBO), cv2.COLOR_BGR2RGB)
    rgb[~valid] = 0
    return rgb


def make_figure(rgb, truth, prediction, valid, depth, depth_valid, scene, metrics, target):
    gt_valid = np.isfinite(truth) & (truth > 0)
    low, high = np.percentile(truth[gt_valid], [1, 99])
    dlow, dhigh = np.percentile(depth[depth_valid], [1, 99])
    evaluated = gt_valid & valid
    error = np.zeros_like(truth)
    error[evaluated] = np.abs(prediction[evaluated] - truth[evaluated])
    ehigh = max(1.0, float(np.percentile(error[evaluated], 95)))
    # Display ranges are for figures only; quantitative metrics use raw float arrays.
    panels = [
        (rgb, "Left RGB", "Input at original quarter resolution"),
        (colorize(truth, gt_valid, low, high), "Ground-truth disparity", f"{low:.1f} to {high:.1f} px; black = invalid"),
        (colorize(prediction, valid, low, high), "SGBM disparity", "Same color range as ground truth"),
        (np.repeat((~valid)[..., None], 3, axis=2).astype(np.uint8) * 255,
         "Invalid predictions", "White = invalid; black = valid"),
        (colorize(depth, depth_valid, dlow, dhigh), "Depth from calibration", f"{dlow:.2f} to {dhigh:.2f} m; black = invalid"),
        (colorize(error, evaluated, 0, ehigh), "Absolute disparity error", f"0 to {ehigh:.1f} px; black = not evaluated"),
    ]
    width = 420
    height = round(rgb.shape[0] * width / rgb.shape[1])
    tile_height = height + 64
    sheet = Image.new("RGB", (3 * width, 2 * tile_height + 78), "white")
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.load_default(size=23)
    font = ImageFont.load_default(size=18)
    small = ImageFont.load_default(size=15)
    draw.text((14, 10), f"{scene} | CPU StereoSGBM baseline", fill="black", font=title_font)
    draw.text((14, 43), f"MAE = {metrics['mae_px']:.3f} px | Valid GT coverage = {metrics['valid_fraction']:.1%}", fill="black", font=font)
    for i, (array, title, subtitle) in enumerate(panels):
        x, y = (i % 3) * width, (i // 3) * tile_height + 78
        draw.text((x + 9, y + 5), title, fill="black", font=font)
        draw.text((x + 9, y + 30), subtitle, fill="#444444", font=small)
        sheet.paste(Image.fromarray(array).resize((width - 12, height), Image.Resampling.NEAREST), (x + 6, y + 58))
    sheet.save(target)


def run_scene(scene, output, repeats):
    calibration = read_calibration(scene / "calib.txt")
    left = cv2.imread(str(scene / "im0.png"))
    right = cv2.imread(str(scene / "im1.png"))
    if left is None or right is None or left.shape != right.shape:
        raise ValueError(f"Invalid stereo inputs for {scene.name}")
    if left.shape[:2] != (calibration["height"], calibration["width"]):
        raise ValueError("Image dimensions do not match quarter-resolution calibration")
    gray_l = cv2.cvtColor(left, cv2.COLOR_BGR2GRAY)
    gray_r = cv2.cvtColor(right, cv2.COLOR_BGR2GRAY)
    # Use supplied calibration metadata, never search the ground truth for a disparity range.
    num_disparities = int(np.ceil(calibration["ndisp"] / 16) * 16)
    if num_disparities >= left.shape[1]:
        raise ValueError("Disparity search range is too large for this image")
    parameters = {"minDisparity": 0, "numDisparities": num_disparities, "blockSize": 5,
                  "P1": 8 * 5 ** 2, "P2": 32 * 5 ** 2, "disp12MaxDiff": 1,
                  "preFilterCap": 31, "uniquenessRatio": 10, "speckleWindowSize": 100,
                  "speckleRange": 2, "mode": cv2.STEREO_SGBM_MODE_SGBM_3WAY}
    matcher = cv2.StereoSGBM_create(**parameters)
    matcher.compute(gray_l, gray_r)  # One untimed warmup per scene.
    elapsed = []
    for _ in range(repeats):
        start = time.perf_counter()
        raw = matcher.compute(gray_l, gray_r)
        elapsed.append(time.perf_counter() - start)
    valid = raw > (parameters["minDisparity"] - 1) * 16
    prediction = raw.astype(np.float32) / 16.0
    prediction[~valid] = np.nan
    depth, depth_valid = depth_from_disparity(prediction, valid, calibration["focal_px"],
                                             calibration["baseline_mm"], calibration["doffs"])
    truth = read_pfm(scene / "disp0GT.pfm")
    metrics = {"scene": scene.name, **disparity_metrics(prediction, truth, valid),
               "width": left.shape[1], "height": left.shape[0], "num_disparities": num_disparities,
               "matcher_seconds_mean": float(np.mean(elapsed)),
               "matcher_seconds_std": float(np.std(elapsed)), "gpu_peak_memory_bytes": None}
    target = output / scene.name
    target.mkdir()
    np.savez_compressed(target / "predictions.npz", raw_disparity_fixed16=raw,
                        disparity_px=prediction, depth_m=depth, prediction_valid=valid,
                        depth_valid=depth_valid, gt_valid=np.isfinite(truth) & (truth > 0))
    (target / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n")
    (target / "config.json").write_text(json.dumps({"calibration": calibration, "sgbm": parameters,
                                                  "matcher_seconds": elapsed}, indent=2) + "\n")
    make_figure(cv2.cvtColor(left, cv2.COLOR_BGR2RGB), truth, prediction, valid, depth,
                depth_valid, scene.name, metrics, target / "comparison.png")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", help="One scene; omit to evaluate all 15")
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("repeats must be positive")
    source = ROOT / "data" / "middlebury" / "trainingQ"
    scenes = sorted(p for p in source.iterdir() if p.is_dir())
    if len(scenes) != 15:
        raise ValueError("Prepare all 15 scenes before running")
    if args.scene:
        scenes = [p for p in scenes if p.name == args.scene]
        if not scenes:
            parser.error("Unknown scene")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    cv2.setNumThreads(1)
    cv2.ocl.setUseOpenCL(False)
    records = []
    for scene in scenes:
        record = run_scene(scene, output, args.repeats)
        records.append(record)
        print(f"{scene.name}: MAE={record['mae_px']:.4f} px, coverage={record['valid_fraction']:.2%}", flush=True)
    with (output / "metrics.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    summary = {"scene_count": len(records),
               "scene_equal_mean_mae_px": float(np.mean([r["mae_px"] for r in records])),
               "scene_equal_mean_valid_fraction": float(np.mean([r["valid_fraction"] for r in records])),
               "pixel_weighted_mae_px": sum(r["absolute_error_sum_px"] for r in records) / sum(r["evaluated_pixels"] for r in records),
               "pixel_weighted_valid_fraction": sum(r["evaluated_pixels"] for r in records) / sum(r["gt_valid_pixels"] for r in records),
               "scene_equal_mean_matcher_seconds": float(np.mean([r["matcher_seconds_mean"] for r in records])),
               "validity_rule": "raw_fixed16 > (minDisparity - 1) * 16; finite prediction",
               "gt_rule": "finite disparity > 0; all such pixels, including occlusions",
               "mae_support": "Intersection of GT-valid and prediction-valid pixels",
               "coverage_denominator": "All GT-valid pixels",
               "timing_scope": "CPU matcher.compute only; excludes loading, gray conversion, depth conversion and output; 1 warmup per scene",
               "gpu_memory": "Not applicable: CPU-only matcher"}
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    environment = {"created_utc": datetime.now(timezone.utc).isoformat(), "platform": platform.platform(),
                   "machine": platform.machine(), "python": sys.version, "numpy": np.__version__,
                   "opencv": cv2.__version__, "opencv_threads": cv2.getNumThreads(),
                   "opencl": cv2.ocl.useOpenCL(), "command": sys.argv,
                   "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   "data_manifest_sha256": hashlib.sha256((source.parent / "downloads.json").read_bytes()).hexdigest()}
    (output / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
