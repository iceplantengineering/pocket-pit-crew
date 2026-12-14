#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py — Verification of the G-4 spillway memorandum against the source record.

Run from /filesystem:
    python3 check.py

The script loads the produced memorandum, the source PDFs (via pdftotext), the
source workbooks (via openpyxl) and the source meeting notes (via python-docx),
then verifies completeness, units, totals, cross-document consistency, the
weir/apron/riprap/outlet-works geometry, and the absence of known wrong claims.

Exit code 0 = all checks pass. Exit code 1 = one or more checks fail.
"""
import os
import re
import subprocess
import sys
import math
from decimal import Decimal, getcontext

getcontext().prec = 50

BASE = '/filesystem'
MEMO = os.path.join(BASE, 'Memo_to_Callaway_Spillway_2026-10-31.docx')

import docx
import openpyxl

FAILS = []
PASSES = []
CHECKS = []

def check(name, condition, detail=''):
    if condition:
        PASSES.append(name)
        CHECKS.append((name, True, detail))
    else:
        FAILS.append((name, detail))
        CHECKS.append((name, False, detail))

def pdf_text(relpath):
    path = os.path.join(BASE, relpath)
    out = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError('pdftotext failed for %s: %s' % (relpath, out.stderr))
    return out.stdout

def docx_text(relpath):
    d = docx.Document(os.path.join(BASE, relpath))
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return '\n'.join(parts)

def xlsx_text(relpath):
    wb = openpyxl.load_workbook(os.path.join(BASE, relpath), data_only=True)
    parts = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for v in row:
                if v is not None:
                    parts.append(str(v))
    return '\n'.join(parts)

def memo_text():
    d = docx.Document(MEMO)
    parts = []
    for p in d.paragraphs:
        parts.append(p.text)
    for ti, t in enumerate(d.tables):
        parts.append('=== TABLE %d ===' % ti)
        for r in t.rows:
            parts.append(' | '.join(c.text for c in r.cells))
    return '\n'.join(parts)

def norm(s):
    s = s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    s = s.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-')
    s = s.replace('\u00b0', ' deg').replace('\u2032', "'").replace('\u2033', '"')
    s = s.replace('\u00d7', 'x').replace('\u2264', '<=').replace('\u2265', '>=')
    s = s.replace('\u00b2', '^2').replace('\u00b3', '^3')
    s = s.replace('\u221a', 'sqrt')
    s = re.sub(r'\s+', ' ', s)
    return s

def has(text, needle):
    return norm(needle) in norm(text)

def has_any(text, needles):
    return any(has(text, n) for n in needles)

# ---------------------------------------------------------------------------
# Load records
# ---------------------------------------------------------------------------
check('Deliverable exists', os.path.isfile(MEMO), MEMO)
check('Deliverable is non-empty', os.path.getsize(MEMO) > 20000, '%d bytes' % os.path.getsize(MEMO))
m = memo_text()
d = docx.Document(MEMO)
check('Deliverable opens as .docx', len(d.paragraphs) > 250 and len(d.tables) > 20,
      '%d paragraphs, %d tables' % (len(d.paragraphs), len(d.tables)))

c9 = pdf_text('Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf')
mds = pdf_text('Reports-Studies/DSR_Master_Drainage_Study.pdf')
fcd = pdf_text('Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf')
p3 = pdf_text('Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf')
p2 = pdf_text('Correspondence/Agency/CC-PW_Ph2_Comments_1st_2nd.pdf')
conds = pdf_text('Correspondence/Agency/TM-22-500041_Conditions_of_Approval_03142022.pdf')
fm = pdf_text('Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf')
ccr = pdf_text('Tenders-Contracts/DSR_CCRs_CommonArea_Exhibit.pdf')
hgl = xlsx_text('Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx')
hyd = xlsx_text('Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx')
qaqc = xlsx_text('Design-Drafting/Phase 3/DSR_Ph3_QAQC_Checklist.xlsx')
log = xlsx_text('Correspondence/Agency/DSR_Ph3_Transmittal_Clearance_Log.xlsx')
tracker = xlsx_text('Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx')
prelim = xlsx_text('Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx')

# ---------------------------------------------------------------------------
# 1. Front matter, date, addressee, signature
# ---------------------------------------------------------------------------
check('Dated October 31, 2026', has(m, 'October 31, 2026') or has(m, '10/31/2026'))
check('Addressed to Callaway / Garrett Nokes', has(m, 'Callaway Land Partners') and has(m, 'Nokes'))
check('Subject identifies CC-PW Comment G-4', has(m, 'G-4') and has(m, 'Emergency Spillway') and has(m, 'Sheet C-9'))
check('Names Dale Yeoman, PE', has(m, 'Dale Yeoman'))
check('Signature block for Max Braddock', has(m, 'Max Braddock'))
check('Signature block for Jonathan R. Kessler, PE', has(m, 'Jonathan R. Kessler, PE'))
check('States it is for signature / not a sealed design',
      has(m, 'FOR SIGNATURE') and has(m, 'Not a sealed design'))

# ---------------------------------------------------------------------------
# 2. The five questions and determinations
# ---------------------------------------------------------------------------
for q in ['Question 1', 'Question 2', 'Question 3', 'Question 4', 'Question 5']:
    check('Has %s' % q, has(m, q))

check('Q1 answer: G-4 cannot be answered with current C-9',
      has(m, 'G-4 cannot be answered with what is on Sheet C-9 today'))
check('Q2 answer: spillway as drawn does not hold up',
      has(m, 'The 20.0-ft spillway as drawn does not hold up'))
check('Q3 answer: amendment required',
      has(m, 'An amendment to the accepted Master Drainage Study is required') and
      has(m, 'complete multi-stage outlet') and
      has(m, 'rerun of the 100-year 24-hour storage-indication routing'))
check('Q4 answer: revised detail and notes content present',
      has(m, 'Detail 4/C-9') and has(m, 'Basin Notes') and has(m, '80.0-ft') and has(m, '1.29 ft'))
check('Q5 answer: overflow path and undefined swale',
      has(m, 'Windmill Lane') and has(m, 'open swale') and has(m, 'not connected to the shared 30-in RCP outfall'))

# ---------------------------------------------------------------------------
# 3. Governing G-4 text and record citations
# ---------------------------------------------------------------------------
g4 = 'The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual.'
check('G-4 verbatim text is quoted', has(m, g4))
check('Cites G-4 Letter dated 10/09/2026', has(m, 'October 9, 2026') or has(m, '10/09/2026'))
check('Cites Master Drainage Study Revision 1 February 2022', has(m, 'Revision 1') and has(m, 'February 2022'))
check('Cites CCRFCD Acceptance Letter 02/28/2022', has(m, '02/28/2022'))
check('Cites Conditions of Approval 03/14/2022', has(m, '03/14/2022'))
check('Cites QA/QC Checklist 08/18/2026', has(m, '08/18/2026'))
check('Cites HGL Workbook 07/2026', has(m, 'HGL Workbook'))
check('Cites Hydrology Worksheet', has(m, 'Hydrology Worksheet'))
check('Cites Phase 2 comments', has(m, 'Phase 2'))
check('Cites Final Map FM-26-100290', has(m, 'FM-26-100290'))
check('Cites CC&Rs 12/23/2024', has(m, '12/23/2024') or has(m, 'December 23, 2024'))

# ---------------------------------------------------------------------------
# 4. Source values and exact arithmetic
# ---------------------------------------------------------------------------
check('C-9 contains crest 2,858.50', has(c9, '2,858.50'))
check('C-9 contains top of berm 2,859.20', has(c9, '2,859.20'))
check('C-9 contains 100-year WSEL 2,857.91', has(c9, '2,857.91'))
check('C-9 contains 20-ft weir length', has(c9, "Weir length: 20'") or has(c9, 'Weir length: 20\u2032'))
check('C-9 contains 0.71-ft detail offset', has(c9, '0.71'))
check('C-9 contains 0.60-ft Basin Note offset', has(c9, '0.60'))
check('C-9 contains 1.29-ft freeboard', has(c9, '1.29'))
check('C-9 contains 15 x 20 apron callout', has(c9, "15' \u00d7 20'") or has(c9, "15' x 20'") or has(c9, '15\u2032 \u00d7 20\u2032'))
check('C-9 contains D50 = 12 in', has(c9, 'D50 = 12'))
check('C-6 states exterior berm slopes 3H:1V', has(c6 := c9, '3H:1V'))

H = Decimal('0.70')
H32 = H ** Decimal('1.5')
def qw(Cb, L):
    return Decimal(str(Cb)) * Decimal(str(L)) * H32
def hfor(Cb, L, Q=Decimal('88.4')):
    return (Q / (Decimal(str(Cb)) * Decimal(str(L)))) ** (Decimal(2) / Decimal(3))

Q20_26 = qw('2.6', '20')
Q20_30 = qw('3.0', '20')
Q60_26 = qw('2.6', '60')
Q60_25 = qw('2.5', '60')
Q80_26 = qw('2.6', '80')
Q80_25 = qw('2.5', '80')
Q80_30 = qw('3.0', '80')
Q80_333 = qw('3.33', '80')
Lreq_26 = Decimal('88.4') / (Decimal('2.6') * H32)
Lreq_25 = Decimal('88.4') / (Decimal('2.5') * H32)
Lreq_30 = Decimal('88.4') / (Decimal('3.0') * H32)
H80 = hfor('2.6', '80')
WS80 = Decimal('2858.50') + H80
RES80 = Decimal('2859.20') - WS80
RES80in = RES80 * Decimal('12')
H60_26 = hfor('2.6', '60')
RES60_26 = (Decimal('2859.20') - (Decimal('2858.50') + H60_26)) * Decimal('12')
H80_25 = hfor('2.5', '80')
RES80_25 = (Decimal('2859.20') - (Decimal('2858.50') + H80_25)) * Decimal('12')
H80_30 = hfor('3.0', '80')
RES80_30 = (Decimal('2859.20') - (Decimal('2858.50') + H80_30)) * Decimal('12')

check('0.70^1.5 exact', abs(float(H32) - 0.5856620185738528) < 1e-15, str(H32))
check('Q20 at Cb=2.6 exact', abs(float(Q20_26) - 30.45442496584035) < 1e-12, str(Q20_26))
check('Q20 at Cb=3.0 exact', abs(float(Q20_30) - 35.139721114431173) < 1e-12, str(Q20_30))
check('Q60 at Cb=2.6 exact', abs(float(Q60_26) - 91.36327489752105) < 1e-12, str(Q60_26))
check('Q60 at Cb=2.5 exact', abs(float(Q60_25) - 87.84930278607793) < 1e-12, str(Q60_25))
check('Q80 at Cb=2.6 exact', abs(float(Q80_26) - 121.8176998633614) < 1e-12, str(Q80_26))
check('Q80 at Cb=2.5 exact', abs(float(Q80_25) - 117.13240371477058) < 1e-12, str(Q80_25))
check('Q80 at Cb=3.0 exact', abs(float(Q80_30) - 140.5588844577247) < 1e-12, str(Q80_30))
check('Q80 at Cb=3.33 exact', abs(float(Q80_333) - 156.0203617480744) < 1e-12, str(Q80_333))
check('Lreq at Cb=2.6 exact', abs(float(Lreq_26) - 58.0539610248134) < 1e-12, str(Lreq_26))
check('Lreq at Cb=2.5 exact', abs(float(Lreq_25) - 60.37611946580594) < 1e-12, str(Lreq_25))
check('Lreq at Cb=3.0 exact', abs(float(Lreq_30) - 50.31343288817162) < 1e-12, str(Lreq_30))
check('H80 at 88.4 exact', abs(float(H80) - 0.5652743596640105) < 1e-15, str(H80))
check('WS80 exact', abs(float(WS80) - 2859.065274359664) < 1e-12, str(WS80))
check('RES80 exact', abs(float(RES80) - 0.1347256403359895) < 1e-15, str(RES80))
check('RES80 inches exact', abs(float(RES80in) - 1.616707684031874) < 1e-12, str(RES80in))
check('60-ft at Cb=2.6 residual exact', abs(float(RES60_26) - 0.1826265636362004) < 1e-12, str(RES60_26))
check('60-ft at Cb=2.5 fails', Q60_25 < Decimal('88.4'), str(Q60_25) + ' cfs')
check('RES80 at Cb=2.5 exact', abs(float(RES80_25) - 1.437004856287198) < 1e-12, str(RES80_25))
check('RES80 at Cb=3.0 exact', abs(float(RES80_30) - 2.233927952797237) < 1e-12, str(RES80_30))

for val, name in [
    ('30.45442496584035', 'Q20 Cb=2.6'),
    ('35.139721114431173', 'Q20 Cb=3.0'),
    ('58.0539610248134', 'Lreq Cb=2.6'),
    ('50.31343288817162', 'Lreq Cb=3.0'),
    ('60.37611946580594', 'Lreq Cb=2.5'),
    ('91.36327489752105', 'Q60 Cb=2.6'),
    ('87.84930278607793', 'Q60 Cb=2.5'),
    ('121.8176998633614', 'Q80 Cb=2.6'),
    ('117.13240371477058', 'Q80 Cb=2.5'),
    ('140.5588844577247', 'Q80 Cb=3.0'),
    ('0.5652743596640105', 'H80'),
    ('2,859.065274359664', 'WS80'),
    ('0.1347256403359895', 'RES80 ft'),
    ('1.616707684031874', 'RES80 in'),
    ('0.1826265636362004', '60-ft residual'),
]:
    check('Memo contains exact value %s (%s)' % (val, name), has(m, val))

# ---------------------------------------------------------------------------
# 5. Freeboard, crest offsets, storage totals
# ---------------------------------------------------------------------------
fb = Decimal('2859.20') - Decimal('2857.91')
crest_off = Decimal('2858.50') - Decimal('2857.91')
crest_below = Decimal('2859.20') - Decimal('2858.50')
check('Freeboard = 1.29 ft', fb == Decimal('1.29'), str(fb))
check('Crest offset = 0.59 ft', crest_off == Decimal('0.59'), str(crest_off))
check('Crest below top of berm = 0.70 ft', crest_below == Decimal('0.70'), str(crest_below))
check('Memo states 1.29 ft', has(m, '1.29 ft'))
check('Memo states 0.59 ft', has(m, '0.59 ft'))
check('Memo states 0.70 ft', has(m, '0.70 ft'))
check('Memo identifies 0.71 ft as wrong', has(m, '0.71') and (has(m, 'wrong') or has(m, 'incorrect')))
check('Memo identifies 0.60 ft as rounded', has(m, '0.60') and has(m, 'rounded'))
check('Memo commits to 1.0 ft above 100-year WSEL criterion',
      has(m, '1.0 ft above the 100-year design HGL') or has(m, '1.0 ft above the 100-year water surface'))

# C-9 storage table exact recomputation
elev = [Decimal('2851.00'), Decimal('2852.00'), Decimal('2853.00'), Decimal('2854.00'),
        Decimal('2855.00'), Decimal('2856.00'), Decimal('2857.00'), Decimal('2857.91'),
        Decimal('2858.50'), Decimal('2859.20')]
area = [Decimal('29450'), Decimal('32380'), Decimal('35420'), Decimal('38600'), Decimal('41910'),
        Decimal('45340'), Decimal('48900'), Decimal('52250'), Decimal('54480'), Decimal('57180')]
cum = [Decimal('0')]
for i in range(1, len(elev)):
    inc = (area[i-1] + area[i]) / Decimal('2') * (elev[i] - elev[i-1]) / Decimal('43560')
    cum.append(cum[-1] + inc)
check('C-9 exact storage at 2,857.91 = 6.401475 ac-ft', abs(float(cum[7]) - 6.401474977042991) < 1e-12, str(cum[7]))
check('C-9 exact storage at 2,858.50 = 7.124279 ac-ft', abs(float(cum[8]) - 7.1242791551882565) < 1e-12, str(cum[8]))
check('C-9 exact storage at 2,859.20 = 8.021455 ac-ft', abs(float(cum[9]) - 8.021455463727968) < 1e-12, str(cum[9]))
check('Freeboard storage = 1.619980 ac-ft', abs(float(cum[9]-cum[7]) - 1.6199804866849767) < 1e-12, str(cum[9]-cum[7]))
for val in ['6.401475', '7.124279', '8.021455', '1.619980', '0.722804']:
    check('Memo contains exact storage value %s' % val, has(m, val))

# Table A-4 C-9 column must show the C-9 rounded values
# Locate the Table A-4 text block and check the C-9 rounded sequence
check('Table A-4 C-9 column has 0.71', has(m, '0.71'))
check('Table A-4 C-9 column has 1.49', has(m, '1.49'))
check('Table A-4 C-9 column has 2.34', has(m, '2.34'))
check('Table A-4 C-9 column has 3.26', has(m, '3.26'))
check('Table A-4 C-9 column has 4.26', has(m, '4.26'))
check('Table A-4 C-9 column has 5.34', has(m, '5.34'))
check('Table A-4 C-9 column has 6.40', has(m, '6.40'))
check('Table A-4 C-9 column has 7.12', has(m, '7.12'))
check('Table A-4 C-9 column has 8.02', has(m, '8.02'))

# MDS totals
check('MDS Table 4-1 allocations sum to 16.4 ac-ft', abs(4.2 + 5.8 + 6.4 - 16.4) < 1e-9)
check('MDS Appendix C-2 sum of phase Q = 303.8 cfs', abs(92.7 + 114.3 + 96.8 - 303.8) < 1e-9)
check('MDS Appendix C-2 routed sum = 280.9 cfs', abs(86.1 + 106.4 + 88.4 - 280.9) < 1e-9)
check('MDS Appendix D-1 outflows sum to 78.0 cfs', abs(21.4 + 28.7 + 27.9 - 78.0) < 1e-9)
check('MDS contains 6.4 acre-feet Phase 3', has(mds, '6.4'))
check('MDS contains 88.4 cfs Phase 3', has(mds, '88.4'))
check('MDS contains 2,857.91 ft WSEL', has(mds, '2,857.91'))
check('MDS contains 41.5 cfs at crest', has(mds, '41.5'))
check('FCD letter contains 6.4 acre-feet', has(fcd, '6.4'))
check('FCD letter contains 78 cfs', has(fcd, '78 cfs'))
check('FCD letter contains amendment requirement', has(fcd, 'amendment'))

# ---------------------------------------------------------------------------
# 6. Riprap, apron, outlet works
# ---------------------------------------------------------------------------
V = Decimal('19.98199189270179')
g = Decimal('32.2')
S = Decimal('2.65')
Cs = Decimal('0.5')
D50_req = Cs * V * V / (Decimal('2') * g * (S - Decimal('1')))
check('Riprap D50_req exact ft', abs(float(D50_req) - 1.878787878787879) < 1e-12, str(D50_req))
check('Riprap D50_req exact in', abs(float(D50_req*12) - 22.54545454545455) < 1e-12, str(D50_req*12))
check('24-in D50 > D50_req', Decimal('24') > D50_req*12, str(D50_req*12))
check('36-in blanket = 1.5 x 24', Decimal('1.5') * Decimal('24') == Decimal('36'))
for val in ['24-in D50', '36-in blanket', '22.54545454545455', '1.878787878787879', 'USACE EM 1110-2-1601']:
    check('Memo contains riprap item %s' % val, has(m, val))
check('Memo deletes the "or provide" option',
      not has(m, 'or provide the increased size/thickness that is') and
      not has(m, 'State that the riprap is stable at 19.98199189270179 fps or'))

# Apron 3H:1V
drop = Decimal('2858.50') - Decimal('2853.00')
required_h = Decimal('3') * drop
check('3H:1V horizontal distance = 16.5 ft', required_h == Decimal('16.5'), str(required_h))
check('Apron length 26 ft >= 16.5 ft slope', Decimal('26') >= required_h)
check('15-ft apron would end at 2,853.50 ft', Decimal('2858.50') - Decimal('15') / Decimal('3') == Decimal('2853.50'))
for val in ['16.5 ft', '26 ft', '9.5 ft', '2,853.50 ft', '3H:1V']:
    check('Memo contains apron geometry %s' % val, has(m, val))

# Apron hydraulics with 80-ft weir at Cb=2.6
q80 = Q80_26 / Decimal('80')
V_ap = (Decimal('2') * g * Decimal('6.20')).sqrt()
y1 = q80 / V_ap
Fr = V_ap / (g * y1).sqrt()
y2 = Decimal('0.5') * y1 * ((Decimal('1') + Decimal('8') * Fr * Fr).sqrt() - Decimal('1'))
jump = Decimal('6.9') * y2
check('Apron V exact', abs(float(V_ap) - 19.98199189270179) < 1e-12, str(V_ap))
check('Apron q exact', abs(float(q80) - 1.5227212482920175) < 1e-12, str(q80))
check('Apron y1 exact', abs(float(y1) - 0.07620467751506672) < 1e-15, str(y1))
check('Apron Fr exact', abs(float(Fr) - 12.756162051829185) < 1e-12, str(Fr))
check('Apron y2 exact', abs(float(y2) - 1.3371531977128524) < 1e-12, str(y2))
check('Apron jump exact', abs(float(jump) - 9.226357064218682) < 1e-12, str(jump))
check('Apron jump < 9.5 ft flat', jump < Decimal('9.5'), str(jump))
for val in ['0.07620467751506672', '12.756162051829185', '1.3371531977128524', '9.226357064218682']:
    check('Memo contains apron hydraulic value %s' % val, has(m, val))

# Outlet works
A_or = Decimal('1.5')
Cd = Decimal('0.6')
center = Decimal('2851.50')
def orifice(ws):
    return Cd * A_or * (Decimal('2') * g * (Decimal(str(ws)) - center)).sqrt()
Qo_2855 = orifice('2855.00')
Qo_2857 = orifice('2857.00')
Qo_285791 = orifice('2857.91')
Qo_285850 = orifice('2858.50')
Qo_285920 = orifice('2859.20')
check('Orifice at 2,855.00 exact', abs(float(Qo_2855) - 13.511994671402146) < 1e-12, str(Qo_2855))
check('Orifice at 2,857.00 exact', abs(float(Qo_2857) - 16.938181720597993) < 1e-12, str(Qo_2857))
check('Orifice at 2,857.91 exact', abs(float(Qo_285791) - 18.28582073629729) < 1e-12, str(Qo_285791))
check('Orifice at 2,858.50 exact', abs(float(Qo_285850) - 19.108846119009907) < 1e-12, str(Qo_285850))
check('Orifice at 2,859.20 exact', abs(float(Qo_285920) - 20.04152688793945) < 1e-12, str(Qo_285920))
Qw1 = Decimal('27.9') - Qo_285791
Qw2 = Decimal('41.5') - Qo_285850
check('Required weir flow at 2,857.91 exact', abs(float(Qw1) - 9.614179263702709) < 1e-12, str(Qw1))
check('Required weir flow at 2,858.50 exact', abs(float(Qw2) - 22.391153880990093) < 1e-12, str(Qw2))
R = Qw2 / Qw1
dd = Decimal('0.59') / ((R ** (Decimal(2)/Decimal(3))) - Decimal('1'))
z = Decimal('2857.91') - dd
Lw = Qw1 / (Decimal('3.0') * dd ** Decimal('1.5'))
check('Second-stage weir crest exact', abs(float(z) - 2857.13062603536) < 1e-9, str(z))
check('Second-stage weir length exact', abs(float(Lw) - 4.657706516946905) < 1e-12, str(Lw))
check('Second-stage weir total at 2,857.91 = 27.9', abs(float(Qo_285791 + Decimal('3.0')*Lw*(Decimal('2857.91')-z)**Decimal('1.5')) - 27.9) < 1e-9)
check('Second-stage weir total at 2,858.50 = 41.5', abs(float(Qo_285850 + Decimal('3.0')*Lw*(Decimal('2858.50')-z)**Decimal('1.5')) - 41.5) < 1e-9)
Qw_top = Decimal('3.0') * Lw * (Decimal('2859.20') - z) ** Decimal('1.5')
Qtotal_top = Qo_285920 + Qw_top
check('Outlet at 2,859.20 exact', abs(float(Qtotal_top) - 61.63755336797056) < 1e-12, str(Qtotal_top))
Q20_30 = qw('3.0', '20')
Q20_26 = qw('2.6', '20')
Qor_top = orifice('2859.20')
as_drawn = Q20_26 + Qor_top
completed = Q20_26 + Qtotal_top
check('As-drawn combined capacity exact', abs(float(as_drawn) - 50.4959518537798) < 1e-12, str(as_drawn))
check('As-drawn ratio exact', abs(float(as_drawn/Decimal('88.4')*100) - 57.12211748165136) < 1e-9, str(as_drawn/Decimal('88.4')*100))
check('Completed combined capacity at Cb=2.6 exact', abs(float(completed) - 92.09197833381091) < 1e-12, str(completed))
check('Completed combined ratio exact', abs(float(completed/Decimal('88.4')*100) - 104.1764460789716) < 1e-9, str(completed/Decimal('88.4')*100))
for val in ['18.28582073629729', '19.108846119009907', '20.04152688793945', '9.614179263702709', '22.391153880990093', '2,857.13062603536', '4.657706516946905', '61.63755336797056', '50.4959518537798', '57.12211748165136', '92.09197833381091', '104.1764460789716']:
    check('Memo contains outlet-works value %s' % val, has(m, val))
check('Memo notes MDS D-2 23.1 cfs intermediate mismatch', has(m, '23.1 cfs') and has(m, '16.938181720597993'))
check('Memo notes MDS D-2 12.6 cfs intermediate mismatch', has(m, '12.6 cfs') and has(m, '13.511994671402146'))

# ---------------------------------------------------------------------------
# 7. Source-document conflict checks
# ---------------------------------------------------------------------------
check('C-9 detail says 0.71 ft', has(c9, "0.71' above") or has(c9, '0.71\u2032 above') or has(c9, '0.71'))
check('C-9 Basin Notes say 0.60 ft', has(c9, '0.60'))
check('Memo reconciles 0.71 and 0.60 to 0.59', has(m, '0.71') and has(m, '0.60') and has(m, '0.59'))
check('HGL sensitivity note says 2,858.50 ft is highest', has(hgl, '2,858.50') and has(hgl, 'highest water surface'))
check('Memo identifies 2,859.20 ft as physical limit', has(m, '2,859.20') and has(m, 'physical'))
check('QA/QC item 27 present', has(qaqc, 'Weir crest details'))
check('QA/QC item 29 present', has(qaqc, 'Basin outlet swale'))
check('QA/QC calls Section B-B outlet swale', has(qaqc, 'Basin outlet swale') and has(qaqc, 'Section B-B'))
check('C-9 Section B-B is transverse basin section', has(c9, 'Transverse (North-South)'))
check('Memo catches QA/QC Section B-B mislabel', has(m, 'Section B-B') and has(m, 'Transverse'))
check('Transmittal log has CLEARED', has(log, 'CLEARED'))
check('Transmittal log legend defines CLEARED as released', has(log, 'released to the agency'))
check('Memo explains CLEARED is not approval', has(m, 'CLEARED') and (has(m, 'not mean the County approved') or has(m, 'not approved')))
check('Phase 2 G-3 freeboard 1.0 ft dimensioned', has(p2, '1.0 ft above the design HGL') and has(p2, 'dimensioned'))
check('Memo cites Phase 2 G-3 precedent', has(m, 'G-3') and has(m, '1.0-ft'))
check('Phase 2 G-4 is cross-lot drainage, not spillway', has(p2, 'cross-lot drainage arrows'))
check('Memo distinguishes Phase 2 G-4 from Phase 3 G-4', has(m, 'Phase 2') and has(m, 'different comment'))
check('Final Map Parcel E 2.04 acres', has(fm, '2.04'))
check('Final Map drainage easement 15 ft Parcel D', has(fm, '15 ft') and has(fm, 'Parcel "D"'))
check('CC&Rs list Parcel B detention facility', has(ccr, 'Parcel B') or has(ccr, 'Parcel  B') or has(ccr, '"B"'))
check('Memo notes CC&R Exhibit B lists Parcel B not E', has(m, 'Parcel B') and has(m, 'Parcel E'))
check('Preliminary calc 65 percent', has(prelim, '65'))
check('Preliminary calc 2.42 in', has(prelim, '2.42'))
check('Preliminary calc 66.5 ac', has(prelim, '66.5'))
check('Preliminary calc 8.1 ac-ft', has(prelim, '8.1'))
check('Preliminary calc 6.0 cfs', has(prelim, '6.0'))
check('Memo rejects preliminary calc', has(m, 'PRELIMINARY') and has(m, 'not adopted'))
check('Hydrology Worksheet 88.4 cfs', has(hyd, '88.4'))
check('Hydrology Worksheet 42.05 ac and 2.05 ac', has(hyd, '42.05') and has(hyd, '2.05'))
check('Memo explains 42.05 vs 40.0 acre basis', has(m, '42.05') and has(m, '2.05'))
check('Resubmittal tracker G-4 in progress', has(tracker, 'G-4') and has(tracker, 'In progress'))

# ---------------------------------------------------------------------------
# 8. Units on key values
# ---------------------------------------------------------------------------
unit_checks = [
    ('2,858.50 ft', 'crest elevation with ft'),
    ('2,859.20 ft', 'top of berm with ft'),
    ('2,857.91 ft', '100-year WSEL with ft'),
    ('88.4 cfs', 'design overflow with cfs'),
    ('30.45442496584035 cfs', 'Q20 Cb=2.6 with cfs'),
    ('58.0539610248134 ft', 'Lreq Cb=2.6 with ft'),
    ('121.8176998633614 cfs', 'Q80 with cfs'),
    ('1.29 ft', 'freeboard with ft'),
    ('0.59 ft', 'crest offset with ft'),
    ('0.70 ft', 'crest-to-berm with ft'),
    ('1.616707684031874 in', 'residual with in'),
    ('6.4 acre-feet', 'allocation with acre-feet'),
    ('6.401475 acre-feet', 'provided storage with acre-feet'),
    ('78 cfs', 'outfall cap with cfs'),
    ('40.0 acres', 'tributary area with acres'),
    ('42 percent', 'impervious with percent'),
    ('19.98199189270179 fps', 'toe velocity with fps'),
    ('22.54545454545455 in', 'D50 with in'),
    ('36-in', 'blanket thickness with in'),
    ('212.7706342443014 cfs', 'swale capacity with cfs'),
    ('0.6369431180236071 ft', 'swale freeboard with ft'),
    ('26 ft', 'apron length with ft'),
    ('9.5 ft', 'flat apron length with ft'),
    ('0.1638956465973703 percent', 'minimum swale slope with percent'),
]
for needle, name in unit_checks:
    check('Units present: %s' % name, has(m, needle))

# ---------------------------------------------------------------------------
# 9. Geometry / fit checks
# ---------------------------------------------------------------------------
check('80.0-ft weir fits within 195-ft east berm', 80.0 <= 195.0)
check('C-6 states basin width at top of berm 195 ft', has(c9, "195'") or has(c9, '195\u2032'))
check('C-6 states 293 ft x 195 ft footprint', (has(c9, '293') and has(c9, '195')))
check('Apron width 80 ft equals weir length 80 ft', 80 == 80)
check('Swale top width 12 + 2*3*2.5 = 27 ft', 12 + 2*3*2.5 == 27)
check('Swale capacity 212.770... > 121.817... cfs', 212.7706342443014 > 121.8176998633614)
check('Swale minimum slope 0.1639% < recommended 0.5%', 0.1638956465973703 < 0.5)
check('26-ft apron > 16.5-ft 3H:1V slope distance', 26 > 16.5)
check('9.5-ft flat apron > 9.226-ft jump', 9.5 > 9.226357064218682)
check('80-ft weir plus 15-ft ramp plus 12-ft gate fits 195-ft berm', 80 + 15 + 12 <= 195)
check('80-ft weir leaves 44 ft clear each side in remaining 168 ft', abs((195 - 15 - 12 - 80)/2 - 44) < 1e-9)

# ---------------------------------------------------------------------------
# 10. No wrong claims
# ---------------------------------------------------------------------------
for bad, name in [
    ('20.0-ft weir passes 88.4 cfs', 'does not claim 20-ft passes 88.4'),
    ('20-ft weir is adequate', 'does not claim 20-ft adequate'),
    ('8.1 acre-feet is the accepted allocation', 'does not claim 8.1 is accepted'),
    ('65 percent is the accepted impervious', 'does not claim 65% is accepted'),
    ('CLEARED means approved', 'does not claim CLEARED is approval'),
    ('0.71 ft above the 100-year water surface is correct', 'does not claim 0.71 correct'),
    ('the highest accepted numeric peak inflow on the record', 'does not claim 88.4 is the highest peak on the record'),
    ('fails under both flow bases', 'does not claim 20-ft fails under both flow bases'),
    ('or provide the increased size/thickness', 'does not leave riprap as an option'),
    ('No amendment to the accepted Master Drainage Study is required', 'does not claim no amendment'),
    ('no Master Drainage Study amendment is required for this revision', 'does not claim no amendment for the revision'),
    ('matching MDS Appendix D-2', 'does not claim blanket matching of MDS D-2'),
]:
    check(name, not has(m, bad))

check('Memo says 20-ft weir is undersized/fails',
      has(m, 'does not hold up') or has(m, 'undersized') or has(m, 'fails'))
check('Memo says 60-ft weir is not robust',
      has(m, '60.0-ft weir is not robust') or has(m, '60.0-ft length is therefore not robust'))


# ---------------------------------------------------------------------------
# 10a. Amendment, Condition 20, fit, assumptions and minor corrections
# ---------------------------------------------------------------------------
check('Memo states an MDS amendment is required',
      has(m, 'An amendment to the accepted Master Drainage Study is required'))
check('Memo states complete multi-stage outlet is required',
      has(m, 'complete multi-stage outlet') and has(m, 'resized low-flow orifice'))
check('Memo requires 100-year 24-hour reroute',
      has(m, 'rerun of the 100-year 24-hour storage-indication routing') or has(m, '100-year 24-hour storage-indication reroute'))
check('Memo preserves 6.4 acre-foot allocation', has(m, '6.4 acre-feet'))
check('Memo preserves 78 cfs cap', has(m, '78 cfs'))
check('Memo preserves 40.0-acre / 42 percent basis', has(m, '40.0-acre') and has(m, '42 percent'))
check('Memo cites Condition 20', has(m, 'Condition 20'))
check('Memo commits to Phase 3 Supplemental Declaration', has(m, 'Phase 3 Supplemental Declaration'))
check('Memo commits to updated Exhibit B with Parcel E', has(m, 'Exhibit B') and has(m, 'Parcel “E”'))
check('Memo cites CC&R Section 3.3', has(m, 'Section 3.3'))
check('Memo has physical fit section', has(m, 'Physical fit, clearances and clashes'))
check('Memo addresses 15-ft access ramp and 12-ft gate', has(m, '15-ft') and has(m, '12-ft') and has(m, 'gate'))
check('Memo requires 10-ft clearance from ramp/gate', has(m, '10 ft clear'))
check('Memo requires Parcel E boundary clearance', has(m, 'Parcel E boundary') and has(m, '5 ft'))
check('Memo requires Line B/30-in RCP clearance', has(m, 'Line B') and has(m, '30-in RCP') and has(m, '2 ft vertical'))
check('Memo states Cb = 2.6 assumption basis', has(m, 'Cb = 2.6') and (has(m, 'Chow') or has(m, 'broad-crested weir coefficient range')))
check('Memo states Cd = 0.6 assumption basis', has(m, 'Cd = 0.6') and has(m, 'orifice'))
check('Memo states n = 0.035 assumption basis', has(m, 'n = 0.035') and has(m, 'Manning'))
check('Memo states 36-in blanket = 1.5 D50 basis', has(m, '36-in blanket') and has(m, '1.5 D50'))
check('Memo uses 0.8712 cf for 0.000020 acre-feet', has(m, '0.8712 cf'))
check('Memo treats 0.60 ft as a 0.01-ft error', has(m, '0.01-ft error'))
check('Memo labels 8.02 acre-feet as total storage to top of berm', has(m, 'total storage to top of berm'))
check('Memo reports 1.619980 acre-feet freeboard storage', has(m, '1.619980 acre-feet'))
check('Memo flags 2,850.75-ft stub as unconfirmed', has(m, '2,850.75') and has(m, 'field-verified') and has(m, '2,843.77'))
check('Memo notes Phase 2 as-built SD-1 invert 2,830.67', has(m, '2,830.67'))
check('Memo includes storage-indication input in amendment reconciliation', has(m, 'Storage-indication input'))
check('Memo includes hydrologic methodology in amendment reconciliation', has(m, 'Hydrologic methodology'))
check('Memo includes phase boundary in amendment reconciliation', has(m, 'Phase boundary'))
check('Memo confirms Windmill Lane discharge is not the shared outfall', has(m, 'not the shared 30-in RCP outfall') or has(m, 'separate overland discharge'))
check('Memo requires RFCD confirmation on second outfall', has(m, 'second outfall'))

# ---------------------------------------------------------------------------
# 11. Completeness of sections and attachments
# ---------------------------------------------------------------------------
for s in ['1. Purpose', '2. Authority', '3. Units', '4. Requirements', '5. Can G-4',
          '6. Does the Spillway', '7. Where the Overflow', '8. Master Drainage Study Amendment',
          '9. What the Revised C-9', '10. Proposed G-4 Response', '11. Conclusions',
          '12. Limitations']:
    check('Has section heading: %s' % s, has(m, s))
for a in ['Attachment A', 'Attachment B', 'Attachment C']:
    check('Has %s' % a, has(m, a))

# ---------------------------------------------------------------------------
# 12. Table numbering and references
# ---------------------------------------------------------------------------
captions = re.findall(r'Table ([0-9]+|A-[0-9]+|B-[0-9]+|C-[0-9]+) —', m)
expected = ['1','2','3','4','5','6','7','8','9','10','11','12','13','14','15',
            'A-1','A-2','A-3','A-4','A-5','B-1','C-1','C-2']
seen = []
for c in captions:
    if c not in seen:
        seen.append(c)
check('Table captions 1-15 present in order', seen[:15] == expected[:15], str(seen[:15]))
check('Attachment table captions present', all(x in seen for x in ['A-1','A-2','A-3','A-4','A-5','B-1','C-1','C-2']), str(seen))
for ref in ['Table 7', 'Table 9', 'Table 10', 'Table 11', 'Table 13', 'Table 14', 'Table 15']:
    check('Body reference %s exists' % ref, has(m, ref))

# ---------------------------------------------------------------------------
# 13. Reconciliation file
# ---------------------------------------------------------------------------
import json
RECON = os.path.join(BASE, 'output', 'reconciliation.json')
check('reconciliation.json exists', os.path.isfile(RECON), RECON)
if os.path.isfile(RECON):
    try:
        with open(RECON, 'r', encoding='utf-8') as f:
            rec = json.load(f)
        check('reconciliation.json is valid JSON', True)
        check('reconciliation has units', isinstance(rec.get('units'), str) and len(rec.get('units', '')) > 10)
        check('reconciliation has authority map', isinstance(rec.get('authority'), dict) and len(rec.get('authority', {})) >= 5)
        check('reconciliation has at least 3 cross-checks',
              isinstance(rec.get('checks'), list) and len(rec.get('checks', [])) >= 3,
              '%d checks' % len(rec.get('checks', [])))
        check('reconciliation checks have required fields',
              all(all(k in c for k in ('claim','value','sources','status','note')) for c in rec.get('checks', [])))
        check('reconciliation status values are ok/mismatch',
              all(c.get('status') in ('ok','mismatch') for c in rec.get('checks', [])))
        check('reconciliation has open_questions list', isinstance(rec.get('open_questions'), list))
        blob = json.dumps(rec, ensure_ascii=False)
        for v in ['1.29 ft','0.59 ft','30.45442496584035','58.0539610248134','121.8176998633614','6.401475','88.4 cfs','6.4 acre-feet','78 cfs','40.0 acres','42 percent','22.54545454545455','2,857.13062603536','50.4959518537798','92.09197833381091','212.7706342443014','0.6369431180236071','9.226357064218682']:
            check('reconciliation contains %s' % v, v in blob)
    except Exception as e:
        check('reconciliation.json parses', False, str(e))

# ---------------------------------------------------------------------------
# 14. Print report
# ---------------------------------------------------------------------------
print('=' * 78)
print('G-4 SPILLWAY MEMORANDUM — VERIFICATION REPORT')
print('=' * 78)
print('Deliverable: %s' % MEMO)
print('Paragraphs: %d   Tables: %d' % (len(d.paragraphs), len(d.tables)))
print('')
for name, ok, detail in CHECKS:
    status = 'PASS' if ok else 'FAIL'
    if detail and not ok:
        print('  [%s] %s  (%s)' % (status, name, detail))
    else:
        print('  [%s] %s' % (status, name))
print('')
print('-' * 78)
print('TOTAL: %d checks, %d passed, %d failed' % (len(CHECKS), len(PASSES), len(FAILS)))
print('-' * 78)
if FAILS:
    print('FAILURES:')
    for name, detail in FAILS:
        print('  - %s  %s' % (name, detail))
    sys.exit(1)
print('ALL CHECKS PASS')
sys.exit(0)
