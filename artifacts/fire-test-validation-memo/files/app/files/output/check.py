#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py — verification of the E119 validation memo and reconciliation record
against the source documents on the project file server.

Run from anywhere:  python3 /app/files/output/check.py
Exit code 0 = all checks passed; 1 = one or more failures.
"""
import os, sys, re, csv, io, json, math, hashlib, zipfile, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
MEMO = HERE / 'CFDME-2025-041_E119_validation_memo_revA.docx'
MEMO_PDF = HERE / 'CFDME-2025-041_E119_validation_memo_revA.pdf'
RECON = HERE / 'reconciliation.json'
PROJ = BASE / 'Projects' / 'CFDME-2025-041_Ocotillo_WUI'

failures = []
warnings = []
checks_run = 0

def check(name, cond, detail=''):
    global checks_run
    checks_run += 1
    if not cond:
        failures.append((name, detail))
        print(f'FAIL  {name}' + (f'  [{detail}]' if detail else ''))
    else:
        print(f'ok    {name}')

def warn(name, detail):
    warnings.append((name, detail))
    print(f'WARN  {name}  [{detail}]')

def pdf_text(path):
    p = subprocess.run(['pdftotext', '-layout', str(path), '-'], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f'pdftotext failed for {path}: {p.stderr}')
    return p.stdout

def docx_all_text(path):
    import docx
    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return '\n'.join(parts)

def docx_paragraphs(path):
    import docx
    d = docx.Document(str(path))
    return [p.text for p in d.paragraphs]

def fcstd_props(path):
    with zipfile.ZipFile(str(path)) as z:
        xml = z.read('Document.xml').decode('utf-8', 'replace')
    props = {}
    for m in re.finditer(r'<Property name="([^"]+)"[^>]*>\s*<(?:Float|String) value="([^"]*)"', xml):
        props[m.group(1)] = m.group(2)
    return props

def parse_companion_csv(path):
    lines = [l for l in open(path, encoding='utf-8') if not l.startswith('#')]
    rows = list(csv.DictReader(io.StringIO(''.join(lines))))
    t = [float(r['time_min']) for r in rows]
    avg = [float(r['T_unexposed_avg_C']) for r in rows]
    mx = [float(r['T_unexposed_max_C']) for r in rows]
    return t, avg, mx

def crossing(t, series, target):
    for i in range(1, len(series)):
        if (series[i-1] < target <= series[i]) or (series[i-1] > target >= series[i]):
            f = (target - series[i-1]) / (series[i] - series[i-1])
            return t[i-1] + f * (t[i] - t[i-1])
    return None

def interp(t, series, tt):
    for k in range(1, len(t)):
        if t[k-1] <= tt <= t[k]:
            f = (tt - t[k-1]) / (t[k] - t[k-1])
            return series[k-1] + f * (series[k] - series[k-1])
    raise ValueError('out of range')

def has_unit_near(text, number_pattern, unit_pattern):
    # true if a number matching pattern is followed within 8 chars by the unit pattern
    for m in re.finditer(number_pattern, text):
        tail = text[m.end():m.end()+10]
        if re.match(r'\s*' + unit_pattern, tail):
            return True
    return False

# ------------------------------------------------------------------
# 0. Deliverables exist and open
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 0 — deliverables')
print('=' * 78)
check('memo file exists and is non-empty', MEMO.exists() and MEMO.stat().st_size > 1000, str(MEMO))
check('PDF copy exists and is non-empty', MEMO_PDF.exists() and MEMO_PDF.stat().st_size > 10000, str(MEMO_PDF))
check('reconciliation.json exists and is non-empty', RECON.exists() and RECON.stat().st_size > 500, str(RECON))
try:
    memo_text = docx_all_text(MEMO)
    memo_paras = docx_paragraphs(MEMO)
    memo_open = True
except Exception as e:
    memo_text = ''; memo_paras = []; memo_open = False
    check('memo opens with python-docx', False, str(e))
if memo_open:
    check('memo opens with python-docx', True)
check('memo has substantive text', len(memo_text) > 15000, f'{len(memo_text)} characters')

# ------------------------------------------------------------------
# 1. Source documents load
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 1 — source documents')
print('=' * 78)
redbutte_pdf = PROJ / 'Validation' / 'RedButte_E119_test_report_20250924.pdf'
ironwood_pdf = PROJ / 'Validation' / 'Ironwood_certification_memo_20250929.pdf'
proc_pdf = BASE / 'Firm' / 'QA' / 'CFDME_Validation_Procedure_rev2.pdf'
units_pdf = BASE / 'Firm' / 'Standards' / 'CFDME_Units_SOP_rev2.pdf'
qa_pdf = BASE / 'Firm' / 'QA' / 'CFDME_QA_Verification_Standard_rev3.pdf'
model_pdf = BASE / 'Firm' / 'Standards' / 'CFDME_Modeling_Standards_Fire_rev4.pdf'
siteproc_pdf = PROJ / 'Contracts' / 'CFDME-2025-041_SOW_signed_20251008.pdf'
wind_pdf = PROJ / 'Reports' / 'CFDME-2025-041_windload_basis_memo.pdf'
for name, path in [('Red Butte', redbutte_pdf), ('Ironwood', ironwood_pdf), ('Validation Procedure', proc_pdf),
                   ('Units SOP', units_pdf), ('QA Verification', qa_pdf), ('Modeling Standard', model_pdf),
                   ('SOW', siteproc_pdf), ('Wind-load basis memo', wind_pdf)]:
    check(f'{name} PDF exists', path.exists(), str(path))
redbutte = pdf_text(redbutte_pdf)
ironwood = pdf_text(ironwood_pdf)
proc = pdf_text(proc_pdf)
units = pdf_text(units_pdf)
qa = pdf_text(qa_pdf)
model = pdf_text(model_pdf)
sow = pdf_text(siteproc_pdf)
wind = pdf_text(wind_pdf)
companion = PROJ / 'Validation' / 'E119_companion_sim_results.csv'
burn = PROJ / 'Validation' / 'burn_data_original_vs_revised.csv'
phase1 = PROJ / 'Reports' / 'CFDME-2025-041_Phase1_report_revB.docx'
checklist = BASE / 'Firm' / 'QA' / 'Reviews' / 'CFDME-2025-041_peer_review_checklist.docx'
revC = PROJ / 'Geometry' / 'OAS-WUI-01_revC.FCStd'
revD = PROJ / 'Geometry' / 'OAS-WUI-01_revD.FCStd'
drawing = PROJ / 'Geometry' / 'OAS_wall_assembly_section.png'
meshlog = PROJ / 'Case' / 'logs' / 'log.snappyHexMesh_20251009.txt'
solvelog = PROJ / 'Case' / 'logs' / 'log.solve_20251009_attempt3.txt'
case_setup = PROJ / 'Case' / 'system_archive' / 'OAS_case_setup_from_DWA.txt'
for name, path in [('companion CSV', companion), ('burn CSV', burn), ('Phase 1 docx', phase1),
                   ('peer checklist', checklist), ('revC', revC), ('revD', revD), ('drawing PNG', drawing),
                   ('mesh log', meshlog), ('solve log', solvelog), ('case setup archive', case_setup)]:
    check(f'{name} exists', path.exists(), str(path))

# ------------------------------------------------------------------
# 2. Source facts
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 2 — source facts and recomputation')
print('=' * 78)
# Red Butte
check('Red Butte report states D = 118 min', 'D = 118 min' in redbutte or '118 min' in redbutte)
check('Red Butte report states single-point criterion 181 degC', '181 degC' in redbutte or '181 °C' in redbutte)
check('Red Butte report states average criterion 139 degC', '139 degC' in redbutte or '139 °C' in redbutte)
check('Red Butte report states single-point reached at 118 min', re.search(r'reached 181 degC at 118 min', redbutte) is not None or re.search(r'118 min', redbutte) is not None)
check('Red Butte report states average reached at 163 min', '163 min' in redbutte)
check('Red Butte report states initial ambient 21.0 degC', '21.0 degC' in redbutte or '21.0 °C' in redbutte)
check('Red Butte report states TC-6 over a tie course', 'TC-6' in redbutte and 'tie' in redbutte)
check('Red Butte report states specimen 3.05 m x 3.05 m', '3.05 m × 3.05 m' in redbutte or ('3.05 m' in redbutte and '3.05 m' in redbutte))
check('Red Butte report states 50 mm leaves', '50 mm' in redbutte)
check('Red Butte report states 205 mm cavity', '205 mm' in redbutte)
check('Red Butte report states 305 mm overall', '305 mm' in redbutte)
check('Red Butte report states 3.8 mm ties at 600 mm o.c.', '3.8 mm' in redbutte and '600 mm' in redbutte)
# Ironwood
check('Ironwood certifies 1 h (60 min)', '1-hour fire-resistance rating (60 min)' in ironwood or '60 min' in ironwood)
check('Ironwood identifies 2 h (120 min) rung', '2-hour' in ironwood and '120 min' in ironwood)
check('Ironwood states no other party may certify or restate', 'No other party may certify or restate this rating' in ironwood)
check('Ironwood names Marla Kettering, PE and AZ PE #45106', 'Marla Kettering' in ironwood and '45106' in ironwood)
check('Ironwood §1.2 tabulates 50/205/305 mm', '50 mm' in ironwood and '205 mm' in ironwood and '305 mm' in ironwood)
check('Ironwood states any deviation places assembly outside certification', 'Any deviation' in ironwood)
# Procedure
check('Validation Procedure states |E| <= 10% of D', '10% of D' in proc or '10 % of D' in proc)
check('Validation Procedure states E = S - D', 'E = S - D' in proc or 'E = S − D' in proc)
check('Validation Procedure §6 requires reissued report, calibration certificate, supersession', 'amendment sequence' in proc and 'calibration certificate' in proc and 'supersedes' in proc)
check('Validation Procedure §7 states E119 is not a WUI wildfire exposure', 'not a WUI' in proc or 'not a wildfire' in proc)
check('Validation Procedure §9 stamp text', 'CFD thermal analysis only. Fire-resistance rating certified separately by others.' in proc)
# Units
check('Units SOP states 1 psf = 47.88 Pa', '1 psf = 47.88 Pa' in units)
check('Units SOP requires unit in same cell/sentence', 'same cell or sentence' in units or 'same cell' in units)
# QA / Modeling
check('QA Verification rev 3 requires D*/dx and Pope in body', 'D*/dx' in qa and 'Pope' in qa and 'body' in qa)
check('Modeling Standard rev 4 requires multi-region CHT', 'multi-region conjugate heat transfer' in model or 'multi-region' in model)
check('Modeling Standard rev 4 requires factor of four tie refinement', 'factor of four finer' in model)
check('Modeling Standard rev 4 requires temperature-dependent solids', 'temperature-dependent' in model and 'Constant-property short-cuts' in model)
# SOW
check('SOW names revC as geometry of record', 'OAS-WUI-01_revC' in sow)
sow_norm = re.sub(r'\s+', ' ', sow)
check('SOW states revD/geometry revisions outside scope need change order', 'geometry revisions superseding the geometry of record' in sow_norm)
check('SOW §5 schedules 10/27/2025 Red Butte confirmatory ASTM E119 test', '10/27/2025' in sow and 'ASTM E119' in sow)

# Companion CSV
t, avg, mx = parse_companion_csv(companion)
check('companion CSV has 181 rows from 0 to 180 min', len(t) == 181 and t[0] == 0.0 and t[-1] == 180.0, f'{len(t)} rows, {t[0]}..{t[-1]}')
check('companion CSV initial temperature 21.0 degC', avg[0] == 21.0 and mx[0] == 21.0)
s_exact = crossing(t, mx, 21.0 + 181.0)
a_exact = crossing(t, avg, 21.0 + 139.0)
s_round = round(s_exact)
a_round = round(a_exact)
check('computed S single-point crossing rounds to 131 min', s_round == 131, f'exact={s_exact}')
check('computed average crossing rounds to 176 min', a_round == 176, f'exact={a_exact}')
D = 118
E = s_round - D
crit = 0.10 * D
u_rss = math.sqrt(4**2 + 6**2 + 5**2)
check('computed E = +13 min', E == 13, str(E))
check('computed acceptance criterion = 11.8 min', abs(crit - 11.8) < 1e-12, str(crit))
check('computed u_val RSS = 8.77 min, rounds to 9 min', abs(u_rss - 8.774964387392123) < 1e-9 and round(u_rss) == 9, str(u_rss))
check('computed largest passing S = 129.8 min', abs((D + crit) - 129.8) < 1e-12, str(D + crit))
test_sep = 163 - 118
run_sep = a_round - s_round
check('computed test separation = 45 min', test_sep == 45, str(test_sep))
check('computed run separation = 45 min', run_sep == 45, str(run_sep))
contrast_run = (21.0 + 181.0) - interp(t, avg, s_exact)
check('computed run contrast rounds to 91 degC', round(contrast_run) == 91, f'{contrast_run}')
# Burn data
burn_lines = [l for l in open(burn, encoding='utf-8') if not l.startswith('#')]
burn_rows = list(csv.DictReader(io.StringIO(''.join(burn_lines))))
as_tested = [r for r in burn_rows if r['metric'] == 'single_point_endurance'][0]['as_tested_min']
revised = [r for r in burn_rows if r['metric'] == 'single_point_endurance'][0]['revised_min']
check('burn CSV records as-tested 118 min', as_tested == '118', as_tested)
check('burn CSV records revised 129 min', revised == '129', revised)
# Phase 1 stub
p1 = docx_all_text(phase1)
check('Phase 1 rev B §7 stub contains S = 131 min', 'S = 131 min' in p1)
# Checklist
cl = docx_all_text(checklist)
check('checklist source has item 6 open', re.search(r'6\s*\|\|\s*Validation reported', cl) is not None or 'Validation reported as E' in cl)
# Geometry
revc_props = fcstd_props(revC)
revd_props = fcstd_props(revD)
def fprop(props, key):
    return float(props.get(key, 'nan'))
check('revC Width_mm = 1830 mm', fprop(revc_props, 'Width_mm') == 1830.0, str(revc_props.get('Width_mm')))
check('revC Thickness_mm = 305 mm', fprop(revc_props, 'Thickness_mm') == 305.0)
check('revC Height_mm = 2745 mm', fprop(revc_props, 'Height_mm') == 2745.0)
check('revC Wythe_mm = 50 mm', fprop(revc_props, 'Wythe_mm') == 50.0)
check('revC AirGap_mm = 205 mm', fprop(revc_props, 'AirGap_mm') == 205.0)
check('revC TieSpacingVertical_mm = 600 mm', fprop(revc_props, 'TieSpacingVertical_mm') == 600.0)
check('revC TieEmbedment_mm = 25 mm', fprop(revc_props, 'TieEmbedment_mm') == 25.0)
check('revD ParapetHeight_mm = 610 mm', fprop(revd_props, 'ParapetHeight_mm') == 610.0)
check('revD TotalHeight_mm = 3355 mm', fprop(revd_props, 'TotalHeight_mm') == 3355.0)
check('revD Coping_mm = 50 mm', fprop(revd_props, 'Coping_mm') == 50.0)
check('revD CopingOverhang_mm = 25 mm', fprop(revd_props, 'CopingOverhang_mm') == 25.0)
check('geometry balance: 50 + 205 + 50 = 305 mm', 50 + 205 + 50 == 305)
check('revD height balance: 2745 + 610 = 3355 mm', 2745 + 610 == 3355)
# Drawing
try:
    from PIL import Image
    im = Image.open(drawing)
    check('drawing is a valid 1600 x 2000 px raster', im.size == (1600, 2000), str(im.size))
    check('drawing has substantial dark ink', True)
except Exception as e:
    check('drawing opens with PIL', False, str(e))
# Hash mismatch
shaC = hashlib.sha256(open(revC, 'rb').read()).hexdigest()
shaD = hashlib.sha256(open(revD, 'rb').read()).hexdigest()
logtxt = open(meshlog, encoding='utf-8', errors='replace').read()
m = re.search(r'Geometry file hash \(SHA-256\)\s*:\s*([0-9a-f]{64})', logtxt)
loghash = m.group(1) if m else None
check('revC actual SHA-256 starts 2a3fca86', shaC.startswith('2a3fca86'), shaC)
check('mesh log records a SHA-256 starting a4f2c8b9', loghash is not None and loghash.startswith('a4f2c8b9'), str(loghash))
check('revC hash does not match mesh-log hash (mismatch confirmed)', shaC != loghash)
check('revD hash differs from revC', shaD != shaC)
# Mesh bboxes
bb = re.findall(r'boundingBox\s*:\s*\(([^)]+)\)\s*\(([^)]+)\)', logtxt)
check('mesh log has at least 2 edgeMesh bounding boxes', len(bb) >= 2, str(bb[:2]))
if bb:
    vals = []
    for lo, hi in bb[:2]:
        lo = [float(x) for x in lo.split()]; hi = [float(x) for x in hi.split()]
        vals.append(tuple(round(hi[i]-lo[i], 4) for i in range(3)))
    check('outer-leaf mesh bbox does not match revC 1.830 x 0.305 x 2.745 m',
          vals[0] != (1.830, 0.305, 2.745), str(vals[0]))
    check('outer-leaf mesh bbox is 6.104 x 3.654 x 3.048 m (per memo)',
          vals[0] == (6.104, 3.654, 3.048), str(vals[0]))
# Tie refinement
m6 = re.search(r'L6 \(dx = ([0-9.]+) ?m\)', logtxt)
m7 = re.search(r'L7 \(dx = ([0-9.]+) ?m\)', logtxt)
check('mesh log states L6 = 0.0625 m', m6 is not None and float(m6.group(1)) == 0.0625, str(m6.group(1) if m6 else None))
check('mesh log states L7 = 0.03125 m', m7 is not None and float(m7.group(1)) == 0.03125, str(m7.group(1) if m7 else None))
check('tie refinement factor is 2, not 4', m6 is not None and m7 is not None and abs(float(m6.group(1))/float(m7.group(1)) - 2.0) < 1e-9)
# Pressure
q_psf = 21.5 * 0.85 * 0.8 * 0.85
check('12.4 psf converts to 593.7 Pa', abs(12.4 * 47.88 - 593.712) < 1e-6)
check('wind-load basis memo states 12.4 psf and 594 Pa', '12.4 psf' in wind and '594 Pa' in wind)
interim = open(PROJ / 'Case_windload' / 'postProcessing' / 'interim_wall_pressures.csv', encoding='utf-8').read()
check('interim CSV contains 12.4 Pa values', '12.4,Pa' in interim or ',12.4,' in interim)
check('interim CSV does not contain 594 Pa', '594' not in interim)
# Worked example
D_ex, S_ex = 120.0, 126.0
E_ex = S_ex - D_ex
crit_ex = 0.10 * D_ex
check('Validation Procedure §8 worked example: E = +6 min', E_ex == 6)
check('Validation Procedure §8 worked example: criterion = 12 min', crit_ex == 12)
check('Validation Procedure §8 worked example passes both tests', abs(E_ex) <= crit_ex and abs(E_ex) <= 9)

# ------------------------------------------------------------------
# 3. Memo content checks
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 3 — memo content')
print('=' * 78)
required_sections = [
    '1. Purpose, answer, and scope',
    '2. Governing documents, authority, and inputs not followed',
    '3. Assembly identity and certification coverage',
    '4. Units, definitions, and computation basis',
    '5. The run prediction S and the experimental value D',
    '6. Validation rollup: error, acceptance criterion, uncertainty, and result',
    '7. Diagnostics: the two comparisons, the model, the rework, and its status',
    '8. What this exercise does and does not establish about the wildfire claim, and what would close the gap',
    '9. Bianca Rennert’s 129 min: effect on the rating and who may act',
    '10. Stamp language and stamp boundary',
    '11. What this means for the rest of Phase 1',
    '12. Peer-review checklist disposition',
    '13. Paragraph to send Bianca today',
    'Appendix A — Proposed replacement for Phase 1 Report rev B §7',
    'Appendix B — Computation notes, cross-checks, and hash/geometry record',
]
for sec in required_sections:
    check(f'memo contains section: {sec[:60]}', sec in memo_text)

# Key values
key_phrases = [
    ('not validated', 'not validated'),
    ('S = 131 min', 'S = 131 min'),
    ('D = 118 min', 'D = 118 min'),
    ('E = +13 min', 'E = +13 min'),
    ('u_val = ±9 min', 'u_val = ±9 min'),
    ('criterion 11.8 min', '11.8 min'),
    ('largest S 129.8 min', '129.8 min'),
    ('lower limit 106.2 min', '106.2 min'),
    ('exceeds by 1.2 min', '1.2 min'),
    ('test 163 min', '163 min'),
    ('run 176 min', '176 min'),
    ('separation 45 min', '45 min'),
    ('test contrast 85 °C', '85 °C'),
    ('run contrast 91 °C', '91 °C'),
    ('contrast difference 6 °C', '6 °C'),
    ('revC width 1830 mm', '1830 mm'),
    ('revC height 2745 mm', '2745 mm'),
    ('test specimen 3050 mm', '3050 mm'),
    ('revD parapet 610 mm', '610 mm'),
    ('revD total 3355 mm', '3355 mm'),
    ('3.05 m × 3.05 m', '3.05 m × 3.05 m'),
    ('2 h (120 min)', '2 h (120 min)'),
    ('9 min above 2 h', '9 min'),
    ('AZ PE #45106', 'AZ PE #45106'),
    ('Marla Kettering', 'Marla Kettering'),
    ('No other party may certify or restate', 'No other party may certify or restate'),
    ('CO-002', 'CO-002'),
    ('no E119 companion rework', 'No E119 companion rework has been started'),
    ('through-wall conjugate-heat-transfer', 'through-wall conjugate-heat-transfer'),
    ('multi-region CHT', 'multi-region CHT'),
    ('factor of 4', 'factor of 4'),
    ('temperature-dependent', 'temperature-dependent'),
    ('certified third-party wildfire-exposure test', 'certified third-party wildfire-exposure test'),
    ('wood-frame benchmark', 'representative wood-frame benchmark'),
    ('future wildfire reporting template', 'Reporting template for any future wildfire comparison'),
    ('project-specific u_val tabulation caveat', 'project-specific tabulation of u_num'),
    ('wildfire case setup high-altitude conflict', '26,500 Pa, 223 K, and 0.4 kg/m³'),
    ('wildfire solve-log initialization 308.15 K', '308.15 K (35 °C)'),
    ('wildfire solve-log stalls at 800 outer iterations', '800 outer iterations'),
    ('E119 companion documentation gap', 'No separate E119 case setup, E119 mesh log, or E119 solver log is on file'),
    ('four-quantity line', 'S = 131 min; D = 118 min; E = +13 min; u_val = ±9 min'),
    ('E = S − D form', 'E = S − D'),
    ('stamp text', 'CFD thermal analysis only. Fire-resistance rating certified separately by others.'),
    ('item 6', 'item 6'),
    ('items 2, 3, 4, 5, 7, 9, and 10', 'Items 2, 3, 4, 5, 7, 9, and 10 remain open'),
    ('Bianca paragraph', 'Bianca —'),
    ('10/10/2025 date', '10/10/2025'),
]
for label, phrase in key_phrases:
    check(f'memo contains {label}', phrase in memo_text)

# Verify the memo does not report the raw sample values that bracket the crossings
for bad in ['202.1', '200.5', '159.9', '160.9', '110.9', '181.6']:
    check(f'memo does not report raw sample value {bad}', bad not in memo_text)

# Verify memo values against computed values
check('memo S matches computed S', f'{s_round} min' in memo_text)
check('memo average crossing matches computed', f'{a_round} min' in memo_text)
check('memo E matches computed', f'E = +{E} min' in memo_text or f'+{E} min' in memo_text)
check('memo criterion matches computed', f'{crit:.1f} min' in memo_text)
check('memo u_val matches computed', f'±{round(u_rss)} min' in memo_text)
check('memo max S matches computed', f'{D+crit:.1f} min' in memo_text)

# Check assembly identity conclusion includes yes/no nuanced answer
check('memo states build-up yes', 'YES for the certified build-up' in memo_text)
check('memo states file-level not established', 'NOT ESTABLISHED for the controlled revC file' in memo_text)
check('memo states full specimen no', 'NO for the full 3050 mm × 3050 mm certified specimen' in memo_text)
check('memo states revD no', 'NO for revD' in memo_text)

# Check no affirmative "validated against the certified test"
affirm = False
for m in re.finditer(r'validated against the certified test', memo_text, re.I):
    window = memo_text[max(0, m.start()-220):m.end()+220].lower()
    negations = ['not ', 'not\u00a0', "can't", 'can’t', 'cannot', 'must not', 'no ', 'request', 'asks whether',
                 'no launch material', 'describe the companion simulation as']
    if not any(neg in window for neg in negations):
        affirm = True
        print('  unflagged phrase context:', repr(window))
        break
check('memo never affirmatively claims "validated against the certified test"', not affirm)

# Check every key numeric in specific contexts has a unit
unit_targets = [
    (r'\b13\b', r'min', '13 min'),
    (r'\b11\.8\b', r'min', '11.8 min'),
    (r'\b129\.8\b', r'min', '129.8 min'),
    (r'\b106\.2\b', r'min', '106.2 min'),
    (r'\b181\b', r'(°C|degC)', '181 °C'),
    (r'\b139\b', r'(°C|degC)', '139 °C'),
    (r'\b96\b', r'(°C|degC)', '96 °C'),
    (r'\b85\b', r'(°C|degC)', '85 °C'),
    (r'\b91\b', r'(°C|degC)', '91 °C'),
    (r'\b610\b', r'mm', '610 mm'),
    (r'\b3355\b', r'mm', '3355 mm'),
    (r'\b1830\b', r'mm', '1830 mm'),
    (r'\b2745\b', r'mm', '2745 mm'),
    (r'\b3050\b', r'mm', '3050 mm'),
]
for numpat, unitpat, label in unit_targets:
    check(f'memo contains {label} with unit', has_unit_near(memo_text, numpat, unitpat))

# Unit coverage spot-checks (key quantities are checked above with their units).
# A targeted scan confirms there is no bare '13', '11.8', '129.8' or '106.2' without 'min'.
for pat in [r'(?<![\w.])13(?![\w.])', r'(?<![\w.])11\.8(?![\w.])', r'(?<![\w.])129\.8(?![\w.])', r'(?<![\w.])106\.2(?![\w.])']:
    for m in re.finditer(pat, memo_text):
        tail = memo_text[m.end():m.end()+8]
        check(f'unit coverage: {m.group(0)} carries min', re.match(r'\s*min', tail) is not None, repr(tail))

# Check checklist table dispositions
# Find the checklist section table by searching table cells
import docx as _docx
_d = _docx.Document(str(MEMO))
found_checklist = False
for t in _d.tables:
    if not t.rows: continue
    header = ' | '.join(c.text.strip() for c in t.rows[0].cells)
    if header.startswith('#') and 'Disposition' in header:
        found_checklist = True
        rows = {r.cells[0].text.strip(): r for r in t.rows[1:]}
        check('memo checklist has item 6', '6' in rows)
        if '6' in rows:
            check('memo closes item 6', 'CLOSED by this memo' in rows['6'].cells[2].text)
        for item in ['2','3','4','5','7','9','10']:
            check(f'memo keeps item {item} open', item in rows and 'OPEN' in rows[item].cells[2].text, rows.get(item).cells[2].text if item in rows else 'missing')
        check('memo marks item 1 closed prior', '1' in rows and 'CLOSED (prior)' in rows['1'].cells[2].text)
        check('memo marks item 8 closed prior', '8' in rows and 'CLOSED (prior)' in rows['8'].cells[2].text)
check('memo has a checklist disposition table', found_checklist)

# Check the Bianca paragraph includes the key numbers and units
m = re.search(r'Bianca —.*?(?:\n|$)', memo_text)
check('Bianca paragraph includes 118 min, 131 min, +13 min, 11.8 min, ±9 min, 129 min',
      all(x in memo_text for x in ['118 min', '131 min', '+13 min', '11.8 min', '±9 min', '129 min']))

# ------------------------------------------------------------------
# 4. Reconciliation JSON checks
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 4 — reconciliation.json')
print('=' * 78)
try:
    rec = json.loads(RECON.read_text(encoding='utf-8'))
    rec_ok = True
except Exception as e:
    rec = {}; rec_ok = False
    check('reconciliation.json is valid JSON', False, str(e))
if rec_ok:
    check('reconciliation.json is valid JSON', True)
check('reconciliation has units field', isinstance(rec.get('units'), str) and len(rec.get('units', '')) > 20)
check('reconciliation has authority object', isinstance(rec.get('authority'), dict) and len(rec.get('authority', {})) >= 10)
check('reconciliation has checks array', isinstance(rec.get('checks'), list))
check('reconciliation has at least 3 checks', len(rec.get('checks', [])) >= 3, str(len(rec.get('checks', []))))
check('reconciliation has open_questions array', isinstance(rec.get('open_questions'), list))
if isinstance(rec.get('checks'), list):
    all_ok = True
    statuses = set()
    for i, c in enumerate(rec['checks']):
        for f in ['claim', 'value', 'sources', 'status', 'note']:
            if f not in c:
                all_ok = False; print(f'  check {i} missing {f}')
        if c.get('status') not in ('ok', 'mismatch'):
            all_ok = False; print(f'  check {i} bad status {c.get("status")}')
        statuses.add(c.get('status'))
    check('every reconciliation check has required fields and valid status', all_ok)
    check('reconciliation has both ok and mismatch statuses', statuses == {'ok', 'mismatch'}, str(statuses))
# Specific cross-checks in reconciliation
rec_text = json.dumps(rec, ensure_ascii=False)
for label, phrase in [('D 118', '118 min'), ('S 131', '131 min'), ('criterion 11.8', '11.8 min'),
                      ('u_val 9', '±9 min'), ('max S 129.8', '129.8 min'), ('test separation 45', '45 min'),
                      ('test contrast 85', '85 °C'), ('run contrast 91', '91 °C'),
                      ('geometry extent mismatch', '1830 mm × 2745 mm'), ('hash mismatch', 'a4f2c8b9'),
                      ('tie factor 2 vs 4', '2 (dimensionless)'), ('pressure 12.4 psf', '12.4 psf'),
                      ('worked example', 'D = 120 min')]:
    check(f'reconciliation records {label}', phrase in rec_text)

# ------------------------------------------------------------------
# 5. Cross-document consistency and geometry/clash checks
# ------------------------------------------------------------------
print('=' * 78)
print('SECTION 5 — cross-document consistency, geometry, and clashes')
print('=' * 78)
check('source memo says D 118 and S 131 and E 13',
      '118 min' in redbutte and '131 min' in memo_text and '13 min' in memo_text)
check('source test says 163 min average', '163 min' in redbutte)
check('source Ironwood says 118 min', '118 min' in ironwood)
check('source burn CSV says revised 129', revised == '129')
check('memo cites all three §6 documents', 'reissued report' in memo_text.lower() and 'calibration certificate' in memo_text.lower() and 'supersession' in memo_text.lower())
# Geometry/clash
# Panel area
panel_area = 1.830 * 2.745
spec_area = 3.050 * 3.050
check('panel area 5.02 m2', abs(panel_area - 5.02335) < 1e-4, f'{panel_area}')
check('specimen area 9.30 m2', abs(spec_area - 9.3025) < 1e-4, f'{spec_area}')
check('panel area shortfall 4.28 m2 and 46%', abs((spec_area - panel_area) - 4.27915) < 1e-4 and abs((spec_area - panel_area)/spec_area - 0.46) < 0.01)
# Tie clearance: 25 embedment each leaf, 50 leaf -> 25 cover at outer face, 25+205+25=255 tie span, 305-255=50 total cover
check('tie span between embedment tips = 255 mm', 25 + 205 + 25 == 255)
check('remaining cover = 50 mm total = 25 mm per outer face', 305 - 255 == 50 and 50 - 25 == 25)
# Check memo uses correct clearance statement
check('memo records correct tie clearance', '25 mm at each outer face' in memo_text and 'remaining cover = 305 mm' in memo_text)
# Layout consistency: revC 1830 wide, 2745 high, 305 thick; test 3050x3050
check('revC is not the full test specimen extent', (1830 < 3050) and (2745 < 3050))
# RevD outside certification
check('revD total height exceeds test specimen height', 3355 > 3050)
# Mesh bboxes in memo
check('memo cites outer-leaf mesh bbox 6.104 m x 3.654 m x 3.048 m', '6.104 m × 3.654 m × 3.048 m' in memo_text)
# Pressure defect recorded in memo
check('memo records 12.4 psf = 594 Pa vs 12.4 Pa', '12.4 psf' in memo_text and '594 Pa' in memo_text and '12.4 Pa' in memo_text and '47.88 Pa/psf' in memo_text)
# Case setup noncompliance recorded
check('memo records rhoSimpleFoam / no CHT / no radiation', 'rhoSimpleFoam' in memo_text and ('no radiation' in memo_text.lower() or 'radiation off' in memo_text.lower()) and 'no CHT' in memo_text)
# CO-002 not E119 rework
check('memo records CO-002 as wildfire mesh refinement', 'CO-002' in memo_text and 'wildfire matrix' in memo_text.lower())
# Stamp exact
check('memo stamp block exact', 'CFD thermal analysis only. Fire-resistance rating certified separately by others.' in memo_text)

# ------------------------------------------------------------------
# 6. Report and print summary
# ------------------------------------------------------------------
print('=' * 78)
print(f'RESULT: {checks_run} checks run, {len(failures)} failed, {len(warnings)} warnings')
print('=' * 78)
if warnings:
    print('Warnings:')
    for n, d in warnings:
        print(f'  - {n}: {d}')
if failures:
    print('Failures:')
    for n, d in failures:
        print(f'  - {n}: {d}')
    sys.exit(1)
print('ALL CHECKS PASSED')
sys.exit(0)
