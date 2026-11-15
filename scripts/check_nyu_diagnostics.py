"""Small CPU checks for diagnostic support, boundary proxies and case rules."""
import json
from pathlib import Path
import numpy as np

from diagnose_nyu_dev import PLAN, choose_cases, metrics, region_masks, validate_summary
from nyu_protocol import evaluate_depth

plan = json.loads(PLAN.read_text())
gt = np.ones((15, 20), dtype=np.float64); gt[:, 10:] = 2.
masks = region_masks(gt, plan)
# Step endpoints at x9/10, radius3 -> exactly columns6..13.
assert np.array_equal(np.flatnonzero(masks['gt_boundary_band'][7]), np.arange(6, 14))
assert not np.any(masks['gt_boundary_band'] & masks['gt_nonboundary'])
assert np.array_equal(masks['gt_boundary_band'] | masks['gt_nonboundary'], masks['all'])
flat = region_masks(np.ones((15, 20)), plan)
assert not flat['gt_boundary_band'].any()
invalid = np.ones((15,20)); invalid[7,10] = np.nan
assert not region_masks(invalid, plan)['gt_boundary_band'].any(), 'Invalid GT must not seed a boundary'
values = np.array([[.001, 2, 4, 6, 10, 10.001, 0, np.nan]])
m = region_masks(values, plan)
bins = [v for k,v in m.items() if k.startswith('depth_')]
assert [int(b.sum()) for b in bins] == [1,1,1,2]
assert np.array_equal(np.stack(bins).sum(axis=0), m['all'].astype(int))
assert metrics(np.ones_like(gt), gt, np.zeros_like(gt,dtype=bool)) == {'valid_pixels':0}
assert metrics(gt*1.1,gt,np.ones_like(gt,dtype=bool))['signed_relative_error'] > 0
assert metrics(gt*.9,gt,np.ones_like(gt,dtype=bool))['signed_relative_error'] < 0
pred = np.ones((480,640)); target = pred.copy(); pred[0,0] = np.nan
try: evaluate_depth(pred,target)
except ValueError: pass
else: raise AssertionError('Non-finite prediction outside crop must fail')
rows=[{'abs_rel':v,'boundary_pixels':1000,'nonboundary_pixels':1000,'boundary_minus_nonboundary_abs_rel':gap,'index_matlab_one_based':i+1} for i,(v,gap) in enumerate([(0.1,.1),(.2,.2),(.3,.3),(.4,.4),(.5,.5),(.9,.6)])]
cases=choose_cases(rows,500)
assert [c['position'] for c in cases][:3] == [5,4,3]
assert len({c['position'] for c in cases})==len(cases)
assert 'largest_boundary_gap' in cases[0]['selection_reasons']
for summary in [{'split':'test','sample_count':654},{'split':'dev','sample_count':20}]:
 try: validate_summary(summary,np.arange(795))
 except ValueError: pass
 else: raise AssertionError('Test/incomplete run must be rejected before data access')
print('NYU_DIAGNOSTIC_CONTRACT_OK: invalid/finite support, exact boundary width, bin endpoints, signed bias, case selection and test-run rejection')

# Compact research evidence can be checked in CI without any dataset/prediction array.
import csv
import hashlib
root = Path(__file__).resolve().parents[1]
archive = root / 'results/part3-diagnostics/dev795_20261115'
summary = json.loads((archive/'summary.json').read_text())
provenance = json.loads((archive/'archive_provenance.json').read_text())
for name, entry in provenance['files'].items():
    assert hashlib.sha256((archive/name).read_bytes()).hexdigest() == entry['sha256'], name
assert summary['split'] == 'dev' and summary['sample_count'] == 795
assert summary['stop_after_diagnosis'] and not summary['test_predictions_opened'] and not summary['test_GT_RGB_rows_read']
assert not summary['model_inference_run'] and not summary['parameters_fitted_or_searched'] and not summary['improvement_or_ablation_run']
assert summary['input_sha256']['plan'] == hashlib.sha256(PLAN.read_bytes()).hexdigest()
assert summary['input_sha256']['predictions'] == json.loads((root/'results/part2a-nyu/development_numeric_audit.json').read_text())['runs'][0]['downloaded_files_sha256']['pred_depths.npy']
images = list(csv.DictReader((archive/'per_image.csv').open()))
regional = list(csv.DictReader((archive/'regional_per_image.csv').open()))
base = list(csv.DictReader((root/'results/part2a-nyu/dev795/per_image_metrics.csv').open()))
assert len(images) == len(base) == 795
by_position = {}
for row in regional:
    by_position.setdefault(int(row['position']), {})[row['group']] = row
for i, (row, original) in enumerate(zip(images, base)):
    assert int(row['position']) == i and row['index_zero_based'] == original['index_zero_based']
    for key in ['abs_rel','rmse_m','delta1']:
        assert abs(float(row[key])-float(original[key])) < 1e-12
    groups = by_position[i]; total = int(groups['all']['valid_pixels'])
    assert sum(int(r['valid_pixels']) for k,r in groups.items() if k.startswith('depth_')) == total
    assert sum(int(groups[k]['valid_pixels']) for k in ['gt_boundary_band','gt_nonboundary']) == total
    weighted = sum(int(groups[k]['valid_pixels'])*float(groups[k]['abs_rel']) for k in ['gt_boundary_band','gt_nonboundary'])/total
    assert abs(weighted-float(row['abs_rel'])) < 1e-12
for group in summary['regions']:
    entries = [r for r in regional if r['group']==group['group'] and int(r['valid_pixels'])]
    assert len(entries) == group['images_present']
    assert sum(int(r['valid_pixels']) for r in entries) == group['total_valid_pixels']
    for key in ['abs_rel','rmse_m','delta1','signed_relative_error']:
        assert abs(np.mean([float(r[key]) for r in entries])-group[key]) < 1e-12
for case in summary['cases']:
    assert case['index_matlab_one_based'] == int(images[case['position']]['index_matlab_one_based'])
    assert (archive/case['figure']).is_file()
print('NYU_DIAGNOSTIC_ARCHIVE_OK: all compact hashes, dev-only provenance, frozen baseline agreement,795 disjoint supports and regional image-equal means; no full data re-evaluation')
