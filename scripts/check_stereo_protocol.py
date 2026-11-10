"""Small independent fixtures for units, PFM orientation and validity/coverage."""

from pathlib import Path
import tempfile
import numpy as np

from stereo_baseline import depth_from_disparity, disparity_metrics, read_pfm


def main():
    # 1000 px focal length * 100 mm baseline / (40 + 10) px = 2000 mm = 2 m.
    prediction = np.array([[40.0, -10.0, np.nan]], dtype=np.float32)
    depth, valid = depth_from_disparity(prediction, np.array([[True, True, False]]), 1000, 100, 10)
    assert depth[0, 0] == 2.0 and valid.tolist() == [[True, False, False]]
    assert np.isnan(depth[0, 1:]).all()
    # An invalid prediction still counts in the coverage denominator.
    truth = np.array([[1, 4, 6, 0, np.inf]], dtype=np.float32)
    pred = np.array([[2, 2, np.nan, 9, 9]], dtype=np.float32)
    result = disparity_metrics(pred, truth, np.array([[True, True, False, True, True]]))
    assert result["mae_px"] == 1.5
    assert result["valid_fraction"] == 2 / 3
    assert result["gt_valid_pixels"] == 3 and result["evaluated_pixels"] == 2
    ideal = disparity_metrics(truth, truth, np.isfinite(truth))
    assert ideal["mae_px"] == 0 and ideal["valid_fraction"] == 1
    # PFM stores rows from bottom to top; test both endian conventions independently.
    expected = np.array([[1, 2], [3, 4]], dtype=np.float32)
    with tempfile.TemporaryDirectory() as folder:
        for endian, scale in [("<f4", "-1.0"), (">f4", "1.0"), ("<f4", "-0.003922")]:
            path = Path(folder) / "sample.pfm"
            path.write_bytes(f"Pf\n2 2\n{scale}\n".encode() + np.array([[3, 4], [1, 2]], dtype=endian).tobytes())
            np.testing.assert_array_equal(read_pfm(path), expected)
    print("PASS: metric units, invalid depth, coverage denominator, ideal prediction, Middlebury PFM orientation/endian/header magnitude")


if __name__ == "__main__":
    main()
