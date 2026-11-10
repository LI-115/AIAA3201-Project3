#!/usr/bin/env python3
"""Check NYU metrics against analytically known examples before GPU inference."""

import numpy as np

from nyu_protocol import evaluate_depth


def main():
    gt = np.full((480, 640), 2.0, dtype=np.float64)
    perfect = evaluate_depth(gt, gt)
    assert perfect == {'abs_rel': 0.0, 'rmse_m': 0.0, 'delta1': 1.0,
                       'valid_pixels': 426 * 560}, perfect
    doubled = evaluate_depth(2 * gt, gt)
    assert doubled['abs_rel'] == 1.0 and doubled['rmse_m'] == 2.0
    assert doubled['delta1'] == 0.0

    # Outside-crop errors must not change the score.
    pred = gt.copy()
    pred[:45] = 1000
    pred[471:] = 1000
    pred[:, :41] = 1000
    pred[:, 601:] = 1000
    assert evaluate_depth(pred, gt) == perfect

    # Invalid truth is excluded; finite predictions are clipped to [0.001, 10].
    sparse_gt = np.zeros_like(gt)
    sparse_gt[45, 41:44] = [10.0, 0.001, np.nan]
    sparse_pred = np.ones_like(gt)
    sparse_pred[45, 41:43] = [20.0, -1.0]
    sparse = evaluate_depth(sparse_pred, sparse_gt)
    assert sparse == {'abs_rel': 0.0, 'rmse_m': 0.0, 'delta1': 1.0,
                      'valid_pixels': 2}, sparse

    # Delta1 uses a strict threshold, and non-finite predictions fail explicitly.
    assert evaluate_depth(np.full_like(gt, 2.5), gt)['delta1'] == 0.0
    for value in [np.nan, np.inf]:
        pred = gt.copy()
        pred[0, 0] = value
        try:
            evaluate_depth(pred, gt)
        except ValueError:
            pass
        else:
            raise AssertionError('A non-finite prediction was silently accepted')
    try:
        evaluate_depth(gt, np.zeros_like(gt))
    except ValueError:
        pass
    else:
        raise AssertionError('Empty valid ground truth was silently accepted')
    print('NYU_PROTOCOL_OK: identity, scale error, crop, range, delta1, and failure cases')


if __name__ == '__main__':
    main()
