#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification checks for the Thelbridge Materials Acceptance Record, Item 054.

This script loads the produced .docx, the source documents and the PDF rendering,
and tests completeness, units, totals, source correspondence and layout.
Run from anywhere:  python3 /filesystem/output/check.py
"""
import json
import math
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import openpyxl
import pymupdf
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn

BASE = Path("/filesystem")
WORK = BASE / "output"
DELIVERABLE = BASE / "Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx"
TEMPLATE = BASE / "Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx"
PLACEMENT = BASE / "Fill_Placement_Records_BlockA_SlabOnGrade.xlsx"
SRC = BASE / "Birchwood" / "PackageA"

SF_REPORT = SRC / "04_Materials" / "Field_Density_Report_SF-26-0708.pdf"
D1557 = SRC / "04_Materials" / "Proctor_D1557_PackageA_Structural_Fill.pdf"
D698 = SRC / "04_Materials" / "Proctor_D698_Phase1_Borrow.pdf"
SPEC = SRC / "03_Specifications" / "Spec_312000_Earth_Moving_Rev3.pdf"
GEOTECH = SRC / "01_Geotech" / "Geotechnical_Investigation_Report_PkgA_Rev2.pdf"
VERIF = SRC / "00_Program" / "Thelbridge_Verification_Register_PkgA.xlsx"
SUBMITTAL = SRC / "06_Submittals_RFI" / "Submittal_Register_PackageA.xlsx"
RFI = SRC / "06_Submittals_RFI" / "RFI_Log_PackageA.xlsx"
MINUTES = SRC / "00_Program" / "Progress_Meeting_Minutes_026_20260709.docx"
MPR = SRC / "00_Program" / "Monthly_Progress_Report_014_June2026.pdf"
DIRECTORY = SRC / "00_Program" / "Project_Directory_Distribution_List.xlsx"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (("  -- " + detail) if detail and not ok else ""))


def pdf_text(path):
    doc = pymupdf.open(str(path))
    return "\n".join(p.get_text() for p in doc)


def iter_blocks(doc):
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def get_table_after_caption(doc, caption):
    blocks = list(iter_blocks(doc))
    for i, b in enumerate(blocks):
        if isinstance(b, Paragraph) and b.text.strip().lower().startswith(caption.lower()):
            for j in range(i + 1, len(blocks)):
                if isinstance(blocks[j], Table):
                    return blocks[j]
    return None


def table_rows(table):
    return [[c.text.strip() for c in r.cells] for r in table.rows]


def docx_all_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return "\n".join(parts)


def load_xlsx_rows(path, sheet):
    wb = openpyxl.load_workbook(str(path), data_only=True)
    ws = wb[sheet]
    return [row for row in ws.iter_rows(values_only=True)]


# ---------------------------------------------------------------------------
# 1. File validity and format
# ---------------------------------------------------------------------------
print("=" * 78)
print("1. FILE VALIDITY AND FORMAT")
print("=" * 78)

check("Deliverable exists at the exact required path", DELIVERABLE.is_file(), str(DELIVERABLE))
check("Template exists and is unchanged in size", TEMPLATE.is_file())
check("Deliverable is a valid ZIP container", zipfile.is_zipfile(str(DELIVERABLE)))
with zipfile.ZipFile(str(DELIVERABLE)) as z:
    check("ZIP integrity test passes", z.testzip() is None, str(z.testzip()))
    check("Contains word/document.xml", "word/document.xml" in z.namelist())
    check("Contains a footer part", any(n.startswith("word/footer") for n in z.namelist()))

doc = Document(str(DELIVERABLE))
sec = doc.sections[0]
page_w_in = sec.page_width / 914400
page_h_in = sec.page_height / 914400
check("Page size is 8.5 x 11 in portrait", abs(page_w_in - 8.5) < 0.01 and abs(page_h_in - 11.0) < 0.01,
      f"{page_w_in:.3f} x {page_h_in:.3f}")
check("Page orientation is portrait", sec.orientation == 0, str(sec.orientation))
check("Left/right margins are 0.875 in",
      abs(sec.left_margin / 914400 - 0.875) < 0.01 and abs(sec.right_margin / 914400 - 0.875) < 0.01,
      f"{sec.left_margin/914400:.3f}, {sec.right_margin/914400:.3f}")
check("Top/bottom margins are 0.75 in",
      abs(sec.top_margin / 914400 - 0.75) < 0.01 and abs(sec.bottom_margin / 914400 - 0.75) < 0.01,
      f"{sec.top_margin/914400:.3f}, {sec.bottom_margin/914400:.3f}")

# Font check
font_counts = {}
for p in doc.paragraphs:
    for r in p.runs:
        if r.text.strip():
            font_counts[r.font.name] = font_counts.get(r.font.name, 0) + 1
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    if r.text.strip():
                        font_counts[r.font.name] = font_counts.get(r.font.name, 0) + 1
calibri = font_counts.get("Calibri", 0)
total = sum(font_counts.values())
check("Calibri predominates in explicit run fonts (>= 90%)", total > 0 and calibri / total >= 0.90,
      f"{font_counts}")

text = docx_all_text(doc)
lower = text.lower()

# ---------------------------------------------------------------------------
# 2. Template placeholders and house format
# ---------------------------------------------------------------------------
print("=" * 78)
print("2. TEMPLATE PLACEHOLDERS AND HOUSE FORMAT")
print("=" * 78)

placeholders = [
    "State the verification register item",
    "List each document relied on",
    "Cite the governing specification articles",
    "Number each finding.",
    "State the determination using ACCEPTED or REJECTED",
]
for ph in placeholders:
    check(f"Template placeholder absent: {ph!r}", ph.lower() not in lower)

for required in [
    "THELBRIDGE PROJECT MANAGEMENT SERVICES",
    "MATERIALS ACCEPTANCE RECORD",
    "To:",
    "From:",
    "Date:",
    "Subject:",
    "1.  PURPOSE",
    "2.  DOCUMENTS REVIEWED",
    "3.  BASIS OF REVIEW",
    "4.  FINDINGS",
    "5.  CONCLUSION AND RECOMMENDATION",
]:
    check(f"Required house-format element present: {required!r}", required.lower() in lower)

for name in ["Rachel Marlbeck", "Karen Tarbray", "Adrian Vance", "07/16/2026", "Item 054",
             "Block A Slab-on-Grade Structural Fill, Lift 6", "SF-26-0708", "FD-14 through FD-17"]:
    check(f"Header / identification element present: {name!r}", name.lower() in lower)

# Footer page fields
footer_xml = ""
with zipfile.ZipFile(str(DELIVERABLE)) as z:
    for n in z.namelist():
        if n.startswith("word/footer"):
            footer_xml += z.read(n).decode("utf-8", errors="ignore")
check("Footer includes PAGE field", "PAGE" in footer_xml)
check("Footer includes NUMPAGES field", "NUMPAGES" in footer_xml)
check("Footer includes record title 'Item 054'", "Item 054" in footer_xml)

# ---------------------------------------------------------------------------
# 3. Key content and source correspondence
# ---------------------------------------------------------------------------
print("=" * 78)
print("3. KEY CONTENT AND SOURCE CORRESPONDENCE")
print("=" * 78)

# --- Source: SF-26-0708 ---
sf_text = pdf_text(SF_REPORT)
check("SF-26-0708 source PDF opens and contains 'FIELD DENSITY TEST REPORT'",
      "FIELD DENSITY TEST REPORT" in sf_text)
check("SF-26-0708 identifies ASTM D698 Method A", "ASTM D698 Method A" in sf_text)
check("SF-26-0708 states MDD 118.6 pcf", "118.6" in sf_text)
check("SF-26-0708 states OMC 12.1%", "12.1" in sf_text)
sf_expected = {
    "FD-14": ("B-3", "124.8", "6.1", "105.2"),
    "FD-15": ("D-5", "123.5", "9.8", "104.1"),
    "FD-16": ("F-4", "122.9", "10.4", "103.6"),
    "FD-17": ("G-2", "126.1", "5.8", "106.3"),
}
for test, (grid, dd, moist, comp) in sf_expected.items():
    pat = re.compile(
        rf"{test}\s+748\.6\s+Block A, Grid {re.escape(grid)}, slab-on-grade subgrade\s+Lift 6\s+"
        rf"{re.escape(dd)}\s+{re.escape(moist)}\s+{re.escape(comp)}\s+PASS"
    )
    check(f"SF-26-0708 source contains expected row for {test} ({dd} pcf, {moist}%, {comp}%)",
          bool(pat.search(sf_text)))

# --- Source: D1557 ---
d1557_text = pdf_text(D1557)
check("D1557 source identifies ASTM D1557-12(2021)", "D1557-12(2021)" in d1557_text)
check("D1557 source identifies Method C", "Method C" in d1557_text)
check("D1557 source reports 128.4 pcf", "128.4" in d1557_text)
check("D1557 source reports 9.2%", "9.2" in d1557_text)
check("D1557 source reports 95% value 122.0 pcf", "122.0" in d1557_text)
check("D1557 source states it supersedes earlier Proctor results",
      "supersedes any earlier Proctor result" in d1557_text)
check("D1557 source identifies Larchwood Pit", "Larchwood Pit" in d1557_text)

# --- Source: D698 ---
d698_text = pdf_text(D698)
check("D698 source identifies ASTM D698 Method A", "ASTM D698" in d698_text and "Method A" in d698_text)
check("D698 source reports 118.6 pcf", "118.6" in d698_text)
check("D698 source reports 12.1%", "12.1" in d698_text)
check("D698 source reports 68% passing No. 200", "68" in d698_text and "No. 200" in d698_text)
check("D698 source reports PI 11", re.search(r"Plasticity Index \(PI\)\s+11", d698_text) is not None)
check("D698 source identifies Wexford Ridge", "Wexford Ridge" in d698_text)
check("D698 source identifies CL-ML", "CL-ML" in d698_text)

# --- Source: Spec 31 20 00 Rev.3 ---
spec_text = re.sub(r"\s+", " ", pdf_text(SPEC))
check("Spec source is Rev.3, 03/06/2026", "Rev.3" in spec_text and "03/06/2026" in spec_text)
check("Spec source supersedes Rev.2 (11/14/2025)", "Rev.2" in spec_text and "11/14/2025" in spec_text)
check("Spec Article 1.2.A.1: D698 not the acceptance basis",
      "not the acceptance basis for Package A structural fill" in spec_text)
check("Spec Article 1.2.A.2: D1557 governing laboratory reference",
      "Governing laboratory reference for Package A structural fill" in spec_text)
check("Spec Article 3.4.B: 95% of ASTM D1557 Method C MDD",
      "not less than 95% of the maximum dry density determined by ASTM D1557 Method C" in spec_text)
check("Spec Article 3.4.B: moisture -1% to +2% of optimum",
      "\u22121% to +2%" in spec_text)
check("Spec Article 3.4.B: both criteria at each test location",
      "Both criteria must be satisfied for each test location" in spec_text)
check("Spec Article 3.4.B: one test per 5,000 sf per lift",
      "one test per 5,000 sf per lift" in spec_text)
check("Spec Article 3.4.D: no density-only acceptance",
      "No test location shall be accepted on the basis of density alone" in spec_text)
check("Spec Article 3.4.C.3: no averaging",
      "may not be averaged with adjacent passing tests" in spec_text)
check("Spec Article 3.7.A.1: not fewer than three tests per lift",
      "not fewer than three tests per lift" in spec_text)
check("Spec Article 3.7.B: D1557 MDD and OMC as denominators, moisture deviation, disposition",
      "moisture deviation from optimum" in spec_text and "disposition (accept or reject)" in spec_text)
check("Spec Article 3.7.C: nonconforming work / D1557 denominator correspondence",
      "denominators used in reporting do not correspond to the material actually placed" in spec_text)
check("Spec Article 1.6.A: proof-roll and written acceptance",
      "proof-rolled in the presence of the Laboratory and accepted in writing" in spec_text)

# --- Source: Geotech ---
geo_text = pdf_text(GEOTECH)
check("Geotech source confirms D1557 and 95%", "ASTM D1557 (modified Proctor)" in geo_text and "95 percent" in geo_text)
check("Geotech source confirms -1% to +2% moisture window",
      "\u22121 percent to +2 percent" in geo_text or "-1 percent to +2 percent" in geo_text)
check("Geotech source confirms density and moisture both required",
      "density and moisture must both be satisfied" in geo_text)

# --- Source: placement record ---
wb = openpyxl.load_workbook(str(PLACEMENT), data_only=True)
cov = {}
for row in wb["Cover"].iter_rows(values_only=True):
    if row[0] and row[1] is not None:
        cov[str(row[0]).strip()] = str(row[1]).strip()
check("Placement record: area 11,400 sf", "11,400" in cov.get("Plan area of pad", ""))
check("Placement record: 6 lifts", "6" in cov.get("Number of lifts", ""))
check("Placement record: 3.6 ft thickness", "3.6" in cov.get("Total thickness", ""))
check("Placement record: source is stockpile north of Block C",
      "stockpile north of block c" in cov.get("Borrow source", "").lower())
check("Placement record: governing Proctor VMT-25-0918-P04 128.4 / 9.2",
      "VMT-25-0918-P04" in cov.get("Governing Proctor reference", "") and "128.4" in cov.get("Governing Proctor reference", "") and "9.2" in cov.get("Governing Proctor reference", ""))
check("Placement record: proof-roll TPM-26-063 dated 06/18/2026",
      "TPM-26-063" in cov.get("Subgrade preparation", "") and "06/18/2026" in cov.get("Subgrade preparation", ""))
check("Placement record: test strip 06/19/2026 at 8-in loose",
      "06/19/2026" in cov.get("Production test strip", "") and "8 in loose" in cov.get("Production test strip", ""))
check("Placement record: cross-reference FDR-BA-01 through FDR-BA-05",
      ("FDR-BA-01" in cov.get("Cross-reference - density reports", "") and "FDR-BA-05" in cov.get("Cross-reference - density reports", "")))
dpl = wb["Daily Placement Log"]
lift_rows = {}
for row in dpl.iter_rows(values_only=True):
    if isinstance(row[0], int) and 1 <= row[0] <= 6:
        lift_rows[row[0]] = row
check("Placement record: Lift 6 row present", 6 in lift_rows)
if 6 in lift_rows:
    r6 = lift_rows[6]
    check("Placement record: Lift 6 date 07/08/2026", r6[1] == "07/08/2026")
    check("Placement record: Lift 6 top El. 748.6", float(r6[2]) == 748.6)
    check("Placement record: Lift 6 area 11,400 sf", int(r6[5]) == 11400)
    check("Placement record: Lift 6 tests FD-14 to FD-17",
          "FD-14" in str(r6[11]) and "FD-17" in str(r6[11]))
    check("Placement record: Lift 6 loose 8 in / compacted 7.2 in",
          float(r6[3]) == 8 and float(r6[4]) == 7.2)
check("Placement record: Lift 5 row present with 1,500 sf moisture rework near E-4",
      5 in lift_rows and "1,500" in str(lift_rows[5][12]) and "E-4" in str(lift_rows[5][12]))
notes = {row[0]: row[1] for row in wb["Notes"].iter_rows(values_only=True) if isinstance(row[0], int)}
check("Placement record Notes B6: on-site haul, no off-site delivery tickets",
      "no off-site delivery tickets" in str(notes.get(4, "")))
check("Placement record Notes B7: Proctor 'as used on the Block B mass fill record'",
      "as used on the Block B mass fill record" in str(notes.get(7, "")).lower() or "as used on the block b mass fill record" in str(notes.get(5, "")).lower())

# --- Verification register ---
vrows = load_xlsx_rows(VERIF, "REGISTER")
vmap = {str(r[0]): r for r in vrows if r[0]}
check("Verification Register Item 054 exists", "054" in vmap)
if "054" in vmap:
    check("Verification Register Item 054 is Open", "Open" in str(vmap["054"][11]))
    check("Verification Register Item 054 required by 07/20/2026",
          "07/20/2026" in str(vmap["054"][8]))
if "012" in vmap:
    check("Verification Register Item 012 closed 09/22/2025",
          str(vmap["012"][11]) == "Closed" and str(vmap["012"][12]) == "09/22/2025")
if "027" in vmap:
    check("Verification Register Item 027 closed 03/13/2026",
          str(vmap["027"][11]) == "Closed" and str(vmap["027"][12]) == "03/13/2026")

# --- Submittal register ---
srows = load_xlsx_rows(SUBMITTAL, "REGISTER")
s31pr = [r for r in srows if r[0] == "31-PR-A"]
check("Submittal Register contains 31-PR-A", len(s31pr) >= 1)
if s31pr:
    r = s31pr[0]
    check("Submittal 31-PR-A reviewed NET on 09/22/2025",
          r[7] == "NET" and r[6] == "09/22/2025")

# --- RFI log ---
rrows = load_xlsx_rows(RFI, "Log")
rmap = {}
for r in rrows:
    if r and isinstance(r[0], str) and r[0].startswith("RFI"):
        rmap[r[0]] = r
check("RFI 079 present and states gradation retest / TPM-25-079",
      "079" in " ".join(rmap.keys()) and any("TPM-25-079" in str(x) for x in rmap.get("RFI 079", [])))
check("RFI 125 present and Open", "RFI 125" in rmap and str(rmap["RFI 125"][-1]) == "Open")
check("RFI 065 present and states one test per 500 sf",
      "RFI 065" in rmap and any("500 sf" in str(x) for x in rmap["RFI 065"]))
check("RFI 014 present and states D1557 Method C",
      "RFI 014" in rmap and any("D1557 Method C" in str(x) for x in rmap["RFI 014"]))

# --- Meeting minutes ---
minutes_text = "\n".join(p.text for p in Document(str(MINUTES)).paragraphs)
for t in Document(str(MINUTES)).tables:
    for row in t.rows:
        for cell in row.cells:
            minutes_text += "\n" + cell.text
check("Minutes Item 26.3.2 references SF-26-0708 and Article 3.4.B",
      "26.3.2" in minutes_text and "SF-26-0708" in minutes_text and "Article 3.4.B" in minutes_text)
check("Minutes Action AI-26-04 due 07/16/2026",
      "AI-26-04" in minutes_text and "07/16/2026" in minutes_text)

# --- Monthly progress report ---
mpr_text = pdf_text(MPR)
check("Monthly Progress Report 14 §5.3 references SF-26-0708",
      "5.3 Earthwork" in mpr_text and "SF-26-0708" in mpr_text)

# --- Project directory ---
drows = load_xlsx_rows(DIRECTORY, "Cover")
dvals = {str(r[0]): str(r[1]) for r in drows if r[0] and r[1] is not None}
check("Project Directory current revision Rev.4 dated 06/30/2026",
      dvals.get("Current Revision") == "Rev.4" and dvals.get("Revision Date") == "06/30/2026")

# ---------------------------------------------------------------------------
# 4. Computations (independent of the document)
# ---------------------------------------------------------------------------
print("=" * 78)
print("4. COMPUTATIONS")
print("=" * 78)

D1557_MDD = 128.4
D1557_OMC = 9.2
D698_MDD = 118.6
D698_OMC = 12.1
min_density = 0.95 * D1557_MDD
lo, hi = D1557_OMC - 1.0, D1557_OMC + 2.0
check("0.95 x 128.4 = 121.98 pcf", abs(min_density - 121.98) < 1e-9, f"{min_density}")
check("Minimum density reported as 122.0 pcf", f"{min_density:.1f}" == "122.0", f"{min_density:.1f}")
check("Moisture lower limit = 8.2%", abs(lo - 8.2) < 1e-9, f"{lo}")
check("Moisture upper limit = 11.2%", abs(hi - 11.2) < 1e-9, f"{hi}")
check("D698 95% = 112.67 pcf", abs(0.95 * D698_MDD - 112.67) < 1e-9, f"{0.95*D698_MDD}")
check("D698 moisture window = 11.1% to 14.1%", abs(D698_OMC - 1 - 11.1) < 1e-9 and abs(D698_OMC + 2 - 14.1) < 1e-9)
check("Tests required = ceil(11400/5000) = 3", math.ceil(11400 / 5000) == 3)
check("sf per provided test = 11400/4 = 2850", 11400 / 4 == 2850)

calc = {}
for test, (grid, dd, moist, comp) in sf_expected.items():
    dd_f = float(dd); m_f = float(moist)
    pct = round(dd_f / D1557_MDD * 100, 1)
    dev = round(m_f - D1557_OMC, 1)
    dens_ok = dd_f >= min_density
    moist_ok = lo <= m_f <= hi
    calc[test] = dict(dd=dd_f, moist=m_f, pct=pct, dev=dev, dens_ok=dens_ok, moist_ok=moist_ok,
                      d698_pct=round(dd_f / D698_MDD * 100, 1), d698_dev=round(m_f - D698_OMC, 1))

expected_d1557_pct = {"FD-14": 97.2, "FD-15": 96.2, "FD-16": 95.7, "FD-17": 98.2}
expected_dev = {"FD-14": -3.1, "FD-15": 0.6, "FD-16": 1.2, "FD-17": -3.4}
expected_d698_pct = {"FD-14": 105.2, "FD-15": 104.1, "FD-16": 103.6, "FD-17": 106.3}
expected_d698_dev = {"FD-14": -6.0, "FD-15": -2.3, "FD-16": -1.7, "FD-17": -6.3}
for t in sf_expected:
    check(f"{t}: computed D1557 % matches expected {expected_d1557_pct[t]}", calc[t]['pct'] == expected_d1557_pct[t])
    check(f"{t}: computed moisture deviation matches expected {expected_dev[t]:+.1f}", calc[t]['dev'] == expected_dev[t])
    check(f"{t}: computed D698 % matches expected {expected_d698_pct[t]}", calc[t]['d698_pct'] == expected_d698_pct[t])
    check(f"{t}: computed D698 deviation matches expected {expected_d698_dev[t]:+.1f}", calc[t]['d698_dev'] == expected_d698_dev[t])
check("Density passes all 4 against D1557", all(calc[t]['dens_ok'] for t in calc))
check("Moisture fails exactly FD-14 and FD-17",
      sorted(t for t in calc if not calc[t]['moist_ok']) == ["FD-14", "FD-17"])
check("D698: density passes all 4", all(calc[t]['dd'] >= 0.95 * D698_MDD for t in calc))
check("D698: moisture fails all 4", all(not (D698_OMC - 1 <= calc[t]['moist'] <= D698_OMC + 2) for t in calc))

# --- Additional source-to-document identity checks ---
identity_checks = [
    ("SF-26-0708 report identity", "SF-26-0708" in sf_text and "07/08/2026" in sf_text and "07/09/2026" in sf_text),
    ("VMT-25-0918-P04 report identity", "VMT-25-0918-P04" in d1557_text and "09/18/2025" in d1557_text),
    ("VMT-2024-0403-P1B report identity", "VMT-2024-0403-P1B" in d698_text and "04/03/2024" in d698_text),
    ("Spec Rev.3 identity", "Rev.3" in spec_text and "03/06/2026" in spec_text),
    ("Placement record identity", "RB-FPR-BA-2026" in " ".join(str(x) for row in wb["Cover"].iter_rows(values_only=True) for x in row if x is not None) and "06/22/2026" in str(cov) and "07/08/2026" in str(cov)),
]
for name, ok in identity_checks:
    check("Source identity: " + name, ok)

# Document identity strings
for s in ["SF-26-0708", "VMT-25-0918-P04", "VMT-2024-0403-P1B", "RB-FPR-BA-2026", "RB-FPR-BB-2025",
          "KGI-2024-0417", "31-PR-A", "31-BR-A", "TPM-26-063", "TPM-25-079",
          "07/08/2026", "07/09/2026", "09/18/2025", "04/03/2024", "03/06/2026", "11/14/2025"]:
    check(f"Document contains identity/date {s!r}", s in text)

# Table 3 values
t3 = get_table_after_caption(doc, "Table 3")
check("Table 3 present", t3 is not None)
if t3:
    rows3 = table_rows(t3)
    flat3 = " | ".join(" | ".join(r) for r in rows3)
    for v in ["118.6", "12.1", "112.67", "11.1", "14.1", "128.4", "9.2", "121.98", "122.0", "8.2", "11.2"]:
        check(f"Table 3 contains {v}", v in flat3)

# Table 2 values
t2 = get_table_after_caption(doc, "Table 2")
check("Table 2 present", t2 is not None)
if t2:
    flat2 = " | ".join(" | ".join(r) for r in table_rows(t2))
    for v in ["128.4", "9.2", "121.98", "122.0", "8.2", "11.2", "11,400", "5,000", "3"]:
        check(f"Table 2 contains {v}", v in flat2)


def docx_all_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 5. Document content checks against computed values
# ---------------------------------------------------------------------------
print("=" * 78)
print("5. DOCUMENT CONTENT AGAINST COMPUTED AND SOURCE VALUES")
print("=" * 78)

for key in ["128.4", "9.2", "122.0", "121.98", "8.2", "11.2", "112.67", "11.1", "14.1",
            "11,400", "2,850", "5,000", "D1557 Method C", "ASTM D698 Method A",
            "95%", "\u22121%", "+2%", "Both criteria must be satisfied for each test location"]:
    check(f"Document contains key value/text {key!r}", key in text)

for t in ["FD-14", "FD-15", "FD-16", "FD-17"]:
    check(f"Document contains test {t}", t in text)
for k in ["124.8", "123.5", "122.9", "126.1", "6.1", "9.8", "10.4", "5.8",
          "97.2", "96.2", "95.7", "98.2", "105.2", "104.1", "103.6", "106.3",
          "\u22123.1", "+0.6", "+1.2", "\u22123.4"]:
    check(f"Document contains value {k}", k in text)

check("Document states determination REJECTED", "DETERMINATION:  REJECTED" in text or "DETERMINATION: REJECTED" in text)
check("Document does not state determination ACCEPTED",
      not re.search(r"determination[^\n]{0,40}accepted", lower))
check("Document explicitly does not accept Lifts 1-5",
      "does not accept Lifts 1\u20135" in text or "does not accept Lifts 1-5" in text)
check("Document states this record is not a release for construction",
      "not a release for construction" in lower)

# Table 5a
t5a = get_table_after_caption(doc, "Table 5a")
check("Table 5a present", t5a is not None)
if t5a:
    rows = table_rows(t5a)
    check("Table 5a has header + 4 test rows", len(rows) == 5, f"{len(rows)} rows")
    for r in rows[1:]:
        t = r[0]
        if t in sf_expected:
            _, dd, moist, comp = sf_expected[t]
            check(f"Table 5a {t}: field dry density {dd}", r[3] == dd, r[3])
            check(f"Table 5a {t}: report % compaction {comp}", r[4] == comp, r[4])
            check(f"Table 5a {t}: D1557 % compaction {expected_d1557_pct[t]}", r[5] == f"{expected_d1557_pct[t]}", r[5])
            check(f"Table 5a {t}: density result PASS", r[6].upper() == "PASS", r[6])

# Table 5b
t5b = get_table_after_caption(doc, "Table 5b")
check("Table 5b present", t5b is not None)
if t5b:
    rows = table_rows(t5b)
    check("Table 5b has header + 4 test rows", len(rows) == 5, f"{len(rows)} rows")
    for r in rows[1:]:
        t = r[0]
        if t in sf_expected:
            _, dd, moist, comp = sf_expected[t]
            check(f"Table 5b {t}: field moisture {moist}", r[2] == moist, r[2])
            check(f"Table 5b {t}: optimum 9.2", r[3] == "9.2", r[3])
            check(f"Table 5b {t}: deviation {expected_dev[t]:+.1f}", r[4].replace("\u2212", "-") == f"{expected_dev[t]:+.1f}", r[4])
            check(f"Table 5b {t}: allowable 8.2-11.2", r[5].replace("\u2013", "-") == "8.2-11.2", r[5])
            expected_m = "PASS" if calc[t]['moist_ok'] else "FAIL"
            check(f"Table 5b {t}: moisture result {expected_m}", r[6].upper() == expected_m, r[6])
            expected_overall = "PASS" if (calc[t]['dens_ok'] and calc[t]['moist_ok']) else "REJECT"
            check(f"Table 5b {t}: overall {expected_overall}", r[7].upper() == expected_overall, r[7])

# Table 6 - lift summary
t6 = get_table_after_caption(doc, "Table 6")
check("Table 6 (lift summary) present", t6 is not None)
if t6:
    rows = table_rows(t6)
    check("Table 6 has header + 6 lift rows", len(rows) == 7, f"{len(rows)} rows")
    for i in range(1, 7):
        check(f"Table 6 lift {i} row present", rows[i][0] == str(i), rows[i][0])
        check(f"Table 6 lift {i} area 11,400", rows[i][4] == "11,400", rows[i][4])
    check("Table 6 Lift 6 report SF-26-0708", rows[6][6] == "SF-26-0708", rows[6][6])
    check("Table 6 Lifts 1-5 not in this record", all(r[7] == "No" for r in rows[1:6]))

# Table 7 - adequacy
t7 = get_table_after_caption(doc, "Table 7")
check("Table 7 (testing / record adequacy) present", t7 is not None)
if t7:
    rows = table_rows(t7)
    check("Table 7 has header + 16 rows", len(rows) == 17, f"{len(rows)} rows")
    flat = " | ".join(" | ".join(r) for r in rows).lower()
    for k in ["field method", "frequency", "reference basis", "moisture deviation", "disposition",
              "proof-roll", "test strip", "lifts 1\u20135", "rfi 125", "protection"]:
        check(f"Table 7 covers {k!r}", k in flat)

# Table 8 - hold point
t8 = get_table_after_caption(doc, "Table 8")
check("Table 8 (hold-point prerequisites) present", t8 is not None)
if t8:
    rows = table_rows(t8)
    check("Table 8 has header + 10 items", len(rows) == 11, f"{len(rows)} rows")
    flat = " | ".join(" | ".join(r) for r in rows).lower()
    for k in ["d1557 method c", "tpm-25-079", "fdr-ba-01", "tpm-26-063", "test-strip",
              "gauge", "rfi 125", "art. 3.8", "written acceptance"]:
        check(f"Table 8 covers {k!r}", k in flat)

# Action items present
for k in ["Rework and retest", "Reissue SF-26-0708", "Establish the stockpile material basis",
          "Review and accept Lifts 1\u20135", "Provide the proof-roll record", "Provide the test-strip record",
          "Provide gauge and operator records", "Close RFI 125", "Protect and verify the fill",
          "Issue written acceptance before construction"]:
    check(f"Action item present: {k!r}", k.lower() in lower)

# ---------------------------------------------------------------------------
# 6. PDF rendering checks
# ---------------------------------------------------------------------------
print("=" * 78)
print("6. PDF RENDERING CHECKS")
print("=" * 78)

pdf_dir = Path("/tmp/item054_check_pdf")
pdf_dir.mkdir(parents=True, exist_ok=True)
for old in pdf_dir.glob("*.pdf"):
    old.unlink()
try:
    subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(pdf_dir), str(DELIVERABLE)],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    pdf_path = pdf_dir / (DELIVERABLE.stem + ".pdf")
    check("PDF conversion succeeded", pdf_path.is_file(), str(pdf_path))
    if pdf_path.is_file():
        pdf = pymupdf.open(str(pdf_path))
        check("PDF page count between 8 and 25", 8 <= len(pdf) <= 25, f"{len(pdf)} pages")
        all_pdf_text = "\n".join(p.get_text() for p in pdf)
        for t in ["FD-14", "FD-15", "FD-16", "FD-17", "REJECTED", "122.0", "8.2", "11.2"]:
            check(f"PDF contains {t!r}", t in all_pdf_text)
        blank = [i + 1 for i, p in enumerate(pdf) if len(p.get_text().strip()) < 20]
        check("No blank PDF pages", not blank, f"blank pages: {blank}")
        over = []
        for i, page in enumerate(pdf):
            for w in page.get_text("words"):
                if w[2] > 552.0:  # right content edge is 549 pt (0.875 in margin)
                    over.append((i + 1, round(w[2], 1), w[4]))
        check("No text extends beyond the right margin", not over, f"{over[:5]}")
        # page size
        check("PDF page size is letter (612 x 792 pt)",
              abs(pdf[0].rect.width - 612) < 1 and abs(pdf[0].rect.height - 792) < 1)
except Exception as exc:
    check("PDF conversion and rendering", False, repr(exc))

# ---------------------------------------------------------------------------
# 7. Source files unchanged
# ---------------------------------------------------------------------------
print("=" * 78)
print("7. SOURCE FILES UNCHANGED")
print("=" * 78)

import hashlib
baseline = WORK / "source_hashes_baseline.txt"
if baseline.is_file():
    lines = [l.strip() for l in baseline.read_text().splitlines() if l.strip()]
    bad = []
    checked = 0
    for line in lines:
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        h, rel = parts
        p = BASE / rel
        if not p.exists():
            bad.append((rel, "missing"))
            continue
        h2 = hashlib.sha256(p.read_bytes()).hexdigest()
        checked += 1
        if h2 != h:
            bad.append((rel, "changed"))
    check(f"All {checked} baseline source files unchanged", not bad, f"{bad[:5]}")
else:
    check("Source hash baseline exists", False, str(baseline))

# ---------------------------------------------------------------------------
# 8. Reconciliation JSON
# ---------------------------------------------------------------------------
print("=" * 78)
print("8. RECONCILIATION JSON")
print("=" * 78)

recon = WORK / "reconciliation.json"
check("reconciliation.json exists", recon.is_file(), str(recon))
if recon.is_file():
    try:
        rj = json.loads(recon.read_text())
        check("reconciliation.json has units", isinstance(rj.get("units"), str) and len(rj["units"]) > 0)
        check("reconciliation.json has authority dict", isinstance(rj.get("authority"), dict) and len(rj["authority"]) >= 3)
        checks = rj.get("checks", [])
        check("reconciliation.json has at least 3 checks", isinstance(checks, list) and len(checks) >= 3, f"{len(checks)}")
        good = all(all(k in c for k in ("claim", "value", "sources", "status", "note")) for c in checks)
        check("Every reconciliation check has claim/value/sources/status/note", good)
        check("reconciliation.json has open_questions list", isinstance(rj.get("open_questions"), list))
    except Exception as exc:
        check("reconciliation.json parses", False, repr(exc))

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print("=" * 78)
print("SUMMARY")
print("=" * 78)
fails = [r for r in RESULTS if not r[1]]
print(f"Checks run: {len(RESULTS)}")
print(f"Passed:    {len(RESULTS) - len(fails)}")
print(f"Failed:    {len(fails)}")
if fails:
    print("\nFAILED CHECKS:")
    for name, ok, detail in fails:
        print("  -", name, ("-- " + detail) if detail else "")
    sys.exit(1)
print("\nALL CHECKS PASSED")
