# -*- coding: utf-8 -*-
"""Build the Thelbridge Materials Acceptance Record for Verification Register Item 054.

Output: /filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx
Source template: /filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx
"""
import os
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from build_helpers import *

TEMPLATE = "/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx"
OUT = "/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx"


def clear_body(doc):
    body = doc.element.body
    for child in list(body):
        if child.tag == qn('w:sectPr'):
            continue
        body.remove(child)


def setup_styles(doc):
    """Set the document default font to Calibri 10 pt (the template has no Normal style)."""
    styles_el = doc.styles.element
    docDefaults = styles_el.find(qn('w:docDefaults'))
    if docDefaults is None:
        docDefaults = OxmlElement('w:docDefaults')
        styles_el.insert(0, docDefaults)
    rPrDefault = docDefaults.find(qn('w:rPrDefault'))
    if rPrDefault is None:
        rPrDefault = OxmlElement('w:rPrDefault')
        docDefaults.append(rPrDefault)
    rPr = rPrDefault.find(qn('w:rPr'))
    if rPr is None:
        rPr = OxmlElement('w:rPr')
        rPrDefault.append(rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rFonts.set(qn(attr), FONT)
    sz = rPr.find(qn('w:sz'))
    if sz is None:
        sz = OxmlElement('w:sz'); rPr.append(sz)
    sz.set(qn('w:val'), '20')
    szCs = rPr.find(qn('w:szCs'))
    if szCs is None:
        szCs = OxmlElement('w:szCs'); rPr.append(szCs)
    szCs.set(qn('w:val'), '20')


def build_header(doc):
    # Company name
    p = doc.add_paragraph()
    para_format(p, before=0, after=0)
    r = p.add_run("THELBRIDGE PROJECT MANAGEMENT SERVICES")
    set_run(r, size=12, bold=True, spacing=20)

    # Address line with bottom rule
    p = doc.add_paragraph()
    para_format(p, before=0, after=3)
    add_bottom_border(p, color="1F1F1F", sz="12", space="4")
    r = p.add_run("500 South High Street, Suite 720, Columbus, OH 43215  |  (614) 555-0125  |  thelbridgepm.com")
    set_run(r, size=8, color=GREY)

    # Document title
    p = doc.add_paragraph()
    para_format(p, before=11, after=9)
    r = p.add_run("MATERIALS ACCEPTANCE RECORD")
    set_run(r, size=11, bold=True, spacing=30)

    # To / From / Date
    def label_para(label, value):
        p = doc.add_paragraph()
        para_format(p, before=0, after=1)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(1.2), WD_TAB_ALIGNMENT.LEFT)
        r = p.add_run(label + "\t")
        set_run(r, size=10, bold=True)
        r = p.add_run(value)
        set_run(r, size=10)
        return p

    label_para("To:", "Rachel Marlbeck, University Program Director, Thornbury State University \u2014 Office of Capital Programs")
    label_para("From:", "Karen Tarbray, Materials / QA Reviewer, Thelbridge Project Management Services")
    label_para("Date:", "07/16/2026")
    p = label_para("Subject:", "Item 054 \u2014 Block A Slab-on-Grade Structural Fill, Lift 6 \u2014 Acceptance Determination, Field Density Report SF-26-0708 (Tests FD-14 through FD-17, 07/08/2026)")
    add_bottom_border(p, color="7F7F7F", sz="6", space="6")
    para_format(p, before=0, after=3)

    # Distribution and identification
    add_runs_para(doc, [
        ("Distribution: ", {'bold': True}),
        ("Owner (R. Marlbeck); Owner\u2019s Representative (A. Vance); EOR (G. Nash, PE); Contractor (S. Kendrow; M. Whitfield); Laboratory (T. Brennard, PE); Project Record.", {}),
    ], size=9, before=2, after=6)


def build_record_id(doc):
    rows = [
        ("Record", "Thelbridge Materials Acceptance Record \u2014 Verification Register Item 054"),
        ("Project / site", "Birchwood Village Expansion Program \u2014 Package A; 1802 Larchwood Avenue, Columbus, OH 43210. Contractor: Rowan Bay Constructors, Inc. Laboratory: Vantree Materials Testing, LLC."),
        ("Register item", "054 \u2014 Slab-on-grade fill compaction, Block A (Thelbridge Review Comment and Verification Register \u2014 Package A, last updated 07/15/2026)"),
        ("Determination", "REJECTED \u2014 Lift 6 of the Block A slab-on-grade structural fill is not accepted as submitted"),
        ("Governing specification", "Section 31 20 00 \u2014 Earth Moving, Rev.3, issued 03/06/2026 (supersedes Rev.2, 11/14/2025)"),
        ("Acceptance basis", "ASTM D1557 Method C on the material actually placed; minimum 95% of the D1557 maximum dry density; moisture within \u22121% to +2% of the D1557 optimum; both criteria at each test location; no averaging (Spec 31 20 00 Rev.3, Articles 3.4.B and 3.4.D)."),
        ("Acceptance limits applied", "Minimum dry density 122.0 pcf (0.95 \u00d7 128.4 pcf); allowable moisture 8.2% to 11.2% (9.2% \u2212 1% to 9.2% + 2%) \u2014 VMT-25-0918-P04, applied provisionally as to material source."),
        ("Report under review", "Vantree Materials Testing Field Density Report SF-26-0708, tests FD-14 through FD-17, tested 07/08/2026, issued 07/09/2026"),
        ("Record status", "Final \u2014 Rev.0, issued 07/16/2026. Closes Verification Register Item 054 with a determination of REJECTED."),
        ("Units / conventions", "U.S. survey feet (NAVD 88); density in pcf; moisture in percent by mass; moisture deviation in percentage points; area in sf; lift thickness in inches; dates MM/DD/YYYY."),
        ("Record date", "07/16/2026 (Verification Register Item 054 required by 07/20/2026)"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed(table)
    set_table_borders(table, color="BFBFBF")
    set_table_cell_margins(table, top=25, bottom=25, left=60, right=60)
    for label, value in rows:
        tr = table.add_row()
        set_row_cant_split(tr)
        c0, c1 = tr.cells
        c0.text = ""; c1.text = ""
        p0 = c0.paragraphs[0]; para_format(p0, before=0, after=0)
        r0 = p0.add_run(label); set_run(r0, size=8.5, bold=True)
        shade_cell(c0, "EDEDED")
        p1 = c1.paragraphs[0]; para_format(p1, before=0, after=0)
        r1 = p1.add_run(value); set_run(r1, size=8.5, bold=(label == "Determination"),
                                         color=(DARKRED if label == "Determination" else None))
    set_col_widths(table, [1.35, 5.4])


def build_determination_box(doc):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed(table)
    set_table_cell_margins(table, top=90, bottom=90, left=110, right=110)
    cell = table.rows[0].cells[0]
    shade_cell(cell, "FBE5E5")
    set_cell_borders(cell, color="C00000", sz="24", edges=("left",))
    set_cell_borders(cell, color="FBE5E5", sz="4", edges=("top", "bottom", "right"))
    p = cell.paragraphs[0]
    para_format(p, before=0, after=2)
    r = p.add_run("DETERMINATION:  REJECTED")
    set_run(r, size=14, bold=True, color=DARKRED)
    p = cell.add_paragraph()
    para_format(p, before=0, after=0)
    r = p.add_run("Lift 6 of the Block A slab-on-grade structural fill is not accepted as submitted. "
                  "The report uses the wrong Proctor basis and omits the mandatory moisture criterion; "
                  "on the only ASTM D1557 Method C basis on file, FD-14 and FD-17 fail the moisture criterion. "
                  "See Section 5 for the reasons and for the actions required before reconsideration.")
    set_run(r, size=9.5, color=DARK)
    set_col_widths(table, [6.75])


def build_section_1(doc):
    add_section_heading(doc, "1.  PURPOSE")

    add_para(doc, "1.1  This record closes Verification Register Item 054 and records Thelbridge\u2019s acceptance determination for Lift 6 of the Block A slab-on-grade structural fill. The fill was tested by Vantree Materials Testing, LLC on 07/08/2026 (Tests FD-14 through FD-17) and reported in Field Density Report SF-26-0708 dated 07/09/2026. The question is whether Lift 6 complies with Specification Section 31 20 00 \u2014 Earth Moving, Rev.3 (03/06/2026), Article 3.4.B, and whether the testing and reporting in the record are sufficient to support that determination.", after=5)

    add_para(doc, "1.2  The record also identifies what must be in hand before the capillary break, vapor barrier or slab-on-grade is placed on this fill, and before construction traffic is allowed on it. The Owner\u2019s written-verification directive of 07/06/2026 confirms that no permanent work proceeds until Thelbridge has issued a written verification; this record\u2019s determination is not a release for construction.", after=5)

    add_para(doc, "1.3  Scope limitation \u2014 Lift 6 only. This record addresses Lift 6 only. It does not accept Lifts 1\u20135. Those lifts are referenced in the Contractor\u2019s placement record RB-FPR-BA-2026 as covered by Vantree reports FDR-BA-01 through FDR-BA-05 (three tests per lift), but those reports are not in the record reviewed here and are not accepted by this record. Acceptance of the full 3.6-ft fill from El. 745.0 to El. 748.6 is not established by SF-26-0708 alone.", after=5)

    add_para(doc, "1.4  Determination in brief. REJECTED. The report uses the wrong laboratory reference \u2014 ASTM D698 Method A, Wexford Ridge Phase 1 standard Proctor (118.6 pcf / 12.1%) \u2014 instead of the governing ASTM D1557 Method C basis for the placed material. It omits the mandatory moisture criterion and states a density-only acceptance. On the only ASTM D1557 Method C basis on file, applied provisionally (128.4 pcf / 9.2%; limits 122.0 pcf and 8.2%\u201311.2%), FD-14 and FD-17 fail the moisture criterion. The record also does not establish that the only D1557 report on file applies to the material actually placed (the stockpile north of Block C). Section 5 states the full determination and the actions required before reconsideration.", after=5)


def build_section_2(doc):
    add_section_heading(doc, "2.  DOCUMENTS REVIEWED")

    add_para(doc, "2.1  The documents relied on in this record are listed in Table 1. Documents that are referenced in the record but were not provided to Thelbridge are listed in Section 2.2.", after=4)

    add_para(doc, "Table 1 \u2014 Documents reviewed", bold=True, size=9, before=2, after=2, keep_next=True)
    rows = [
        ("Specification Section 31 20 00 \u2014 Earth Moving", "Rev.3, issued 03/06/2026 (supersedes Rev.2, 11/14/2025)",
         "Governing acceptance criteria. Articles 1.2, 1.3, 1.4, 1.5, 1.6, 2.1, 3.2, 3.3, 3.4, 3.7 and 3.8."),
        ("Geotechnical Investigation Report, KGI-2024-0417", "Rev.2, 02/14/2025 (supersedes Rev.1, 12/12/2024)",
         "\u00a79.5 confirms ASTM D1557 modified Proctor, 95% minimum dry density and \u22121%/+2% moisture window; both density and moisture required."),
        ("Geotechnical Laboratory Index Test Data \u2014 Package A (Vantree)", "Report date 01/09/2025",
         "USCS classifications and index properties, including the SP-SM, non-plastic upper sand; supports the material-classification point in Finding 11."),
        ("Vantree Materials Testing Report VMT-25-0918-P04 \u2014 Modified Proctor, Package A Structural Fill (Larchwood Pit)", "09/18/2025; ASTM D1557-12(2021) Method C",
         "The only ASTM D1557 Method C report on file. \u03b3d,max = 128.4 pcf; wopt = 9.2%; 95% = 122.0 pcf. States it supersedes earlier Proctor results for Package A structural fill."),
        ("Vantree Materials Testing Report VMT-2024-0403-P1B \u2014 Standard Proctor, Wexford Ridge Borrow \u2014 Phase 1", "04/03/2024; ASTM D698 Method A",
         "Reviewed only to identify it as inapplicable to Package A structural fill acceptance. Not the acceptance basis."),
        ("Vantree Materials Testing Field Density Report SF-26-0708", "Tests 07/08/2026; issued 07/09/2026",
         "The report under review: Tests FD-14 through FD-17, ASTM D6938 nuclear gauge, Lift 6."),
        ("Rowan Bay Fill Placement and Grading Records \u2014 Block A Slab-on-Grade, Record No. RB-FPR-BA-2026", "Record period 06/22/2026\u201307/08/2026; signed 07/09/2026",
         "Contractor\u2019s placement log: lifts, source, Proctor reference, proof-roll, test strip, prior-lift reports."),
        ("Fill Placement and Grading Records \u2014 Block B, Record No. RB-FPR-BB-2025", "Record period 10/06/2025\u201311/02/2025",
         "Read for Proctor lineage and context only. It is another area\u2019s fill record and cannot substitute for Block A acceptance."),
        ("Thelbridge Review Comment and Verification Register \u2014 Package A", "Last updated 07/15/2026",
         "Item 054 (open); Item 012 (D1557 review, closed 09/22/2025); Item 027 (dual density/moisture criteria confirmed 03/13/2026)."),
        ("Submittal Register \u2014 Package A", "Last updated 07/13/2026",
         "Submittal 31-BR-A Rev.1 (borrow source qualification, reviewed 07/17/2025); Submittal 31-PR-A (Modified Proctor, reviewed NET 09/22/2025)."),
        ("RFI Log \u2014 Package A", "Last updated 07/13/2026",
         "RFI 014 (D1557 Method C basis); RFI 065 (frequency conflict); RFI 079 (stockpile reuse conditional on gradation retest / TPM-25-079); RFI 118 (proof-roll article); RFI 125 (moisture interpretation, open)."),
        ("Progress Meeting Minutes No. 26", "Meeting 07/09/2026; issued 07/10/2026",
         "Item 26.3.2 and Action AI-26-04 (review SF-26-0708; due 07/16/2026)."),
        ("Monthly Progress Report No. 14 \u2014 June 2026", "Issued 07/06/2026",
         "\u00a75.3 earthwork status; Item 054 open awaiting SF-26-0708."),
        ("Owner verification directive email (R. Marlbeck to A. Vance)", "07/06/2026",
         "Confirms written verification is required before permanent work on Package A."),
        ("Contractor pour-readiness notification email (S. Kendrow to A. Vance)", "07/14/2026",
         "Reviewed but not relied upon. Density-only statement; not an acceptance record."),
        ("Drawings S-101 Foundation Plan and S-201 Foundation Sections and Details", "Rev.4, 05/29/2026 (both sheets)",
         "Fill extents and foundation notes; S-201 note that compaction of subgrade conforms to Specification Section 31 20 00 Article 3.4.B."),
        ("Project Directory and Distribution List", "Rev.4, 06/30/2026",
         "Correct names, titles and distribution for this record."),
        ("Design Basis Memorandum CB-DBM-001", "Rev.2, 11/14/2025",
         "Design context only. Its reference to \u201c31 20 00 (Rev.2, current at the date of this memorandum)\u201d is outdated; Rev.3 governs acceptance."),
        ("ASTM D1557-12(2021)", "Current edition",
         "Modified Proctor; Method C is the governing laboratory reference for Package A structural fill."),
        ("ASTM D6938", "Current edition",
         "Nuclear gauge in-place density and water content; governing field density test method."),
        ("ASTM D2216", "Current edition",
         "Laboratory moisture determination; referee method where a nuclear-gauge moisture reading is disputed."),
        ("ASTM D2487", "Current edition",
         "USCS classification."),
        ("ASTM D698", "Current edition",
         "Standard Proctor; historical borrow characterization only, not the acceptance basis."),
    ]
    t1 = add_table(doc, ["Document", "Revision / date", "Role in this record"], rows,
              widths=[2.35, 1.45, 2.95], font_size=7.2, header_size=7.8,
              bold_first_col=False)
    set_table_cell_margins(t1, top=15, bottom=15, left=50, right=50)
    add_para(doc, "", size=2, after=2)

    add_subheading(doc, "2.2  Documents referenced but not in the record")
    add_para(doc, "The following documents are referenced in RB-FPR-BA-2026, SF-26-0708, the RFI Log or the Verification Register, but were not provided to Thelbridge and are not in the record reviewed for this determination:", after=3)
    missing = [
        "FDR-BA-01 through FDR-BA-05 \u2014 the Vantree field density reports for Lifts 1 through 5 (three tests per lift).",
        "Proof-roll acceptance memo TPM-26-063 dated 06/18/2026 and Vantree\u2019s witness record for the 06/18/2026 proof roll.",
        "Production test-strip report/results dated 06/19/2026 and the written authorization to proceed with general production.",
        "RFI 079 letter TPM-25-079 and the stockpile gradation retest.",
        "An ASTM D1557 Method C report for the stockpile north of Block C, unless it is proven to be the same Larchwood Pit material covered by VMT-25-0918-P04.",
        "RFI 125 response (interpretation of the moisture criteria).",
        "Gauge calibration certificate and reference standard-count record.",
        "Operator radiation-safety training and ASTM D6938 direct-transmission competency records.",
        "Source records (delivery tickets, stockpile records or equivalent) demonstrating the origin of the stockpile north of Block C.",
        "The Contractor\u2019s pre-placement submittals for the stockpile required by Article 1.5.A: source identification, gradation (sieve analysis), Atterberg limits, USCS classification, D1557 Method C report and placement/compaction plan.",
    ]
    for m in missing:
        add_bullet(doc, m, size=9.5)


def build_section_3(doc):
    add_section_heading(doc, "3.  BASIS OF REVIEW")

    # 3.1
    add_subheading(doc, "3.1  Governing specification and definitions", before=2)
    add_para(doc, "Specification Section 31 20 00 \u2014 Earth Moving, Rev.3, issued 03/06/2026, supersedes Rev.2 dated 11/14/2025 and governs this work. The provisions that control this determination are:", after=3)
    spec_items = [
        "Article 1.2.A.1 \u2014 ASTM D698 is cited for historical borrow characterization only; it is \u201cnot the acceptance basis for Package A structural fill.\u201d",
        "Article 1.2.A.2 \u2014 ASTM D1557 is the \u201cGoverning laboratory reference for Package A structural fill.\u201d",
        "Article 1.2.A.3 \u2014 ASTM D6938 is the governing field density test method.",
        "Article 1.3.A \u2014 Structural Fill is engineered soil placed and compacted beneath building foundations, mat foundations, pile caps, footings or slabs-on-grade, meeting the material, gradation and compaction requirements of the Section.",
        "Article 1.3.C \u2014 Lift is a single loose layer not exceeding the maximum specified loose lift thickness.",
        "Article 1.3.D \u2014 Test Location is a single field-density test point at which both dry density and moisture content are measured for compliance evaluation.",
        "Article 1.3.E \u2014 Placed Material is the specific soil actually placed at the test location, whose ASTM D1557 Method C maximum dry density and optimum moisture content have been established prior to placement, as required by Article 2.1.",
        "Article 1.4.A\u2013C \u2014 Testing by the Owner\u2019s independent Laboratory; nuclear-gauge operators trained and documented as competent in ASTM D6938 direct transmission; gauges calibrated and standard-count checked daily; and placed-material correspondence: the D1557 values used as acceptance denominators must be those determined on the material actually placed, with a new D1557 Method C test where the placed material differs materially from the previously characterized borrow.",
        "Article 1.5.A \u2014 Prior to structural fill placement, submit source identification for each proposed borrow (gradation, Atterberg limits, USCS classification), a D1557 Method C laboratory report for each proposed source material, and a placement and compaction plan.",
        "Article 1.5.B \u2014 During placement, submit daily field density reports per ASTM D6938 identifying test location, lift number, elevation, dry density, moisture content, the D1557 Method C maximum dry density and optimum moisture content used as denominators, percent compaction and moisture deviation from optimum.",
        "Article 1.6.A \u2014 No structural fill until the underlying subgrade has been proof-rolled in the presence of the Laboratory and accepted in writing by the Owner\u2019s Representative Engineer.",
        "Article 1.6.B \u2014 No fill placement on any lift until the preceding lift has been tested and accepted per Article 3.4.",
        "Article 2.1.A\u2013D \u2014 Material must be well-graded granular fill classified SM or SW-SM, laboratory-tested per ASTM D1557 Method C prior to placement; no more than 12% passing the No. 200 sieve and PI not exceeding 6; free of organic material, frozen soil, debris and particles greater than 3 in; and a D1557 Method C determination for each source and each material change before placement.",
        "Article 3.3.A\u2013D \u2014 Horizontal lifts not exceeding 12 in loose; moisture-condition each lift before compaction; compact throughout the full thickness of the lift; do not place fill on frozen subgrade or during precipitation that raises moisture above the upper limit.",
        "Article 3.4.A \u2014 Contractor-conducted test strip witnessed by the Laboratory and the Owner\u2019s Representative Engineer, using the production source, moisture-conditioning method, lift thickness and compaction equipment, demonstrating Article 3.4.B compliance before general production is authorized; hand-operated compaction adjacent to walls, columns and utilities in lifts not exceeding 6 in loose; each lift tested and accepted before the next is placed.",
        "Article 3.4.B \u2014 Acceptance criteria (quoted in Section 3.2 below).",
        "Article 3.4.C \u2014 Failing tests: affected area scarified, moisture-conditioned and recompacted, or removed and replaced; retested; both criteria must be satisfied on the retest; no averaging of isolated failing tests.",
        "Article 3.4.D \u2014 No test location accepted on density alone or moisture alone; both criteria must be independently satisfied against the D1557 Method C values of the material actually placed at that location.",
        "Article 3.7.A \u2014 One ASTM D6938 test per 5,000 sf per lift and not fewer than three tests per lift; one D1557 Method C determination per source and one additional for each material change.",
        "Article 3.7.B \u2014 Field density reports within 24 hours of testing, identifying the D1557 Method C maximum dry density and optimum moisture content used as denominators, measured dry density, measured moisture content, percent compaction, moisture deviation from optimum and the disposition (accept or reject) against Article 3.4.B.",
        "Article 3.7.C \u2014 Any lift not meeting Article 3.4.B, or for which the D1557 denominators do not correspond to the material actually placed, must be reworked as required by Article 3.4.C before any additional lift is placed.",
        "Article 3.8 \u2014 Protect accepted subgrade and completed structural fill from disturbance, softening by precipitation, freezing and construction traffic until covered by permanent construction; rework and retest any area disturbed or softened.",
    ]
    for item in spec_items:
        add_bullet(doc, item, size=9)

    # 3.2
    add_subheading(doc, "3.2  Acceptance criteria and limits")
    add_para(doc, "Article 3.4.B states the acceptance criteria in the Contract Documents:", after=3)
    quote = ("\u201cStructural fill shall be placed and compacted to a dry density of not less than 95% of the maximum dry density "
             "determined by ASTM D1557 Method C for the placed material, AND shall be placed at a moisture content within \u22121% to +2% "
             "of the optimum moisture content determined by the same test. Both criteria must be satisfied for each test location. "
             "Field density shall be measured per ASTM D6938 (nuclear gauge, direct-transmission mode) at a frequency of one test per 5,000 sf per lift.\u201d")
    p = doc.add_paragraph()
    para_format(p, before=0, after=4, left=0.3, first=0)
    r = p.add_run(quote)
    set_run(r, size=9, italic=True)

    add_para(doc, "Article 3.4.D reinforces the requirement: \u201cNo test location shall be accepted on the basis of density alone. No test location shall be accepted on the basis of moisture alone. Compliance requires that both the density criterion and the moisture criterion of Article 3.4.B be independently satisfied at that test location, as measured against the ASTM D1557 Method C laboratory maximum dry density and optimum moisture content of the material actually placed at that location.\u201d Article 3.4.C.3 provides that isolated failing tests may not be averaged with adjacent passing tests.", after=4)

    p = doc.add_paragraph()
    para_format(p, before=2, after=5)
    r = p.add_run("Acceptance basis applied in this record: ")
    set_run(r, size=9.5, bold=True)
    r = p.add_run("ASTM D1557 Method C on the material actually placed; minimum dry density of 95% of the D1557 maximum dry density (122.0 pcf using VMT-25-0918-P04); moisture within \u22121% to +2% of the D1557 optimum (8.2% to 11.2% using VMT-25-0918-P04); both criteria satisfied at each test location; no averaging of failing tests; and one ASTM D6938 test per 5,000 sf per lift, with not fewer than three tests per lift.")
    set_run(r, size=9.5)

    add_para(doc, "The limits produced by the only ASTM D1557 Method C report on file, VMT-25-0918-P04, are set out in Table 2. These are the limits applied in this record, provisionally as to material source (see Section 3.3).", after=4)
    cap2 = add_para(doc, "Table 2 \u2014 Acceptance limits from VMT-25-0918-P04", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Parameter", "Value", "Derivation / source"], [
        ("ASTM D1557 Method C maximum dry density, \u03b3d,max", "128.4 pcf", "VMT-25-0918-P04, Section 7 Result Summary (p. 3)"),
        ("ASTM D1557 Method C optimum moisture content, wopt", "9.2%", "VMT-25-0918-P04, Section 7 (p. 3)"),
        ("Minimum acceptable dry density (95% of \u03b3d,max)", "121.98 pcf, reported as 122.0 pcf", "0.95 \u00d7 128.4 = 121.98 pcf; VMT-25-0918-P04 p. 3 reports 95% as 122.0 pcf"),
        ("Allowable moisture range (wopt \u2212 1% to wopt + 2%)", "8.2% to 11.2%", "9.2 \u2212 1.0 = 8.2%; 9.2 + 2.0 = 11.2%"),
        ("Minimum number of tests for the 11,400-sf pad, per lift", "3 tests (one per 5,000 sf; 11,400 / 5,000 = 2.28, rounded up to 3)", "Spec 31 20 00 Article 3.7.A.1"),
    ], widths=[2.35, 1.85, 2.55], font_size=8, header_size=8.5, align_center_cols=[1])
    add_para(doc, "", size=2, after=2)

    # 3.3
    add_subheading(doc, "3.3  What in the record establishes the basis for this fill")
    add_para(doc, "The record establishes the intended ASTM D1557 Method C basis for Package A structural fill through the following chain:", after=3)
    chain = [
        "Specification Section 31 20 00 Rev.3, Article 3.4.B, requires ASTM D1557 Method C on the placed material, with the dual density and moisture criteria at each test location (Spec pp. 4\u20135).",
        "Vantree Report VMT-25-0918-P04 dated 09/18/2025 is the only ASTM D1557 Method C report on file. It reports \u03b3d,max = 128.4 pcf and wopt = 9.2% for the Larchwood Pit \u2014 Package A structural fill source and states that its values \u201cconstitute the laboratory reference values for percent-compaction determinations on Package A structural fill placed from the Larchwood Pit source\u201d and \u201csupersede[] any earlier Proctor result for structural fill on Package A\u201d (VMT-25-0918-P04 pp. 1, 3).",
        "Submittal 31-PR-A, \u201cModified Proctor Test Report \u2014 Package A Borrow,\u201d was reviewed NET on 09/22/2025 (Submittal Register row 33), and Verification Register Item 012 (Modified Proctor D1557 \u2014 Package A Structural Fill) closed on 09/22/2025 (Verification Register row 14). RFI 014\u2019s response confirms \u201cD1557 Method C per Spec 31 20 00 Article 3.4.B; laboratory Proctor result on file\u201d (RFI Log row 18).",
        "The Contractor\u2019s placement record RB-FPR-BA-2026 identifies VMT-25-0918-P04 as the \u201cGoverning Proctor reference\u201d for this fill, with \u03b3d,max = 128.4 pcf and wopt = 9.2% (Cover B24), and Notes sheet, cell B7 (Note 5) states that it is \u201cas used on the Block B mass fill record RB-FPR-BB-2025.\u201d",
    ]
    for i, item in enumerate(chain, 1):
        add_numbered(doc, i, item, size=9.5)

    add_para(doc, "The record does not, however, establish that this basis applies to the material actually placed in this fill:", before=3, after=3)
    caveat = [
        "RB-FPR-BA-2026 identifies the actual borrow source as the \u201cStockpile north of Block C \u2014 approved for reuse per RFI 079\u201d (Cover B23). Notes sheet, cell B6 (Note 4) states: \u201cStructural fill for this pad was drawn from the stockpile north of Block C, approved for reuse under RFI 079 (closed 10/10/2025). Haul was by on-site scraper and articulated truck from the stockpile face; no off-site delivery tickets apply to this work.\u201d",
        "VMT-25-0918-P04, by contrast, is for the \u201cLarchwood Pit \u2014 Package A structural fill\u201d source, described as an \u201capproved off-site borrow, Package A\u201d (p. 1). It is not a report on the stockpile north of Block C.",
        "RFI 079\u2019s response was \u201cApproved subject to gradation retest; see letter TPM-25-079\u201d (RFI Log row 23). Neither letter TPM-25-079 nor the stockpile gradation retest is in the record. No stockpile-specific ASTM D1557 Method C report is in the record.",
        "Article 1.5.A required source identification (gradation, Atterberg limits, USCS classification) and a D1557 Method C report for each proposed source before placement. The record contains these only for the Larchwood Pit source (Submittal 31-PR-A / VMT-25-0918-P04); none is present for the stockpile north of Block C.",
        "The placement record\u2019s Proctor note cross-references \u201cthe Block B mass fill record RB-FPR-BB-2025\u201d \u2014 another area\u2019s record \u2014 rather than a material-specific D1557 for this fill.",
    ]
    for item in caveat:
        add_bullet(doc, item, size=9.5)

    add_para(doc, "Accordingly, the values 128.4 pcf and 9.2% are applied in this record only provisionally, as the best available basis. They are not established for the material actually placed unless the Contractor demonstrates that the stockpile north of Block C is the same Larchwood Pit material covered by VMT-25-0918-P04, or unless a new ASTM D1557 Method C test is performed on the stockpile material. Under Articles 1.3.E, 1.4.C, 2.1.D and 3.7.C, without that basis the lift cannot be accepted.", before=2, after=4)

    add_para(doc, "Article 1.3.E also requires the D1557 maximum dry density and optimum moisture content to have been established \u201cprior to placement.\u201d A D1557 performed on the stockpile after Lift 6 was placed does not, by itself, satisfy that condition for Lift 6. It could support a re-evaluation only if the Contractor demonstrates that the stockpile material tested is representative of the material placed in Lift 6 and that no material change has occurred; otherwise, Lift 6 must be reworked or replaced and retested against a D1557 established before placement.", after=4)

    add_para(doc, "One further material point is relevant to the stockpile qualification. The Geotechnical Report classifies the site\u2019s upper sand as SP-SM (poorly-graded sand with silt), with fines on the order of 8 to 12 percent (\u00a76.2), and the Package A index test data confirm SP-SM, non-plastic classifications. Article 2.1.A permits structural fill classified SM or SW-SM. If the stockpile north of Block C is derived from the on-site upper sand, the material does not meet Article 2.1.A unless the RFI 079 gradation retest establishes otherwise; no such retest is in the record. The stockpile\u2019s classification and gradation must therefore be established as part of the material qualification.", after=4)

    # 3.4
    add_subheading(doc, "3.4  Basis not used \u2014 ASTM D698")
    add_para(doc, "SF-26-0708 reports percent compaction against ASTM D698 Method A (standard Proctor), maximum dry density 118.6 pcf, optimum moisture content 12.1%, curve of record VMT-2024-0403-P1B dated 04/03/2024 (SF-26-0708 p. 1, Section 3). That is not a permissible acceptance basis for Package A structural fill:", after=3)
    d698 = [
        "Article 1.2.A.1 of Spec 31 20 00 expressly states that ASTM D698 is \u201ccited for historical borrow characterization only; not the acceptance basis for Package A structural fill.\u201d",
        "VMT-2024-0403-P1B is an ASTM D698 Method A standard Proctor (12,375 ft-lbf/ft\u00b3) on the Wexford Ridge Borrow \u2014 Phase 1 source, a CL-ML silty clay with liquid limit 32, plastic limit 21, plasticity index 11, 68% passing the No. 200 sieve and specific gravity 2.71 (pp. 1\u20132). It is not an ASTM D1557 test, and the material does not meet Article 2.1.B (no more than 12% passing No. 200 and PI not exceeding 6).",
        "VMT-25-0918-P04 expressly states that its values supersede any earlier Proctor result for structural fill on Package A (p. 3).",
        "Even if D698 were used, it would not produce an acceptance: its 95% minimum is 112.67 pcf, so all four densities would pass, but its allowable moisture range would be 11.1% to 14.1%, and all four measured moisture contents (6.1, 9.8, 10.4 and 5.8%) are below 11.1%. The report\u2019s density-only \u201cPASS\u201d therefore cannot be supported on either basis.",
    ]
    for item in d698:
        add_bullet(doc, item, size=9.5)

    add_para(doc, "Table 3 compares the two reference bases and the resulting evaluations. The D698 values are shown only to demonstrate why the report\u2019s numbers cannot be used; they are not an alternative acceptance basis.", before=3, after=4)
    add_para(doc, "Table 3 \u2014 Comparison of the report\u2019s D698 basis with the governing D1557 basis", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Parameter", "Report basis: ASTM D698 Method A (VMT-2024-0403-P1B)", "Governing basis: ASTM D1557 Method C (VMT-25-0918-P04)"], [
        ("Maximum dry density", "118.6 pcf", "128.4 pcf"),
        ("Optimum moisture content", "12.1%", "9.2%"),
        ("95% minimum dry density", "112.67 pcf", "121.98 pcf, reported 122.0 pcf"),
        ("Allowable moisture range", "11.1% to 14.1%", "8.2% to 11.2%"),
        ("Density result at FD-14 / FD-15 / FD-16 / FD-17", "105.2% / 104.1% / 103.6% / 106.3% \u2014 all pass 95%", "97.2% / 96.2% / 95.7% / 98.2% \u2014 all pass 95%"),
        ("Moisture result at FD-14 / FD-15 / FD-16 / FD-17", "6.1% / 9.8% / 10.4% / 5.8% \u2014 all below 11.1%; all four fail", "6.1% FAIL / 9.8% PASS / 10.4% PASS / 5.8% FAIL"),
        ("Status under Spec 31 20 00", "Not the acceptance basis (Article 1.2.A.1); wrong method and wrong material", "Governing basis (Article 3.4.B); provisional as to material source (Section 3.3)"),
    ], widths=[1.7, 2.4, 2.65], font_size=8, header_size=8.5)
    add_para(doc, "", size=2, after=2)

    # 3.5
    add_subheading(doc, "3.5  Order of precedence and terminology")
    prece = [
        "The Contract Documents \u2014 current Specification Section 31 20 00 Rev.3 and the current drawings \u2014 govern over Contractor records, laboratory reports, RFI logs and emails.",
        "Later revisions govern over earlier revisions: Rev.3 over Rev.2; the 2025 D1557 report over the 2024 D698 report.",
        "Specific provisions govern over general statements: the Article 3.4.B dual criteria govern over the report\u2019s general \u201c95%\u201d statement and its density-only \u201cPASS.\u201d",
        "An RFI response does not change the Contract Documents unless incorporated by an ASI or change order. RFI 065\u2019s \u201cone test per 500 sf\u201d statement has no ASI/CO cross-reference and does not govern the frequency. RFI 118\u2019s reference to \u201cArticle 3.5\u201d for proof-rolling is a misreference; Article 3.2.B is the proof-roll requirement.",
        "Thelbridge\u2019s materials-acceptance terms are ACCEPTED and REJECTED. Thelbridge does not use \u201capproved\u201d; that word belongs to the EOR.",
    ]
    for item in prece:
        add_bullet(doc, item, size=9.5)


def finding(doc, num, title, body, size=9.5):
    p = doc.add_paragraph()
    para_format(p, before=0, after=4, left=0.3, first=-0.3)
    r = p.add_run(f"{num}.\t")
    set_run(r, size=size, bold=True)
    r = p.add_run(title + "  ")
    set_run(r, size=size, bold=True)
    r = p.add_run(body)
    set_run(r, size=size)
    return p


def build_section_4(doc):
    add_section_heading(doc, "4.  FINDINGS")

    add_para(doc, "4.1  The findings are grouped below. Each finding cites the document and page, sheet or row on which it rests. The test results are presented in Tables 5a and 5b; the testing and record-adequacy assessment is summarised in Table 7.", after=4)

    # Summary table
    add_para(doc, "Table 4 \u2014 Summary of findings", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Group", "Findings", "Outcome"], [
        ("A. Basis and material correspondence", "1\u201311", "The D1557 Method C basis is intended and traceable to VMT-25-0918-P04, but it is not established for the stockpile north of Block C; the D698 basis is inapplicable."),
        ("B. Report basis and reporting", "12\u201319", "Wrong reference method and source; percent compaction values unconservative; moisture criterion omitted; Article 3.7.B reporting incomplete."),
        ("C. Test results", "20\u201324", "Density passes 4 of 4 against the provisional D1557 basis; moisture fails 2 of 4 (FD-14 and FD-17); Lift 6 fails Article 3.4.B."),
        ("D. Testing and reporting adequacy", "25\u201330", "Field method, frequency and report timing adequate on their face; gauge and operator records missing; RFI 065 and the pour-readiness email do not support acceptance."),
        ("E. Record completeness, sequencing and protection", "31\u201338", "Proof-roll, test-strip and Lifts 1\u20135 reports are not in the record; Lift 5 rework and edge-zone lift thickness are not documented; RFI 125 is open; protection is not documented."),
    ], widths=[1.75, 0.7, 4.3], font_size=8, header_size=8.5, align_center_cols=[1])
    add_para(doc, "", size=2, after=3)

    # Group A
    add_subheading(doc, "A.  Basis and material correspondence", before=4)
    finding(doc, 1, "Governing specification.",
            "Specification Section 31 20 00 \u2014 Earth Moving, Rev.3, issued 03/06/2026, supersedes Rev.2 dated 11/14/2025 and governs this work. Article 1.2.A.1 cites ASTM D698 for historical borrow characterization only and states that it is \u201cnot the acceptance basis for Package A structural fill\u201d; Article 1.2.A.2 makes ASTM D1557 the \u201cGoverning laboratory reference for Package A structural fill\u201d; Article 1.2.A.3 makes ASTM D6938 the governing field density test method. [Spec 31 20 00 Rev.3 pp. 1, 6 (Revision History).]")
    finding(doc, 2, "Dual acceptance criteria.",
            "Article 3.4.B requires (i) a dry density of not less than 95% of the maximum dry density determined by ASTM D1557 Method C for the placed material and (ii) a moisture content within \u22121% to +2% of the optimum moisture content determined by the same test; both criteria must be satisfied for each test location. Article 3.4.D expressly prohibits acceptance on density alone or moisture alone. Article 3.4.C.3 prohibits averaging isolated failing tests. [Spec pp. 4\u20135.]")
    finding(doc, 3, "Geotechnical confirmation.",
            "Geotechnical Investigation Report KGI-2024-0417 Rev.2 (02/14/2025), \u00a79.5, confirms compaction to 95% of the ASTM D1557 modified Proctor maximum dry density with a moisture window of \u22121% to +2% of the modified Proctor optimum, and states that \u201cdensity and moisture must both be satisfied for acceptance.\u201d [Geotech Report \u00a79.5, pp. 18\u201319 (PDF pp. 19\u201320).]")
    finding(doc, 4, "Register confirmation.",
            "Verification Register Item 027 records the EOR\u2019s confirmation on 03/13/2026 that both density and moisture criteria bind independently. [Verification Register, REGISTER row 29.]")
    finding(doc, 5, "The only ASTM D1557 Method C report on file.",
            "Vantree Report VMT-25-0918-P04, dated 09/18/2025, ASTM D1557-12(2021) Method C, is the only ASTM D1557 Method C report on file. It covers the Larchwood Pit \u2014 Package A structural fill source (described as an \u201capproved off-site borrow\u201d); the material is classified SM/SW-SM, with 9.4% passing the No. 200 sieve and non-plastic fines; the maximum dry density is 128.4 pcf at an optimum moisture content of 9.2%, and 95% of maximum dry density is reported as 122.0 pcf. The report states that its values \u201cconstitute the laboratory reference values for percent-compaction determinations on Package A structural fill placed from the Larchwood Pit source\u201d and that the result \u201csupersedes any earlier Proctor result for structural fill on Package A.\u201d [VMT-25-0918-P04 pp. 1\u20134, especially pp. 1 and 3.]")
    finding(doc, 6, "Submittal review and register closure.",
            "Submittal 31-PR-A, \u201cModified Proctor Test Report \u2014 Package A Borrow,\u201d was received 09/12/2025 and reviewed NET (No Exception Taken) on 09/22/2025. Verification Register Item 012 (Modified Proctor D1557 \u2014 Package A Structural Fill) closed 09/22/2025. RFI 014\u2019s response (06/23/2025) likewise confirms \u201cD1557 Method C per Spec 31 20 00 Article 3.4.B; laboratory Proctor result on file.\u201d [Submittal Register row 33; Verification Register row 14; RFI Log row 18.] Note: the Submittal Register\u2019s received date of 09/12/2025 precedes the report date of 09/18/2025; the report date governs the report content, but the discrepancy should be corrected in the document-control record.")
    finding(doc, 7, "Contractor\u2019s stated Proctor reference.",
            "RB-FPR-BA-2026 identifies VMT-25-0918-P04 as the \u201cGoverning Proctor reference\u201d for this fill, with \u03b3d,max = 128.4 pcf and wopt = 9.2% (Cover B24), and Notes sheet, cell B7 (Note 5) states that it is \u201cas used on the Block B mass fill record RB-FPR-BB-2025.\u201d [RB-FPR-BA-2026 Cover B24; Notes sheet, cell B7 (Note 5).]")
    finding(doc, 8, "Actual source is the on-site stockpile, not the Larchwood Pit.",
            "RB-FPR-BA-2026 identifies the borrow source as \u201cStockpile north of Block C \u2014 approved for reuse per RFI 079\u201d (Cover B23), and Notes sheet, cell B6 (Note 4) states: \u201cStructural fill for this pad was drawn from the stockpile north of Block C, approved for reuse under RFI 079 (closed 10/10/2025). Haul was by on-site scraper and articulated truck from the stockpile face; no off-site delivery tickets apply to this work.\u201d VMT-25-0918-P04, by contrast, is for the \u201cLarchwood Pit \u2014 Package A structural fill\u201d off-site borrow source. [RB-FPR-BA-2026 Cover B23; Notes sheet, cell B6 (Note 4); VMT-25-0918-P04 p. 1.]")
    finding(doc, 9, "RFI 079 conditions are not in the record.",
            "RFI 079\u2019s response states: \u201cApproved subject to gradation retest; see letter TPM-25-079\u201d (RFI Log row 23). Neither letter TPM-25-079 nor the stockpile gradation retest is in the record. No ASTM D1557 Method C report for the stockpile material is in the record. [RFI Log row 23.]")
    finding(doc, 10, "The D1557 basis is not established for the placed material.",
            "Because VMT-25-0918-P04 is for the off-site Larchwood Pit and the fill was placed from the on-site stockpile north of Block C, the record does not establish that 128.4 pcf and 9.2% are the ASTM D1557 Method C values for the material actually placed at FD-14 through FD-17. Under Articles 1.3.E, 1.4.C and 2.1.D, the laboratory maximum dry density and optimum moisture content must be determined on the material actually placed, and a new ASTM D1557 Method C test is required where the placed material differs materially from the previously characterized borrow. Absent proof that the stockpile is the same Larchwood Pit material with no material change, a new ASTM D1557 Method C test is required. Article 1.3.E also requires that the D1557 values be established prior to placement; a retrospective D1557 would need a demonstrated representativeness link to the material placed in Lift 6. [Spec pp. 2\u20133; VMT-25-0918-P04 p. 1; RB-FPR-BA-2026 Cover B23\u2013B24.]")
    finding(doc, 11, "Pre-placement submittals for the stockpile are absent.",
            "Article 1.5.A requires, prior to structural fill placement: source identification for each proposed borrow including gradation (sieve analysis), Atterberg limits and USCS classification; a laboratory report of maximum dry density and optimum moisture content per ASTM D1557 Method C for each proposed source material; and a placement and compaction plan. The record contains these only for the Larchwood Pit source (Submittal 31-PR-A / VMT-25-0918-P04); none is present for the stockpile north of Block C. The same gap applies to the material-classification requirement of Article 2.1.A: the site upper sand is classified SP-SM (poorly-graded sand with silt) in the Geotechnical Report \u00a76.2 and in the index test data, which is not SM or SW-SM; if the stockpile is derived from the on-site upper sand, the material does not meet Article 2.1.A unless the RFI 079 gradation retest establishes otherwise. [Spec pp. 2\u20133; Submittal Register rows 9\u201310, 33; Geotech Report \u00a76.2, pp. 12\u201313 (PDF pp. 13\u201314); Geotech Index Test Data, INDEX TESTS.]")

    # Group B
    add_subheading(doc, "B.  Report basis and reporting")
    finding(doc, 12, "Wrong reference method and source.",
            "Section 3 of SF-26-0708 states that percent compaction is reported relative to ASTM D698 Method A (standard Proctor), maximum dry density 118.6 pcf, optimum moisture content 12.1%, curve of record Vantree Report VMT-2024-0403-P1B dated 04/03/2024. Neither the method nor the source is the governing basis for Package A structural fill. [SF-26-0708 p. 1, Section 3.]")
    finding(doc, 13, "The D698 report is inapplicable.",
            "VMT-2024-0403-P1B is an ASTM D698 Method A standard Proctor (12,375 ft-lbf/ft\u00b3) performed on the Wexford Ridge Borrow \u2014 Phase 1 source, a CL-ML silty clay with liquid limit 32, plastic limit 21, plasticity index 11, 68% passing the No. 200 sieve and specific gravity 2.71. It is not an ASTM D1557 test, and the material does not meet Article 2.1.B (no more than 12% passing the No. 200 sieve and PI not exceeding 6). [VMT-2024-0403-P1B pp. 1\u20132; Spec p. 3.]")
    finding(doc, 14, "The D1557 report supersedes earlier Proctor results.",
            "VMT-25-0918-P04 states that its values supersede \u201cany earlier Proctor result for structural fill on Package A.\u201d The 2024 D698 report cannot be used as the acceptance reference for this fill. [VMT-25-0918-P04 p. 3.]")
    finding(doc, 15, "The reported percent compaction values are unconservative and incorrect for the governing basis.",
            "SF-26-0708 reports percent compaction of 105.2, 104.1, 103.6 and 106.3% against 118.6 pcf. Against the D1557 maximum dry density of 128.4 pcf, the corresponding values are 97.2, 96.2, 95.7 and 98.2%. The report\u2019s values are not the Article 3.7.B percent compaction values and overstate the margin against the 95% criterion. [SF-26-0708 pp. 1\u20132; calculation.]")
    finding(doc, 16, "The moisture criterion is omitted.",
            "Section 4 of SF-26-0708 states only a minimum dry density requirement of 95% of the \u201creference Proctor\u201d and does not mention moisture. Section 6 states \u201cAll tests exceed the specified 95 percent of maximum dry density; PASS\u201d and \u201cThe fill placement observed and tested this date is accepted for density.\u201d The report\u2019s \u201cDensity Pass/Fail\u201d column is a density-only column; the report has no overall acceptance column. Both the omitted moisture criterion and the density-only disposition conflict with Article 3.4.B (dual criteria) and Article 3.4.D (no density-only acceptance). [SF-26-0708 pp. 1\u20132; Spec pp. 4\u20135.]")
    finding(doc, 17, "Article 3.7.B reporting is incomplete.",
            "SF-26-0708 does not identify the ASTM D1557 Method C maximum dry density and optimum moisture content used as denominators, does not report the moisture deviation from optimum, and does not state a disposition against Article 3.4.B. It therefore does not satisfy Article 3.7.B (or Article 1.5.B). [SF-26-0708 pp. 1\u20132; Spec pp. 2, 5.]")
    finding(doc, 18, "The report does not identify the placed material or its source.",
            "SF-26-0708 identifies the area of work as \u201cBlock A slab-on-grade fill\u201d and the lift as \u201cLift 6,\u201d but it does not identify the borrow source, the USCS classification, the gradation or the Atterberg limits of the placed fill. It therefore cannot be tied to the stockpile north of Block C or to any D1557 report. [SF-26-0708 p. 1.]")
    finding(doc, 19, "The report\u2019s PASS disposition is not supportable even on its own D698 basis.",
            "If the D698 values in the report were applied, the allowable moisture range would be 11.1% to 14.1% (12.1 \u2212 1 to 12.1 + 2). All four measured moisture contents \u2014 6.1, 9.8, 10.4 and 5.8% \u2014 are below 11.1%, with deviations of \u22126.0, \u22122.3, \u22121.7 and \u22126.3 percentage points. The report never applies a moisture criterion, so its PASS disposition cannot be supported on either the D698 or the D1557 basis. [SF-26-0708 pp. 1\u20132; VMT-2024-0403-P1B p. 2; calculation.]")

    # Group C
    add_subheading(doc, "C.  Test results")
    finding(doc, 20, "Results reported.",
            "The four ASTM D6938 test results reported in SF-26-0708 are: FD-14, Grid B-3, El. 748.6, dry density 124.8 pcf, moisture 6.1%; FD-15, Grid D-5, El. 748.6, dry density 123.5 pcf, moisture 9.8%; FD-16, Grid F-4, El. 748.6, dry density 122.9 pcf, moisture 10.4%; FD-17, Grid G-2, El. 748.6, dry density 126.1 pcf, moisture 5.8%. All are Lift 6. [SF-26-0708 pp. 1\u20132; Tables 5a and 5b below.]")
    finding(doc, 21, "Density results against the D1557 basis pass at all four locations.",
            "All four dry densities exceed the 95% D1557 minimum of 121.98 pcf (reported as 122.0 pcf). The computed percent compaction values are FD-14 97.2%, FD-15 96.2%, FD-16 95.7% and FD-17 98.2%. All four density results pass. [SF-26-0708 pp. 1\u20132; VMT-25-0918-P04 p. 3; calculation.]")
    finding(doc, 22, "Moisture results against the D1557 basis fail at FD-14 and FD-17.",
            "The allowable moisture range is 8.2% to 11.2% (9.2 \u2212 1 to 9.2 + 2). FD-14 at 6.1% is 3.1 percentage points below optimum and fails. FD-17 at 5.8% is 3.4 percentage points below optimum and fails. FD-15 at 9.8% (+0.6 pp) and FD-16 at 10.4% (+1.2 pp) pass. [SF-26-0708 pp. 1\u20132; VMT-25-0918-P04 p. 3; calculation.]")
    finding(doc, 23, "Lift 6 fails Article 3.4.B at two of four test locations.",
            "Because both criteria must be satisfied at each test location and isolated failing tests may not be averaged, FD-14 and FD-17 fail the lift regardless of the passing density results at all four locations and the passing moisture results at FD-15 and FD-16. Density alone is not acceptance under Article 3.4.D. [Spec pp. 4\u20135.]")
    finding(doc, 24, "Moisture conditioning was not effective across the tested area.",
            "The low moisture at FD-14 and FD-17 \u2014 3.1 and 3.4 percentage points below the D1557 optimum \u2014 shows that Lift 6 was not moisture-conditioned within the Article 3.4.B window across the tested area. That is a nonconformance with Article 3.3.B (moisture-condition each lift before compaction) and Article 3.4.B. [SF-26-0708 p. 2; Spec pp. 4\u20135.]")

    # Results tables
    add_para(doc, "Table 5a \u2014 Density results and evaluation against the governing (provisional) D1557 Method C basis", bold=True, size=9, before=6, after=2, keep_next=True)
    add_table(doc, ["Test", "Location / lift", "Elev. (ft)", "Field dry density (pcf)", "Report % compaction (D698, 118.6 pcf)", "% compaction (D1557, 128.4 pcf)", "Density result (min. 122.0 pcf)"], [
        ("FD-14", "Block A, Grid B-3 / Lift 6", "748.6", "124.8", "105.2", "97.2", "PASS"),
        ("FD-15", "Block A, Grid D-5 / Lift 6", "748.6", "123.5", "104.1", "96.2", "PASS"),
        ("FD-16", "Block A, Grid F-4 / Lift 6", "748.6", "122.9", "103.6", "95.7", "PASS"),
        ("FD-17", "Block A, Grid G-2 / Lift 6", "748.6", "126.1", "106.3", "98.2", "PASS"),
    ], widths=[0.5, 1.6, 0.5, 0.75, 1.1, 1.1, 1.2], font_size=8, header_size=7.5, align_center_cols=[0, 2, 3, 4, 5, 6],
       row_fills={0: "FBE5E5", 3: "FBE5E5"})
    add_para(doc, "D1557 Method C: \u03b3d,max = 128.4 pcf (95% = 122.0 pcf). Report values are from SF-26-0708 pp. 1\u20132; the D1557 percentages are computed in this record. Density passes at all four locations.", size=8, italic=True, after=6)

    add_para(doc, "Table 5b \u2014 Moisture results and evaluation against the governing (provisional) D1557 Method C basis", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Test", "Location / lift", "Field moisture (%)", "D1557 optimum (%)", "Moisture deviation (pp)", "Allowable range (%)", "Moisture result", "Overall"], [
        ("FD-14", "Block A, Grid B-3 / Lift 6", "6.1", "9.2", "\u22123.1", "8.2\u201311.2", "FAIL", "REJECT"),
        ("FD-15", "Block A, Grid D-5 / Lift 6", "9.8", "9.2", "+0.6", "8.2\u201311.2", "PASS", "PASS"),
        ("FD-16", "Block A, Grid F-4 / Lift 6", "10.4", "9.2", "+1.2", "8.2\u201311.2", "PASS", "PASS"),
        ("FD-17", "Block A, Grid G-2 / Lift 6", "5.8", "9.2", "\u22123.4", "8.2\u201311.2", "FAIL", "REJECT"),
    ], widths=[0.5, 1.6, 0.75, 0.7, 0.8, 0.8, 0.75, 0.85], font_size=8, header_size=7.5, align_center_cols=[0, 2, 3, 4, 5, 6, 7],
       row_fills={0: "FBE5E5", 3: "FBE5E5"})
    add_para(doc, "Both criteria must be satisfied at each test location (Article 3.4.B); density alone is not acceptance (Article 3.4.D). Two of four locations fail moisture; the lift is REJECTED.", size=8, italic=True, after=6)

    # Group D
    add_subheading(doc, "D.  Testing and reporting adequacy")
    finding(doc, 25, "Field method and equipment \u2014 adequate on the face of the report.",
            "SF-26-0708 reports ASTM D6938 direct transmission at a 6-in probe depth, 60-second counts, a Troxler Model 3440 gauge, serial number 34-047162, calibration date 02/06/2026, standard counts of 2,478 (density) and 738 (moisture), and site standardization on 07/08/2026 within manufacturer tolerance of the recorded standard counts. The report is signed by J. Rennick (field technician), reviewed by K. Halbrenn (laboratory manager) and sealed by Talia Brennard, PE (p. 2). This is consistent with Articles 1.2.A.3, 1.4.B and 3.4.B on its face. [SF-26-0708 pp. 1\u20132; Spec pp. 1\u20132, 4.]")
    finding(doc, 26, "Test frequency and distribution \u2014 adequate.",
            "Four tests over the 11,400-sf pad equal one test per 2,850 sf, which meets Article 3.7.A.1 (one ASTM D6938 test per 5,000 sf per lift, and not fewer than three tests per lift). The tested locations \u2014 Grids B-3, D-5, F-4 and G-2 \u2014 span the pad. [SF-26-0708 pp. 1\u20132; RB-FPR-BA-2026 Cover B22 and Daily Placement Log row 24; Spec p. 5.]")
    finding(doc, 27, "Report timing \u2014 adequate on its face.",
            "Testing was performed on 07/08/2026 and the report was issued 07/09/2026. On its face this is within the 24-hour reporting requirement of Article 3.7.B. [SF-26-0708 p. 1; Spec p. 5.]")
    finding(doc, 28, "RFI 065\u2019s frequency statement does not govern.",
            "RFI 065\u2019s response states \u201cOne test per 500 sf per lift, plus one at each transition \u2014 per Spec 31 20 00\u201d (RFI Log row 22). That statement conflicts with Rev.3 Articles 3.4.B and 3.7.A.1 (one test per 5,000 sf per lift, minimum three per lift). No ASI or change order accompanies the response, so it does not change the Contract Documents; the specification governs. The four tests satisfy the specification but would not satisfy a 500-sf rate (which would require 23 tests over 11,400 sf). [RFI Log row 22; Spec pp. 4\u20135.]")
    finding(doc, 29, "The Contractor\u2019s pour-readiness statement is not acceptance evidence.",
            "The 07/14/2026 pour-readiness notification states, at item (b), \u201cSlab-on-grade fill compaction report SF-26-0708 issued 07/09/2026 \u2014 all four tests exceed 95% requirement.\u201d That is a density-only statement; it does not address the moisture criterion, the wrong reference basis or the material-source issue. It is not an acceptance record. [Kendrow email 07/14/2026; Spec 3.4.B/3.4.D.]")
    finding(doc, 30, "Gauge and operator records are incomplete.",
            "The record does not contain the gauge calibration certificate, the reference standard-count record, or the operator\u2019s radiation-safety training and ASTM D6938 direct-transmission competency documentation required by Article 1.4.B. The entries in SF-26-0708 (calibration date, standard counts, site standardization) are evidence of gauge status but are not the required records. [SF-26-0708 p. 1; Spec p. 2.]")

    # Group E
    add_subheading(doc, "E.  Record completeness, sequencing and protection")
    finding(doc, 31, "Proof-roll record not in the record.",
            "RB-FPR-BA-2026 records that the subgrade was proof-rolled on 06/18/2026 with a loaded tandem-axle dump truck in the presence of Vantree Materials Testing and that written acceptance was issued by Thelbridge under memo TPM-26-063 dated 06/18/2026 (Cover A26; Notes sheet, cell B4 (Note 2)). Article 1.6.A requires proof-rolling in the presence of the Laboratory and written acceptance by the Owner\u2019s Representative Engineer before structural fill. The memo itself and Vantree\u2019s witness record are not in the record. [RB-FPR-BA-2026 Cover A26; Notes sheet, cell B4 (Note 2); Spec p. 3.]")
    finding(doc, 32, "Test-strip record not in the record.",
            "RB-FPR-BA-2026 records a production test strip on 06/19/2026 at the north end of the pad, witnessed by Vantree and Thelbridge, establishing six coverage passes of the CS56B smooth-drum roller with pneumatic follow-pass at 8-in loose lift thickness (Cover A27; Notes sheet, cell B5 (Note 3)). No test-strip report, density/moisture results or written production authorization is in the record. Article 3.4.A requires the test strip to demonstrate Article 3.4.B compliance, using the production source, moisture-conditioning method, lift thickness and equipment, before general production is authorized. [RB-FPR-BA-2026 Cover A27; Notes sheet, cell B5 (Note 3); Spec p. 4.]")
    finding(doc, 33, "Lifts 1\u20135 reports are not in the record.",
            "RB-FPR-BA-2026 references Vantree field density reports FDR-BA-01 through FDR-BA-05, three tests per lift, for Lifts 1\u20135 (Cover A31; Notes sheet, cell B8 (Note 6)), but none of those reports is in the record. Articles 1.6.B and 3.4.A require each lift to be tested and accepted before the next lift is placed. Acceptance of the full 3.6-ft fill from El. 745.0 to El. 748.6 is not established by SF-26-0708 alone. [RB-FPR-BA-2026 Cover A31; Notes sheet, cell B8 (Note 6); Spec pp. 3\u20135.]")
    finding(doc, 34, "Lift 5 moisture rework requires a passing retest.",
            "The Daily Placement Log row 23 records one rework pass covering approximately 1,500 sf near Grid E-4 for moisture correction on the dry side, with water applied and re-rolled. The retest results should be in FDR-BA-05 and must show both density and moisture passing at each retest location. [RB-FPR-BA-2026 Daily Placement Log row 23; Notes sheet, cell B10 (Note 8); Spec 3.4.C.]")
    finding(doc, 35, "Edge-zone lift thickness is not documented.",
            "The placement log records 8-in loose lifts across the full 11,400-sf pad and a Wacker DPU 6555 walk-behind plate at edges and tie-ins (Cover B29; Daily Placement Log row 24). Article 3.4.A limits hand-operated compaction adjacent to walls, columns and utilities to lifts not exceeding 6 in loose. The record does not show that edge-zone lifts were limited to 6 in. Confirm with edge-zone records before acceptance. [RB-FPR-BA-2026 Cover B29; Daily Placement Log row 24; Spec p. 4.]")
    finding(doc, 36, "RFI 125 remains open.",
            "RFI 125, opened 07/08/2026, seeks an interpretation of the moisture criteria on SF-26-0708 and remains open with response pending (RFI Log row 26). Item 054 cannot rely on an unresolved interpretation of the governing moisture criterion. [RFI Log row 26.]")
    finding(doc, 37, "Nonconforming work must be reworked before additional lift is placed.",
            "Article 3.7.C requires any lift not meeting Article 3.4.B, or any lift for which the D1557 Method C denominators used in reporting do not correspond to the material actually placed, to be reworked as required by Article 3.4.C before any additional lift is placed. The same principle bars covering Lift 6 with the capillary break or slab until Lift 6 is accepted. [Spec p. 5.]")
    finding(doc, 38, "Protection of the fill is not documented.",
            "Article 3.8 requires accepted subgrade and completed structural fill to be protected from disturbance, softening by precipitation, freezing and construction traffic until covered by permanent construction, and any disturbed or softened area to be reworked and retested. The record does not show that Lift 6 has been protected since testing; confirm before placing the capillary break or slab. [Spec p. 6.]")

    # Placement summary table
    cap6 = add_para(doc, "Table 6 \u2014 Lift-by-lift placement summary from RB-FPR-BA-2026", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Lift", "Date", "Top El. (ft)", "Loose / compacted (in)", "Area (sf)", "Tests recorded", "Field density report", "In this record?"], [
        ("1", "06/22/2026", "745.6", "8 / 7.2", "11,400", "3", "FDR-BA-01", "No"),
        ("2", "06/23/2026", "746.2", "8 / 7.2", "11,400", "3", "FDR-BA-02", "No"),
        ("3", "06/25/2026", "746.8", "8 / 7.2", "11,400", "3", "FDR-BA-03", "No"),
        ("4", "06/26/2026", "747.4", "8 / 7.2", "11,400", "3", "FDR-BA-04", "No"),
        ("5", "06/30/2026", "748.0", "8 / 7.2", "11,400", "3", "FDR-BA-05", "No"),
        ("6", "07/08/2026", "748.6", "8 / 7.2", "11,400", "4", "SF-26-0708", "Yes"),
    ], widths=[0.4, 0.9, 0.6, 0.9, 0.7, 0.75, 1.3, 1.2], font_size=8, header_size=7.5, align_center_cols=[0, 1, 2, 3, 4, 5, 6, 7])
    add_para(doc, "Source: RB-FPR-BA-2026, Daily Placement Log rows 19\u201324 and Cover B31; the Lift 6 data are from SF-26-0708. The record reviewed here covers Lift 6 only; the Lifts 1\u20135 reports are not in the record.", size=8, italic=True, after=6)

    # Adequacy matrix
    add_para(doc, "Table 7 \u2014 Testing and record-adequacy assessment", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["Element", "Requirement", "What the record shows", "Adequacy"], [
        ("Field method", "ASTM D6938 direct transmission (Art. 1.2.A.3, 3.4.B)", "Troxler 3440, s/n 34-047162, 6-in probe, 60-s counts", "Adequate on face"),
        ("Gauge calibration and standard counts", "Calibrated within interval; standard-count checked at start of each testing day (Art. 1.4.B)", "Calibration 02/06/2026; standard counts 2,478 / 738; site standardization 07/08/2026 within tolerance", "Partial \u2014 certificate and standard-count record not in the record"),
        ("Operator training and competency", "Radiation-safety training and documented ASTM D6938 direct-transmission competency (Art. 1.4.B)", "Named field technician J. Rennick; no training or competency record", "Not established"),
        ("Test frequency", "One test per 5,000 sf per lift; not fewer than three per lift (Art. 3.7.A.1)", "4 tests / 11,400 sf = 1 per 2,850 sf", "Adequate"),
        ("Test distribution", "Tests at locations representative of the lift (Art. 3.4.B)", "Grids B-3, D-5, F-4 and G-2", "Adequate"),
        ("Reference basis", "ASTM D1557 Method C on the placed material (Art. 3.4.B, 1.3.E, 1.4.C, 2.1.D)", "ASTM D698 Method A, 118.6 pcf / 12.1%, Wexford Ridge Phase 1", "Wrong basis"),
        ("D1557 denominators reported", "MDD and OMC used as denominators identified (Art. 3.7.B)", "Only D698 values reported; no D1557 denominators", "Nonconforming"),
        ("Moisture deviation reported", "Moisture deviation from optimum reported (Art. 3.7.B)", "Not reported", "Nonconforming"),
        ("Disposition against Article 3.4.B", "Accept or reject against Article 3.4.B (Art. 3.7.B)", "\u201cAccepted for density\u201d only", "Nonconforming"),
        ("Material / source identification", "Source identification and material classification (Art. 1.5.A; 2.1.A\u2013C)", "Not identified; Contractor record identifies stockpile north of Block C while the D1557 is for Larchwood Pit", "Not established"),
        ("Report timing", "Within 24 hours of testing (Art. 3.7.B)", "Tested 07/08/2026; issued 07/09/2026", "Adequate on face"),
        ("Proof-roll", "Proof-roll witnessed by Laboratory; written acceptance before fill (Art. 1.6.A, 3.2.B)", "Referenced only (memo TPM-26-063 dated 06/18/2026); memo and witness record not in the record", "Record missing"),
        ("Test strip", "Demonstrate Article 3.4.B compliance before general production (Art. 3.4.A)", "Referenced only (06/19/2026); no report, results or production authorization in the record", "Record missing"),
        ("Lifts 1\u20135", "Each lift tested and accepted before the next (Art. 1.6.B, 3.4.A)", "Referenced only (FDR-BA-01 through FDR-BA-05); none in the record", "Record missing"),
        ("RFI 125", "Moisture interpretation resolved", "Open, response pending", "Open"),
        ("Protection", "Protect fill from disturbance, softening, freezing and traffic (Art. 3.8)", "No protection record", "Not documented"),
    ], widths=[1.25, 1.55, 2.6, 1.35], font_size=7.5, header_size=8)
    add_para(doc, "", size=2, after=3)


def build_section_5(doc):
    add_section_heading(doc, "5.  CONCLUSION AND RECOMMENDATION")

    add_subheading(doc, "5.1  Determination", before=2)
    p = doc.add_paragraph()
    para_format(p, before=0, after=5)
    r = p.add_run("REJECTED \u2014 Lift 6 of the Block A slab-on-grade structural fill is not accepted as submitted.")
    set_run(r, size=11, bold=True, color=DARKRED)

    add_para(doc, "The determination rests on the following four reasons:", after=3)

    add_subheading(doc, "5.2  Reasons for the determination", before=4)
    reasons = [
        ("Wrong reference basis. ", "SF-26-0708 uses ASTM D698 Method A and the Wexford Ridge Phase 1 standard Proctor (118.6 pcf / 12.1%), not the governing ASTM D1557 Method C values for the placed material. D698 is the wrong method and the wrong material and is superseded for Package A structural fill by VMT-25-0918-P04. [Findings 12\u201314.]"),
        ("Actual moisture failures. ", "Even applying the only D1557 on file, VMT-25-0918-P04 (128.4 pcf / 9.2%; limits 122.0 pcf and 8.2\u201311.2%), FD-14 (6.1%, \u22123.1 pp) and FD-17 (5.8%, \u22123.4 pp) fail the mandatory moisture criterion. Density passes all four locations, but density alone is not acceptable under Article 3.4.D. Two of four test locations fail Article 3.4.B. [Findings 21\u201323.]"),
        ("Material basis not established. ", "The record does not establish that VMT-25-0918-P04 applies to the on-site stockpile north of Block C; the D1557 is for the off-site Larchwood Pit, and RFI 079\u2019s required gradation retest and letter TPM-25-079 are absent, as is any stockpile-specific D1557. Under Articles 1.3.E, 1.4.C, 2.1.D and 3.7.C, the basis for the material actually placed is not established. [Findings 8\u201311.]"),
        ("Reporting nonconformance. ", "SF-26-0708 does not meet Article 3.7.B: it does not identify the D1557 Method C denominators, does not report moisture deviation from optimum, and states a density-only acceptance contrary to Article 3.4.D. [Findings 16\u201318.]"),
    ]
    for title, body in reasons:
        p = doc.add_paragraph()
        para_format(p, before=0, after=4, left=0.3, first=-0.2)
        r = p.add_run("\u2022  ")
        set_run(r, size=9.5)
        r = p.add_run(title)
        set_run(r, size=9.5, bold=True)
        r = p.add_run(body)
        set_run(r, size=9.5)

    add_subheading(doc, "5.3  Testing adequacy versus record adequacy")
    add_para(doc, "The field testing itself appears to have been performed using the correct field method (ASTM D6938 direct transmission) and at adequate frequency (four tests over 11,400 sf, exceeding one per 5,000 sf and the three-test minimum), with the tested locations spanning the pad. The record is nevertheless insufficient to support acceptance because of the wrong reference basis, the actual moisture failures at two of four test locations, and the missing material, proof-roll, test-strip and prior-lift records. Testing adequacy does not remedy a wrong acceptance basis or a failed acceptance criterion.", after=4)

    add_subheading(doc, "5.4  Required actions before reconsideration")
    actions = [
        ("Rework and retest the areas represented by FD-14 (Grid B-3) and FD-17 (Grid G-2). ", "Per Article 3.4.C, scarify, moisture-condition and recompact, or remove and replace, the affected areas; retest both density and moisture; do not average with passing tests. If the dry material extends beyond those points, define the full extent by additional moisture testing and rework the full affected area."),
        ("Reissue SF-26-0708, or issue a supplemental Vantree report, using the correct ASTM D1557 Method C denominators for the placed material. ", "The report must include all Article 3.7.B data: the D1557 Method C maximum dry density and optimum moisture content used as denominators, measured dry density, measured moisture content, percent compaction, moisture deviation from optimum, and an accept/reject disposition against Article 3.4.B. It must be signed and sealed. If the Contractor disputes the nuclear-gauge moisture readings, ASTM D2216 referee testing per Article 1.2.A.4 should be performed before the report is reissued; no such dispute is currently recorded."),
        ("Establish the stockpile material basis. ", "Provide RFI 079 letter TPM-25-079 and the gradation retest, and either (a) demonstrate that the stockpile north of Block C is the same Larchwood Pit material covered by VMT-25-0918-P04, with supporting delivery or stockpile records, or (b) perform a new ASTM D1557 Method C test on the stockpile material before further acceptance. Include source identification, gradation, Atterberg limits, USCS classification and confirmation that the material meets Articles 2.1.A\u2013C. A D1557 performed after Lift 6 was placed can support re-evaluation only if the Contractor demonstrates that the tested stockpile material is representative of the material placed in Lift 6 and that no material change has occurred; otherwise, Lift 6 must be reworked or replaced and retested against a D1557 established before placement."),
        ("Review and accept Lifts 1\u20135. ", "Obtain FDR-BA-01 through FDR-BA-05 (three tests each), evaluate them against the same valid D1557 basis, and confirm that each lift was accepted before the next lift was placed. Any failing location must be reworked and retested; the Lift 5 moisture rework near Grid E-4 must be shown to have passed."),
        ("Provide the proof-roll record. ", "Memo TPM-26-063 dated 06/18/2026 and Vantree\u2019s witness record for the 06/18/2026 proof roll."),
        ("Provide the test-strip record. ", "The 06/19/2026 test-strip report/results demonstrating Article 3.4.B compliance, using the production source, moisture-conditioning method, lift thickness and equipment, and the written production authorization."),
        ("Provide gauge and operator records. ", "The gauge calibration certificate, the reference standard-count record, and the operator\u2019s radiation-safety training and ASTM D6938 direct-transmission competency documentation required by Article 1.4.B."),
        ("Close RFI 125 in writing. ", "Thelbridge Materials/QA\u2019s interpretation should confirm that the D1557 dual criteria govern and that no waiver has been granted."),
        ("Confirm edge-zone lift thickness and compaction. ", "Provide records showing that hand-operated compaction adjacent to walls, columns and utilities was performed in lifts not exceeding 6 in loose, as required by Article 3.4.A."),
        ("Protect and verify the fill. ", "No construction traffic or disturbance; confirm finished grade; rework and retest any area disturbed or softened per Article 3.8."),
        ("Issue written acceptance before construction on the fill. ", "Thelbridge must issue written acceptance of all lifts (or the accepted reworked areas) before the capillary break, vapor barrier or slab-on-grade is placed. This record\u2019s REJECTED determination is not a release."),
    ]
    for i, (title, body) in enumerate(actions, 1):
        p = doc.add_paragraph()
        para_format(p, before=0, after=4, left=0.35, first=-0.3)
        r = p.add_run(f"{i}.\t")
        set_run(r, size=9.5, bold=True)
        r = p.add_run(title)
        set_run(r, size=9.5, bold=True)
        r = p.add_run(body)
        set_run(r, size=9.5)

    add_subheading(doc, "5.5  Hold-point: what must be in hand before anything is built on this fill")
    add_para(doc, "Do not place the capillary break, vapor barrier or slab-on-grade, and do not allow construction traffic on the fill, until all of the items in Table 8 are in hand and Thelbridge has issued written acceptance. This record closes Verification Register Item 054 with a determination of REJECTED; it does not release the fill or any work on it.", after=4)

    cap8 = add_para(doc, "Table 8 \u2014 Hold-point prerequisites", bold=True, size=9, before=2, after=2, keep_next=True)
    add_table(doc, ["#", "Prerequisite", "Status in the record", "Governing requirement"], [
        ("1", "A valid ASTM D1557 Method C basis for the stockpile material: either written confirmation and supporting records that the stockpile north of Block C is the same Larchwood Pit material covered by VMT-25-0918-P04, including the RFI 079 gradation retest and letter TPM-25-079; or a new ASTM D1557 Method C report on the stockpile material with source identification, gradation, Atterberg limits, USCS classification and Article 2.1.A\u2013C compliance. A retrospective D1557 must be shown to be representative of the material placed in Lift 6 (Article 1.3.E requires the basis to be established prior to placement); otherwise Lift 6 must be reworked or replaced.", "Not in the record", "Arts. 1.3.E, 1.4.C, 1.5.A, 2.1.A\u2013D, 3.7.C; RFI 079"),
        ("2", "A corrected or reissued Lift 6 field density report using that D1557 basis, with all Article 3.7.B data and a proper accept/reject disposition, signed and sealed by Vantree.", "Not in the record", "Arts. 1.5.B, 3.7.B"),
        ("3", "Rework and passing retest records for FD-14 and FD-17 (and any additional area shown to be dry), with both density and moisture passing at each retest location; no averaging.", "Not in the record", "Art. 3.4.C"),
        ("4", "Accepted FDR-BA-01 through FDR-BA-05 for Lifts 1\u20135, including the Lift 5 moisture rework retest near Grid E-4, with evidence that each lift was accepted before the next lift was placed.", "Referenced only; not in the record", "Arts. 1.6.B, 3.4.A, 3.4.C"),
        ("5", "Proof-roll acceptance memo TPM-26-063 dated 06/18/2026 and Vantree\u2019s witness record.", "Referenced only; not in the record", "Arts. 1.6.A, 3.2.B"),
        ("6", "Test-strip report/results dated 06/19/2026 demonstrating Article 3.4.B compliance, and written production authorization.", "Referenced only; not in the record", "Art. 3.4.A"),
        ("7", "Gauge calibration certificate, reference standard-count record, and operator radiation-safety training / ASTM D6938 competency records.", "Not in the record", "Art. 1.4.B"),
        ("8", "Written closure of RFI 125 confirming that the D1557 dual criteria govern.", "Open", "Arts. 3.4.B, 3.4.D"),
        ("9", "Final grade survey/verification and protection record for the fill; any disturbed or softened area reworked and retested.", "Not in the record", "Art. 3.8"),
        ("10", "Thelbridge written acceptance of the fill \u2014 all lifts or the accepted reworked areas \u2014 before the capillary break, vapor barrier or slab-on-grade.", "Not issued; this record is REJECTED", "Owner directive 07/06/2026; Specification 31 20 00"),
    ], widths=[0.3, 3.1, 1.4, 1.95], font_size=7.5, header_size=8, align_center_cols=[0])
    add_para(doc, "", size=2, after=3)

    add_subheading(doc, "5.6  Effect of this record")
    add_para(doc, "This record closes Verification Register Item 054 with a determination of REJECTED. It is a materials-acceptance determination, not a release for construction. Lifts 1\u20135 are not accepted by this record. The capillary break, vapor barrier and slab-on-grade may not be placed, and construction traffic may not be allowed on the fill, until the requirements of Section 5.5 are satisfied and Thelbridge has issued written acceptance.", after=4)
    add_para(doc, "This determination is based on the documents listed in Table 1 and the record gaps identified in Section 2.2. If the missing documents are provided and demonstrate compliance, Thelbridge will reconsider the determination. This record does not waive any requirement of Specification Section 31 20 00 or any other Contract Document.", after=4)


def build_signature(doc):
    p = doc.add_paragraph()
    para_format(p, before=16, after=0)
    add_bottom_border(p, color="7F7F7F", sz="6", space="6")
    p.paragraph_format.keep_with_next = True

    add_para(doc, "Prepared by:", bold=True, size=10, before=10, after=2, keep_next=True)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("_________________________________________"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Karen Tarbray"); set_run(r, size=10, bold=True)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Materials / QA Reviewer"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Thelbridge Project Management Services"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=2, keep_next=True)
    r = p.add_run("Date:  07/16/2026"); set_run(r, size=10)

    add_para(doc, "Issued by:", bold=True, size=10, before=10, after=2, keep_next=True)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("_________________________________________"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Adrian Vance"); set_run(r, size=10, bold=True)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Project Engineer (Structural / Geotechnical), Owner\u2019s Representative"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=0, keep_next=True)
    r = p.add_run("Thelbridge Project Management Services \u2014 Owner\u2019s Representative"); set_run(r, size=10)
    p = doc.add_paragraph(); para_format(p, before=0, after=6, keep_next=True)
    r = p.add_run("Date:  07/16/2026"); set_run(r, size=10)

    p = doc.add_paragraph()
    para_format(p, before=6, after=0)
    r = p.add_run("This record closes Verification Register Item 054 with a determination of REJECTED. It is not a release for construction.")
    set_run(r, size=8.5, italic=True, color=MIDGREY)


def add_footer(doc):
    section = doc.sections[0]
    section.footer_distance = Inches(0.3)
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    para_format(p, before=0, after=0)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.75), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run("Thelbridge Materials Acceptance Record \u2014 Item 054")
    set_run(r, size=8, color=GREY)
    r = p.add_run("\t")
    set_run(r, size=8, color=GREY)
    r = p.add_run("Page ")
    set_run(r, size=8, color=GREY)
    add_page_number_field(p, "PAGE")
    r = p.add_run(" of ")
    set_run(r, size=8, color=GREY)
    add_page_number_field(p, "NUMPAGES")
    # Format field runs
    for run in p.runs:
        run.font.name = FONT
        run.font.size = Pt(8)
        run.font.color.rgb = GREY


def main():
    doc = Document(TEMPLATE)
    setup_styles(doc)
    clear_body(doc)
    build_header(doc)
    build_record_id(doc)
    build_determination_box(doc)
    build_section_1(doc)
    build_section_2(doc)
    build_section_3(doc)
    build_section_4(doc)
    build_section_5(doc)
    build_signature(doc)
    add_footer(doc)

    # Core properties
    cp = doc.core_properties
    cp.title = "Thelbridge Materials Acceptance Record \u2014 Item 054 \u2014 Block A Slab-on-Grade Structural Fill, Lift 6"
    cp.subject = "Acceptance determination for Vantree Field Density Report SF-26-0708 (Tests FD-14 through FD-17, 07/08/2026)"
    cp.author = "Karen Tarbray, Thelbridge Project Management Services"
    cp.category = "Materials Acceptance Record"
    cp.comments = "Verification Register Item 054. Determination: REJECTED."
    cp.keywords = "Birchwood Village; Package A; Block A; structural fill; compaction; ASTM D1557; ASTM D6938; Item 054"
    cp.last_modified_by = "Karen Tarbray, Thelbridge Project Management Services"
    cp.revision = 1

    # Tell Word to update the PAGE / NUMPAGES fields when the document opens.
    settings = doc.settings.element
    update = OxmlElement('w:updateFields')
    update.set(qn('w:val'), 'true')
    settings.append(update)

    doc.save(OUT)
    print("Saved:", OUT)
    print("Size:", os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
