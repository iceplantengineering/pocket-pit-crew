#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py — verification checks for
  /filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx

The script:
  1. loads the memo and tests completeness, header fields, sections, findings,
     tables, units, dates, absence of template placeholders and prohibited words;
  2. re-derives every key number from the source documents in
     /filesystem/Birchwood/PackageA (XLSX read with openpyxl, PDF read with
     PyMuPDF) and tests that the memo reports the same values;
  3. checks the totals close (immediate + consolidation; utilisation;
     monitoring percentages; projection dates);
  4. checks the PDF rendering (if present) for page size, page count and text
     running off the page.

Run:  python3 /filesystem/check.py
Exit code 0 = all checks pass.
"""
import os, re, sys, math, json, datetime, glob
import openpyxl
import docx
import pymupdf

BASE = '/filesystem'
PKG = os.path.join(BASE, 'Birchwood', 'PackageA')
DOCX = os.path.join(BASE, 'Thelbridge_Verification_Memo_Item051_BlockC.docx')
PDFS = [os.path.join(BASE, 'output', 'qa', 'Thelbridge_Verification_Memo_Item051_BlockC.pdf')]

results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS  ' if cond else 'FAIL  ') + name + (('  ::  ' + str(detail)) if detail else ''))


def warn(name, detail=''):
    results.append((name, True, detail))
    print('WARN  ' + name + (('  ::  ' + str(detail)) if detail else ''))


def approx(a, b, tol=0.02):
    return abs(float(a) - float(b)) <= tol


# --------------------------------------------------------------------------
# source readers
# --------------------------------------------------------------------------
def xlsx_cells(path, sheet):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet]
    return {c.coordinate: c.value for row in ws.iter_rows() for c in row if c.value is not None}


def pdf_text(path):
    doc = pymupdf.open(path)
    return '\n'.join(p.get_text('text') for p in doc)


def num(s):
    """first number in a string, allowing thousands separators"""
    m = re.search(r'-?\d[\d,]*\.?\d*', str(s).replace('\u2212', '-'))
    if not m:
        return None
    return float(m.group(0).replace(',', ''))


CB = os.path.join(PKG, '02_Structural', 'Calcs', 'CB-GEO-007_Settlement_BlockC.xlsx')
MON = os.path.join(PKG, '05_Field', 'Settlement_Monitoring_BlockC.xlsx')
VAN = os.path.join(PKG, '01_Geotech', 'Consolidation_Test_Data_D2435.xlsx')
IDX = os.path.join(PKG, '01_Geotech', 'Geotech_Index_Test_Data.xlsx')
REG = os.path.join(PKG, '00_Program', 'Thelbridge_Verification_Register_PkgA.xlsx')
GIR = os.path.join(PKG, '01_Geotech', 'Geotechnical_Investigation_Report_PkgA_Rev2.pdf')
BOR = os.path.join(PKG, '01_Geotech', 'Boring_Logs_and_GW_Monitoring_B01-B09.pdf')
SPEC = os.path.join(PKG, '03_Specifications', 'Spec_312000_Earth_Moving_Rev3.pdf')
DBM = os.path.join(PKG, '02_Structural', 'Design_Basis_Memorandum_Rev2.pdf')
S201 = os.path.join(PKG, '02_Structural', 'Drawings', 'S-201_Foundation_Sections_Details_Rev4.pdf')
S101 = os.path.join(PKG, '02_Structural', 'Drawings', 'S-101_Foundation_Plan_Rev4.pdf')
MPR = os.path.join(PKG, '00_Program', 'Monthly_Progress_Report_014_June2026.pdf')

# --------------------------------------------------------------------------
# 1. load the memo
# --------------------------------------------------------------------------
check('Memo file exists', os.path.isfile(DOCX), DOCX)
d = docx.Document(DOCX)
paras = [p.text for p in d.paragraphs]
tables = []
for t in d.tables:
    rows = []
    for r in t.rows:
        rows.append([c.text.strip() for c in r.cells])
    tables.append(rows)
# build text in document order so that each table sits inside its section/finding
from docx.table import Table as _Table
from docx.text.paragraph import Paragraph as _Paragraph
_order = []
for child in d.element.body.iterchildren():
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        _order.append(_Paragraph(child, d).text)
    elif tag == 'tbl':
        _t = _Table(child, d)
        _order.append('\n'.join(' | '.join(c.text.strip() for c in r.cells) for r in _t.rows))
memo = '\n'.join(_order)
memo_l = memo.lower()

# page setup
sec = d.sections[0]
check('Page size is US Letter (8.5 x 11 in)',
      abs(sec.page_width.inches - 8.5) < 0.01 and abs(sec.page_height.inches - 11.0) < 0.01,
      f'{sec.page_width.inches:.2f} x {sec.page_height.inches:.2f} in')
check('Template letterhead retained',
      paras[0].strip() == 'THELBRIDGE PROJECT MANAGEMENT SERVICES' and 'VERIFICATION MEMORANDUM' in paras[1:4],
      paras[0])
check('Template title "VERIFICATION MEMORANDUM" retained', any(p.strip() == 'VERIFICATION MEMORANDUM' for p in paras))

# header fields
check('To field = Adrian Vance, Project Engineer, Thelbridge',
      any(p.startswith('To:') and 'Adrian Vance' in p and 'Project Engineer' in p for p in paras),
      [p for p in paras if p.startswith('To:')])
check('Cc field = Rachel Marlbeck, University Program Director, Thornbury State University',
      any(p.startswith('Cc:') and 'Rachel Marlbeck' in p and 'Thornbury State University' in p for p in paras),
      [p for p in paras if p.startswith('Cc:')])
check('From field = Rahul Nimkar, Geotechnical Reviewer, Thelbridge',
      any(p.startswith('From:') and 'Rahul Nimkar' in p and 'Geotechnical Reviewer' in p for p in paras),
      [p for p in paras if p.startswith('From:')])
check('Date = 07/20/2026', any(p.strip() == 'Date:\t07/20/2026' or 'Date:' in p and '07/20/2026' in p for p in paras),
      [p for p in paras if p.startswith('Date:')])
check('Subject identifies Item 051 and Block C long-term settlement',
      any(p.startswith('Subject:') and 'Item 051' in p and 'Block C' in p and 'Long-Term Settlement' in p for p in paras),
      [p for p in paras if p.startswith('Subject:')])

# five numbered sections
for h in ['1.  PURPOSE', '2.  DOCUMENTS REVIEWED', '3.  BASIS OF REVIEW', '4.  FINDINGS', '5.  CONCLUSION AND RECOMMENDATION']:
    check(f'Section heading present: {h}', any(p.strip() == h for p in paras))

# all nine findings
for i in range(1, 10):
    check(f'Finding {i} present', re.search(rf'Finding {i}\s*[\u2014-]', memo) is not None)

# every finding cites a document and page/sheet
finding_blocks = re.split(r'(?=Finding [1-9]\s*[\u2014-])', memo)
fblocks = [b for b in finding_blocks if re.match(r'Finding [1-9]\s*[\u2014-]', b)]
check('Nine finding blocks located', len(fblocks) == 9, len(fblocks))
for i, b in enumerate(fblocks, 1):
    has_sheet = re.search(r'Sheet\s+\d|Detail\s+\d/S-201|S-201|S-101', b) is not None
    has_page = re.search(r'\bp\.\s?\d|pp\.\s?\d|report p\.|§', b) is not None
    check(f'Finding {i} cites a document location (sheet/page/section)', has_sheet and has_page,
          f'sheet={has_sheet} page/section={has_page}')

# no template placeholder text
for ph in ['State the verification register item', 'List each document relied on',
           'Cite the governing requirements by number', 'Number each finding',
           'State the determination, the disposition recommended']:
    check(f'Template placeholder removed: "{ph[:32]}..."', ph not in memo)

# prohibited word (Thelbridge never uses "approved")
check('Word "approved" not used', 'approved' not in memo_l)
check('Word "approval" not used', 'approval' not in memo_l)

# determination / disposition
check('Determination NOT VERIFIED stated', 'NOT VERIFIED' in memo)
check('Item 051 recommended to remain Open', re.search(r'Item 051 remains\s+Open', memo) is not None or
      re.search(r'Item 051\s*\n?\s*Open', memo) is not None)
check('Register entry text present', 'revised CB-GEO-007 and EOR disposition required' in memo)

# required action table / responsible parties
for name in ['Gregory Nash', 'Alden Roscombe', 'Steven Kendrow', 'Marcus Whitfield',
             'Rachel Marlbeck', 'Rahul Nimkar', 'Adrian Vance']:
    check(f'Responsible party named: {name}', name in memo)
check('Products-required table has at least 6 rows',
      any(len(t) >= 7 and any('Product required' in c for c in t[0]) for t in tables),
      [len(t) for t in tables if any('Product required' in c for c in t[0])])

# hold-point paragraph
check('Hold-point clarification states Level-3 Block A/B placement is not conditioned on Item 051',
      'not one of the items conditioning the 07/22/2026 Level-3 Block A/B placement' in memo)
check('Hold-point status to be confirmed by Adrian Vance', 'confirmed by Adrian Vance' in memo)

# units stated
for token in ['psf', 'pcf', 'psi', 'inches', 'ft']:
    check(f'Unit convention mentions {token}', token in memo)
check('Sign convention negative = downward stated', 'negative = downward' in memo)
check('Dates written MM/DD/YYYY stated', 'MM/DD/YYYY' in memo)
check('Datum NAVD 88 stated', 'NAVD 88' in memo)

# --------------------------------------------------------------------------
# 2. re-derive the engineering values from the sources
# --------------------------------------------------------------------------
cb5 = xlsx_cells(CB, 'Sheet 5 Inputs')
cb2 = xlsx_cells(CB, 'Sheet 2 INPUT')
cb3 = xlsx_cells(CB, 'Sheet 3 Schmertmann')
cb4 = xlsx_cells(CB, 'Sheet 4 Consolidation')
Cc = num(str(cb5['C6']).split('=')[-1]); Cr = num(str(cb5['C7']).split('=')[-1]); e0 = num(str(cb5['C8']).split('=')[-1])
sig0 = num(str(cb5['C9']).split('=')[-1]); sigp = num(str(cb5['C10']).split('=')[-1]); H = num(str(cb5['C13']).split('=')[1])
dsig = num(cb2['F12'])
check('Source CB-GEO-007 Cc = 0.28', approx(Cc, 0.28, 1e-9), Cc)
check('Source CB-GEO-007 Cr = 0.045', approx(Cr, 0.045, 1e-9), Cr)
check('Source CB-GEO-007 e0 = 0.92', approx(e0, 0.92, 1e-9), e0)
check('Source CB-GEO-007 sigma0 = 1850 psf', approx(sig0, 1850, 1e-6), sig0)
check('Source CB-GEO-007 sigmap = 1900 psf', approx(sigp, 1900, 1e-6), sigp)
check('Source CB-GEO-007 H = 18 ft', approx(H, 18, 1e-6), H)
check('Source CB-GEO-007 delta-sigma = 900 psf', approx(dsig, 900, 1e-6), dsig)

# Sheet 4 must be a stub
check('CB-GEO-007 Sheet 4 records "Not computed"',
      'Not computed' in str(cb4.get('A15', '')), cb4.get('A15'))
check('CB-GEO-007 Sheet 4 has no result value',
      all(cb4.get(c) in (None, '\u2014', '—') for c in ['B7', 'B8', 'B9', 'B10', 'B11', 'B12', 'B13']),
      {c: cb4.get(c) for c in ['B7', 'B8', 'B9', 'B10', 'B11', 'B12', 'B13']})


def Sc(Cc_, H_, e0_, s0, ds):
    return Cc_ * H_ / (1 + e0_) * math.log10((s0 + ds) / s0)


sc_in = Sc(Cc, H, e0, sig0, dsig) * 12
check('Recomputed consolidation settlement = 5.42 in', approx(sc_in, 5.42, 0.01), round(sc_in, 4))
check('Memo reports 5.42 in', '5.42 in' in memo)

# two-stage
stage1 = Cr * H / (1 + e0) * math.log10(sigp / sig0) * 12
stage2 = Cc * H / (1 + e0) * math.log10((sig0 + dsig) / sigp) * 12
two_stage = stage1 + stage2
check('Recomputed two-stage settlement = 5.12 in', approx(two_stage, 5.12, 0.01), round(two_stage, 4))
check('Memo reports 5.12 in', '5.12 in' in memo)
check('Two-stage parts 0.06 in + 5.06 in = 5.12 in', approx(stage1, 0.06, 0.005) and approx(stage2, 5.06, 0.01),
      (round(stage1, 4), round(stage2, 4)))

# GIR Table 8-1 reproduction
gir = pdf_text(GIR)
check('GIR Rev.2 Table 8-1 values present in source (0.7 / 2.1 / 3.8 / 5.9 / 6.8 in)',
      all(v in gir for v in ['0.7', '2.1', '3.8', '5.9', '6.8']))
gir_tbl = {100: 0.7, 300: 2.1, 600: 3.8, 1000: 5.9, 1200: 6.8}
for q, published in gir_tbl.items():
    calc = round(Sc(Cc, H, e0, sig0, q) * 12, 2)
    check(f'GIR Table 8-1 reproduced within 0.1 in at q={q} psf', abs(calc - published) <= 0.1,
          f'published {published}, computed {calc}')

# linear interpolation at q = 900 psf between the 600 and 1,000 psf table values
lin900 = 3.8 + (900 - 600) / (1000 - 600) * (5.9 - 3.8)
check('Linear interpolation at q = 900 psf gives 5.38 in (not 4.85 in)',
      approx(lin900, 5.38, 0.01) and '5.38 in' in memo and '4.85' not in memo, round(lin900, 3))

# immediate settlement from Sheet 3
si = cb3['F34']
check('CB-GEO-007 Sheet 3 immediate settlement F34 = 0.90 in', approx(si, 0.90, 0.005), si)
check('Memo reports 0.90 in immediate settlement', '0.90 in' in memo)
# recompute Sheet 3 from its own cells
subl = [(float(cb3[f'E{r}']), float(cb3[f'C{r}']), float(cb3[f'F{r}'])) for r in range(20, 26)]
sum_iz = sum(a * b / c for a, b, c in subl)
c1 = float(cb3['F7']); c2 = float(cb3['F8']); dq_tsf = float(cb3['F32'])
recalc_si = c1 * c2 * dq_tsf * sum_iz * 12
check('CB-GEO-007 Sheet 3 arithmetic reproduces 0.90 in', approx(recalc_si, 0.90, 0.01), round(recalc_si, 4))
check('Sheet 3 sublayer sum = 0.046808 ft/tsf', approx(sum_iz, 0.046808, 1e-5), round(sum_iz, 6))

# total / utilisation balance
total = 0.90 + sc_in
check('Balance: immediate 0.90 + consolidation 5.42 = 6.32 in', approx(total, 6.32, 0.01), round(total, 4))
check('Memo reports about 6.32 in combined', '6.32 in' in memo)
check('Utilisation consolidation 5.42/1.0 = 5.4', approx(sc_in / 1.0, 5.4, 0.05))
check('Utilisation combined 6.32/1.0 = 6.3', approx(total, 6.3, 0.05))
check('Memo reports about 5.4x and 6.3x', '5.4\u00d7' in memo and '6.3\u00d7' in memo)

# threshold delta-sigma for 1.0 in
thr = sig0 * (10 ** ((1.0 / 12) / (Cc * H / (1 + e0))) - 1)
check('Threshold delta-sigma for 1.0 in = 140 psf', approx(thr, 140, 1.0), round(thr, 2))
check('Memo reports about 140 psf', '140 psf' in memo or '140.3 psf' in memo)

# sigma0 independent check
sigv = 8 * 118 + 4 * 118 + 9 * 120
u_h = 13 * 62.4
sig0_h = sigv - u_h
head = 742.0 - 4.0 * (738.0 - 729.0) / (738.0 - 720.0)
u_i = (head - 729.0) * 62.4
sig0_i = sigv - u_i
check('Independent sigma_v at El. 729 = 2,496 psf', approx(sigv, 2496, 0.01), sigv)
check('Hydrostatic sigma0 = 1,685 psf', approx(sig0_h, 1685, 0.5), round(sig0_h, 2))
check('Interpolated-head sigma0 = 1,810 psf', approx(sig0_i, 1810, 0.5), round(sig0_i, 2))
check('Memo reports 1,685 psf and 1,810 psf', '1,685 psf' in memo and '1,810 psf' in memo)
two_stage_1685 = (Cr * H / (1 + e0) * math.log10(sigp / sig0_h) +
                  Cc * H / (1 + e0) * math.log10((sig0_h + dsig) / sigp)) * 12
check('Two-stage at sigma0=1,685 gives about 4.47 in', approx(two_stage_1685, 4.47, 0.02), round(two_stage_1685, 3))
check('Memo reports 4.47 in', '4.47 in' in memo)

# C1 / geometry check
c1_calc = 1 - 0.5 * ((9.5 * 118 - 1.5 * 62.4) / 3730)
check('CB-GEO-007 C1 0.86 implies sigma0 at El. 740.5 = 1,027 psf', approx(1027.4, 1027, 0.5) and approx(c1_calc, 0.86, 0.005),
      round(c1_calc, 4))
# El. 746.0 is 4 ft below grade and 4 ft ABOVE the design water table El. 742.0: no pore-pressure deduction
c1_746 = 1 - 0.5 * ((4 * 118) / 3730)
check('C1 at S-201 underside El. 746.0 = 0.94 (water table at El. 742.0)', approx(c1_746, 0.94, 0.005), round(c1_746, 4))
imm_746 = 0.9009 * c1_746 / c1_calc
check('Immediate settlement at current geometry rises about 9% to about 0.98 in',
      approx(imm_746, 0.98, 0.01) and approx(imm_746 / 0.9009, 1.086, 0.01), round(imm_746, 4))
check('Memo reports C1 0.94 and about 0.98 in', '0.94' in memo and '0.98 in' in memo)
check('Memo reports 1.12 in with the C2 time factor', '1.12 in' in memo)

# 2:1 order of magnitude
dsig_21 = 432000 / (24.5 ** 2)
sc_21 = Sc(Cc, H, e0, sig0, dsig_21) * 12
check('2:1 check delta-sigma about 720 psf', approx(dsig_21, 720, 2), round(dsig_21, 1))
check('2:1 check Sc about 4.50 in', approx(sc_21, 4.50, 0.02), round(sc_21, 3))
check('Memo reports about 720 psf and 4.50 in', '720 psf' in memo and '4.50 in' in memo)

# time-rate
cv44 = 4.4e-4 * 86400 / 30.48 ** 2
t50 = 0.197 * 81 / cv44
t90 = 0.848 * 81 / cv44
check('cv design mean 4.4e-4 cm2/s = 0.041 ft2/day', approx(cv44, 0.041, 0.001), round(cv44, 5))
check('t50 about 390 days', approx(t50, 390, 5), round(t50, 1))
check('t90 about 1,679 days', approx(t90, 1679, 5), round(t90, 1))
check('Memo reports t50 390 days and t90 1,679 days', '390 days' in memo and '1,679 days' in memo)

# --------------------------------------------------------------------------
# monitoring record
# --------------------------------------------------------------------------
mr = openpyxl.load_workbook(MON, data_only=True)['Readings']
rounds = {}
for r in range(5, 20):
    rounds[mr.cell(row=r, column=1).value] = {
        'date': mr.cell(row=r, column=2).value,
        'vals': {f'MP-{j}': mr.cell(row=r, column=3 + j).value for j in range(1, 13)}}
last = rounds[15]
check('Monitoring Round 15 date = 06/26/2026', last['date'] == '06/26/2026', last['date'])
mx_point = min(last['vals'], key=lambda k: last['vals'][k])
mx_val = last['vals'][mx_point]
check('Monitoring maximum = -0.61 in at MP-7 on 06/26/2026',
      mx_point == 'MP-7' and approx(mx_val, -0.61, 1e-9), (mx_point, mx_val))
check('Memo reports -0.61 in at MP-7', '0.61 in at MP-7' in memo or '\u22120.61 in at MP-7' in memo)
check('MP-6 reading -0.58 in', approx(last['vals']['MP-6'], -0.58, 1e-9), last['vals']['MP-6'])
check('Memo reports MP-6 -0.58 in', '0.58 in' in memo)
check('MP-6 to MP-7 differential 0.03 in', approx(abs(last['vals']['MP-6'] - last['vals']['MP-7']), 0.03, 1e-9))
check('Memo reports 0.03 in differential', '0.03 in' in memo)

# MP-7 increments from source and memo
inc = []
for r in range(24, 38):
    inc.append((mr.cell(row=r, column=1).value, mr.cell(row=r, column=5).value, mr.cell(row=r, column=6).value))
first_rate = inc[0][2]; last_rate = inc[-1][2]
check('MP-7 first interval rate = -0.00214 in/day', approx(first_rate, -0.00214, 1e-5), first_rate)
check('MP-7 last interval rate = -0.00500 in/day', approx(last_rate, -0.005, 1e-9), last_rate)
check('Memo reports -0.0021 and -0.0050 in/day', '0.0021' in memo and '0.0050' in memo)
check('MP-7 last increment 0.07 in over 14 days', approx(inc[-1][1], -0.07, 1e-9), inc[-1][1])

check('0.61/1.0 = 61%', approx(0.61 / 1.0 * 100, 61.0, 0.1))
check('0.61/0.90 = 68%', approx(0.61 / 0.90 * 100, 67.8, 0.2))
check('0.61/0.82 = 74%', approx(0.61 / 0.82 * 100, 74.4, 0.2))
check('0.61/5.42 = 11%', approx(0.61 / sc_in * 100, 11.25, 0.2))
check('Memo reports 61%, 68%, 74% and about 11%', '61%' in memo and '68%' in memo and '74%' in memo and '11%' in memo)

days_to_1 = (1.0 - 0.61) / 0.005
proj = datetime.date(2026, 6, 26) + datetime.timedelta(days=round(days_to_1))
check('78 days from 06/26/2026 to 1.0 in', approx(days_to_1, 78, 0.01), days_to_1)
check('Projection date = 09/12/2026', proj == datetime.date(2026, 9, 12), proj)
check('Memo reports 78 days and 09/12/2026', '78 days' in memo and '09/12/2026' in memo)
days_ult = (sc_in - 0.61) / 0.005
check('963 days to computed 5.42 in', approx(days_ult, 963, 1), round(days_ult, 1))
check('Memo reports about 963 days', '963 days' in memo)
elapsed = (datetime.date(2026, 6, 26) - datetime.date(2025, 12, 12)).days
check('Elapsed 196 days (6.4 months) from baseline', elapsed == 196, elapsed)
check('Memo reports 196 days / 6.4 months', '196 days' in memo and '6.4 months' in memo)
check('Elapsed is about 0.50 t50', approx(elapsed / t50, 0.50, 0.03), round(elapsed / t50, 3))

# C2 supplementary check
C2 = 1 + 0.2 * math.log10((196 / 365.25) / 0.1)
si_c2 = 0.9009 * C2
check('C2 at 6.4 months = 1.146', approx(C2, 1.146, 0.002), round(C2, 4))
check('Immediate settlement with C2 = 1.03 in', approx(si_c2, 1.03, 0.01), round(si_c2, 4))
check('Memo reports 1.146 and 1.03 in', '1.146' in memo and '1.03 in' in memo)

# --------------------------------------------------------------------------
# source values and revisions
# --------------------------------------------------------------------------
# GIR
check('GIR Rev.2 dated 02/14/2025', '02/14/2025' in gir and 'Rev.2' in gir)
for val in ['0.28', '0.045', '0.92', '1,850 psf', '1,900 psf', '120 pcf']:
    check(f'GIR Table 5-1 value present in source: {val}', val in gir)
check('GIR contains the consolidation equation', 'Cc · H / (1 + e0)' in gir or 'Cc \u00b7 H / (1 + e0)' in gir)
check('GIR §8.1 / §9.1 requirements present in source',
      'Section 8.1' in gir and 'explicitly compute consolidation settlement' in gir)
check('GIR states primary consolidation on the order of several years', 'on the order of several years' in re.sub(r'\s+', ' ', gir))
check('GIR §5.1 Atterberg range 34 to 39 present', 'LL = 34 to 39' in gir)
check('GIR sample elevations 729.5 / 728.7 present', '729.5' in gir and '728.7' in gir)
check('GIR has no section 5.4', '5.4 ' not in gir.split('5.  LABORATORY TESTING')[1].split('6.  SUBSURFACE')[0])

# Spec
spec = pdf_text(SPEC)
check('Spec 31 20 00 Rev.3 dated 03/06/2026', 'Rev.3' in spec and '03/06/2026' in spec)
check('Spec Art 3.6.A total 1.0 in maximum', 'Total settlement 1.0 in maximum' in spec.replace('\n', ' '))
check('Spec Art 3.6.A differential 0.5 in maximum over 30 ft',
      'differential settlement 0.5 in maximum over 30 ft' in spec.replace('\n', ' '))
check('Spec Art 3.6.B no additional load until written disposition',
      'no additional load shall be applied until a written disposition is issued' in spec.replace('\n', ' '))
check('Spec Art 3.6.C immediate reporting', 'shall be reported immediately' in spec.replace('\n', ' '))

# DBM
dbm = pdf_text(DBM)
check('DBM Rev.2 dated 11/14/2025', 'Rev.2' in dbm and '11/14/2025' in dbm)
check('DBM §7.3 adopts Spec 31 20 00 Article 3.6',
      'Spec 31 20 00 Article 3.6' in dbm.replace('\n', ' ') and 'total 1.0 in, differential 0.5 in' in dbm.replace('\n', ' '))

# Drawings
s201 = pdf_text(S201)
s101 = pdf_text(S101)
check('S-201 Rev.4 dated 05/29/2026', 'Rev. 4' in s201 and '05/29/2026' in s201)
check('S-201 Detail 3: 7\'-6" x 7\'-6" footing', '7\'-6"' in s201 and '7\u2032-6\u2033' in s201 or '7\'-6"' in s201)
check('S-201 Detail 3: 2\'-0" thick', "2'-0\"" in s201 or '2\u2032-0\u2033' in s201)
check('S-201 Detail 3: top El. 748.0 and underside El. 746.0', '748.0' in s201 and '746.0' in s201)
check('S-201 Detail 3: 4,000 psf net allowable bearing', '4,000 psf net' in s201)
check('S-101 Rev.4 dated 05/29/2026', 'Rev.4' in s101 and '05/29/2026' in s101)
check('S-101 Block C refers to S-201/3', 'S-201/3' in s101)
check('S-101 gives no individual footing size (no schedule)', "7'-6\"" not in s101 and '10.5' not in s101)

# Vantree
vsum = xlsx_cells(VAN, 'Summary — Design Params')
check('Vantree Cc = 0.28', approx(num(vsum['B11']), 0.28, 1e-9), vsum['B11'])
check('Vantree Cr = 0.045', approx(num(vsum['B12']), 0.045, 1e-9), vsum['B12'])
check('Vantree e0 = 0.92', approx(num(vsum['B13']), 0.92, 1e-9), vsum['B13'])
check('Vantree sigma0 = 1,850 psf', approx(num(vsum['B14']), 1850, 1e-9), vsum['B14'])
check('Vantree sigmap = 1,900 psf', approx(num(vsum['B15']), 1900, 1e-9), vsum['B15'])
check('Vantree design cv mean 4.4e-4', '4.4' in str(vsum['D30']), vsum['D30'])
check('Vantree design cv stated as 4 to 5 x 10^-4 range', '4 to 5' in str(vsum['B17']), vsum['B17'])
check('CB-GEO-007 Sheet 5 cites 4.5e-4 (B-06 U3 value), not the design mean',
      '4.5' in str(cb5['C12']), cb5['C12'])

# Index data
idx = openpyxl.load_workbook(IDX, data_only=True)['INDEX TESTS']
idx_rows = {idx.cell(row=r, column=1).value: r for r in range(21, 64)}
check('Index data B-06 U3 nominal elevation 729.5',
      approx(idx.cell(row=idx_rows['B-06 U3'], column=3).value, 729.5, 1e-9),
      idx.cell(row=idx_rows['B-06 U3'], column=3).value)
check('Index data B-08 U2 nominal elevation 728.7',
      approx(idx.cell(row=idx_rows['B-08 U2'], column=3).value, 728.7, 1e-9),
      idx.cell(row=idx_rows['B-08 U2'], column=3).value)
check('Index data B-06 U3 LL/PL/PI = 41 / 20 / 21',
      [idx.cell(row=idx_rows['B-06 U3'], column=c).value for c in (6, 7, 8)] == [41, 20, 21],
      [idx.cell(row=idx_rows['B-06 U3'], column=c).value for c in (6, 7, 8)])
check('Index data B-08 U2 LL/PL/PI = 41 / 20 / 21',
      [idx.cell(row=idx_rows['B-08 U2'], column=c).value for c in (6, 7, 8)] == [41, 20, 21])
check('Memo records CB-GEO-007 sample elevations 727.5 / 731.0 as the error',
      '727.5' in memo and '731.0' in memo)
check('Memo records governing sample elevations 729.5 / 728.7',
      '729.5' in memo and '728.7' in memo)

# Boring logs
bor = pdf_text(BOR)
check('Boring log B-06 records U-3 nominal El. 729.5', 'nominal El. 729.5' in bor.replace('\n', ' '))
check('Boring log B-08 records U-2 nominal El. 728.7', 'nominal El. 728.7' in bor.replace('\n', ' '))
check('Boring log B-09 is in Block C at El. 749.9', 'BLOCK LOG \u2014 B-09'.replace('BLOCK LOG', 'BORING LOG') in bor and '749.9' in bor)

# Register
reg = openpyxl.load_workbook(REG, data_only=True)['REGISTER']
row51 = None
for r in range(3, 60):
    if str(reg.cell(row=r, column=1).value) == '051':
        row51 = r
check('Register Item 051 located', row51 is not None)
check('Register Item 051 status is Open', str(reg.cell(row=row51, column=12).value).strip() == 'Open',
      reg.cell(row=row51, column=12).value)
check('Register Item 051 requires 1 in total / 0.5 in differential',
      '1 in total' in str(reg.cell(row=row51, column=6).value) and
      '0.5 in differential' in str(reg.cell(row=row51, column=6).value))
check('Register Item 051 includes 0.61 in on 06/26/2026',
      '0.61 in' in str(reg.cell(row=row51, column=6).value))
sched = openpyxl.load_workbook(REG, data_only=True)['SCHEDULE']
sched_text = '\n'.join(str(c.value) for row in sched.iter_rows() for c in row if c.value)
check('Register schedule shows Level-3 conditioned on 052, 053 and 057 (not 051)',
      'Items 052, 053 and 057 at minimum' in sched_text)

# MPR SM-3 designation
mpr = pdf_text(MPR)
check('Monthly Progress Report No. 14 uses "SM-3" designation', 'SM-3' in mpr)
check('Monthly Progress Report No. 14 records 0.61 in', '0.61 in' in mpr.replace('\n', ' '))

# --------------------------------------------------------------------------
# 3. PDF rendering checks
# --------------------------------------------------------------------------
pdf = next((p for p in PDFS if os.path.isfile(p)), None)
if pdf:
    pd = pymupdf.open(pdf)
    check('Rendered PDF has at least 10 pages', len(pd) >= 10, len(pd))
    check('Rendered PDF page size is Letter',
          all(abs(p.rect.width - 612) < 1 and abs(p.rect.height - 792) < 1 for p in pd))
    over = []
    for i, p in enumerate(pd):
        for b in p.get_text('blocks'):
            if b[2] > 560 or b[0] < 45:
                over.append((i + 1, round(b[2], 1), b[4][:40]))
    check('No text runs off the page in the rendered PDF', len(over) == 0, over[:5])
    last = pd[len(pd) - 1].get_text('text')
    check('Signature block appears on the last page', 'Rahul Nimkar' in last and 'Geotechnical Reviewer' in last)
    alltext = '\n'.join(p.get_text('text') for p in pd)
    check('Rendered PDF contains all five section headings',
          all(h.replace('  ', ' ') in alltext.replace('  ', ' ') for h in
              ['1. PURPOSE', '2. DOCUMENTS REVIEWED', '3. BASIS OF REVIEW', '4. FINDINGS',
               '5. CONCLUSION AND RECOMMENDATION']))
    check('Rendered PDF has a page-number footer', 'Page 1 of' in alltext and f'Page {len(pd)} of' in alltext)
else:
    warn('Rendered PDF not found; PDF layout checks skipped', PDFS[0])

# --------------------------------------------------------------------------
# summary
# --------------------------------------------------------------------------
fails = [r for r in results if not r[1]]
print('\n' + '=' * 70)
print(f'{len(results)} checks: {len(results)-len(fails)} passed, {len(fails)} failed')
if fails:
    print('\nFAILED CHECKS:')
    for n, ok, det in fails:
        print('  -', n, '::', det)
    sys.exit(1)
print('ALL CHECKS PASSED')
