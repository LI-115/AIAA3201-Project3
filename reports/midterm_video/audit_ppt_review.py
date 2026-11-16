"""Read-only final package/content checks for the small v6 review revision."""
import argparse
import hashlib
import json
from pathlib import Path
import posixpath
import re
import xml.etree.ElementTree as E
import zipfile

p = argparse.ArgumentParser()
for key in ['input', 'source', 'receipt', 'media-dir', 'output']:
    p.add_argument('--' + key, type=Path, required=True)
a = p.parse_args()
ns = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def digest(b):
    return hashlib.sha256(b).hexdigest()
def chart_values(z):
    return [[v.text for v in E.fromstring(z.read(n)).findall('.//c:numCache/c:pt/c:v', ns)]
            for n in sorted(z.namelist()) if re.fullmatch(r'ppt/slides/charts/chart\d+\.xml', n)]
def table_body(root):
    return [[' '.join(t.text or '' for t in c.findall('.//a:t', ns))
             for c in row.findall('a:tc', ns)] for row in root.findall('.//a:tbl/a:tr', ns)][1:]
with zipfile.ZipFile(a.input) as z, zipfile.ZipFile(a.source) as old:
    names = z.namelist()
    roots = [E.fromstring(z.read(f'ppt/slides/slide{i}.xml')) for i in range(1, 11)]
    assert sum(bool(re.fullmatch(r'ppt/slides/slide\d+\.xml', n)) for n in names) == 10
    texts = [' '.join(t.text or '' for t in s.findall('.//a:t', ns)) for s in roots]
    requirements = {1: ['How it works', 'Match left/right', 'Disparity + calibration',
                        'Single RGB image', 'DAV2: per frame', 'VDA: jointly over time',
                        'Stereo: left image', 'Stereo: right image'],
                    3: ['AbsRel ↓', 'RMSE (m) ↓', 'δ1 ↑'],
                    5: ['Boundary regions have higher local error', 'but most error lies elsewhere'],
                    9: ['Target: existing UniDepthV2 depth predictions',
                        'Inputs: corresponding RGB image + frozen depth prediction',
                        'Proposed: RGB-guided local depth post-processing',
                        'nonboundary', 'runtime', 'Freeze first']}
    for i, needles in requirements.items():
        for needle in needles:
            assert needle in texts[i], (i + 1, needle)
    for i in [3, 4, 6]:
        assert 'Yellow box = evaluation crop' in texts[i]
    assert 'Automatic playback' not in texts[7]
    for needle in ['KamSeng LEI', '50024680', 'Zixiang Zeng', '50026535']:
        assert needle in texts[0]
    pngs = [n for n in names if n.startswith('ppt/media/') and n.endswith('.png')]
    assert all(z.read(n).startswith(b'\x89PNG\r\n\x1a\n') for n in pngs)
    pics = sum(len(x.findall('.//p:pic', ns)) for x in roots)
    tables = [i + 1 for i, x in enumerate(roots) if x.findall('.//a:tbl', ns)]
    charts = [i + 1 for i, x in enumerate(roots) if x.findall('.//c:chart', ns)]
    assert (pics, tables, charts) == (17, [2, 4, 9, 10], [6])
    assert sum(n.endswith('.xlsx') for n in names) == 2
    assert sum(bool(re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml', n)) for n in names) == 10
    assert chart_values(z) == chart_values(old)
    assert table_body(roots[3]) == table_body(E.fromstring(old.read('ppt/slides/slide4.xml')))
    movie = digest(z.read('ppt/media/midterm_depth_demo.mp4'))
    assert movie == digest(old.read('ppt/media/midterm_depth_demo.mp4'))
    assert roots[7].find('.//p:timing//p:cond', ns).get('delay') == '0'
    for n in names:
        if n.endswith(('.xml', '.rels')):
            assert b'/Users/' not in z.read(n)
        if n.endswith('.rels'):
            for rel in E.fromstring(z.read(n)):
                assert not (rel.get('TargetMode') == 'External' and
                            any(k in rel.get('Type', '') for k in ['/image', '/video', '/media']))
    rels = {r.get('Id'): r.get('Target') for r in E.fromstring(z.read('ppt/slides/_rels/slide2.xml.rels'))}
    stereo = []
    for i, side in enumerate(['left', 'right']):
        src = a.media_dir / f'stereo_{side}.png'
        sha = digest(src.read_bytes())
        pic = roots[1].findall('.//p:pic', ns)[i]
        rid = pic.find('.//a:blip', ns).get('{' + ns['r'] + '}embed')
        part = posixpath.normpath(posixpath.join('ppt/slides', rels[rid])).lstrip('/')
        assert digest(z.read(part)) == sha
        stereo.append({'side': side, 'dataset_relative_path': f'MiddEval3/trainingQ/Shelves/im{i}.png',
                       'bytes': src.stat().st_size, 'sha256': sha,
                       'transformation': 'none; exact bytes embedded; native scaling preserves aspect ratio'})
receipt = json.loads(a.receipt.read_text())
sha = digest(a.input.read_bytes())
assert receipt['finalSha256'] == sha
assert receipt['packageIntegrity']['status'] == 'pass'
assert receipt['presentationLayout']['finding_count'] == 0
assert receipt['firstPartyImport']['passed']
report = {'file': str(a.input), 'bytes': a.input.stat().st_size, 'sha256': sha,
          'source_deck_sha256': digest(a.source.read_bytes()), 'slides': 10,
          'picture_objects': pics, 'native_tables': 4, 'native_table_owner_slides': tables,
          'native_charts': 2, 'native_chart_owner_slides': charts, 'workbooks': 2,
          'notes_slides': 10, 'movie_owner_slide': 8, 'embedded_movie_sha256': movie,
          'metric_table_data_unchanged': True, 'chart_cache_data_unchanged': True,
          'stereo_input_assets': stereo, 'package_content_audit': 'pass',
          'external_media_relationships': 0, 'local_path_in_package_xml': False}
a.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print('REVIEW_PPT_OK', report['bytes'], sha)
