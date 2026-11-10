"""Shared course NYU protocol, independent of the model and GPU runtime."""

import numpy as np
from scipy.io import loadmat

DEPTH_METERS_MIN = 0.001
DEPTH_METERS_MAX = 10.0
CROP = (45, 471, 41, 601)


def load_split(split_path, split):
    data = loadmat(split_path)
    arrays = {}
    for name, count in [('trainNdxs', 795), ('testNdxs', 654)]:
        raw = np.asarray(data[name]).reshape(-1)
        if not np.isfinite(raw).all() or not np.equal(raw, np.floor(raw)).all():
            raise ValueError(f'Noninteger NYU indices: {name}')
        values = raw.astype(np.int64) - 1
        if (len(values) != count or len(np.unique(values)) != count
                or np.any(values < 0) or np.any(values >= 1449)):
            raise ValueError(f'Invalid NYU indices: {name}')
        arrays[name] = values
    if len(np.intersect1d(arrays['trainNdxs'], arrays['testNdxs'])):
        raise ValueError('NYU development and test indices overlap')
    return arrays[{'dev': 'trainNdxs', 'test': 'testNdxs'}[split]]


def evaluate_depth(prediction, ground_truth):
    pred = np.asarray(prediction)
    gt = np.asarray(ground_truth)
    if pred.shape != (480, 640) or gt.shape != (480, 640):
        raise ValueError('NYU evaluation requires 480 x 640 arrays')
    if not np.isfinite(pred).all():
        raise ValueError('Non-finite prediction; do not remove failed pixels from evaluation')
    y0, y1, x0, x1 = CROP
    gt_crop = gt[y0:y1, x0:x1].astype(np.float64)
    pred_crop = np.clip(pred[y0:y1, x0:x1].astype(np.float64),
                        DEPTH_METERS_MIN, DEPTH_METERS_MAX)
    valid = (np.isfinite(gt_crop) & (gt_crop >= DEPTH_METERS_MIN)
             & (gt_crop <= DEPTH_METERS_MAX))
    if not np.any(valid):
        raise ValueError('No valid ground truth inside the NYU crop')
    gt_values, pred_values = gt_crop[valid], pred_crop[valid]
    ratio = np.maximum(gt_values / pred_values, pred_values / gt_values)
    return {
        'abs_rel': float(np.mean(np.abs(gt_values - pred_values) / gt_values)),
        'rmse_m': float(np.sqrt(np.mean((gt_values - pred_values) ** 2))),
        'delta1': float(np.mean(ratio < 1.25)),
        'valid_pixels': int(np.count_nonzero(valid)),
    }
