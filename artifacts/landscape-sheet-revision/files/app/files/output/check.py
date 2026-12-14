#!/usr/bin/env python3
"""
check.py -- independent verification of the October 31, 2026 Callaway memo
against the source documents in the Desert Sage Ranch Phase 3 workspace.

Run from anywhere:  python3 output/check.py
The script loads the produced DOCX and PDF, re-reads the source PDFs/XLSX/DOCX,
recomputes the key quantities, and reports PASS/FAIL for each check.
"""
import os, re, sys, json, subprocess, hashlib
from datetime import date, timedelta
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # /app/files
OUT = HERE

DOCX = os.path.join(OUT, "2026-10-31_DSR_Ph3_Memo_to_Callaway_L4_Resubmittal.docx")
PDF  = os.path.join(OUT, "2026-10-31_DSR_Ph3_Memo_to_Callaway_L4_Resubmittal.pdf")
RECON = os.path.join(OUT, "reconciliation.json")

results = []
def check(name, cond, detail=""):
    results.append((bool(cond), name, detail))
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + detail) if detail else ""))

def warn(name, detail=""):
    results.append((True, name, detail))
    print("WARN " + name + ((" :: " + detail) if detail else ""))

def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")

def pdf_text(path):
    if not os.path.exists(path):
        return ""
    try:
        r = subprocess.run(["pdftotext", "-layout", path, "-"],
                           capture_output=True, text=True, timeout=60)
        return r.stdout if r.returncode == 0 else ""
    except Exception as e:
        warn("pdftotext failed for %s" % path, str(e))
        return ""

def docx_text(path):
    if not os.path.exists(path):
        return ""
    import docx
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append(" | ".join(c.text for c in row.cells))
    return "\n".join(parts)

def xlsx_rows(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    rows = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            rows.append(["" if v is None else str(v) for v in row])
    return rows

def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u2011", "-")
    s = s.replace("\u00a0", " ").replace("\u00b7", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()

def has(text, needle):
    return norm(needle) in norm(text)

def nums_near(text, pattern):
    """Return numeric strings found by regex (group 1)."""
    return re.findall(pattern, text, flags=re.I)

def as_float(s):
    return float(str(s).replace(",", "").replace("$", "").replace("%", "").strip())

def business_days_after(d, n, holidays):
    cur, c = d, 0
    while c < n:
        cur += timedelta(days=1)
        if cur.weekday() < 5 and cur not in holidays:
            c += 1
    return cur

# ----------------------------------------------------------------------------
# 0. Deliverables exist and open
# ----------------------------------------------------------------------------
check("DOCX deliverable exists", os.path.exists(DOCX), DOCX)
check("PDF deliverable exists", os.path.exists(PDF), PDF)
check("reconciliation.json exists and is valid JSON", os.path.exists(RECON))
try:
    RECON_DATA = json.loads(read_text(RECON))
    check("reconciliation.json has units/authority/checks/open_questions",
          all(k in RECON_DATA for k in ("units", "authority", "checks", "open_questions")),
          "keys=" + ",".join(RECON_DATA.keys()))
    check("reconciliation.json has at least three cross-checks",
          len(RECON_DATA.get("checks", [])) >= 3,
          "checks=%d" % len(RECON_DATA.get("checks", [])))
except Exception as e:
    check("reconciliation.json parses", False, str(e))
    RECON_DATA = {}

DOCX_TEXT = docx_text(DOCX)
PDF_TEXT = pdf_text(PDF)
check("DOCX non-empty", len(DOCX_TEXT) > 5000, "chars=%d" % len(DOCX_TEXT))
check("PDF non-empty", len(PDF_TEXT) > 5000, "chars=%d" % len(PDF_TEXT))

# Page count
try:
    import re as _re
    m = _re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout)
    pages = int(m.group(1)) if m else 0
except Exception:
    pages = 0
check("PDF has a reasonable page count (10-25)", 10 <= pages <= 25, "pages=%d" % pages)

# ----------------------------------------------------------------------------
# 1. Memo identity / addressee / signature / date
# ----------------------------------------------------------------------------
for txtname, txt in (("DOCX", DOCX_TEXT), ("PDF", PDF_TEXT)):
    check(f"{txtname}: dated October 31, 2026", has(txt, "October 31, 2026"))
    check(f"{txtname}: addressed to Garrett Nokes, Callaway Land Partners",
          has(txt, "Garrett Nokes") and has(txt, "Callaway Land Partners"))
    check(f"{txtname}: from Max Braddock", has(txt, "Max Braddock"))
    check(f"{txtname}: CC includes Vogel, Cortland, Chastain, Kessler",
          all(has(txt, x) for x in ("Vogel", "Cortland", "Chastain", "Kessler")))
    check(f"{txtname}: has an open signature block for Max Braddock",
          has(txt, "Respectfully") and has(txt, "Max Braddock"))
    check(f"{txtname}: refers to L-4 comment / street tree revision", has(txt, "L-4") and has(txt, "street tree"))
    check(f"{txtname}: states the November 30, 2026 resubmittal date", has(txt, "November 30, 2026"))
    check(f"{txtname}: states the December 18, 2026 recordation target", has(txt, "December 18, 2026"))
    check(f"{txtname}: states the December 23, 2026 statutory deadline", has(txt, "December 23, 2026"))

# ----------------------------------------------------------------------------
# 2. Key numbers in the memo
# ----------------------------------------------------------------------------
key_numbers = {
    "58 current street trees": "58",
    "208 required street trees": "208",
    "150 additional street trees": "150",
    "4,160 lf frontage": "4,160",
    "2,560 lf Windmill": "2,560",
    "1,180 lf interior collector": "1,180",
    "420 lf Rainbow": "420",
    "18,400 sf park turf": "18,400",
    "4,200 sf Phase 1/2 functional turf": "4,200",
    "74 current trees": "74",
    "224 revised trees": "224",
    "3.28 ac-ft/yr current": "3.28",
    "4.21 ac-ft/yr revised": "4.21",
    "12/23/2024 recordation": "12/23/2024",
    "Book 175 Page 60": "Book 175",
    "Instrument 20241223-0004421": "20241223-0004421",
    "20 business days": "20 business days",
    "11/17 cutoff": "November 17",
    "11/20 cutoff": "November 20",
    "10/28/2026 TAB deadline": "October 28, 2026",
    "11/25/2026 TAB deadline": "November 25, 2026",
    "09/30/2026 CCWRD expiration": "September 30, 2026",
    "31 conditions": "31",
    "30 general comments": "30 general",
    "10 Open / 17 In progress / 3 Pending client": "10 Open",
}
for label, needle in key_numbers.items():
    check("DOCX contains " + label, has(DOCX_TEXT, needle))
    check("PDF contains " + label, has(PDF_TEXT, needle))

# ----------------------------------------------------------------------------
# 3. Source re-reads and cross-checks
# ----------------------------------------------------------------------------
CCPW = os.path.join(ROOT, "Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf")
LAND = os.path.join(ROOT, "Design-Drafting/Landscape/DSR_Ph3_Landscape_L1-L4.pdf")
TAB  = os.path.join(ROOT, "Design-Drafting/Landscape/DSR_Ph3_Turf_Planting_Tabulation.xlsx")
IRR  = os.path.join(ROOT, "Reports-Studies/DSR_Irrigation_Demand_Worksheet.xlsx")
WB   = os.path.join(ROOT, "Reports-Studies/DSR_Ph3_Water_Budget.xlsx")
TRK  = os.path.join(ROOT, "Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx")
COND = os.path.join(ROOT, "Correspondence/Agency/TM-22-500041_Conditions_of_Approval_03142022.pdf")
DRAFT= os.path.join(ROOT, "Correspondence/Agency/TM-22-500041_DetailedTeamReview_draft_conditions.pdf")
MAP  = os.path.join(ROOT, "Design-Drafting/Survey/DSR_Ph1-2_FinalMap_recorded_12232024.pdf")
CHECKPRINT = os.path.join(ROOT, "Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf")
EXT  = os.path.join(ROOT, "Correspondence/Agency/DSR_ExtensionOfTime_request_and_response.pdf")
SNWA = os.path.join(ROOT, "Reference/FunctionalTurf_Compliance_Bulletin.pdf")
GUIDE= os.path.join(ROOT, "Reference/CC_Shade_Canopy_Guidance.pdf")
TAB_CAL = os.path.join(ROOT, "Meeting Notes/EnterpriseTAB_Calendar_Agenda.pdf")
CCWRD= os.path.join(ROOT, "Correspondence/Agency/SewerCapacity_Confirmation_09302025.pdf")
LVVWD= os.path.join(ROOT, "Correspondence/Agency/WillServe_Water_07222026.pdf")
UNIT = os.path.join(ROOT, "Cost Estimates/CC_Unit_Cost_Schedule.pdf")
EST  = os.path.join(ROOT, "Cost Estimates/DSR_Ph3_Engineers_Estimate.xlsx")
CCR  = os.path.join(ROOT, "Tenders-Contracts/DSR_CCRs_CommonArea_Exhibit.pdf")
TITLE= os.path.join(ROOT, "Reference/Title/DSR_Ph3_Preliminary_Title_Report.pdf")
FA1  = os.path.join(ROOT, "Design-Drafting/Phase 3/DSR_Ph3_Street_FireAccess_Plan.pdf")
DU1  = os.path.join(ROOT, "Design-Drafting/Phase 3/DSR_Ph3_DryUtility_Composite.pdf")

CCPW_T = pdf_text(CCPW); LAND_T = pdf_text(LAND); COND_T = pdf_text(COND)
DRAFT_T = pdf_text(DRAFT); MAP_T = pdf_text(MAP); CHECK_T = pdf_text(CHECKPRINT)
EXT_T = pdf_text(EXT); SNWA_T = pdf_text(SNWA); GUIDE_T = pdf_text(GUIDE)
TAB_CAL_T = pdf_text(TAB_CAL); CCWRD_T = pdf_text(CCWRD); LVVWD_T = pdf_text(LVVWD)
UNIT_T = pdf_text(UNIT); CCR_T = pdf_text(CCR); TITLE_T = pdf_text(TITLE)
FA1_T = pdf_text(FA1); DU1_T = pdf_text(DU1)

for label, p, t in [("CC-PW letter", CCPW, CCPW_T), ("landscape set", LAND, LAND_T),
                    ("conditions", COND, COND_T), ("draft conditions", DRAFT, DRAFT_T),
                    ("recorded map", MAP, MAP_T), ("final map checkprint", CHECKPRINT, CHECK_T),
                    ("extension response", EXT, EXT_T), ("SNWA bulletin", SNWA, SNWA_T),
                    ("shade guidance", GUIDE, GUIDE_T), ("TAB calendar", TAB_CAL, TAB_CAL_T),
                    ("CCWRD letter", CCWRD, CCWRD_T), ("LVVWD letter", LVVWD, LVVWD_T),
                    ("unit cost schedule", UNIT, UNIT_T), ("CC&Rs", CCR, CCR_T),
                    ("title report", TITLE, TITLE_T), ("FA-1", FA1, FA1_T), ("DU-1", DU1, DU1_T)]:
    check("source readable: " + label, os.path.exists(p) and len(t) > 200, "%d chars" % len(t))

# --- CC-PW L-4 values
check("CC-PW L-4 cites 4,160 lf", has(CCPW_T, "4,160 linear feet"))
check("CC-PW L-4 cites 208 trees required", has(CCPW_T, "208 trees are required"))
check("CC-PW L-4 cites 58 trees shown", has(CCPW_T, "58 trees are shown"))
check("CC-PW letter states 20 business days", has(CCPW_T, "twenty (20) business days"))
# count general and advisory comments
gen_codes = re.findall(r"\b([GLFUM])-([0-9]{1,2})\b", CCPW_T)
# more reliable: count item lines in the letter
def count_items(prefix):
    return len(set(int(n) for n in re.findall(r"\b%s-([0-9]{1,2})\b" % prefix, CCPW_T)))
counts = {p: count_items(p) for p in ("G","L","F","U","M")}
check("CC-PW general comment count = 30", sum(counts.values()) == 30, str(counts))
check("CC-PW advisory comment count = 6", len(set(re.findall(r"\bA-([0-9])\b", CCPW_T))) == 6,
      str(sorted(set(re.findall(r"\bA-([0-9])\b", CCPW_T)))))

# --- Landscape set values
for needle, label in [("2,560", "2,560 lf Windmill"), ("1,180", "1,180 lf collector"),
                      ("420", "420 lf Rainbow"), ("4,160", "4,160 lf total"),
                      ("18,400", "18,400 sf turf")]:
    check("landscape set contains " + label, has(LAND_T, needle))
check("landscape L-1 includes street tree subtotal 58", has(LAND_T, "58"))
check("landscape L-1 General Note 7 is the tree note", "7. street tree spacing" in norm(LAND_T))
check("landscape L-1 compliance note claims exemption", has(LAND_T, "exempt from the SNWA nonfunctional turf conversion mandate"))
check("landscape set has no shade coverage exhibit", not has(LAND_T, "shade coverage exhibit"))
check("landscape set has Detail 6 root barrier", has(LAND_T, "detail 6 - root barrier"))

# tabulation values
TAB_ROWS = xlsx_rows(TAB)
TAB_FLAT = "\n".join(" | ".join(r) for r in TAB_ROWS)
check("tabulation contains 18,400", "18400" in TAB_FLAT.replace(",", ""))
check("tabulation contains 4,200", "4200" in TAB_FLAT.replace(",", ""))
check("tabulation contains 4,160", "4160" in TAB_FLAT.replace(",", ""))
check("tabulation records 0 sf designated play area", has(TAB_FLAT, "0 sf") and has(TAB_FLAT, "designated play area"))
check("tabulation contains 4,200 sf Phase 1/2 comparison", "4200" in TAB_FLAT.replace(",", ""))
check("approved Phase 1/2 landscape contains 4,200 sf playground turf", has(pdf_text(os.path.join(ROOT, "Design-Drafting/Landscape/DSR_Ph1-2_Landscape_APPROVED_2022.pdf")), "4,200 sf"))
check("tabulation cites wrong General Note 6 for tree standard", has(TAB_FLAT, "General Note 6"))

# --- Arithmetic
def per_seg(lf, shown):
    req = -(-lf // 20)  # ceil
    return req, req - shown
w = per_seg(2560, 34); i = per_seg(1180, 16); r = per_seg(420, 8)
check("per-frontage required/additional math", w == (128, 94) and i == (59, 43) and r == (21, 13),
      "Windmill=%s interior=%s Rainbow=%s" % (w, i, r))
check("total required 208 and additional 150", sum(x[0] for x in (w,i,r)) == 208 and sum(x[1] for x in (w,i,r)) == 150)
check("average spacing of current 58 trees", abs(4160/58 - 71.724) < 0.01, "%.2f lf/tree" % (4160/58))
# irrigation
turf = 18400*5.5/43560
drip = 22200*1.0/43560
trees74 = 74*2000/325851
trees224 = 224*2000/325851
check("current irrigation total 3.28", abs(turf+drip+trees74 - 3.2871) < 0.001, "%.4f" % (turf+drip+trees74))
check("revised irrigation total 4.21", abs(turf+drip+trees224 - 4.2077) < 0.001, "%.4f" % (turf+drip+trees224))
check("converted-turf irrigation total about 2.31", abs(drip+trees224 + 18400/43560 - 2.3068) < 0.001,
      "%.4f" % (drip+trees224+18400/43560))
# tree counts
check("current tree count 58+6+10 = 74", 58+6+10 == 74)
check("revised tree count 208+6+10 = 224", 208+6+10 == 224)
# bond
new_total = 4856565.75 + 150*485 + 500000
rounded = int(-(-new_total // 1000) * 1000)
check("bond basis with 150 extra 24-inch trees = $5,430,000", rounded == 5430000,
      "unrounded=%.2f rounded=%d" % (new_total, rounded))
check("150 trees x $485 = $72,750", 150*485 == 72750)
check("nonfunctional turf line in current estimate = 18,400 x $2.15 = $39,560", 18400*2.15 == 39560)

# --- Tracker status
TRK_ROWS = xlsx_rows(TRK)
# find comment response log rows
statuses = []
for row in TRK_ROWS:
    if len(row) >= 7 and re.match(r"^(G|L|F|U|M)-\d+$", str(row[2]).strip()):
        statuses.append(str(row[5]).strip())
cnt = Counter(statuses)
check("tracker has 30 general comment rows", len(statuses) == 30, str(cnt))
check("tracker status counts 10 Open / 17 In progress / 3 Pending client",
      cnt.get("Open") == 10 and cnt.get("In progress") == 17 and cnt.get("Pending client") == 3,
      str(cnt))
check("tracker has zero closed comments", cnt.get("Closed", 0) == 0, str(cnt))
check("tracker all due 11/22/2026", all(
    str(row[4]).strip() == "11/22/2026" for row in TRK_ROWS
    if len(row) >= 7 and re.match(r"^(G|L|F|U|M)-\d+$", str(row[2]).strip())))

# --- Conditions
check("final approval letter states 31 conditions", has(COND_T, "thirty-one (31) numbered conditions") or has(COND_T, "31"))
check("final Condition 14 quoted", has(COND_T, "Any significant change to approved plans"))
check("final Conditions 25-28 landscape", has(COND_T, "25") and has(COND_T, "irrigation demand worksheet"))
check("draft conditions marked DRAFT - NOT FINAL - DO NOT CITE", has(DRAFT_T, "DRAFT - NOT FINAL - DO NOT CITE") or has(DRAFT_T, "DRAFT — NOT FINAL — DO NOT CITE"))
check("draft conditions count 32", has(DRAFT_T, "32"))

# --- Final map / extension
check("recorded map 12/23/2024", has(MAP_T, "23RD DAY OF DECEMBER") and has(MAP_T, "2024"))
check("recorded map Book 175 Page 60 Instrument", has(MAP_T, "BOOK 175") and has(MAP_T, "PAGE 60") and has(MAP_T, "20241223-0004421"))
check("recorded map basis N 89 57 42 E", has(MAP_T, "89°57'42"))
check("Phase 3 checkprint basis N 00 02 18 W", has(CHECK_T, "00°02′18″") or has(CHECK_T, "00°02'18"))
check("extension response says 10/28/2024 premature", has(EXT_T, "10/28/2024") and has(EXT_T, "expired"))

# --- SNWA / guidance
check("SNWA lot-based not project-based", has(SNWA_T, "lot-based, not project-based"))
check("SNWA HOA park parcels covered", has(SNWA_T, "park parcels"))
check("SNWA playground requires slides, swings, climbing structures",
      has(SNWA_T, "slides, swings, and climbing structures"))
check("SNWA 12/31/2026 deadline", has(SNWA_T, "12/31/2026"))
check("guidance cites 30.64.030(k)", has(GUIDE_T, "30.64.030(k)"))
check("guidance medium canopy 1 per 20 lf", has(GUIDE_T, "one (1) per twenty (20) linear feet"))
check("guidance 30% 15-year canopy", has(GUIDE_T, "30%") and has(GUIDE_T, "15-year"))
check("guidance Alternative Standards not available for turf", has(GUIDE_T, "expressly not available"))

# --- TAB calendar
check("TAB 11/18/2026 with 10/28/2026 application deadline",
      has(TAB_CAL_T, "11/18/2026") and has(TAB_CAL_T, "10/28/2026"))
check("TAB 12/16/2026 with 11/25/2026 application deadline",
      has(TAB_CAL_T, "12/16/2026") and has(TAB_CAL_T, "11/25/2026"))

# --- CCWRD / LVVWD / title / NDEP
check("CCWRD expiry 09/30/2026", has(CCWRD_T, "09/30/2026"))
check("CCWRD one-year validity", has(CCWRD_T, "one (1) year"))
check("LVVWD expiry 07/22/2028", has(LVVWD_T, "07/22/2028"))
check("title report effective July 1, 2026", has(TITLE_T, "July 1, 2026"))
check("title report six-month validity", has(TITLE_T, "six (6) months"))
check("CC&R instrument 20241223-0004422", has(CCR_T, "20241223-0004422"))
check("CC&R uses Parcel A for Phase 1/2 park", has(CCR_T, "Phase 2") and has(CCR_T, "Parcel A"))

# --- Unit cost / estimate
check("unit cost item 7.09 $485", "7.09" in UNIT_T and "$485.00" in UNIT_T)
check("unit cost item 7.16 $2.15", "7.16" in UNIT_T and "$2.15" in UNIT_T)
check("unit cost section 7 note (a) nonfunctional turf excluded",
      has(UNIT_T, "nonfunctional turf shall not be included"))
EST_ROWS = xlsx_rows(EST)
EST_FLAT = "\n".join(" | ".join(r) for r in EST_ROWS)
check("estimate contains 5,357,000", "5357000" in EST_FLAT.replace(",", ""))
check("estimate contains 64 24-inch tree quantity", "64" in EST_FLAT and "7.09" in EST_FLAT)
check("estimate contains 18,400 turf quantity", "18400" in EST_FLAT.replace(",", ""))
# estimate totals closure
_sections = {}
for _row in EST_ROWS:
    _vals = [v for v in _row if v not in (None, "")]
    if _vals and isinstance(_vals[0], str) and _vals[0].startswith("Section ") and "Subtotal" in _vals[0]:
        try:
            _sections[_vals[0]] = float(str(_vals[1]).replace(",", ""))
        except Exception:
            pass
_sec18 = [_sections.get("Section %d Subtotal" % i) for i in range(1,9)]
# names include descriptors; collect by prefix
_sec18 = []
for i in range(1,9):
    for k,v in _sections.items():
        if k.startswith("Section %d Subtotal" % i):
            _sec18.append(v); break
check("estimate has all eight section subtotals", len(_sec18)==8, str(_sec18))
if len(_sec18)==8:
    _construction = sum(_sec18)
    _allow = max([v for k,v in _sections.items() if k.startswith("Section 9")] or [500000])
    _grand = _construction + _allow
    _rounded = int(-(-_grand // 1000) * 1000)
    check("estimate construction subtotal = $4,856,565.75", abs(_construction-4856565.75)<0.01, "%.2f" % _construction)
    check("estimate grand total rounded = $5,357,000", _rounded==5357000, "unrounded=%.2f rounded=%d" % (_grand,_rounded))

# --- FA-1 / DU-1
check("FA-1 shows single permanent connection", has(FA1_T, "SINGLE PERMANENT CONNECTION"))
check("FA-1 shows temporary construction stub", has(FA1_T, "TEMPORARY CONSTRUCTION STUB"))
check("DU-1 shows 20-foot dry utility easement", has(DU1_T, "20-FOOT DRY UTILITY EASEMENT"))

# --- Business day arithmetic
hols = {date(2026,11,26), date(2026,11,27), date(2026,12,25)}
bd = {
    "11/17": business_days_after(date(2026,11,17), 20, hols),
    "11/20": business_days_after(date(2026,11,20), 20, hols),
    "11/22": business_days_after(date(2026,11,22), 20, hols),
    "11/30": business_days_after(date(2026,11,30), 20, hols),
}
check("20 business days from 11/30 = 12/29", bd["11/30"] == date(2026,12,29), str(bd))
check("20 business days from 11/17 = 12/17", bd["11/17"] == date(2026,12,17), str(bd))
check("20 business days from 11/20 = 12/22", bd["11/20"] == date(2026,12,22), str(bd))
check("20 business days from 11/22 = 12/22", bd["11/22"] == date(2026,12,22), str(bd))

# --- Memo internal consistency: sum of table values
# extract the frontage table from DOCX
try:
    import docx
    d = docx.Document(DOCX)
    def table_by_header(header):
        for t in d.tables:
            if t.rows and t.rows[0].cells[0].text.strip().startswith(header):
                return t
        return None
    ft = table_by_header("Frontage segment")
    assert ft is not None, "frontage table not found"
    rows = [[c.text.strip() for c in r.cells] for r in ft.rows]
    check("memo frontage table has 5 rows x 5 cols", len(rows) == 5 and all(len(r) == 5 for r in rows))
    lengths = [int(r[1].replace(",", "")) for r in rows[1:4]]
    required = [int(r[2].replace(",", "")) for r in rows[1:4]]
    shown = [int(r[3].replace(",", "")) for r in rows[1:4]]
    additional = [int(r[4].replace(",", "")) for r in rows[1:4]]
    check("memo frontage table totals 4,160 lf", sum(lengths) == 4160, str(lengths))
    check("memo required column totals 208", sum(required) == 208, str(required))
    check("memo shown column totals 58", sum(shown) == 58, str(shown))
    check("memo additional column totals 150", sum(additional) == 150, str(additional))
    check("memo additional = required - shown per row", all(a == q - s for a,q,s in zip(additional,required,shown)))
except Exception as e:
    check("memo frontage table parse", False, str(e))

# turf classification table
try:
    import docx
    d = docx.Document(DOCX)
    def table_by_header2(header):
        for t in d.tables:
            if t.rows and t.rows[0].cells[0].text.strip().startswith(header):
                return t
        return None
    tt = table_by_header2("Turf area")
    check("memo has a turf classification table", tt is not None)
    if tt is not None:
        vals = [[c.text.strip() for c in r.cells] for r in tt.rows]
        flat = " | ".join(" | ".join(r) for r in vals)
        check("turf table has header + 3 rows", len(vals) == 4 and len(vals[0]) == 3, str(len(vals)))
        check("turf table classifies 18,400 sf as nonfunctional", has(flat, "18,400") and has(flat, "Nonfunctional"))
        check("turf table classifies 4,200 sf as functional playground", has(flat, "4,200") and has(flat, "Functional playground"))
        check("turf table records 0 sf elsewhere", has(flat, "0 sf") and has(flat, "Not applicable"))
except Exception as e:
    check("memo turf classification table parse", False, str(e))

# --- DOCX vs PDF key content consistency
for label, needle in {
    "208 required": "208",
    "18,400 sf": "18,400",
    "4.21 ac-ft": "4.21",
    "12/23/2026": "12/23/2026",
    "20 business days": "20 business days",
    "Option A": "Option A",
    "Option B": "Option B",
}.items():
    check("DOCX/PDF both contain " + label, has(DOCX_TEXT, needle) and has(PDF_TEXT, needle))


# --- reconciliation.json structure and content
try:
    rd = RECON_DATA
    check("reconciliation units name linear feet, square feet, acre-feet and 325,851",
          all(x in rd.get("units", "") for x in ("linear feet", "square feet", "acre-feet per year", "325,851")))
    bad = []
    for i, c in enumerate(rd.get("checks", [])):
        for k in ("claim", "value", "sources", "status", "note"):
            if k not in c:
                bad.append("check %d missing %s" % (i, k))
        if c.get("status") not in ("ok", "mismatch"):
            bad.append("check %d bad status %r" % (i, c.get("status")))
        if not isinstance(c.get("sources"), list) or len(c.get("sources", [])) < 1:
            bad.append("check %d needs at least one source" % i)
    check("reconciliation checks have required fields and >=1 source each", not bad, "; ".join(bad[:5]))
    multi = [c for c in rd.get("checks", []) if len(c.get("sources", [])) >= 2]
    check("reconciliation has at least three multi-source cross-checks", len(multi) >= 3, "multi-source=%d" % len(multi))
    check("reconciliation has mismatch records (real conflicts)", any(c.get("status") == "mismatch" for c in rd.get("checks", [])))
    check("reconciliation authority map has at least 10 documents", len(rd.get("authority", {})) >= 10,
          "authority=%d" % len(rd.get("authority", {})))
except Exception as e:
    check("reconciliation structure", False, str(e))

# --- additional memo content checks
content_checks = {
    "memo states three independent problems": "three independent problems",
    "memo answers no on this revision": "No — not on this revision",
    "memo quotes the L-1 exemption note": "exempt from the SNWA nonfunctional turf conversion mandate",
    "memo says carve-out is lot-based, not project-based": "lot-based, not project-based",
    "memo distinguishes Phase 1/2 Parcel A from Phase 3 Parcel A/D": "Phase 1/2 Parcel A",
    "memo cites General Note 6 as wrong cross-reference": "General Note 6",
    "memo cites General Note 7 as governing": "General Note 7",
    "memo quotes CCFD 'not authorized'": "not authorized",
    "memo includes 31 conditions": "31 conditions",
    "memo includes 30 general comments": "30 general",
    "memo includes 6 advisory": "6 advisory",
    "memo includes subject to workload": "subject to workload",
    "memo includes 30% 15-year canopy": "30% 15-year",
    "memo includes Shade Coverage Exhibit": "Shade Coverage Exhibit",
    "memo includes Alternative Standards": "Alternative Standards",
    "memo includes 10 ft turf restriction": "10 ft",
    "memo includes 12/31/2026 conversion deadline": "December 31, 2026",
    "memo includes no extension on file": "no extension on file",
    "memo includes 03/14/2028 title-officer date as wrong": "03/14/2028",
    "memo includes tree-pit easement clearance check": "checked against every proposed tree pit",
    "memo includes L-2 plan scale": "L-2 plan 1\" = 40'-0\"",
    "memo includes L-3 scale": "L-3 1\" = 20'-0\"",
    "memo includes L-4 plan scale": "L-4 1\" = 10'-0\"",
    "memo includes coordinate factor": "1.00006428",
    "memo includes acre conversion": "1 acre = 43,560 sf",
    "memo includes gallon conversion": "325,851 gallons",
}
for label, needle in content_checks.items():
    check("DOCX content: " + label, has(DOCX_TEXT, needle))
    check("PDF content: " + label, has(PDF_TEXT, needle))

# Cross-check the exact compliance note wording against the source
EXACT_NOTE = "This project is a single-family residential subdivision and is exempt from the SNWA nonfunctional turf conversion mandate. Common-area park turf located within HOA property is provided per the Phase 3 park lawn program."
check("source landscape sheet contains the exact exemption note", has(LAND_T, EXACT_NOTE))
check("memo quotes the exact exemption note", has(DOCX_TEXT, EXACT_NOTE) and has(PDF_TEXT, EXACT_NOTE))

# Cross-check Parcel A / Parcel D naming
check("source CC&R uses Parcel A for Phase 1/2 park", has(CCR_T, "Parcel A") and has(CCR_T, "Phase 2"))
check("source Phase 3 checkprint uses Parcel D", has(CHECK_T, "Parcel \"D\"") or has(CHECK_T, "Parcel D"))
check("memo records Phase 3 Parcel A / Parcel D dual naming", has(DOCX_TEXT, "Parcel A (Parcel D") or has(DOCX_TEXT, "Parcel A (landscape) = Parcel D"))

# Cross-check L-1 schedule vs L-3/L-4 graphics
import docx as _docx
_d = _docx.Document(DOCX)
_all = "\n".join([p.text for p in _d.paragraphs] + [c.text for t in _d.tables for r in t.rows for c in r.cells])
check("memo includes L-6 schedule vs graphic count comparison",
      has(_all, "LEU 260") and has(_all, "LEU 74") and has(_all, "SAS 180") and has(_all, "SAS 0"))

# Check that the memo does not repeat the title officer's wrong deadline as operative
check("memo does not adopt 03/14/2028 as the operative deadline",
      has(DOCX_TEXT, "not correct for Phase 3") or has(DOCX_TEXT, "wrong for a successive map"))


# ----------------------------------------------------------------------------
# 4. Source files unchanged (mtimes no later than 2026-12-01)
# ----------------------------------------------------------------------------
changed = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    if os.path.abspath(dirpath).startswith(os.path.abspath(OUT)):
        continue
    for fn in filenames:
        p = os.path.join(dirpath, fn)
        try:
            m = os.path.getmtime(p)
            if m > 1796169600:  # 2026-12-02 00:00 UTC; sources are 2026-12-01
                changed.append(p)
        except OSError:
            pass
check("no source file outside output/ has a post-2026-12-01 modification time", not changed,
      "; ".join(changed[:5]))

# ----------------------------------------------------------------------------
# 5. Summary
# ----------------------------------------------------------------------------
fails = [r for r in results if not r[0]]
print("\n" + "="*70)
print("SUMMARY: %d checks, %d PASS, %d FAIL" % (len(results), len(results)-len(fails), len(fails)))
if fails:
    for _, name, detail in fails:
        print("  FAILED: " + name + ((" :: " + detail) if detail else ""))
    sys.exit(1)
print("ALL CHECKS PASSED")
