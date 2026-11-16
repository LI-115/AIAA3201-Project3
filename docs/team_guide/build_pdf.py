"""Render the teammate Markdown guide as six CJK-font-embedded A4 pages.

Only archived evidence and images are read; no inference or metric evaluation.
Requires reportlab, Pillow and pypdf. Supply a licensed, embeddable CJK TTF.
"""
import argparse
from datetime import datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re

from PIL import Image as PILImage
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EVIDENCE_COMMIT = '0d1cd66755869d22e778608bf861e069c9429b27'
WEB = f'https://github.com/LI-115/AIAA3201-Project3/blob/{EVIDENCE_COMMIT}/'
INK, NAVY, TEAL, MUTED = '#243648', '#16384D', '#117F82', '#60717D'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inline(value):
    value = escape(value)
    def link(match):
        title, target = match.groups()
        if not re.match(r'https?://', target):
            path = (HERE / target).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError('External local link in guide')
            relative = path.relative_to(ROOT).as_posix()
            target = (f'https://github.com/LI-115/AIAA3201-Project3/blob/docs/teammate-guide/{relative}'
                      if relative.startswith('docs/team_guide/') else WEB + relative)
        return f'<link href="{target}" color="{TEAL}"><u>{title}</u></link>'
    value = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, value)
    value = re.sub(r'\*\*(.+?)\*\*', rf'<font color="{TEAL}">\1</font>', value)
    return re.sub(r'`([^`]+)`', r'<font face="Courier" size="9">\1</font>', value)


def validate_numbers(text):
    read = lambda p: json.loads((ROOT / p).read_text())
    stereo = read('results/part1a-stereo/summary.json')
    expected = [f"{stereo['scene_equal_mean_mae_px']:.4f}", f"{stereo['scene_equal_mean_valid_fraction']*100:.2f}%"]
    for split in ['dev795', 'test654']:
        m = read(f'results/part2a-nyu/{split}/summary.json')['metrics']
        expected += [f"{m['abs_rel']:.6f}", f"{m['rmse_m']:.6f}", f"{m['delta1']*100:.2f}%"]
    for part in ['part1b-framewise', 'part2b-video']:
        s = read(f'results/{part}/formal70_20261112/summary.json')
        expected += [f"{s['inference_seconds']:.3f}", f"{s['amortized_seconds_per_real_frame']*1000:.3f}",
                     f"{s['peak_allocated_bytes']/1024**3:.3f}"]
    for token in expected:
        if token not in text:
            raise ValueError(f'Missing/mistyped source metric: {token}')
    return expected


def build(font, output):
    if output.exists():
        raise FileExistsError('Use a new PDF path; preserve prior exports')
    text = (HERE / 'README.md').read_text()
    tokens = validate_numbers(text)
    pdfmetrics.registerFont(TTFont('GuideCN', str(font)))
    pdfmetrics.registerFontFamily('GuideCN', normal='GuideCN', bold='GuideCN', italic='GuideCN', boldItalic='GuideCN')
    glyphs = pdfmetrics.getFont('GuideCN').face.charToGlyph
    missing = sorted({c for c in text if not c.isspace() and ord(c) not in glyphs})
    if missing:
        raise ValueError(f'CJK font missing glyphs: {missing}')
    width, height = A4
    usable = width - 100
    body = ParagraphStyle('Body', fontName='GuideCN', fontSize=10.4, leading=15.6,
                          textColor=colors.HexColor(INK), wordWrap='CJK', spaceAfter=6,
                          alignment=TA_LEFT, allowWidows=0, allowOrphans=0)
    style = {
        'body': body,
        'title': ParagraphStyle('Title', parent=body, fontSize=25, leading=33, textColor=colors.HexColor(NAVY), spaceAfter=10),
        'section': ParagraphStyle('Section', parent=body, fontSize=17.3, leading=25, textColor=colors.HexColor(NAVY), spaceBefore=4, spaceAfter=11),
        'sub': ParagraphStyle('Sub', parent=body, fontSize=12.2, leading=18, textColor=colors.HexColor(TEAL), spaceBefore=8, spaceAfter=6),
        'caption': ParagraphStyle('Caption', parent=body, fontSize=8.7, leading=12.5, textColor=colors.HexColor(MUTED), spaceAfter=9),
        'cell': ParagraphStyle('Cell', parent=body, fontSize=9.0, leading=13.0, spaceAfter=0),
        'head': ParagraphStyle('Head', parent=body, fontSize=9.2, leading=13.5, textColor=colors.white, spaceAfter=0),
        'formula': ParagraphStyle('Formula', parent=body, fontSize=10, leading=16, backColor=colors.HexColor('#EAF4F3'), borderPadding=8, spaceBefore=5, spaceAfter=14),
    }
    story, images = [], []
    sections = text.split('<!-- PAGEBREAK -->')
    if len(sections) != 6:
        raise ValueError('Expected six explicit guide pages')
    for page, section in enumerate(sections):
        if page:
            story.append(PageBreak())
        lines = section.strip().splitlines()
        i, after_image = 0, False
        while i < len(lines):
            line = lines[i].strip()
            if not line or line.startswith('配套：'):
                i += 1; continue
            if line.startswith('```formula'):
                values = []; i += 1
                while i < len(lines) and not lines[i].startswith('```'):
                    values.append(escape(lines[i])); i += 1
                story.append(Paragraph('<br/>'.join(values), style['formula'])); i += 1; continue
            if line.startswith('|'):
                raw = []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    values = [v.strip() for v in lines[i].strip().strip('|').split('|')]
                    if not all(re.fullmatch(r'[: -]+', v) for v in values):
                        raw.append(values)
                    i += 1
                cols = len(raw[0])
                fractions = [0.34, 0.66] if cols == 2 else [0.32, 0.43, 0.25] if cols == 3 else [0.20, 0.25, 0.25, 0.30]
                if page == 0:
                    fractions = [0.14, 0.32, 0.20, 0.34]
                if page == 2 and cols == 3:
                    fractions = [0.15, 0.68, 0.17]
                rows = [[Paragraph(inline(v), style['head' if j == 0 else 'cell']) for v in values] for j, values in enumerate(raw)]
                table = Table(rows, colWidths=[usable * x for x in fractions], repeatRows=1, hAlign='LEFT')
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(NAVY)),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F0F5F7'), colors.white]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
                    ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('LINEBELOW', (0, -1), (-1, -1), .4, colors.HexColor('#CCD8DE')),
                ]))
                story += [Spacer(1, 3), table, Spacer(1, 10)]; continue
            picture = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', line)
            if picture:
                path = (HERE / picture[2]).resolve()
                if not path.is_relative_to(ROOT):
                    raise ValueError('External image path')
                with PILImage.open(path) as image:
                    w, h = image.size
                story.append(Image(str(path), width=usable, height=usable*h/w))
                story.append(Spacer(1, 6))
                images.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path), 'transformation': 'none; scaled proportionally for layout'})
                after_image = True; i += 1; continue
            heading = re.match(r'^(#{1,3}) (.+)$', line)
            if heading:
                key = {1: 'title', 2: 'section', 3: 'sub'}[len(heading[1])]
                story.append(Paragraph(inline(heading[2]), style[key])); i += 1; continue
            story.append(Paragraph(inline(line), style['caption' if after_image or '建议阅读10分钟' in line else 'body']))
            after_image = False; i += 1

    def decoration(canvas, doc):
        canvas.saveState()
        canvas.setTitle('AIAA3201 Project 3 - 队友导读')
        canvas.setAuthor('AIAA3201 Project 3 team')
        canvas.setFont('GuideCN', 8.3)
        canvas.setFillColor(colors.HexColor(MUTED))
        canvas.drawString(50, height-29, 'AIAA3201  /  Introduction to Computer Vision')
        canvas.drawRightString(width-50, height-29, 'Project 3  |  队友导读')
        canvas.setStrokeColor(colors.HexColor('#D2DEE3')); canvas.setLineWidth(.5)
        canvas.line(50, height-36, width-50, height-36)
        canvas.line(50, 37, width-50, 37)
        canvas.drawString(50, 23, '证据核对：2026-11-16  |  科研停点：dev795诊断')
        canvas.drawRightString(width-50, 23, f'{doc.page} / 6')
        canvas.restoreState()

    output.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=50, rightMargin=50,
                            topMargin=51, bottomMargin=49, pageCompression=1)
    doc.build(story, onFirstPage=decoration, onLaterPages=decoration)
    reader = PdfReader(output)
    if len(reader.pages) != 6:
        raise ValueError(f'Unexpected overflow: {len(reader.pages)} pages; expected 6')
    extracted = '\n'.join(p.extract_text() for p in reader.pages)
    for token in tokens:
        if token not in extracted:
            raise ValueError(f'Metric not extractable from PDF: {token}')
    manifest = {'created_utc': datetime.now(timezone.utc).isoformat(), 'evidence_base_commit': EVIDENCE_COMMIT,
                'markdown': 'docs/team_guide/README.md', 'markdown_sha256': digest(HERE / 'README.md'),
                'builder_sha256': digest(Path(__file__)), 'pdf': output.relative_to(ROOT).as_posix(),
                'pdf_sha256': digest(output), 'page_count': 6, 'cjk_font_embedded': True,
                'metric_tokens_checked_against_archives': tokens, 'source_images': images,
                'scope': 'educational packaging of archived results; no new model/GT evaluation or improvement',
                'visual_qa': 'pending page raster inspection'}
    (HERE / 'guide_manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    print(f'GUIDE_PDF_CREATED: 6 pages; {len(tokens)} metric tokens; visual raster QA still required')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    build(args.font, args.output.resolve())
