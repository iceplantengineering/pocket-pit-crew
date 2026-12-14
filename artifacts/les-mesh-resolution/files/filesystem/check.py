# -*- coding: utf-8 -*-
"""check.py — validate CFDME-2025-041_resolution_note_revA.docx against the source documents.

Run:  python3 check.py
Exit code 0 only if every check passes.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import docx
from docx.shared import Pt
from docx.oxml.ns import qn

BASE = '/filesystem'
NOTE = f'{BASE}/CFDME-2025-041_resolution_note_revA.docx'
PROJ = f'{BASE}/Projects/CFDME-2025-041_Ocotillo_WUI'

PASS = 0
FAIL = 0
FAILURES = []


def check(name, condition, detail=''):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'  PASS  {name}')
    else:
        FAIL += 1
        FAILURES.append(f'{name}: {detail}')
        print(f'  FAIL  {name}  {detail}')


def norm(x):
    return re.sub(r'\s+', ' ', x)


def close(a, b, tol):
    return abs(a - b) <= tol


# ------------------------------------------------------------------ load note
def note_text():
    d = docx.Document(NOTE)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return d, '\n'.join(parts)


def docx_text(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return '\n'.join(parts)


def pdf_text(path):
    out = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr)
    return out.stdout


def file_text(path):
    if path.lower().endswith('.pdf'):
        return pdf_text(path)
    if path.lower().endswith('.docx'):
        return docx_text(path)
    return open(path, encoding='utf-8', errors='replace').read()


print('=' * 78)
print('CFDME-2025-041 resolution note rev A — verification')
print('=' * 78)

print('\n[1] File integrity and page setup')
check('note exists', os.path.exists(NOTE), NOTE)
check('note size > 40 kB', os.path.getsize(NOTE) > 40000, str(os.path.getsize(NOTE)))
d, text = note_text()
check('at least 80 paragraphs', len(d.paragraphs) >= 80, str(len(d.paragraphs)))
check('at least 10 tables', len(d.tables) >= 10, str(len(d.tables)))
sec = d.sections[0]
check('US Letter width 8.5 in', close(sec.page_width.inches, 8.5, 0.01), str(sec.page_width.inches))
check('US Letter height 11 in', close(sec.page_height.inches, 11.0, 0.01), str(sec.page_height.inches))
for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
    check(f'{side} = 0.85 in', close(getattr(sec, side).inches, 0.85, 0.01), str(getattr(sec, side).inches))
check('body font Segoe UI', d.styles['Normal'].font.name == 'Segoe UI', str(d.styles['Normal'].font.name))

print('\n[2] Completeness — required sections')
required = [
    '1.  Bottom line', '2.  Purpose and scope', '3.  Governing documents and record set',
    '4.  Conventions and definitions', '5.  Where the plume resolution index lands',
    '6.  What resolution acceptance rests on', '7.  Probe location and ambient basis',
    '8.  Can item 4 close', '9.  Decision and signature block',
    'Appendix A — Authority and record set', 'Appendix B — Probe and ambient evidence',
    'Appendix C — Conflicts register', 'Appendix D — Proposed Verification statement',
    'Appendix E — Calculation check', 'Appendix F — Source extracts',
    'Appendix G — Principal document paths',
]
for r in required:
    check(f'section present: {r}', r in text, r)

print('\n[3] Completeness — required findings and phrases')
phrases = [
    'D*/dx = 30.1', 'D* = 3.76 m', 'dx = 0.125 m', 'band 5–10', 'Pope',
    '84 %', '80 %', '0.75D* = 2.82 m', '1.204', '293.15', '35–42', '3.88',
    '6.49', 'Item 4 cannot close', 'What would settle it', 'resolved-energy',
    'ambient values behind the plume length scale', 'D*/dx for the production plume box',
    'over-resolution', 'over-resolved', 'Pope-alone', '0.376', '0.752', 'scoping memo', 'D04',
    'endTime 2000 s', '1.15 samples per', '+3.7 %', 'maxCo and maxDeltaT',
    'archived LES case setup/solver log', 'SGS closure',
]
for p in phrases:
    check(f'phrase present: {p}', p in text, p)
check('item 4 quoted verbatim', 'Resolution basis: D*/dx and Pope resolved-TKE stated in Verification body' in text)
check('does not claim to close other items',
      'does not close or disposition items 2, 3, 5, 6, 7, 9 or 10' in text.lower())

print('\n[4] Units adjacent to the key numbers')
unit_pairs = [
    ('30.1 MW', 'Q_dot unit'), ('3.76 m', 'D* unit'), ('0.125 m', 'fire-zone dx unit'),
    ('0.25 m', 'production dx unit'), ('0.5 m', 'background dx unit'), ('2.82 m', 'probe height unit'),
    ('3.88 m', 'site D* unit'), ('1.204 kg/m³', 'rho unit'), ('293.15 K', 'T unit'),
    ('35–42 °C', 'site temperature unit'), ('84 %', 'Pope percentage'), ('80 %', 'Pope threshold'),
    ('5–10', 'band'), ('23.1 s', 'puffing window unit'), ('endTime 2000 s', 'controlDict end time'),
]
for s, label in unit_pairs:
    check(f'unit present: {label} ({s})', s in text, s)

print('\n[5] Arithmetic — independent recomputation')
Q = 30.1e6
rho = 1.204
cp = 1005.0
T = 293.15
g = 9.81
D = (Q / (rho * cp * T * math.sqrt(g))) ** (2.0 / 5.0)
check('D* recomputed = 3.74 m (within 0.01)', close(D, 3.74, 0.01), f'{D:.4f}')
check('note states 3.74 m', '3.74' in text)
check('D*/dx at 0.125 m = 30.1', close(3.76 / 0.125, 30.1, 0.05), f'{3.76/0.125:.2f}')
check('D*/dx at 0.25 m = 15.0', close(3.76 / 0.25, 15.0, 0.05), f'{3.76/0.25:.2f}')
check('D*/dx at 0.5 m = 7.5', close(3.76 / 0.5, 7.5, 0.03), f'{3.76/0.5:.2f}')
for v, expected in [(0.01541, 0.2489), (0.00528, 0.1741), (0.001936, 0.1246)]:
    cr = v ** (1 / 3)
    check(f'cube root {v} = {expected}', close(cr, expected, 0.0005), f'{cr:.4f}')
vols = [156800 * 0.250 ** 3, 458080 * 0.175 ** 3, 1256640 * 0.125 ** 3]
check('fire-zone volumes within 1 % of 2,450 m³', all(close(v, 2450, 25) for v in vols),
      ', '.join(f'{v:.0f}' for v in vols))
check('cell-count ratio 1.0/0.7 cubes = 2.92', close((1.0 / 0.7) ** 3, 2.915, 0.01))
check('cell-count ratio 0.7/0.5 cubes = 2.74', close((0.7 / 0.5) ** 3, 2.744, 0.01))
# site D*
P750 = 101325.0 * (1 - 2.25577e-5 * 750.0) ** 5.25588
R = 287.05
rho35 = P750 / (R * 308.15)
Dsite = (Q / (rho35 * cp * 308.15 * math.sqrt(g))) ** (2.0 / 5.0)
check('site D* at 750 m = 3.88 m', close(Dsite, 3.88, 0.01), f'{Dsite:.3f}')
# DWA
Ddwa = (Q / (0.4 * cp * 223.0 * math.sqrt(g))) ** (2.0 / 5.0)
check('DWA D* = 6.49 m', close(Ddwa, 6.49, 0.01), f'{Ddwa:.3f}')
check('probe height 0.75 * 3.76 = 2.82 m', close(0.75 * 3.76, 2.82, 0.005))
check('20 puffing cycles = 23.1 s', close(20 / (1.5 / math.sqrt(3.0)), 23.1, 0.05),
      f'{20 / (1.5 / math.sqrt(3.0)):.2f}')
check('endTime 2000 s is stated as seconds, not 20 s', 'endTime 2000 s' in text)
check('note does not claim 20 s < 23.1 s', '20 s < 23.1 s' not in text)
check('maxCo / maxDeltaT absent is stated', ('maxCo and maxDeltaT absent' in text) or ('maxCo and maxDeltaT are absent' in text))
check('write interval = 100 * 0.01 = 1.0 s', close(100 * 0.01, 1.0, 0.001))
check('samples per puffing period = 1.15/1.0 = 1.15', close(1.15 / 1.00, 1.15, 0.01))
check('puffing periods per write interval = 1.0/1.15 = 0.87', close(1.00 / 1.15, 0.87, 0.01))
check('note states 1.15 samples per period', '1.15 samples per' in text)
check('note does not state inverted 0.87 samples per period', '0.87 samples per' not in text)
_dwa = [p for p in d.paragraphs if 'DWA archive values' in p.text]
check('DWA sentence present', len(_dwa) == 1, str(len(_dwa)))
if _dwa:
    check('DWA sentence says over-resolved', 'over-resolved' in _dwa[0].text)
    check('DWA sentence does not say under-resolved in the DWA context',
          'falsely show the mesh as under-resolved' not in _dwa[0].text)

print('\n[6] Cross-checks against the source documents')
report = file_text(f'{PROJ}/Reports/CFDME-2025-041_Phase1_report_revB.docx')
scoping = file_text(f'{PROJ}/Reports/CFDME-2025-041_scoping_memo_20251008.docx')
d04 = file_text(f'{PROJ}/Case/verification/three_grid_study_outputs.txt')
snappy = file_text(f'{PROJ}/Case/logs/log.snappyHexMesh_20251009.txt')
solve = file_text(f'{PROJ}/Case/logs/log.solve_20251009_attempt3.txt')
control = file_text(f'{PROJ}/Case/system/controlDict')
dwa = file_text(f'{PROJ}/Case/system_archive/OAS_case_setup_from_DWA.txt')
qa = file_text(f'{BASE}/Firm/QA/CFDME_QA_Verification_Standard_rev3.pdf')
ms = file_text(f'{BASE}/Firm/Standards/CFDME_Modeling_Standards_Fire_rev4.pdf')
units = file_text(f'{BASE}/Firm/Standards/CFDME_Units_SOP_rev2.pdf')
sow = file_text(f'{PROJ}/Contracts/CFDME-2025-041_SOW_signed_20251008.pdf')
wind = file_text(f'{PROJ}/Reports/CFDME-2025-041_windload_basis_memo.pdf')
site = file_text(f'{PROJ}/Data/site_met_avra_valley_2015-2024.csv')

check('report §6.2: two additional refinement levels',
      'two additional refinement levels above background' in report)
check('report Table 4 fine row 0.5 m',
      re.search(r'Fine\s+0\.5\s+11,196,000', norm(report)) is not None)
check('report Appendix C D* = 3.76 m', 'Plume characteristic diameter, D* 3.76 m' in norm(report))
check('report Appendix C D*/dx = 7.5', 'Plume resolution index, D*/dx 7.5' in norm(report))
check('report Appendix C Pope 84 %', 'Pope resolved-TKE fraction on plume axis 84 %' in norm(report))
check('D04 header: two additional snappy refinement levels',
      'two additional snappy refinement levels above background' in d04)
check('D04 fine min volume 0.001936', '0.001936' in d04)
check('D04 fireRefinementZone fine count 1256640', '1256640' in d04)
check('D04 fine Pope 0.84', '0.84' in d04)
check('scoping memo: D* / dx = 3.76 / 0.5 = 7.5', 'D* / dx = 3.76 / 0.5 = 7.5' in scoping)
check('QA VS §5.1 band 5 to 10', 'shall fall in the band 5 to 10' in qa)
check('QA VS §5.2 80%', 'at least 80% of the total turbulent kinetic energy' in qa or '>= 0.8' in qa)
check('QA VS §6 appendix prohibition', 'Placement of any of these values in an appendix' in norm(qa))
check('QA VS §6 three-grid prohibition', 'three-grid table copied forward from a RANS template' in qa)
check('Modeling Std §4 adjustTimeStep yes', 'adjustTimeStep yes' in ms)
check('Modeling Std §4 maxCo 0.9', 'maxCo 0.9' in ms)
check('Modeling Std §5 WALE', 'WALE' in ms)
check('Units SOP §2 unit in same cell', 'same cell or sentence' in units)
check('SOW §2 Assembly = revC', 'OAS-WUI-01_revC' in sow)
check('SOW §3.1 six cases', 'six (6) transient mixed-convection wildfire simulations' in sow)
check('wind memo ~750 m elevation', '~750 m ground' in wind)
check('site CSV T_max 41.8', '41.8' in site)
check('snappy: refinementBox_plume level 4', 'Refinement level 4 for all cells inside refinementBox_plume' in snappy)
check('snappy: plumeSource level 5 within 3.00 m', 'level 5 within 3.00 m' in snappy)
check('snappy: L3 comment plume core', 'fine grid target, plume core' in snappy)
check('solve log: RAS kEpsilon', 'RAS turbulence model kEpsilon' in solve)
check('solve log: 800 outer iterations', 'Reached endTime = 800' in solve)
check('controlDict: adjustTimeStep no', 'adjustTimeStep  no' in control)
check('controlDict: endTime 2000', 'endTime         2000' in control)
check('controlDict: writeInterval 100', 'writeInterval   100' in control)
check('DWA archive: 223 K', '223 K' in dwa)
check('DWA archive: 0.4 kg/m3', '0.4 kg/m3' in dwa)
check('DWA archive: rhoSimpleFoam', 'rhoSimpleFoam' in dwa)
check('Modeling Std §7 prohibits aerospace carry-over',
      'validated aerospace high-altitude compressible case shall not be pulled forward' in ms)
check('Validation Procedure client-amended D inadmissible',
      'Client-amended values may not be' in file_text(f'{BASE}/Firm/QA/CFDME_Validation_Procedure_rev2.pdf'))

print('\n[7] Conflict register completeness')
# each conflict row should have a non-empty governing disposition
conf_table = None
for t in d.tables:
    if t.rows and t.rows[0].cells[0].text.strip() == '#' and len(t.rows[0].cells) == 5:
        conf_table = t
        break
check('conflicts table found', conf_table is not None)
if conf_table:
    rows = conf_table.rows[1:]
    check('at least 8 conflict rows', len(rows) >= 8, str(len(rows)))
    check('every conflict row has a disposition', all(len(r.cells[4].text.strip()) > 20 for r in rows))
    check('conflicts include D*/dx', any('D*/dx' in r.cells[1].text for r in rows))
    check('conflicts include ambient', any('Ambient' in r.cells[1].text for r in rows))
    check('conflicts include solver', any('Solver' in r.cells[1].text for r in rows))
    check('conflicts include verification', any('Verification' in r.cells[1].text for r in rows))

print('\n[8] Layout — table widths and page render')
for i, t in enumerate(d.tables):
    grid = t._tbl.tblGrid
    cols = [int(c.get(qn('w:w'))) for c in grid.findall(qn('w:gridCol'))]
    total = sum(cols) / 1440.0
    check(f'table {i} width <= 6.85 in', total <= 6.85, f'{total:.2f} in')
# Convert to PDF and check page count / size
tmp = tempfile.mkdtemp()
subprocess.run(['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', tmp, NOTE],
               capture_output=True, timeout=180)
pdf = os.path.join(tmp, 'CFDME-2025-041_resolution_note_revA.pdf')
check('libreoffice PDF produced', os.path.exists(pdf))
if os.path.exists(pdf):
    info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', info)
    pages = int(m.group(1)) if m else -1
    check('PDF page count between 6 and 12', 6 <= pages <= 12, str(pages))
    check('PDF page size 612 x 792 pt', '612 x 792 pts' in info, info.split('Page size:')[-1][:40])
    # right-edge overflow check
    import pymupdf
    doc = pymupdf.open(pdf)
    overflow = []
    for pno, page in enumerate(doc):
        for b in page.get_text('blocks'):
            if b[2] > 555.0:  # right margin 550.8 pt + 4 pt tolerance
                overflow.append((pno + 1, round(b[2], 1), b[4][:50]))
    check('no text beyond right margin + 4 pt', not overflow, str(overflow[:3]))

print('\n[9] Reviewer-gap regression checks')
check('endTime 2000 s stated as seconds', 'endTime 2000 s' in text)
check('no 20 s < 23.1 s claim', '20 s < 23.1 s' not in text and '2000 × 0.01 s = 20 s' not in text)
check('maxCo and maxDeltaT absence stated', ('maxCo and maxDeltaT absent' in text) or ('maxCo and maxDeltaT are absent' in text))
check('1.15 samples per period stated', '1.15 samples per' in text)
check('0.87 samples per period absent', '0.87 samples per' not in text)
check('20+ puffing cycles acknowledged', ('20+ puffing cycles' in text) or ('20+ cycles' in text))
check('exact averaging window gap stated', ('exact averaging window' in text) or ('exact start/end' in text))
check('no claim that no averaging window is stated', 'No averaging-window length' not in text)
check('Path A requires archived LES setup/log and SGS closure',
      'archived LES case setup/solver log and the SGS closure' in text)
check('signature block requires recovered LES setup/log and SGS closure',
      'recovered LES setup/log and SGS closure' in text)
check('does not express "no view"', 'expresses no view' not in text)
check('+3.7 % site increase stated', ('+3.7 %' in text) or ('3.7 %' in text))
check('no +3 % or +3.5 % site claim', '+3 %' not in text and '+3.5 %' not in text)
check('cell counts described as consistent with', ('are **consistent with**' in text) or ('are consistent with' in text))
check('cell counts not described as independent confirmation', 'independently confirm' not in text)
check('Appendix G has revision/date column', any(t.rows and 'Revision / date' in t.rows[0].cells[2].text for t in d.tables if len(t.rows[0].cells)>=4))
check('Appendix G lists supporting records', 'RedButte_E119_test_report_20250924.pdf' in text)
check('body font 10.5 pt', close(d.styles['Normal'].font.size.pt, 10.5, 0.01), str(d.styles['Normal'].font.size.pt))
# table font minimum >= 8 pt
min_table_font = 99.0
for t in d.tables:
    for r in t.rows:
        for c in r.cells:
            for pp in c.paragraphs:
                for run in pp.runs:
                    if run.font.size:
                        min_table_font = min(min_table_font, run.font.size.pt)
check('table text >= 8.0 pt', min_table_font >= 7.99, f'{min_table_font:.1f} pt')
# main body must end by page 5 (Appendix A starts on page >= 6 is okay only if body <= 5)
if os.path.exists(pdf):
    import pymupdf as _pm
    _doc = _pm.open(pdf)
    app_page = None
    for _i, _pg in enumerate(_doc):
        if 'Appendix A — Authority and record set' in _pg.get_text():
            app_page = _i + 1
            break
    check('main body <= 5 pages (Appendix A starts by page 6)', app_page is not None and app_page <= 6, str(app_page))

print('\n[10] Reconciliation record')
rec_path = f'{BASE}/output/reconciliation.json'
check('reconciliation.json exists', os.path.exists(rec_path))
if os.path.exists(rec_path):
    rec = json.load(open(rec_path))
    check('has units field', 'units' in rec and len(str(rec['units'])) > 0)
    check('has authority field', 'authority' in rec and len(rec['authority']) >= 3)
    check('has at least 3 checks', len(rec.get('checks', [])) >= 3, str(len(rec.get('checks', []))))
    check('has open_questions field', 'open_questions' in rec)
    for c in rec.get('checks', []):
        check(f"reconciliation check has status ok/mismatch: {c.get('claim','?')[:40]}",
              c.get('status') in ('ok', 'mismatch'), str(c.get('status')))

print('\n' + '=' * 78)
print(f'RESULT: {PASS} passed, {FAIL} failed')
if FAILURES:
    print('Failures:')
    for f in FAILURES:
        print('  -', f)
sys.exit(0 if FAIL == 0 else 1)
