#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check.py - independent verification of the Desert Sage Ranch Phase 3
Section 2 reconciliation memo and the reconciliation register.

Run:  python3 check.py
Exits 0 if all checks pass; 1 if any fail.
"""
import os, sys, re, json, math
from docx import Document
from docx.shared import Inches
import openpyxl
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.basename(HERE) == 'output':
    BASE = os.path.dirname(HERE)
else:
    BASE = os.path.abspath(os.path.join(HERE, '..', '..'))

MEMO = os.path.join(BASE, 'Correspondence', 'Client', 'Memo_to_Callaway_2026-10-31.docx')
EST = os.path.join(BASE, 'Cost Estimates', 'DSR_Ph3_Engineers_Estimate.xlsx')
HGL = os.path.join(BASE, 'Reports-Studies', 'DSR_Ph3_StormDrain_HGL.xlsx')
PLANS = os.path.join(BASE, 'Design-Drafting', 'Phase 3', 'DSR_Ph3_Improvement_Plans_C1-C9.pdf')
SCHED = os.path.join(BASE, 'Cost Estimates', 'CC_Unit_Cost_Schedule.pdf')
MDS = os.path.join(BASE, 'Reports-Studies', 'DSR_Master_Drainage_Study.pdf')
RECON = os.path.join(BASE, 'output', 'reconciliation.json')
if not os.path.exists(RECON):
    RECON = os.path.join(HERE, 'reconciliation.json')

PASS, FAIL = [], []
def ck(cond, msg):
    (PASS if cond else FAIL).append(msg)

def money(s):
    if s is None:
        return None
    s = str(s).strip().replace(',', '').replace('$', '').replace('+', '').replace('\u2212', '-').replace('\u2013', '-')
    s = s.replace(' ', '')
    try:
        return float(s)
    except Exception:
        return None

def memo_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return '\n'.join(parts)

def headers(t):
    return [c.text.strip() for c in t.rows[0].cells]

def find_table(doc, *must):
    for t in doc.tables:
        h = ' | '.join(headers(t))
        if all(m in h for m in must):
            return t
    return None

def row_by_label(t, label):
    for r in t.rows:
        if any(label.lower() in c.text.lower() for c in r.cells):
            return [c.text.strip() for c in r.cells]
    return None

print('=' * 78)
print('CHECK: Desert Sage Ranch Phase 3 - Section 2 reconciliation')
print('=' * 78)
print('BASE:', BASE)

# ------------------------------------------------------------------ 1. files
for label, path in [('memo', MEMO), ('estimate', EST), ('HGL', HGL), ('plans', PLANS),
                    ('schedule', SCHED), ('MDS', MDS), ('reconciliation', RECON)]:
    ck(os.path.exists(path), f'{label} file exists: {path}')
if FAIL:
    print('\n'.join('FAIL: ' + f for f in FAIL))
    sys.exit(1)

# source protection: source files should not have been modified after the memo was created
memo_mtime = os.path.getmtime(MEMO)
for label, path in [('estimate', EST), ('HGL', HGL), ('plans', PLANS), ('schedule', SCHED), ('MDS', MDS)]:
    ck(os.path.getmtime(path) <= memo_mtime + 5, f'source {label} unchanged (mtime not after memo)')

# ------------------------------------------------------------------ 2. memo opens, page size
try:
    doc = Document(MEMO)
    ck(True, 'memo opens as a valid .docx')
except Exception as e:
    ck(False, f'memo opens as a valid .docx ({e})')
    print('\n'.join('FAIL: ' + f for f in FAIL)); sys.exit(1)

sec = doc.sections[0]
ck(abs(sec.page_width.inches - 8.5) < 0.01 and abs(sec.page_height.inches - 11.0) < 0.01,
   f'memo page size is letter 8.5 x 11 in (found {sec.page_width.inches:.2f} x {sec.page_height.inches:.2f})')
ck(sec.left_margin.inches >= 0.5 and sec.right_margin.inches >= 0.5,
   'memo has usable side margins (>= 0.5 in)')

text = memo_text(doc)
ck(len(text) > 20000, f'memo has substantive content ({len(text)} characters)')
ck(len(doc.tables) >= 20, f'memo contains the expected table set ({len(doc.tables)} tables)')

# ------------------------------------------------------------------ 3. required text
required = [
    ('date 10/31/2026', '10/31/2026'),
    ('date October 31, 2026', 'October 31, 2026'),
    ('addressee Garrett Nokes', 'Garrett Nokes'),
    ('addressee Callaway Land Partners', 'Callaway Land Partners'),
    ('corrected Section 2 subtotal $1,306,890.00', '$1,306,890.00'),
    ('net Section 2 change $29,956.00', '$29,956.00'),
    ('revised bond $5,387,000.00', '$5,387,000.00'),
    ('original Section 2 subtotal $1,276,934.00', '$1,276,934.00'),
    ('revised construction subtotal $4,886,521.75', '$4,886,521.75'),
    ('revised estimate total $5,386,521.75', '$5,386,521.75'),
    ('original bond $5,357,000 superseded', '$5,357,000'),
    ('item 2.03', '2.03'),
    ('item 2.36', '2.36'),
    ('item 2.38', '2.38'),
    ('item 2.44', '2.44'),
    ('Type G flag', 'Type G'),
    ('grouted riprap flag', 'grouted'),
    ('item 2.99 flag', '2.99'),
    ('signer Max Braddock', 'Max Braddock'),
    ('PE of record Jonathan R. Kessler', 'Jonathan R. Kessler'),
    ('Nevada P.E. License No. 14203', '14203'),
    ('PM title', 'Project Manager'),
    ('Actual rule', 'Actual'),
    ('Section 12.02 rounding', '12.02'),
    ('Condition 8', 'Condition 8'),
]
for label, s in required:
    ck(s in text, f'memo contains {label}')

# placeholders
for ph in ['TBD', 'TODO', '[insert', 'Lorem', 'XXX']:
    ck(ph not in text, f'no placeholder text "{ph}"')

# ------------------------------------------------------------------ 4. bottom-line table
bt = find_table(doc, 'Bottom-line item', 'Amount')
ck(bt is not None, 'bottom-line table present')
if bt:
    vals = {r.cells[0].text.strip().lower(): money(r.cells[1].text) for r in bt.rows[1:]}
    def bv(key):
        for k, v in vals.items():
            if key in k:
                return v
        return None
    ck(bv('section 2 subtotal as carried') == 1276934.00, 'bottom line: original Section 2 = $1,276,934.00')
    ck(bv('net section 2 corrections') == 29956.00, 'bottom line: net change = +$29,956.00')
    ck(bv('corrected section 2 subtotal') == 1306890.00, 'bottom line: corrected Section 2 = $1,306,890.00')
    ck(bv('revised construction subtotal') == 4886521.75, 'bottom line: construction subtotal = $4,886,521.75')
    ck(bv('section 9 allowances') == 500000.00, 'bottom line: Section 9 = $500,000.00')
    ck(bv('revised estimate total') == 5386521.75, 'bottom line: estimate total = $5,386,521.75')
    ck(bv('revised performance bond') == 5387000.00, 'bottom line: bond = $5,387,000.00')

# ------------------------------------------------------------------ 5. corrected schedule table
sch = find_table(doc, 'Status / basis', 'Extended')
ck(sch is not None, 'corrected Section 2 schedule table present')
if sch:
    h = headers(sch)
    idx_ext = h.index('Extended')
    idx_item = h.index('Item')
    idx_qty = h.index('Qty')
    idx_price = h.index('Unit price')
    total = 0.0
    items = {}
    rows = 0
    for r in sch.rows[1:]:
        cells = [c.text.strip() for c in r.cells]
        if not cells[idx_item] and 'subtotal' in cells[1].lower():
            continue
        v = money(cells[idx_ext])
        if v is not None:
            total += v
            rows += 1
            items[cells[idx_item]] = (money(cells[idx_qty]), money(cells[idx_price]), v)
    ck(rows == 15, f'corrected schedule has 15 line items (found {rows})')
    ck(abs(total - 1306890.00) < 0.005, f'corrected schedule sums to $1,306,890.00 (found ${total:,.2f})')
    for item, qty, price, ext in [
        ('2.03', 100, 138.00, 13800.00), ('2.04', 870, 172.00, 149640.00),
        ('2.06', 687, 258.00, 177246.00), ('2.08', 1334, 372.00, 496248.00),
        ('2.30', 12, 4850.00, 58200.00), ('2.34', 2, 3900.00, 7800.00),
        ('2.36', 10, 8750.00, 87500.00), ('2.38', 22.02, 685.00, 15084.00),
        ('2.39', 60, 1150.00, 69000.00), ('2.40', 2, 5400.00, 10800.00),
        ('2.42', 500, 86.00, 43000.00), ('2.44', 10325.33, 9.75, 100672.00),
        ('2.45', 1, 28000.00, 28000.00), ('2.46', 1400, 34.00, 47600.00),
        ('2.99', 1, 2300.00, 2300.00)]:
        ck(item in items, f'schedule contains item {item}')
        if item in items:
            q, p, e = items[item]
            ck(abs((q or 0) - qty) < 0.005, f'schedule {item} quantity {qty} (found {q})')
            ck(abs((p or 0) - price) < 0.005, f'schedule {item} unit price ${price:,.2f} (found ${p})')
            ck(abs((e or 0) - ext) < 0.005, f'schedule {item} extension ${ext:,.2f} (found ${e})')

# ------------------------------------------------------------------ 5b. Appendix A classification and totals
app_a = find_table(doc, 'Component classification', 'Struct.')
ck(app_a is not None, 'Appendix A structure/depth table present')
if app_a:
    cls_counts = {}
    for r in app_a.rows[1:]:
        cells = [c.text.strip() for c in r.cells]
        if cells[0] in ('Manhole-only', 'All structures'):
            continue
        cls_counts[cells[7]] = cls_counts.get(cells[7], 0) + 1
    ck(cls_counts.get('Curb inlet', 0) == 4, f"Appendix A classifies 4 curb-inlet-only structures (found {cls_counts.get('Curb inlet', 0)})")
    ck(cls_counts.get('Curb inlet + manhole', 0) == 5, f"Appendix A classifies 5 curb-inlet + manhole structures (found {cls_counts.get('Curb inlet + manhole', 0)})")
    ck(cls_counts.get('Manhole + headwall', 0) == 1, f"Appendix A classifies 1 manhole + headwall structure (found {cls_counts.get('Manhole + headwall', 0)})")
    ck(cls_counts.get('Manhole', 0) == 4, f"Appendix A classifies 4 manhole-only structures (found {cls_counts.get('Manhole', 0)})")
    manhole_total = cls_counts.get('Curb inlet + manhole', 0) + cls_counts.get('Manhole + headwall', 0) + cls_counts.get('Manhole', 0)
    ck(manhole_total == 10, f'Appendix A implies 10 manhole components, matching 10 EA x $8,750 (found {manhole_total})')
    # totals rows
    def total_row(t, label):
        for r in t.rows:
            if r.cells[0].text.strip() == label:
                return [c.text.strip() for c in r.cells]
        return None
    t6 = find_table(doc, 'Manhole?', 'Depth (ft)')
    if t6:
        mo = total_row(t6, 'Manhole-only')
        al = total_row(t6, 'All structures')
        ck(mo is not None and mo[6] == '115.74' and mo[7] == '22.02', 'Table 6 labels the manhole-only total 115.74 ft / 22.02 VF')
        ck(al is not None and al[6] == '161.98' and al[7] == '30.10', 'Table 6 shows the all-14-structure total 161.98 ft / 30.10 VF')
    mo = total_row(app_a, 'Manhole-only')
    al = total_row(app_a, 'All structures')
    ck(mo is not None and mo[6] == '115.74' and mo[8] == '22.02', 'Appendix A labels the manhole-only total 115.74 ft / 22.02 VF')
    ck(al is not None and al[6] == '161.98' and al[8] == '30.10', 'Appendix A shows the all-14-structure total 161.98 ft / 30.10 VF')

# ------------------------------------------------------------------ 6. change table
chg = find_table(doc, 'Sheet basis', 'Change')
ck(chg is not None, 'line-by-line change table present')
if chg:
    total = 0.0
    rows = 0
    seen = {}
    for r in chg.rows[1:]:
        cells = [c.text.strip() for c in r.cells]
        if cells[0].lower().startswith('net'):
            continue
        v = money(cells[-1])
        if v is not None:
            total += v
            rows += 1
            seen[cells[0]] = v
    ck(rows == 4, f'change table has 4 change rows (found {rows})')
    ck(abs(total - 29956.00) < 0.005, f'change table sums to +$29,956.00 (found ${total:,.2f})')
    ck(seen.get('2.03') == 13800.00, 'change 2.03 = +$13,800.00')
    ck(seen.get('2.38') == 15084.00, 'change 2.38 = +$15,084.00')
    ck(seen.get('2.44') == 3172.00, 'change 2.44 = +$3,172.00')
    # row 2.35 -> 2.36
    found = [v for k, v in seen.items() if '2.35' in k and '2.36' in k]
    ck(found and found[0] == -2100.00, 'change 2.35 -> 2.36 = -$2,100.00')

# ------------------------------------------------------------------ 7. bond table
bond = find_table(doc, 'Corrected', 'Change', 'Description')
ck(bond is not None, 'bond calculation table present')
if bond:
    for label, orig, corr in [
        ('Revised estimate total', 5356565.75, 5386521.75),
        ('Bond — rounded up', 5357000.00, 5387000.00),
        ('Construction subtotal', 4856565.75, 4886521.75)]:
        row = row_by_label(bond, label)
        ck(row is not None, f'bond table has row "{label}"')
        if row:
            ck(abs(money(row[2]) - orig) < 0.005, f'bond table {label} original ${orig:,.2f} (found {row[2]})')
            ck(abs(money(row[3]) - corr) < 0.005, f'bond table {label} corrected ${corr:,.2f} (found {row[3]})')

# ------------------------------------------------------------------ 8. estimate workbook
wb = openpyxl.load_workbook(EST, data_only=True)
ws = wb['Estimate']
sec2 = []
section_subtotals = {}
section_rows = []
for row in ws.iter_rows(values_only=True):
    a = row[0]
    if isinstance(a, str) and re.match(r'^2\.\d+$', a):
        sec2.append((a, row[1], row[2], row[3], row[4], row[5]))
    if isinstance(a, int) and isinstance(row[5], (int, float)) and row[1]:
        section_subtotals[a] = row[5]
    if isinstance(a, str) and 'Subtotal' in a and isinstance(row[5], (int, float)):
        section_rows.append((a, row[5]))
s2 = sum(x[5] for x in sec2)
ck(len(sec2) == 13, f'estimate has 13 Section 2 line items (found {len(sec2)})')
ck(abs(s2 - 1276934.00) < 0.005, f'estimate Section 2 sums to $1,276,934.00 (found ${s2:,.2f})')
ck(abs(section_subtotals.get(1, 0) - 504191.75) < 0.005, f'estimate Section 1 = $504,191.75 (found {section_subtotals.get(1)})')
ck(abs(section_subtotals.get(2, 0) - 1276934.00) < 0.005, f'estimate Section 2 = $1,276,934.00 (found {section_subtotals.get(2)})')
ck(abs(section_subtotals.get(3, 0) - 1037800.00) < 0.005, 'estimate Section 3 = $1,037,800.00')
ck(abs(section_subtotals.get(4, 0) - 1031100.00) < 0.005, 'estimate Section 4 = $1,031,100.00')
ck(abs(section_subtotals.get(5, 0) - 517200.00) < 0.005, 'estimate Section 5 = $517,200.00')
ck(abs(section_subtotals.get(6, 0) - 389340.00) < 0.005, 'estimate Section 6 = $389,340.00')
ck(abs(section_subtotals.get(7, 0) - 40000.00) < 0.005, 'estimate Section 7 = $40,000.00')
ck(abs(section_subtotals.get(8, 0) - 60000.00) < 0.005, 'estimate Section 8 = $60,000.00')
orig_construct = sum(section_subtotals.get(i, 0) for i in range(1, 9))
ck(abs(orig_construct - 4856565.75) < 0.005, f'estimate construction subtotal = $4,856,565.75 (found ${orig_construct:,.2f})')
# grand total
grand = None
for row in ws.iter_rows(values_only=True):
    if isinstance(row[1], str) and "ENGINEER'S ESTIMATE" in row[1] and isinstance(row[5], (int, float)):
        grand = row[5]
ck(grand == 5357000, f'estimate grand total = $5,357,000 (found {grand})')
ck(abs(orig_construct + 500000 - 5356565.75) < 0.005, 'estimate total before rounding = $5,356,565.75')

# ------------------------------------------------------------------ 9. HGL reaches
wb2 = openpyxl.load_workbook(HGL, data_only=True)
ps = wb2['Pipe Schedule']
reaches = {}
for row in ps.iter_rows(min_row=5, values_only=True):
    if isinstance(row[0], str) and re.match(r'^R\d+$', row[0]):
        reaches[row[0]] = (row[3], row[4])
ck(len(reaches) == 14, f'HGL workbook has 14 reaches (found {len(reaches)})')
for label, names, expect in [
    ('R1-R4 36-inch', ['R1', 'R2', 'R3', 'R4'], 870),
    ('R5-R7 48-inch', ['R5', 'R6', 'R7'], 687),
    ('R8-R14 60-inch', ['R8', 'R9', 'R10', 'R11', 'R12', 'R13', 'R14'], 1334)]:
    s = sum(reaches[n][0] for n in names)
    ck(math.ceil(round(s, 6)) == expect, f'{label} reach sum {s:.2f} LF rounds to {expect} LF (found {math.ceil(round(s,6))})')
# R14 = 240
ck(abs(reaches['R14'][0] - 240) < 0.005, 'HGL R14 = 240 LF')

# ------------------------------------------------------------------ 10. plans PDF: C-8 and C-9
pdf = pymupdf.open(PLANS)
full = '\n'.join(p.get_text() for p in pdf)
norm = re.sub(r'[\s,]+', '', full)
# C-8 structure schedule data (transcribed and checked against PDF text)
c8 = [
    ('S-1', "5' dia. manhole (headwall / cleanout)", '0+00.00', 2879.10, 2872.10, 'manhole'),
    ('S-2', 'Curb inlet + junction manhole', '2+13.58', 2878.60, 2870.83, 'both'),
    ('S-3', 'Curb inlet', '3+96.65', 2878.05, 2869.74, 'curb'),
    ('S-4', 'Curb inlet + junction manhole', '6+10.23', 2877.42, 2868.47, 'both'),
    ('S-5', 'Curb inlet', '8+69.58', 2876.78, 2866.93, 'curb'),
    ('S-6', 'Curb inlet + junction manhole', '11+28.93', 2876.10, 2865.39, 'both'),
    ('S-7', 'Junction manhole', '13+12.00', 2875.60, 2864.31, 'manhole'),
    ('S-8', 'Curb inlet + junction manhole', '15+56.09', 2874.94, 2862.86, 'both'),
    ('S-9', 'Curb inlet', '17+62.04', 2874.40, 2861.63, 'curb'),
    ('S-10', 'Junction manhole (PC curve area)', '19+75.62', 2873.85, 2860.36, 'manhole'),
    ('S-11', 'Junction manhole (PT curve area)', '21+09.11', 2873.60, 2859.57, 'manhole'),
    ('S-12', 'Curb inlet + junction manhole', '23+03.62', 2873.10, 2858.42, 'both'),
    ('S-13', 'Curb inlet', '25+01.95', 2872.55, 2857.24, 'curb'),
    ('S-14', 'Junction manhole (tie to Line B)', '26+49.65', 2872.10, 2856.36, 'manhole'),
]
missing = []
for s, typ, sta, rim, io, kind in c8:
    for v in [s, sta, f'{rim:,.2f}', f'{io:,.2f}']:
        if v not in full and v.replace('+', '') not in norm:
            missing.append((s, v))
ck(not missing, f'all C-8 structure stations/rims/invert-outs appear in the plans PDF (missing: {missing[:5]})')
ck('Curb inlets are Type G with 8-foot opening' in full, 'C-8 Type G curb-inlet note present in plans PDF')
ck('All manholes are 5-foot inside diameter' in full, 'C-8 5-ft manhole note present in plans PDF')
nm = sum(1 for x in c8 if x[5] in ('manhole', 'both'))
nc = sum(1 for x in c8 if x[5] in ('curb', 'both'))
ck(nm == 10, f'C-8 manhole components = 10 (found {nm})')
ck(nc == 9, f'C-8 curb-inlet components = 9 (found {nc})')
ck(len(c8) == 14, 'C-8 structure count = 14')
depth_total = sum(round(r - io, 2) for s, typ, sta, r, io, kind in c8 if kind in ('manhole', 'both'))
add_depth = sum(max(0.0, round(r - io - 10, 2)) for s, typ, sta, r, io, kind in c8 if kind in ('manhole', 'both'))
ck(abs(depth_total - 115.74) < 0.005, f'C-8 manhole-only depth total = 115.74 ft (found {depth_total:.2f})')
ck(abs(add_depth - 22.02) < 0.005, f'C-8 manhole-only additional depth = 22.02 VF (found {add_depth:.2f})')
all_depth = sum(round(r - io, 2) for s, typ, sta, r, io, kind in c8)
all_add = sum(max(0.0, round(r - io - 10, 2)) for s, typ, sta, r, io, kind in c8)
ck(abs(all_depth - 161.98) < 0.005, f'C-8 all-14-structure depth total = 161.98 ft (found {all_depth:.2f})')
ck(abs(all_add - 30.10) < 0.005, f'C-8 all-14-structure additional depth = 30.10 VF (found {all_add:.2f})')

# C-9 storage table
areas = [(2851.00, 29450), (2852.00, 32380), (2853.00, 35420), (2854.00, 38600),
         (2855.00, 41910), (2856.00, 45340), (2857.00, 48900), (2857.91, 52250)]
for e, a in areas:
    ck(f'{a:,}' in full, f'C-9 storage table area {a:,} SF present in plans PDF')
tot = 0.0
for (e1, a1), (e2, a2) in zip(areas, areas[1:]):
    tot += (a1 + a2) / 2 * (e2 - e1) / 43560
ck(abs(tot - 6.40) < 0.02, f'C-9 storage recomputes to {tot:.3f} ac-ft (target 6.40)')
ck(abs(6.4 * 43560 / 27 - 10325.333333) < 0.02, '6.40 ac-ft converts to 10,325.33 CY')
# MDS
mds_text = '\n'.join(p.get_text() for p in pymupdf.open(MDS))
ck('6.4' in mds_text and 'Table 4-1' in mds_text, 'MDS Rev. 1 Table 4-1 with 6.4 ac-ft present')

# ------------------------------------------------------------------ 11. schedule prices
sched_text = '\n'.join(p.get_text() for p in pymupdf.open(SCHED))
raw_lines = [ln.strip() for ln in sched_text.split('\n')]
# Build item -> (description, unit, price) from the PDF's line order (item, description, unit, price)
sched_items = {}
for i, ln in enumerate(raw_lines):
    if re.fullmatch(r'2\.\d{2}', ln) and i + 3 < len(raw_lines):
        sched_items[ln] = (raw_lines[i+1], raw_lines[i+2], raw_lines[i+3])
expected_prices = {
    '2.03': ('30-inch RCP', 'LF', '$138.00'),
    '2.04': ('36-inch RCP', 'LF', '$172.00'),
    '2.06': ('48-inch RCP', 'LF', '$258.00'),
    '2.08': ('60-inch RCP', 'LF', '$372.00'),
    '2.30': ('Catch basin, Type A, standard curb inlet, depth ≤ 6 ft', 'EA', '$4,850.00'),
    '2.34': ('Drop inlet, area drain', 'EA', '$3,900.00'),
    '2.36': ('Storm drain manhole, 60-inch dia., depth ≤ 10 ft', 'EA', '$8,750.00'),
    '2.38': ('Storm drain manhole additional depth beyond schedule, per foot', 'VF', '$685.00'),
    '2.39': ('Junction structure, cast-in-place, sized per plan', 'CY', '$1,150.00'),
    '2.40': ('Headwall, cast-in-place, up to 48-inch pipe', 'EA', '$5,400.00'),
    '2.42': ('Riprap, D50 = 12 inches, on filter fabric', 'SY', '$86.00'),
    '2.44': ('Detention basin excavation, in unclassified material', 'CY', '$9.75'),
    '2.46': ('Detention basin fencing, 6-ft chain link with 3-strand barbed', 'LF', '$34.00'),
}
for item, (desc, unit, price) in expected_prices.items():
    found = sched_items.get(item)
    ck(found is not None and found[2] == price and found[1] == unit,
       f'schedule item {item} ({desc}) unit price {price}/{unit} present (found {found})')
ck('2.45' in sched_items and 'Actual' in sched_items['2.45'][2], 'schedule item 2.45 is "Actual"')

# ------------------------------------------------------------------ 12. bond arithmetic
new_s2 = 1306890.00
orig_s2 = 1276934.00
new_construct = orig_construct - orig_s2 + new_s2
ck(abs(new_construct - 4886521.75) < 0.005, f'recomputed construction subtotal = $4,886,521.75 (found ${new_construct:,.2f})')
new_total = new_construct + 500000
ck(abs(new_total - 5386521.75) < 0.005, f'recomputed estimate total = $5,386,521.75 (found ${new_total:,.2f})')
new_bond = math.ceil(new_total / 1000) * 1000
ck(new_bond == 5387000, f'recomputed revised bond = $5,387,000 (found ${new_bond:,.0f})')
orig_bond = math.ceil((orig_construct + 500000) / 1000) * 1000
ck(orig_bond == 5357000, f'recomputed Revision 0 bond = $5,357,000 (found ${orig_bond:,.0f})')

# ------------------------------------------------------------------ 12b. sensitivity consistency and S-1 dual count
sens = find_table(doc, 'Scenario', 'Change to Section 2')
ck(sens is not None, 'sensitivity table present')
if sens:
    rows = {}
    for r in sens.rows[1:]:
        cells = [c.text.strip() for c in r.cells]
        rows[cells[0]] = cells
    def first_row_with(txt):
        for k, v in rows.items():
            if txt in k:
                return v
        return None
    tg = first_row_with('Type G inlets accepted')
    ar = first_row_with('Access ramp approved')
    both = first_row_with('Type G + access ramp')
    s1_head = first_row_with('S-1 treated solely as a headwall')
    s1_mh = first_row_with('S-1 treated solely as a manhole')
    ck(tg is not None and money(tg[1]) == 7504.25 and money(tg[2]) == 1314394.25, 'sensitivity Type G row uses exact +$7,504.25 / $1,314,394.25')
    ck(ar is not None and money(ar[1]) == 7288.89 and money(ar[2]) == 1314178.89, 'sensitivity access-ramp row = +$7,288.89 / $1,314,178.89')
    ck(both is not None and money(both[1]) == 14793.14 and money(both[2]) == 1321683.14, 'sensitivity Type G + access ramp = +$14,793.14 / $1,321,683.14')
    ck(tg is not None and ar is not None and both is not None and abs(money(tg[1]) + money(ar[1]) - money(both[1])) < 0.005, 'sensitivity rows add: $7,504.25 + $7,288.89 = $14,793.14')
    ck(s1_head is not None and money(s1_head[1]) == -8750.00 and money(s1_head[2]) == 1298140.00 and money(s1_head[3]) == 5378000, 'sensitivity S-1 solely headwall = -$8,750.00 / $1,298,140.00 / $5,378,000')
    ck(s1_mh is not None and money(s1_mh[1]) == -5400.00 and money(s1_mh[2]) == 1301490.00 and money(s1_mh[3]) == 5382000, 'sensitivity S-1 solely manhole = -$5,400.00 / $1,301,490.00 / $5,382,000')
ck('S-1 is intentionally counted in both item 2.36 and item 2.40' in text, 'memo states the S-1 dual classification is intentional')

# ------------------------------------------------------------------ 13. reconciliation.json
try:
    recon = json.load(open(RECON))
    ck(True, 'reconciliation.json loads as valid JSON')
    ck(isinstance(recon.get('units'), str) and len(recon['units']) > 20, 'reconciliation.json has a units statement')
    ck(isinstance(recon.get('authority'), dict) and len(recon['authority']) >= 5, 'reconciliation.json has an authority map (>= 5 files)')
    checks = recon.get('checks', [])
    ck(isinstance(checks, list) and len(checks) >= 3, f'reconciliation.json has at least 3 checks (found {len(checks)})')
    ok = 0; bad = 0; malformed = []
    for c in checks:
        if all(k in c for k in ('claim', 'value', 'sources', 'status', 'note')):
            if c['status'] == 'ok':
                ok += 1
            elif c['status'] == 'mismatch':
                bad += 1
            else:
                malformed.append(c)
        else:
            malformed.append(c)
    ck(not malformed, f'all reconciliation checks have the required fields and status ok/mismatch ({len(malformed)} malformed)')
    ck(ok >= 3, f'reconciliation.json has at least 3 ok checks (found {ok})')
    ck(bad >= 3, f'reconciliation.json records at least 3 mismatches (found {bad})')
    ck(isinstance(recon.get('open_questions'), list), 'reconciliation.json has an open_questions list')
    ck(not any('S-1 is both' in q for q in recon.get('open_questions', [])), 'reconciliation.json no longer lists the S-1 dual count as an open question')
except Exception as e:
    ck(False, f'reconciliation.json loads as valid JSON ({e})')

# ------------------------------------------------------------------ 14. table widths (document "clashes")
bad_widths = []
for ti, t in enumerate(doc.tables):
    widths = []
    for i in range(len(t.columns)):
        w = t.columns[i].width
        if w is not None:
            widths.append(w.inches)
    if len(widths) == len(t.columns) and widths:
        total = sum(widths)
        if total > 6.96:
            bad_widths.append((ti, round(total, 2), len(widths)))
ck(not bad_widths, f'no table exceeds the 6.9-in usable page width (violations: {bad_widths[:5]})')

# ------------------------------------------------------------------ 15. memo internal consistency
# Change table net vs schedule difference
ck(abs((new_s2 - orig_s2) - 29956.00) < 0.005, 'corrected Section 2 minus Revision 0 Section 2 = $29,956.00')
# Required statements
ck('superseded' in text.lower() and 'surety-broker' in text.lower(), 'memo states the $5,357,000 bond is superseded for surety-broker purposes')
ck('labor-and-material bond' in text.lower(), 'memo addresses the labor-and-material bond')
ck('12.02' in text and 'Condition 8' in text, 'memo cites Schedule Section 12.02 and Condition 8')
ck('6.40' in text and '6.4' in text, 'memo records the 6.40 ac-ft detention storage basis')
ck('22.02' in text and '10,325.33' in text and '100 LF' in text, 'memo records the 22.02 VF, 10,325.33 CY and 100 LF quantities')

# ------------------------------------------------------------------ report
print()
print(f'PASS: {len(PASS)}   FAIL: {len(FAIL)}')
print('-' * 78)
for p in PASS:
    print('  PASS  ' + p)
if FAIL:
    print('-' * 78)
    for f in FAIL:
        print('  FAIL  ' + f)
    sys.exit(1)
print('-' * 78)
print('ALL CHECKS PASSED')
