# -*- coding: utf-8 -*-
import json
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TEMPLATE = '/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v2.docx'
OUT = '/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx'
R = json.load(open('/filesystem/work/calc_results.json'))

doc = Document(TEMPLATE)

# ---------- styles / helpers ----------
def set_run(run, size=10, bold=False, italic=False, color=None):
    run.font.name = 'Calibri'
    run._element.rPr.rFonts.set(qn('w:ascii'), 'Calibri')
    run._element.rPr.rFonts.set(qn('w:hAnsi'), 'Calibri')
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)

def para(text='', size=10, bold=False, italic=False, space_before=0, space_after=4,
         indent=0.0, align=None, keep_next=False, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    if indent:
        pf.left_indent = Inches(indent)
    if align:
        p.alignment = align
    pf.keep_with_next = keep_next
    if text:
        r = p.add_run(text)
        set_run(r, size=size, bold=bold, italic=italic, color=color)
    return p

def rich(parts, size=10, space_before=0, space_after=4, indent=0.0, keep_next=False):
    """parts: list of (text, dict(bold=,italic=))"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before); pf.space_after = Pt(space_after); pf.line_spacing = 1.0
    if indent: pf.left_indent = Inches(indent)
    pf.keep_with_next = keep_next
    for text, fmt in parts:
        r = p.add_run(text)
        set_run(r, size=size, bold=fmt.get('bold', False), italic=fmt.get('italic', False))
    return p

def h1(text):
    return para(text, size=10.5, bold=True, space_before=12, space_after=4, keep_next=True)

def h2(text):
    return para(text, size=10, bold=True, space_before=8, space_after=3, keep_next=True)

def h3(text):
    return para(text, size=9.5, bold=True, italic=True, space_before=6, space_after=2, keep_next=True)

def bullet(text, size=10, indent=0.28, aft=2):
    p = para('•\t' + text, size=size, space_after=aft, indent=indent)
    p.paragraph_format.first_line_indent = Inches(-0.14)
    return p

def numbered(n, text, size=10, indent=0.30, aft=2):
    p = para(f'{n}.\t' + text, size=size, space_after=aft, indent=indent)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    return p

def caption(text):
    return para(text, size=8.5, italic=True, space_before=2, space_after=6)

def _border(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), '808080')
        borders.append(el)
    tblPr.append(borders)

def _shade(cell, fill='D9E2F3'):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def _fixed_layout(t, widths):
    tbl = t._tbl
    tblPr = tbl.tblPr
    tblW = OxmlElement('w:tblW'); tblW.set(qn('w:w'), str(int(sum(widths)*1440))); tblW.set(qn('w:type'), 'dxa'); tblPr.append(tblW)
    layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed'); tblPr.append(layout)
    grid = tbl.tblGrid
    for gc in list(grid.findall(qn('w:gridCol'))):
        grid.remove(gc)
    for w in widths:
        gc = OxmlElement('w:gridCol'); gc.set(qn('w:w'), str(int(w*1440))); grid.append(gc)

def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader'); el.set(qn('w:val'), 'true')
    trPr.append(el)

def _cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:cantSplit'); el.set(qn('w:val'), 'true')
    trPr.append(el)

def table(headers, rows, widths, font=8.0, header_font=None, caption_text=None,
          first_col_bold=False, align_center_cols=None, header_fill='D9E2F3'):
    """rows: list of lists of str. widths in inches."""
    if header_font is None:
        header_font = font
    ncol = len(headers)
    t = doc.add_table(rows=1, cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _border(t)
    _fixed_layout(t, widths)
    hdr = t.rows[0]
    _repeat_header(hdr); _cant_split(hdr)
    for i, htext in enumerate(headers):
        c = hdr.cells[i]
        c.width = Inches(widths[i])
        c.text = ''
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
        r = p.add_run(htext); set_run(r, size=header_font, bold=True)
        _shade(c, header_fill)
    for row in rows:
        tr = t.add_row()
        _cant_split(tr)
        for i, val in enumerate(row):
            c = tr.cells[i]
            c.width = Inches(widths[i])
            c.text = ''
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            if align_center_cols and i in align_center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            set_run(r, size=font, bold=(first_col_bold and i == 0))
    if caption_text:
        caption(caption_text)
    else:
        para('', size=4, space_after=2)
    return t

def add_footer():
    sec = doc.sections[0]
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    def add_run(txt):
        r = p.add_run(txt); set_run(r, size=8, color='595959')
    def add_field(instr, placeholder='1'):
        fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), instr)
        r = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = placeholder
        r.append(t); fld.append(r); p._p.append(fld)
    add_run('Thelbridge — Item 048 Verification — 07/20/2026 — Page ')
    add_field(' PAGE ')
    add_run(' of ')
    add_field(' NUMPAGES ')

# ---------- document header fields ----------
def fill_field(par, value):
    # keep first (bold label) run, set the second run to tab + value
    runs = par.runs
    if len(runs) >= 2:
        runs[1].text = '\t' + value
        for r in runs[2:]:
            r.text = ''
    else:
        par.add_run('\t' + value)

paras = doc.paragraphs
fill_field(paras[3], 'Rachel Marlbeck, University Program Director — Thornbury State University, Office of Capital Programs')
fill_field(paras[4], "Adrian Vance, Project Engineer (Structural/Geotechnical) — Thelbridge Project Management Services, Owner's Representative")
fill_field(paras[5], '07/20/2026')
fill_field(paras[6], 'Item 048 — Verification of Block B Plant-Room Support of Excavation, Submittal 31-SH-B Rev.1 as supplemented by Rev.2 (Kesterline Letter KE-L-2026-0713); request for release of the 08/10/2026 excavation')

# delete everything from paragraph index 7 onward
for p in list(doc.paragraphs[7:]):
    p._element.getparent().remove(p._element)

# ---------- title line ----------
rich([('Determination: ', {'bold': True}), ('NOT VERIFIED', {'bold': True}),
      ('  ·  Register status: ', {'bold': True}), ('Open', {'bold': True}),
      ('  ·  Verification date: ', {'bold': True}), ('— (not verified)', {'bold': True}),
      ('  ·  Excavation start 08/10/2026: ', {'bold': True}), ('NOT RELEASED', {'bold': True})],
     size=10, space_before=2, space_after=8)

# =====================================================================
# 1. PURPOSE
# =====================================================================
h1('1.  PURPOSE')

para('1.1  Register item. Item 048 of the Thelbridge Review Comment and Verification Register — Package A '
     '(last updated 07/15/2026) is the geotechnical design verification of the Block B plant-room support of '
     'excavation (SOE), the delegated design under Submittal 31-SH-B. The item was raised on 07/10/2026 by '
     'R. Nimkar and was assigned to Rahul Nimkar, Geotechnical Reviewer; it is Open and due '
     '07/20/2026. A. Vance has taken the item and records the verification determination under his signature '
     'in this memorandum. The register row carries the response recorded in Section 5.5.', space_after=5)

para('1.2  Question determined. This memorandum determines two things: (a) whether the Block B plant-room '
     'shoring design on its current revision — Submittal 31-SH-B Rev.1, sealed 06/11/2026, as supplemented by '
     'the Revision 2 Engineering Supplement KE-L-2026-0713 dated 07/13/2026 and sealed by Byron A. Halvard, PE '
     '(Ohio P.E. #E-58730) — is verified against the logged groundwater and subsurface conditions of record for '
     'Package A; and (b) whether the Block B plant-room excavation scheduled to begin 08/10/2026 may be '
     'released for construction.', space_after=5)

para('1.3  Determination. NOT VERIFIED. Rev.2 does not demonstrate compliance with Geotechnical Investigation '
     'Report KGI-2024-0417 Rev.2 or with Design Basis Memorandum CB-DBM-001 Rev.2 for the governing logged '
     'conditions. Item 048 remains Open. The Block B plant-room excavation scheduled for 08/10/2026 is not '
     'released, and the Contractor may not mobilize for that excavation on the basis of Submittal 31-SH-B as '
     'currently issued.', space_after=5)

para('1.4  Scope and standing. This is a design-review verification of the temporary SOE and of its '
     'groundwater-control interface with the permanent work. It is not: an approval of permanent work; a release '
     'of Item 049 (Block B pile capacity and downdrag), Item 050 (basement mat buoyancy), Item 056 (basement '
     'seepage and waterproofing) or any of the materials items 052–055 and 057; a direction of the Contractor\'s '
     'means and methods; or a substitute for the delegated designer\'s seal. The Contractor remains responsible '
     'for means, methods, sequencing, temporary works and the adequacy of the delegated design. Thelbridge does '
     'not "approve" design work; it verifies, or does not verify, against the contract documents and the project '
     'record.', space_after=5)

para('1.5  Content. Section 2 lists the documents reviewed and their authority. Section 3 states the governing '
     'requirements, the units and conventions applied, the conflicts found and the governing value adopted for '
     'each, and the scope limits. Section 4 sets out the findings with the calculation working behind them. '
     'Section 5 states the disposition, identifies which checks can and cannot be carried forward as they stand, '
     'lists what must be produced before excavation and by whom, states the effect on the 08/10/2026 start, and '
     'gives the register response recorded under A. Vance dated 07/20/2026.', space_after=5)

# =====================================================================
# 2. DOCUMENTS REVIEWED
# =====================================================================
h1('2.  DOCUMENTS REVIEWED')

para('2.1  The documents listed in Table 2-1 were reviewed. The "status / use" column states the authority '
     'accorded to each document in this review. Documents marked superseded were read only for context and were '
     'not used as a basis.', space_after=4)

rows_docs = [
 ['Geotechnical Investigation Report, Birchwood Village Expansion Program — Package A', 'KGI-2024-0417 Rev.2, 02/14/2025 (Kelbrook Geotechnical)', 'GOVERNING geotechnical basis. Rev.1 (12/12/2024) is superseded in its entirety.'],
 ['Appendix A — Boring Logs and Groundwater Monitoring Record, Borings B-01 through B-09', 'KGI-2024-0417 Appendix A; compilation 06/30/2026; readings through 06/28/2026; 19 rounds', 'GOVERNING logged subsurface and groundwater record. B-04 and B-06 lie inside the plant-room footprint; P-04 and P-08 are the deep piezometers.'],
 ['Field Observation Report — Excavation and Groundwater', 'KGI-FO-2026-0528, 05/28/2026 (Kelbrook Geotechnical)', 'GOVERNING construction-phase observation of the Block A excavation, Block B fill and groundwater record.'],
 ['Design Basis Memorandum — Codes, Loads and Load Combinations', 'CB-DBM-001 Rev.2, 11/14/2025 (Calloway Braddock); sealed G. Nash, PE', 'GOVERNING structural design basis. §6.2 minimum FS 1.5 for sliding and base heave; §9 makes the GIR controlling for all soil parameters. Rev.1 and Rev.0 are superseded.'],
 ['Specification Section 31 20 00 — Earth Moving', 'Rev.3, 03/06/2026 (Calloway Braddock)', 'GOVERNING earthwork requirements. Art. 1.1.B.2 references Section 31 50 00; Art. 3.4.B fill compaction; Art. 3.6 settlement tolerance 1.0 in total / 0.5 in differential over 30 ft. Rev.2 is superseded.'],
 ['Submittal 31-SH-B — Support of Excavation Design Calculations, Block B Plant-Room Excavation', 'Rev.1, sealed 06/11/2026 (Kesterline Engineering); Rev.0 07/29/2025 superseded', 'DELEGATED DESIGN UNDER REVIEW. Rev.1 is the base document; the sections not superseded by Rev.2 remain in force subject to this review.'],
 ['Revision 2 Engineering Supplement, Block B Plant-Room Support of Excavation', 'Letter KE-L-2026-0713, 07/13/2026 (Kesterline Engineering); sealed B. A. Halvard, PE, Ohio P.E. #E-58730', 'CURRENT REVISION. Supersedes Rev.1 §§3.4, 4.3, 5, 6, 7, 9, 10 only. It is a letter supplement, not a numbered reissue (see Finding 4.10).'],
 ['Foundation Plan — Blocks A / B / C', 'S-101 Rev.4, 05/29/2026 (Calloway Braddock)', 'GOVERNING foundation plan. Plant-room outline between grids H–L / 3–5; plant-room subgrade El. 726.0; mat extent and 48-pile layout; note that excavation follows completion of the mat above and that the outline does not release excavation.'],
 ['Foundation Sections and Details', 'S-201 Rev.4, 05/29/2026 (Calloway Braddock)', 'GOVERNING mat, pile-cap, wall and waterstop details. Mat top El. 734.5 / underside El. 731.5 / 3.0 ft; pile-cap top El. 734.5 / underside El. 732.0; pile cutoff El. 732.5; exterior wall to El. 748.5; 16-in piles, 62 ft, tips El. 686–690, design service load 180 kips.'],
 ['Basement Floor Levels, Drainage Zones and Wall-to-Mat Joint Layout', 'S-102 Rev.2, 12/12/2025 (Calloway Braddock)', 'GOVERNING basement layout. Only wall-to-mat joints B-2, F-2 and K-5 are permitted.'],
 ['Below-Grade Waterproofing Details', 'A-501 Rev.3, 01/16/2026 (Keil & Draycott)', 'GOVERNING below-grade waterproofing. Detail 1 (positive-side bentonite membrane) at B-2 and K-5; Detail 3 (bituminous damp-proofing, non-hydrostatic) at F-2.'],
 ['Fill Placement and Grading Records — Block B', 'RB-FPR-BB-2025, 10/06/2025 – 11/02/2025 (Rowan Bay Constructors)', 'AS-BUILT record. 12 ft of engineered fill in 14 lifts, Larchwood Pit structural fill, accepted against ASTM D1557 under Spec 31 20 00 Art. 3.4.B.'],
 ['Pile Installation Records — Block B', 'RBC-BB-PIR-2025, 11/06/2025 – 11/21/2025 (Rowan Bay Constructors)', 'AS-BUILT record. 48 closed-end 16-in pipe piles, tips El. 686–690, driven from working grade El. 750.0.'],
 ['Modified Proctor — Package A Structural Fill, Larchwood Pit', 'VMT-25-0918-P04, 09/18/2025 (Vantree Materials Testing)', 'GOVERNING fill reference. γd,max = 128.4 pcf, wopt = 9.2%; 95% = 122.0 pcf dry. Total at optimum = 140.2 pcf; at 95% and optimum moisture = 133.2 pcf; at the −1% moisture bound = 132.0 pcf. The fill records report acceptance but no measured densities.'],
 ['Laboratory Consolidation Test Report — ASTM D2435', 'VMT-2025-0109-CON, 01/09/2025 (Vantree Materials Testing)', 'GOVERNING consolidation parameters. Cc = 0.28, Cr = 0.045, e0 = 0.92, σ′0 = 1,850 psf, σ′p = 1,900 psf, cv ≈ 4.4 × 10−4 cm²/s; measured total unit weight 118.3–118.5 pcf.'],
 ['Geotechnical Index Test Data', 'VMT-2024-0917-PkgA-INDEX, 01/09/2025 (Vantree Materials Testing)', 'GOVERNING design unit weights: upper sand 118 pcf, clay 120 pcf, SW-GW 130 pcf.'],
 ['Waterproofing Installation Inspection Reports — joints B-2, F-2, K-5', 'WIR-WP-001 (02/19/2026), WIR-WP-002 (03/04/2026), WIR-WP-003 (04/09/2026) (Rowan Bay Constructors / Ordvale)', 'AS-BUILT record of the installed below-grade waterproofing at the three permitted wall-to-mat joints.'],
 ['Submittal Register — Package A', 'Last updated 07/13/2026; 214 entries', 'ADMINISTRATIVE record. 31-SH-B is logged under Section 31 41 00 and remains "Under review" at Rev.1; Rev.2 is not logged. 31-DW-A Rev.1 is "NM" for Block A only.'],
 ['RFI Log — Package A', 'Last updated 07/13/2026; 126 entries', 'ADMINISTRATIVE record. RFI 048 (6 in clear from tieback wale to wall reinforcement; SK-S-013) and RFI 058 (250 psf construction surcharge) are relevant.'],
 ['Thelbridge Review Comment and Verification Register — Package A', 'Last updated 07/15/2026; Item 048', 'ADMINISTRATIVE record. Item 048 is Open and due 07/20/2026.'],
 ['Progress Meeting Minutes No. 26', 'Issued 07/10/2026', 'ADMINISTRATIVE record. Block B plant-room excavation 08/10/2026; no mobilization before Thelbridge written verification; Kesterline comments due 07/17/2026.'],
 ['Owner directive — written verification before permanent work', 'R. Marlbeck email, 07/06/2026', 'GOVERNING Owner direction. No permanent work proceeds without Thelbridge written verification; delay preferred over release of nonconforming work.'],
 ['Monthly Progress Report No. 14 — June 2026', 'Issued 07/06/2026', 'ADMINISTRATIVE record. Open-item status and the 08/10/2026 excavation dependency.'],
 ['Project Directory and Distribution List', 'Rev.4, 06/30/2026', 'ADMINISTRATIVE record. Names, titles and distribution.'],
 ['Submittal 31-DW-A — Dewatering and Groundwater Control Plan', 'Rev.1, 06/04/2025 (Rowan Bay Constructors; sealed B. A. Halvard, PE)', 'READ BUT NOT A BLOCK B BASIS. Art. 1.2 expressly limits the plan to the Block A basement and excludes Block B; Art. 4.2 provides that nothing in it may be relied on as a reduction in the confined head below El. 738.0. Its Block B "slurry cutoff wall toed El. 722.0 / no active drawdown" statement (Art. 1.2; Register Item 006) is a prior concept, not the current Rev.2 concept.'],
 ['Submittal 31-SH-B Rev.0', '07/29/2025', 'SUPERSEDED by Rev.1. Read for context only.'],
 ['GIR Rev.1; DBM Rev.0 and Rev.1; Spec 31 20 00 Rev.2', 'Various', 'SUPERSEDED. Not used.'],
]
table(['Document', 'Number / revision / date', 'Status / use in this review'], rows_docs,
      widths=[2.35, 1.75, 2.65], font=7.6, caption_text='Table 2-1 — Documents reviewed and authority accorded.')

para('2.2  Documents required but not provided. The following documents are necessary to a complete review and '
     'were not in the review file set:', space_after=3)
bullet('Section 31 50 00 — Excavation Support and Protection. This section is cited in the Submittal 31-SH-B '
       'Rev.1 transmittal ("Submitted for review under Specification Section 31 50 00") and in Rev.1 §1.1 '
       '("delegated design under Article 3.1.B of Specification Section 31 50 00"), and by Specification 31 20 00 '
       'Rev.3 Art. 1.1.B.2. It is not in the file set. The Submittal Register instead logs 31-SH-B under Section '
       '31 41 00. The design cannot be verified against an unidentified specification section; the applicable '
       'section must be confirmed and provided (Finding 4.10).')
bullet('Section 31 23 19 — Dewatering. Cited by Submittal 31-DW-A Rev.1 but not provided.')
bullet('Kesterline shoring drawings. S-101 Rev.4 refers to "shoring drawings" prepared by Kesterline; no shoring '
       'drawings were provided. The Rev.1 and Rev.2 calculations contain no dimensioned plans, sections, anchor '
       'layouts, relief-well layouts, or connection details.')
bullet('A Block B dewatering and groundwater control plan. No such plan is on the Submittal Register; 31-DW-A '
       'Rev.1 expressly excludes Block B.')

para('2.3  Text-extraction and readability check. The text layer of the GIR is incomplete and disordered at '
     '§8.2 and §9.4 (the words "base heave" are displaced from their sentences and several bullet fragments are '
     'out of order). GIR Table 6-1 and §6.3, GIR §7.1–7.2, GIR §8.2, §9.4 and §9.6, Rev.2 Tables 2 and 3 and '
     'the R2.4/R2.5 text, and the S-101 plant-room and pile geometry were therefore re-read from page images at '
     '200 dpi before the values in this memorandum were fixed. OCR of GIR PDF pages 14–19 (printed pages 13–18) '
     'confirmed the su = 900–1,100 psf range at §6.3, the design heads at §7.1–7.2, the requirement to account '
     'for perimeter shear and sheet-pile toe embedment at §8.2(1), and the differential-head requirement at '
     '§8.2(3). Page citations are to printed page numbers, not the PDF page index.', space_after=5)

# =====================================================================
# 3. BASIS OF REVIEW
# =====================================================================
h1('3.  BASIS OF REVIEW')

h2('3.1  Governing requirements and order of precedence')
para('The following order of precedence was applied. A lower-ranked document does not override a higher-ranked '
     'one; where the delegated design departs from the GIR on a soil parameter, the GIR governs (DBM §9).', space_after=3)
rows_prec = [
 ['1', 'Contract documents and specifications', 'Section 31 20 00 Rev.3; Section 31 50 00 (or 31 41 00, to be confirmed); Section 31 23 19; Section 01 33 00', 'Contract requirements, including Art. 3.4.B compaction and Art. 3.6 settlement tolerance.'],
 ['2', 'Design Basis Memorandum', 'CB-DBM-001 Rev.2 (11/14/2025)', '§6.2: resisting permanent loads at 0.9D; minimum FS 1.5 for sliding and base heave. §9: the GIR is the controlling document for all soil parameters and any conflict is resolved in favour of the GIR.'],
 ['3', 'Geotechnical Investigation Report and its Appendix A / Field Observation Report', 'KGI-2024-0417 Rev.2 (02/14/2025); Appendix A compilation 06/30/2026; KGI-FO-2026-0528 (05/28/2026)', 'Stratigraphy, groundwater, unit weights, su, consolidation parameters, base-heave and dewatering requirements (GIR §§6–9).'],
 ['4', 'Sealed delegated design', 'Submittal 31-SH-B Rev.1 (06/11/2026) as supplemented by Rev.2 (KE-L-2026-0713, 07/13/2026)', 'Rev.2 governs only the sections it expressly supersedes (Rev.1 §§3.4, 4.3, 5, 6, 7, 9, 10). The remaining Rev.1 sections remain in force subject to this review.'],
 ['5', 'As-built records', 'Fill Placement Records RB-FPR-BB-2025; Pile Installation Records RBC-BB-PIR-2025; Proctor VMT-25-0918-P04; Consolidation Test Data VMT-2025-0109-CON; Index Test Data; Sheets S-101 Rev.4, S-201 Rev.4, S-102 Rev.2 and A-501 Rev.3; Waterproofing Inspection Reports WIR-WP-001 to -003', 'As-built fill acceptance records, pile locations and tips, material properties and the geometry of the permanent work already built.'],
 ['6', 'Register and program documents', 'Submittal Register; RFI Log; Verification Register; Progress Meeting Minutes No. 26; Owner directive 07/06/2026', 'Administrative status, due dates and Owner direction. Not a technical basis for design values.'],
]
table(['Rank', 'Source', 'Document', 'Use'], rows_prec, widths=[0.45, 1.35, 2.55, 2.40], font=7.6,
      caption_text='Table 3-1 — Order of precedence applied in this review.')

para('The specific governing provisions applied are:', space_after=3)
bullet('DBM §6.2 (p.6): "A permanent load that resists overturning, sliding, uplift or flotation is taken at '
       '0.9D, with an explicit factor of safety stated; minimum 1.5 for sliding and base heave."')
bullet('DBM §9 (p.9): "The geotechnical report remains the controlling document for all soil parameters and any '
       'conflict shall be resolved in favor of the report."')
bullet('GIR §8.2 (pp.15–16): a rigorous base-heave analysis comparing total uplift on the base of the clay plug '
       'against the total resisting weight of the plug, "accounting for the plug\'s saturated unit weight, its '
       'shear strength around the perimeter, and any sheet-pile toe embedment penetrating the clay", using an '
       'appropriate factor of safety; and, at item 3: "Any temporary sheeting extending into the clay must be '
       'designed for the differential head across the sheet, which is not the same as the shallow-aquifer head '
       'across the shoring above the clay."')
bullet('GIR §9.4 (p.18): the plant-room subgrade El. 726.0 lies within the clay about 6 ft above the aquifer top '
       'El. 720.0 and the confined head El. 738.0 is about 12 ft above subgrade; the 6-ft plug is "not, on its own, '
       'sufficient to resist the uplift pressure with an adequate factor of safety"; the Contractor\'s dewatering '
       'plan and the shoring design "must together demonstrate an adequate factor of safety against base heave ... '
       'using the confined piezometric head El. 738.0 and the parameters in this report."')
bullet('GIR §9.6 (p.19): "Any activity that penetrates the clay across the plant-room footprint — including '
       'piles, pressure-relief wells, or shoring elements — must be sealed at the aquitard elevation so as not to '
       'short-circuit the aquitard." Dewatering discharge is subject to Ohio EPA NPDES permitting.')
bullet('GIR §7.1–7.2 (pp.13–14): design water table El. 742.0; confined piezometric head El. 738.0; no seasonal '
       'adjustment above El. 742.0; monitoring to continue through construction.')
bullet('Specification 31 20 00 Rev.3 Art. 3.4.B (p.4): structural fill not less than 95% of ASTM D1557 maximum '
       'dry density, at a moisture content within −1% to +2% of optimum; both criteria required at each test '
       'location.')
bullet('Specification 31 20 00 Rev.3 Art. 3.6 (p.5): total settlement 1.0 in maximum; differential settlement '
       '0.5 in maximum over 30 ft; where predicted or monitored settlements exceed these tolerances the Structural '
       'Engineer of Record is to be notified in writing and no additional load applied until a written disposition '
       'is issued.')
bullet('Submittal 31-DW-A Rev.1 Art. 1.2 (p.3) and Art. 4.2 (p.7): the plan is limited to the Block A basement '
       'and excludes Block B; any excavation approaching the confined aquifer requires a separately sealed '
       'dewatering and groundwater control analysis; nothing in the plan may be relied on as a reduction in the '
       'confined head below El. 738.0.')
bullet('S-101 Rev.4: plant-room outline between grids H–L / 3–5; subgrade El. 726.0; 24 ft excavation depth; '
       '"Excavation to be performed under a separate work package following completion of the mat above"; the '
       'extent shown is for coordination only and "does not release excavation for construction."')
bullet('S-201 Rev.4: mat top El. 734.5, underside El. 731.5, thickness 3.0 ft; pile-cap top El. 734.5, underside '
       'El. 732.0, pile cutoff El. 732.5; exterior basement wall to El. 748.5; 16-in closed-end pipe piles, 62 ft, '
       'tips El. 686–690, design service load 180 kips.')
bullet('S-102 Rev.2 and A-501 Rev.3: only joints B-2, F-2 and K-5 are permitted at the wall-to-mat interface; '
       'F-2 uses Detail 3 (bituminous damp-proofing) and B-2 / K-5 use Detail 1 (positive-side bentonite membrane).')
bullet('Owner directive of 07/06/2026: no permanent work proceeds without Thelbridge written verification; delay '
       'is preferred over release of nonconforming work.')

h2('3.2  Units, datum, scales and definitions')
rows_units = [
 ['Elevations and heads', 'U.S. Survey Feet, project datum NAVD 88; reported to 0.1 ft unless the source is more precise.'],
 ['Plan geometry', 'S-101 is at 1 in = 20 ft. S-201 is a details sheet (title block "SCALE: AS NOTED") with dimensions stated on the details at 3/4 in = 1 ft and 1-1/2 in = 1 ft; its dimensions are taken from the detail annotations, not by scaling. Dimensions are not scaled for construction (S-101 General Note 4: "Do not scale drawings"). Where a geometry is scaled from S-101 in this memorandum for a cross-check, it is expressly identified as scaled and is subject to confirmation by a dimensioned shoring plan or by S-101 dimension strings.'],
 ['Units', 'Unit weights pcf; stresses psf or ksf; line loads lb/ft; moments ft-lb/ft or kip-ft/ft; anchor loads kips; water pressure pcf × ft = psf.'],
 ['Dates', 'MM/DD/YYYY.'],
 ['Grid', 'Package A column grid B–L / 1–8, skipping I; north up on S-101.'],
 ['Design values of record', 'Design water table El. 742.0; confined piezometric head El. 738.0; top of confined aquifer El. 720.0; clay aquitard El. 738.0–720.0; basement mat underside El. 731.5 / top El. 734.5; plant-room subgrade El. 726.0.'],
 ['Disposition vocabulary', 'Thelbridge dispositions are VERIFIED / VERIFIED WITH COMMENT / NOT VERIFIED. Thelbridge does not use "approved". Register status values are Open / Closed / Closed-w-Comment. "Accepted" and "rejected" are used for submittals and materials; "EOR review/acceptance" for the Engineer of Record\'s own review.'],
 ['"Carried forward"', 'A check is "carried forward" where it may be relied on for the current revision without re-analysis. "Not carried forward" means it must be re-performed and resubmitted.'],
 ['Sign convention', 'Elevations and heads are positive upward; lateral pressures are positive inward toward the excavation; moments about the anchor or about the toe are taken as stated in each calculation.'],
]
table(['Item', 'Convention applied'], rows_units, widths=[1.35, 5.40], font=8.0,
      caption_text='Table 3-2 — Units, datum, scales and definitions.')

h2('3.3  Conflicts found and governing values adopted')
para('Table 3-3 records each material conflict between sources, both values and their sources, the governing '
     'value adopted, and the status. Where the two sources disagree, the governing value is the one used '
     'throughout Section 4; the other value is recorded but not used.', space_after=4)
rows_conf = [
 ['1', 'Undrained shear strength su of the CL clay', 'su = 1,400 psf — Rev.1 §3.2 (p.6) and Rev.2 R2.4 (p.3, "carried from Rev.1 Section 3.2")', 'su = 900–1,100 psf — GIR Rev.2 §6.3 (p.13), from field vane and UU triaxial testing', 'GIR 900–1,100 psf. DBM §9 makes the GIR controlling for all soil parameters; a conflict is resolved in favour of the report.', 'MISMATCH'],
 ['2', 'Effective-stress parameters for the clay', 'φ′ = 26°, c′ = 100 psf, Ka = 0.390 — Rev.1 §3.2 (p.6), stated to be "from GIR Section 6 and Table 6.2"', 'The GIR contains Table 6-1 only; it reports no φ′ and no c′ values for the clay (GIR §§6.2–6.4, pp.12–13). There is no Table 6.2 in the GIR.', 'No φ′/c′ basis is traceable to the GIR. Kelbrook must confirm or the analysis must revert to a total-stress (su) basis. The Rev.2 Ka = 0.390 is an input, not a verified GIR parameter.', 'MISMATCH'],
 ['3', 'Unit weight of the 12-ft fill behind the wall at Block B', '118 pcf — Rev.2 R2.3 (p.3): "118 pcf for the upper granular fill from El. 750.0 to El. 738.0", carried from Rev.1 §3.2', '≈132–133 pcf at the minimum acceptance condition — Fill Records RB-FPR-BB-2025 (12 ft, 14 lifts, Larchwood Pit, accepted at ≥95% of D1557; no measured densities reported) and Proctor VMT-25-0918-P04 (γd,max 128.4 pcf, wopt 9.2%; 95% = 122.0 pcf dry; total at 95% and optimum moisture = 133.2 pcf; at the −1% moisture bound = 132.0 pcf; total at optimum = 140.2 pcf)', 'Minimum-acceptance engineered fill ≈132 pcf (derived, not measured; denser as-placed fill would raise the load and worsen the toe, anchor and flexure results). The GIR\'s 118 pcf is the natural upper-sand value (GIR Table 6-1, p.12); GIR §6.2 states the upper sand is essentially 0 ft thick beneath Block B, and Rev.1 §3.1 itself records "Upper Sand — Absent beneath Block B".', 'MISMATCH'],
 ['4', 'Lateral earth load from the fill', 'Psoil = 11,622.8 lb/ft and Md = 124,141 ft-lb/ft — Rev.2 R2.3 Table 2 (p.3), reproducible with 118 pcf (this review: 11,622.2 and 124,124)', 'Psoil = 12,718 lb/ft and Md = 135,821 ft-lb/ft with the 132 pcf minimum-acceptance value (this review); total 20,705 lb/ft and Md = 248,973 ft-lb/ft with water', 'The 132 pcf minimum-acceptance value governs (denser fill would increase the load). Rev.2 R2.3 is arithmetically correct for 118 pcf, but 118 pcf is not the fill unit weight. The fill-based load is 9.4% higher in soil load and 4.9% higher in total driving moment.', 'MISMATCH'],
 ['5', 'Base-heave stop-work trigger', 'El. 727.0 — Rev.2 R2.7 (p.4) and Table 3', 'Minimum FS 1.5 — DBM §6.2 (p.6); at El. 727.0 the Rev.2 method gives FS = 1.48', 'DBM FS 1.5 governs. Maximum allowable head on the Rev.2 method is El. 726.92; the operating control should be El. 726.5.', 'MISMATCH'],
 ['6', 'Tieback bond stratum', 'Bond zone "seated in the deep sand and gravel stratum below El. 720.0" — Rev.1 §10.1 (p.15); Rev.2 R2.5 (p.4) adopts the same 20 psi sand/gravel bond stress', 'With a 25 ft free length and a 24 ft bond at 20° from El. 745.5, the bond zone runs from El. 736.95 to El. 728.74 — entirely within the clay aquitard El. 738.0–720.0', 'Geometry governs. The 20 psi sand/gravel bond stress is inapplicable; a clay bond stress or a longer/flatter anchor reaching the SW-GW is required.', 'MISMATCH'],
 ['7', 'Sheet-pile toe elevation', 'El. 722.0, within the clay — Rev.1 §1.3 and §9.3; 31-DW-A Rev.1 Art. 1.2', 'El. 719.5, 0.5 ft into the SW-GW aquifer — Rev.2 R2.4 (p.3)', 'Rev.2 governs the current revision (it supersedes Rev.1 §6 and amends Rev.1 §13.1 item 3), but the 0.5 ft penetration through the base of the aquitard into the aquifer requires a sealed detail compliant with GIR §9.6.', 'SUPERSEDED / CONDITIONAL'],
 ['8', 'Block B groundwater strategy', 'Slurry cutoff wall keyed 4 ft into the clay, toe El. 722.0, no interior drawdown — 31-DW-A Rev.1 Art. 1.2 (p.3) and Register Item 006 (07/10/2025)', 'Sheet-pile wall toe El. 719.5 plus four 8-in relief wells with active drawdown to El. 726.5 — Rev.2 R2.1 and R2.4', 'Neither can be relied on as a completed Block B dewatering plan. 31-DW-A expressly excludes Block B; Rev.2 describes a shoring concept, not a verified dewatering design. A separately sealed Block B dewatering/groundwater control plan is required.', 'UNRESOLVED'],
 ['9', 'Adjacent structures / zone of influence', '"No adjacent structures fall within this zone" (1.5H = 36 ft) — Rev.1 §12.3 (p.18); "the nearest permanent structure is the Blocks A/B basement mat, whose exterior face is beyond the 1H:1V influence line" — Rev.1 §4.4 (p.7)', 'The plant room lies within the continuous Blocks A/B basement mat and immediately adjacent to the 48-pile group. Scaled from S-101 Rev.4, the nearest pile row is about 1 ft from the north pit edge and the pit east edge is about 3 ft from the mat edge.', 'S-101 / S-201 as-built geometry governs. The "no adjacent structures" premise is false; movement and vibration monitoring of the permanent work is required.', 'MISMATCH'],
 ['10', 'Design water table (shallow)', 'El. 742.0 — GIR §7.1 (p.13); DBM §3 (p.2); Rev.2 R2.1', 'Readings El. 741.6–742.4 across 19 rounds — Appendix A Table 4-1 (pp.13–14); GIR Table 7-1 (p.14)', 'El. 742.0 design value per GIR and DBM. Sensitivity check at El. 742.4 shows no adverse change to the base-heave control (the controlled head is independent of the initial shallow head).', 'OK'],
 ['11', 'Confined piezometric head', 'El. 738.0 — GIR §7.2 (p.13); DBM §3 (p.2); Rev.2 R2.1', 'Readings El. 737.7–738.3 across 19 rounds — Appendix A Table 4-1 (pp.13–14)', 'El. 738.0 design value; sensitivity at El. 738.3 gives FS = 0.57 if pumping is lost (versus 0.58 at El. 738.0).', 'OK'],
 ['12', 'Clay total unit weight', '120 pcf — GIR Table 6-1 (p.12); DBM §9 (p.9); Rev.2 R2.2', '118.3–118.5 pcf measured — VMT-2025-0109-CON (B-06 U3 and B-08 U2)', '120 pcf design value per GIR. Using 118.4 pcf, base-heave FS at El. 726.5 is 1.58 (still ≥1.5) and at El. 727.0 is 1.46; maximum allowable head 726.83.', 'OK (minor)'],
 ['13', 'Applicable specification section', 'Section 31 50 00 — Rev.1 transmittal and §1.1; Spec 31 20 00 Rev.3 Art. 1.1.B.2', 'Section 31 41 00 — Submittal Register, entry 31-SH-B', 'The contract specification must be confirmed and provided. The design cannot be fully verified against an unidentified section; both 31 50 00 and 31 41 00 must be obtained or confirmed by the Contract Administrator.', 'UNRESOLVED'],
 ['14', 'Plant-room plan dimensions', 'Approximately 68 ft × 44 ft, perimeter 224 ft — Rev.1 §1.1 (p.3)', 'Outline between grids H–L / 3–5 on S-101 Rev.4; scaled at 1 in = 20 ft this is about 80 ft × 77 ft, perimeter about 314 ft (grid-to-grid 85.7 ft × 75.3 ft)', 'The dimensioned shoring plan and the S-101 dimension string must resolve the discrepancy. It is material: at 6 ft anchor spacing, 224 ft requires 37 anchors while 314 ft requires 52.', 'MISMATCH'],
 ['15', 'Plant-room excavation geometry and sequence', 'Open-cut from working grade El. 750.0, exposed height H = 24.0 ft, tieback row El. 745.5 — Rev.2 R2.1/R2.3', 'Excavation "following completion of the mat above"; mat top El. 734.5, underside El. 731.5; exterior basement wall cast to El. 748.5 — S-101 Rev.4 and S-201 Rev.4', 'S-101 / S-201 as-built geometry governs. The design has not been based on the actual construction condition; the retained height from the mat top to subgrade is about 8.5 ft, not 24 ft, and the sheet line and anchors must negotiate the existing mat, pile caps and wall.', 'MISMATCH'],
]
table(['#', 'Subject', 'Value / source A', 'Value / source B', 'Governing value and basis', 'Status'], rows_conf,
      widths=[0.25, 0.80, 1.55, 1.55, 1.95, 0.65], font=7.0,
      caption_text='Table 3-3 — Conflicts, governing values and status.')

h2('3.4  Scope exclusions and limits')
para('The following limits apply to this verification:', space_after=3)
bullet('Item 048 covers only the Block B plant-room temporary SOE design on its current revision (Rev.1 as '
       'supplemented by Rev.2). It does not close Item 049 (Block B pile capacity and downdrag), Item 050 '
       '(basement mat buoyancy), Item 056 (basement seepage and waterproofing), or Items 052–055 and 057.')
bullet('This memorandum does not verify permanent structural design or permanent waterproofing. It identifies '
       'the interfaces and requires EOR and AOR review of them.')
bullet('This memorandum does not direct the Contractor\'s means and methods. It requires submittals, calculations, '
       'seals, installations, tests and monitoring, and states who must produce them.')
bullet('Submittal 31-DW-A Rev.1 is not used as the Block B dewatering basis; it expressly excludes Block B.')
bullet('CB-GEO-004 (Item 049) uses su,avg = 1,820 psf "from KGI-2024-0417 Rev.2 consolidated-undrained series" '
       '(CB-GEO-004 CAPACITY CALCULATION sheet). That value does not agree with the GIR §6.3 range of 900–1,100 psf '
       'and is not imported into this shoring review. It is a matter for Item 049.')
bullet('Rev.1 §8, §§3.2 and 3.3, and §13 are not carried forward (see Finding 4.8).')
bullet('No site visit was made for this review. The review relies on the project record listed in Section 2; no '
       'independent subsurface investigation, pumping test, or material testing was performed.')

h2('3.5  Review method')
para('The review method was: (a) document review of the full record listed in Section 2, with the hierarchy in '
     'Table 3-1; (b) independent recalculation, from first principles, of every numerical check in Rev.2 and of '
     'every Rev.1 section that Rev.2 leaves in force; (c) reproduction of the Rev.2 published results with the '
     'Rev.2 inputs before re-running them with the governing inputs, so that any difference is attributable to '
     'the input and not to the calculation method; (d) comparison of the design groundwater model against the '
     '19-round monitoring record and the Field Observation Report; (e) comparison of the design geometry against '
     'the as-built geometry on S-101 / S-201 and the fill and pile records; and (f) a permanent-work impact '
     'assessment using the GIR consolidation parameters and the Specification 31 20 00 Art. 3.6 settlement '
     'tolerances.', space_after=4)
para('The calculations were performed in a script; the values quoted in Section 4 are the script outputs, rounded '
     'for presentation. Where a value is reproduced from Rev.2 it is identified as such and both the Rev.2 value '
     'and the reproduced value are given. The R2.3 lateral load and the R2.6 bending moment were reproduced with '
     'the Rev.2 inputs before the governing-input re-run; the reproduction agrees with Rev.2 to within 0.1% and '
     'about 2% respectively (see Findings 4.3 and 4.6).', space_after=4)

h2('3.6  Document control and submittal status')
para('Rev.2 is a five-page letter supplement (KE-L-2026-0713) with a supersession statement and a professional '
     'engineer seal. It is not a numbered reissue of Submittal 31-SH-B. The Submittal Register (last updated '
     '07/13/2026) still records 31-SH-B as "Under review" at Rev.1; Rev.2 is not logged. There are no shoring '
     'drawings, no dimensioned plans, no anchor schedule, no relief-well layout and no revision block for Rev.2. '
     'A formal sealed resubmittal (Rev.3, or a sealed reissue of Rev.2 with a complete revision block and '
     'supersession statement) must be made through the submittal process before verification can be completed.', space_after=4)
para('The Submittal Register logs 31-SH-B under Section 31 41 00, while Rev.1 and Specification 31 20 00 refer to '
     'Section 31 50 00. Section 31 50 00 is not in the review file set. This must be resolved by the Contract '
     'Administrator before the design can be verified against the contract requirements.', space_after=5)

# =====================================================================
# 4. FINDINGS
# =====================================================================
h1('4.  FINDINGS')

para('Each finding below states what was checked, the working, the result and the disposition. Page and sheet '
     'citations are to the printed page number or to the sheet number. Calculations are in the units stated in '
     'Section 3.2.', space_after=4)

# ----------------------------------------------------------------
h2('4.1  Groundwater and stratigraphy — consistent with the logged record; carried forward')
para('4.1.1  Design model. Rev.2 R2.1 (pp.1–2) adopts: design phreatic water table El. 742.0; confining clay '
     'aquitard El. 738.0 to El. 720.0 (18.0 ft); confined aquifer top El. 720.0; initial piezometric head El. 738.0 '
     '(18.0 ft of artesian head above the aquifer top); plant-room subgrade El. 726.0 with a 6.0-ft clay plug '
     'remaining. These are the GIR values (GIR Table 6-1, p.12; §7.1–7.2, pp.13–14) and the DBM values (DBM §3, '
     'pp.2–3).', space_after=4)
para('4.1.2  Logged record. Borings B-04 and B-06 lie inside the plant-room footprint (GIR Table 4-1, p.10; '
     'Appendix A pp.7 and 9). B-04 records ground El. 738.2, top of clay ≈El. 738.0, clay to El. 720.0, SW-GW '
     'below, and an artesian rise on penetration of the SW-GW to El. 738.2. B-06 records ground El. 738.1, top of '
     'clay ≈El. 738.0, clay to El. 720.0, SW-GW below, and an artesian rise to El. 738.0. The 19-round '
     'monitoring record from 11/22/2024 to 06/28/2026 (Appendix A Table 4-1, pp.13–14) gives shallow standpipe '
     'readings of El. 741.6–742.4 and deep piezometer readings of El. 737.7–738.3, with no trend attributable to '
     'fill placement, pile driving or basement excavation. The Field Observation Report KGI-FO-2026-0528 '
     '(§§3–5, pp.3–5) independently confirms both regimes and records no seepage at the top of the clay.', space_after=4)
para('4.1.3  Result. The R2.1 groundwater model and the stratigraphy are consistent with the logged record. The '
     'design values El. 742.0 (shallow) and El. 738.0 (confined) are representative. The sensitivity values are '
     'El. 742.4 and El. 738.3. The stratigraphic column is correct: the 12 ft from El. 750.0 to El. 738.0 beneath '
     'Block B is engineered fill, and the natural upper sand is absent beneath Block B (GIR §6.2, p.12: "essentially '
     '0 ft beneath the low-lying Block B footprint"; Rev.1 §3.1, p.6: "Upper Sand — Absent beneath Block B").', space_after=4)
para('4.1.4  Correction to R2.1/R2.3. Rev.2 R2.3 describes the 12 ft as "upper granular fill" at 118 pcf "carried '
     'from Submittal 31-SH-B Rev.1". That is wrong. The 118 pcf is the GIR design unit weight for the natural '
     'upper sand (GIR Table 6-1, p.12), not for the engineered fill placed at Block B between 10/06/2025 and '
     '11/02/2025. The fill was accepted at not less than 95% of a D1557 maximum dry density of 128.4 pcf at an '
     'optimum moisture content of 9.2% (Proctor VMT-25-0918-P04, pp.1–3; Fill Records RB-FPR-BB-2025, Cover and '
     'Notes sheets; Spec 31 20 00 Rev.3 Art. 3.4.B). The Proctor total unit weight at optimum is 128.4 × 1.092 = '
     '140.2 pcf. The minimum acceptance dry density is 95% × 128.4 = 122.0 pcf; at the optimum moisture content '
     'this corresponds to 122.0 × 1.092 = 133.2 pcf, and at the lower moisture bound (−1% of optimum, i.e. 8.2%) '
     'it corresponds to 122.0 × 1.082 = 132.0 pcf. The fill records report acceptance but contain no measured '
     'density values. This review therefore uses 132 pcf as the minimum acceptance total unit weight — a derived '
     'value, not an as-placed measurement. Because a lower fill unit weight reduces the lateral load and '
     'increases the passive resistance, 132 pcf is slightly unconservative for the toe, anchor and flexure '
     'checks: denser as-placed fill would make those failures worse, not better. The consequences are '
     'quantified in Findings 4.3, 4.4 and 4.6.', space_after=4)
para('4.1.5  Disposition. The groundwater characterization and stratigraphic model can be carried forward as the '
     'basis for the design. The unit weight assigned to the fill cannot (Finding 4.3).', space_after=5)

# ----------------------------------------------------------------
h2('4.2  Base heave, R2.2 — arithmetic correct at the controlled head; stop-work trigger is not')
para('4.2.1  Method and working. Rev.2 R2.2 (p.3) compares the factored weight of the 6.0-ft clay plug with the '
     'confined-aquifer uplift at the controlled head El. 726.5:', space_after=3)
bullet('Plug thickness D = 726.0 − 720.0 = 6.0 ft.')
bullet('Unfactored plug weight W = 6.0 ft × 120 pcf = 720 psf. Factored per DBM §6.2: 0.9W = 648 psf.')
bullet('Uplift at El. 726.5: u = (726.5 − 720.0) ft × 62.4 pcf = 6.5 × 62.4 = 405.6 psf.')
bullet('FS = 0.9W / u = 648 / 405.6 = 1.598 → 1.60 ≥ 1.50. Arithmetic confirmed.')
bullet('At the stated stop-work trigger El. 727.0: u = 7.0 × 62.4 = 436.8 psf; FS = 648 / 436.8 = 1.484 → 1.48 < 1.50. NOT ACCEPTABLE.')
bullet('Maximum head consistent with FS = 1.5 on the same method: h_max = 720.0 + 648 / (1.5 × 62.4) = 720.0 + 6.923 = El. 726.92.')
bullet('At the initial (unpumped) head El. 738.0: u = 18.0 × 62.4 = 1,123.2 psf; FS = 648 / 1,123.2 = 0.577 → 0.58. At the highest logged head El. 738.3: FS = 0.57. The plug is unstable without the relief-well system.')
bullet('Sensitivity using the measured clay total unit weight 118.4 pcf (VMT-2025-0109-CON): W = 710.4 psf; 0.9W = 639.4 psf; FS at El. 726.5 = 1.58; at El. 727.0 = 1.46; maximum head = El. 726.83.')
table(['Head at base of plug (El.)', 'Uplift u (psf)', 'FS (γclay = 120 pcf)', 'FS (γclay = 118.4 pcf)', 'Acceptance (DBM §6.2, FS ≥ 1.50)'],
      [['738.0 (initial)', '1,123.2', '0.58', '0.57', 'Fail — pumping essential'],
       ['727.0 (Rev.2 trigger)', '436.8', '1.48', '1.46', 'Fail'],
       ['726.92 (maximum at FS 1.50)', '431.9', '1.50', '1.48', 'Limit — do not exceed'],
       ['726.5 (Rev.2 control)', '405.6', '1.60', '1.58', 'Pass'],
       ['720.0 (aquifer top)', '0.0', '—', '—', '—']],
      widths=[1.55, 0.95, 1.05, 1.10, 2.10], font=8.0,
      caption_text='Table 4-1 — Base-heave factor of safety against controlled head. At El. 726.92, u = 6.92 × 62.4 = 431.9 psf and FS = 648/431.9 = 1.50; at El. 726.5, u = 405.6 psf.')
para('4.2.2  Findings. (a) The R2.2 arithmetic is correct at the controlled head El. 726.5. (b) The stop-work '
     'trigger at El. 727.0 is inconsistent with the design\'s own check: it permits a head that produces FS 1.48, '
     'below the DBM §6.2 minimum. The trigger must be set at or below El. 726.9; this review recommends El. 726.5, '
     'which is also the relief-well operating control in R2.1, so that the trigger is not above the control it is '
     'meant to protect. (c) The plug is unstable without pumping (FS 0.58 at the initial head), so the relief-well '
     'system is safety-critical: standby pumps, standby power, automatic alarms and a response procedure are '
     'required, not merely a 72-hour pre-excavation confirmation. (d) GIR §8.2(1) requires the base-heave '
     'analysis to account for the plug\'s shear strength around the perimeter and any sheet-pile toe embedment '
     'penetrating the clay. R2.2 uses plug weight only. That is conservative, but if Kesterline intends to rely on '
     'perimeter shear or toe embedment to justify a higher trigger, it must present that analysis; it has not.', space_after=4)
para('4.2.3  Disposition. The base-heave check can be carried forward only with the stop-work trigger corrected to '
     'El. 726.9 or lower (recommended El. 726.5) and with the relief-well system proven to hold that head under '
     'the sealed Block B dewatering plan. The check as issued (with the El. 727.0 trigger) cannot be carried '
     'forward.', space_after=5)

# ----------------------------------------------------------------
h2('4.3  Lateral loading, R2.3 — arithmetically correct but based on the wrong fill unit weight; effective-stress parameters not traceable')
para('4.3.1  Reproduction with the Rev.2 inputs. The layered effective-stress active pressure was recomputed with '
     'the Rev.2 inputs: 12 ft of fill at 118 pcf from El. 750.0 to 738.0, Ka = 0.307; 12 ft of clay at 120 pcf '
     'from El. 738.0 to 726.0, Ka = 0.390; water table El. 742.0; 250 psf surcharge. The results reproduce Rev.2 '
     'R2.3 Table 2 (p.3) closely:', space_after=3)
table(['Quantity', 'Rev.2 R2.3 (p.3)', 'This review, 118 pcf', 'Difference'],
      [['Layered soil + surcharge load, Psoil', '11,622.8 lb/ft', '11,622.2 lb/ft', '−0.005%'],
       ['Soil moment about El. 745.5', '124,141 ft-lb/ft', '124,124 ft-lb/ft', '−0.01%'],
       ['Hydrostatic load El. 742.0–726.0, Pw', '7,987.2 lb/ft', '7,987.2 lb/ft', '0'],
       ['Water moment about El. 745.5', '113,152 ft-lb/ft', '113,152 ft-lb/ft', '0'],
       ['Total horizontal driving load', '19,610 lb/ft', '19,609 lb/ft', '−0.005%'],
       ['Total driving moment, MD', '237,293 ft-lb/ft', '237,275 ft-lb/ft', '−0.008%'],
       ['Total vertical overburden σv0 at El. 726.0', '3,106 psf', '250 + 12×118 + 12×120 = 3,106 psf', '0']],
      widths=[2.30, 1.35, 2.10, 1.00], font=8.0,
      caption_text='Table 4-2 — Reproduction of Rev.2 R2.3 with the Rev.2 inputs. The arithmetic of R2.3 is correct.')
para('4.3.2  The fill unit weight is not 118 pcf. As established in Finding 4.1.4, the 12 ft behind the wall is '
     'engineered fill placed at 95% or more of a 128.4 pcf D1557 maximum dry density and at 9.2% optimum moisture, '
     'giving a total unit weight of 133.2 pcf at 95% compaction and optimum moisture (132.0 pcf at the lower '
     'moisture bound). Rerunning the same layered calculation with 132 pcf — the minimum acceptance value, not a '
     'measured as-placed density — gives:', space_after=3)
table(['Quantity', 'Rev.2 R2.3 (118 pcf)', 'Governing (132 pcf)', 'Change'],
      [['Layered soil + surcharge load, Psoil', '11,622.8 lb/ft', '12,718 lb/ft', '+9.4%'],
       ['Soil moment about El. 745.5', '124,141 ft-lb/ft', '135,821 ft-lb/ft', '+9.4%'],
       ['Hydrostatic load, Pw', '7,987.2 lb/ft', '7,987.2 lb/ft', '0'],
       ['Total horizontal driving load', '19,610 lb/ft', '20,705 lb/ft', '+5.6%'],
       ['Total driving moment, MD', '237,293 ft-lb/ft', '248,973 ft-lb/ft', '+4.9%'],
       ['Total vertical overburden σv0 at El. 726.0', '3,106 psf', '250 + 12×132 + 12×120 = 3,274 psf', '+5.4%']],
      widths=[2.30, 1.45, 2.10, 0.90], font=8.0,
      caption_text='Table 4-3 — R2.3 re-run with the 132 pcf minimum-acceptance fill unit weight. The higher σv0 also reduces the passive resistance in R2.4 (Finding 4.4).')
para('4.3.3  Effective-stress parameters are not traceable. Rev.1 §3.2 (p.6) presents φ′ = 32°, c′ = 0 for the '
     'engineered fill (Ka = 0.307) and φ′ = 26°, c′ = 100 psf for the clay (Ka = 0.390), stating that these are '
     '"adopted from the Geotechnical Report (R-1), Section 6 and Table 6.2". The GIR contains Table 6-1 only and '
     'reports no φ′ or c′ values for either stratum (GIR §§6.2–6.4, pp.12–13). There is no Table 6.2 in the GIR. '
     'The Ka values are therefore inputs of unknown provenance, and the "drained" clay analysis with c′ = 100 psf '
     'is not supported. The GIR does give su = 900–1,100 psf for the clay (GIR §6.3, p.13). Either Kelbrook must '
     'confirm the effective-stress parameters in writing or the lateral analysis must be re-run on a total-stress '
     '(su) basis. This is in addition to the fill unit-weight error.', space_after=4)
para('4.3.4  Rev.1 §5.3 blended-profile check (context only). Rev.1 §5.3 (pp.8–9) computed a layered '
     'earth-pressure component of 1,114 psf at subgrade against its blended 950 psf. The blended value is 14.7% '
     'below the layered value, which is within the 15% tolerance Rev.1 adopted; this review therefore does not '
     'treat the §5.3 comparison as an error. Rev.1 §5 is superseded by R2.3 in any event.', space_after=4)
para('4.3.5  Disposition. R2.3 cannot be carried forward as written. It must be re-run with one consistent '
     '132 pcf minimum-acceptance unit weight and a documented geotechnical basis for φ′/c′; if effective-stress '
     'parameters cannot be supported, the analysis must use the GIR su in a total-stress analysis. The governing '
     'lateral load for the remaining checks is 20,705 lb/ft with MD = 248,973 ft-lb/ft, not 19,610 lb/ft with '
     'MD = 237,293 ft-lb/ft.', space_after=5)

# ----------------------------------------------------------------
h2('4.4  Sheet-pile toe embedment, R2.4 — fails on every GIR-based strength and on the 132 pcf minimum-acceptance fill')
para('4.4.1  Method. Rev.2 R2.4 (p.3) uses the total-stress net passive pressure pn = 4su − σv0 over an '
     'embedment D = 6.5 ft below subgrade (tip El. 719.5), with the passive force acting at mid-embedment '
     'El. 722.75 and a moment arm of 22.75 ft about the anchor at El. 745.5. The rotational toe factor of safety '
     'is FStoe = MR / MD against MD = 237,293 ft-lb/ft, with FStoe ≥ 1.50 required. The method is accepted for '
     'this review; the inputs are not.', space_after=4)
para('4.4.2  Case table. Table 4-4 reruns the R2.4 calculation for the Rev.2 combination, the GIR su range, and '
     'the 132 pcf minimum-acceptance fill. Cases 7–11 use D = 6.0 ft, i.e. they exclude the bottom 0.5 ft of toe which lies in the '
     'SW-GW and cannot be credited with clay su; cases 9–11 also vary σv0 with depth below subgrade (σv0 increases '
     'by 120 psf per foot of clay), which reduces pn with depth and is the physically correct distribution.', space_after=4)
rows_toe = [
 ['1', 'Rev.2 as stated (uniform)', '1,400', '118', '3,106', '2,494', '16,211', '368,800', '237,275', '1.55', 'Pass — Rev.2 only'],
 ['2', 'GIR high (uniform)', '1,100', '118', '3,106', '1,294', '8,411', '191,350', '237,275', '0.81', 'Fail'],
 ['3', 'GIR low (uniform)', '900', '118', '3,106', '494', '3,211', '73,050', '237,275', '0.31', 'Fail'],
 ['4', 'Fill at 132 pcf (min. acceptance), su 1,400, D = 6.5 (uniform)', '1,400', '132', '3,274', '2,326', '15,119', '343,957', '248,973', '1.38', 'Fail'],
 ['5', 'Fill at 132 pcf (min. acceptance), GIR high, D = 6.5 (uniform)', '1,100', '132', '3,274', '1,126', '7,319', '166,507', '248,973', '0.67', 'Fail'],
 ['6', 'Fill at 132 pcf (min. acceptance), GIR low, D = 6.5 (uniform)', '900', '132', '3,274', '326', '2,119', '48,207', '248,973', '0.19', 'Fail'],
 ['7', 'Fill at 132 pcf (min. acceptance), su 1,400, D = 6.0 (uniform)', '1,400', '132', '3,274', '2,326', '13,956', '314,010', '248,973', '1.26', 'Fail'],
 ['8', 'Fill at 132 pcf (min. acceptance), GIR high, D = 6.0 (uniform)', '1,100', '132', '3,274', '1,126', '6,756', '152,010', '248,973', '0.61', 'Fail'],
 ['9', 'Fill at 132 pcf (min. acceptance), su 1,400, D = 6.0, σv varying', '1,400', '132', '3,274', 'varies', '11,796', '263,250', '248,973', '1.06', 'Fail'],
 ['10', 'Fill at 132 pcf (min. acceptance), GIR high, D = 6.0, σv varying', '1,100', '132', '3,274', 'varies', '4,596', '101,250', '248,973', '0.41', 'Fail'],
 ['11', 'Fill at 132 pcf (min. acceptance), GIR low, D = 6.0, σv varying', '900', '132', '3,274', 'varies', '443', '9,036', '248,973', '0.04', 'Fail'],
]
table(['#', 'Description', 'su (psf)', 'γfill (pcf)', 'σv0 at El. 726 (psf)', 'pn (psf)', 'Pp (lb/ft)', 'MR (ft-lb/ft)', 'MD (ft-lb/ft)', 'FStoe', 'Result'],
      rows_toe, widths=[0.38, 1.50, 0.44, 0.42, 0.50, 0.47, 0.55, 0.62, 0.62, 0.48, 0.62], font=6.9,
      caption_text='Table 4-4 — R2.4 toe-embedment re-run. The only passing combination is the exact Rev.2 combination (case 1). Every GIR-based su value fails, and the 132 pcf minimum-acceptance fill fails even with su = 1,400 psf.')
para('4.4.3  Findings. (a) The only case that passes is the exact Rev.2 combination: su = 1,400 psf, 118 pcf and '
     'D = 6.5 ft, giving FS 1.55. (b) On the GIR su range of 900–1,100 psf the factor of safety is 0.31–0.81 at '
     '118 pcf and 0.19–0.67 at the 132 pcf minimum-acceptance fill — all far below 1.50. (c) Even with su = 1,400 psf, the '
     '132 pcf minimum-acceptance fill unit weight gives FS 1.38 (D = 6.5), 1.26 (D = 6.0, uniform) or 1.06 (D = 6.0, σv varying) — '
     'all below 1.50. (d) The bottom 0.5 ft of the toe lies in the SW-GW aquifer (El. 720.0–719.5) and cannot be '
     'credited with undrained clay su; the effective clay embedment is 6.0 ft, not 6.5 ft. (e) Using a constant '
     'σv0 at subgrade over the full embedment overstates the passive resistance at depth; the depth-varying cases '
     'are the correct distribution. (f) The R2.4 check omits the differential water pressure on the sheet below '
     'subgrade required by GIR §8.2(3); that omission is quantified in Finding 4.6 and would take even case 1 '
     'below FS 1.0.', space_after=4)
para('4.4.4  Disposition. R2.4 cannot be carried forward. A revised toe embedment, a heavier sheet section, a '
     'different support system, or a combination of these is required, together with a base-heave and '
     'differential-head analysis that uses the GIR su and the 132 pcf minimum-acceptance fill density. Because case 1 is the only '
     'passing combination and it depends on an su that the GIR does not support, the design has no margin on the '
     'governing geotechnical parameter.', space_after=5)

# ----------------------------------------------------------------
h2('4.5  Tieback ground anchors, R2.5 — bond zone is in the clay, not the sand and gravel; capacity and clearance are not demonstrated')
para('4.5.1  Geometry. Rev.2 R2.5 (pp.3–4) adopts a single row of anchors at waler elevation El. 745.5, inclined '
     '20° below horizontal, at 6 ft centres, with a 25 ft free length and a 24 ft bond length (49 ft total). The '
     'geometry is:', space_after=3)
bullet('Bond zone start: El. 745.5 − 25 sin 20° = 745.5 − 8.55 = El. 736.95.')
bullet('Bond zone end: El. 745.5 − 49 sin 20° = 745.5 − 16.76 = El. 728.74.')
bullet('Clay aquitard: El. 738.0 to El. 720.0. The entire 24-ft bond zone lies in the clay; the bottom of the bond '
       'is still 8.74 ft above the top of the SW-GW aquifer at El. 720.0.')
bullet('To reach El. 720.0 at 20°, the total anchor length would have to be (745.5 − 720.0) / sin 20° = 74.6 ft, '
       'with a bond length of about 49.6 ft — more than double the 24 ft provided.')
bullet('Alternatively, with a 49-ft total length, the inclination needed to reach El. 720.0 is '
       'sin⁻¹(25.5 / 49) = 31.4°, not 20°.')
bullet('Horizontal projection of the 49-ft anchor: 49 cos 20° = 46.0 ft; the free length projects 23.5 ft.')
para('4.5.2  Bond capacity. Rev.2 adopts a 20 psi pressure-grouted bond stress "adopted in Rev.1 Section 10.4 '
     '(FHWA-IF-99-015, Table 4)" — a value for dense sand and gravel. In the clay actually intersected, that '
     'value is inapplicable. Using the same 6-in nominal drill hole and 24-ft bond:', space_after=3)
table(['Bond stress assumed', 'Basis', 'Qult = π·dh·Lb·τbond', 'Applicability'],
      [['20 psi', 'FHWA-IF-99-015 Table 4, dense sand and gravel (Rev.1 §10.4)', '108.6 kips', 'Not applicable — bond is in clay'],
       ['10 psi', 'Pressure-grouted anchor in stiff clay (typical upper bound)', '54.3 kips', 'Applicable only if proven by Kelbrook and a pull-out test'],
       ['5 psi', 'Pressure-grouted anchor in stiff clay (typical lower bound)', '27.1 kips', 'Applicable only if proven']],
      widths=[0.95, 2.30, 1.30, 2.20], font=8.0,
      caption_text='Table 4-5a — Bond capacity of the 24-ft bond at 6-in diameter for the three bond stresses.')
para('4.5.3  Demand. Rev.2 computes the anchor reaction by crediting Pp/1.5 against the 19,610 lb/ft driving load: '
     'Th = 19,610 − 16,211/1.5 = 8,803 lb/ft; Tdesign = (8,803 × 6.0) / cos 20° = 56.2 kips. That demand depends '
     'entirely on the invalid Pp = 16,211 lb/ft (Finding 4.4). Recomputing the anchor demand with the corrected '
     'passive resistance and the 132 pcf minimum-acceptance fill load gives the following:', space_after=3)
rows_anchor = [
 ['Rev.2 as stated (su 1,400, 118 pcf, D 6.5)', '56.2', '1.93', '0.97', '0.48', '75'],
 ['GIR high su 1,100, 118 pcf, D 6.5', '89.4', '1.21', '0.61', '0.30', '119'],
 ['GIR low su 900, 118 pcf, D 6.5', '111.5', '0.97', '0.49', '0.24', '148'],
 ['Fill at 132 pcf (min. acceptance), su 1,400, D 6.5', '67.8', '1.60', '0.80', '0.40', '90'],
 ['Fill at 132 pcf (min. acceptance), GIR high su 1,100, D 6.5', '101.0', '1.07', '0.54', '0.27', '134'],
 ['Fill at 132 pcf (min. acceptance), su 1,400, D 6.0, σv varying', '82.0', '1.32', '0.66', '0.33', '109'],
 ['Fill at 132 pcf (min. acceptance), GIR high su 1,100, D 6.0, σv varying', '112.6', '0.96', '0.48', '0.24', '150'],
 ['Fill at 132 pcf (min. acceptance), GIR low su 900, D 6.0, σv varying', '130.3', '0.83', '0.42', '0.21', '173'],
]
table(['Case', 'Tdesign (kips)', 'FS at 20 psi', 'FS at 10 psi', 'FS at 5 psi', 'Proof 1.33×Tdesign (kips)'],
      rows_anchor, widths=[2.25, 0.85, 0.85, 0.85, 0.80, 1.10], font=8.0,
      caption_text='Table 4-5b — Anchor demand and bond factor of safety. Even the inapplicable 20 psi stress gives FS < 1.0 in several cases; at the applicable clay stresses the anchor is not adequate in any corrected case.')
para('4.5.4  Findings. (a) The 20 psi bond stress is inapplicable — the bond zone is in clay. (b) At clay bond '
     'stresses of 5–10 psi the 24-ft bond gives a factor of safety of 0.21–0.80 against the corrected demand; the '
     'anchor bond is not adequate. (c) The corrected design load rises from 56.2 kips to between 67.8 and 130.3 '
     'kips depending on the case. The 4 × 0.6-in Grade 270 strand has a design strength of 140 kips '
     '(0.6 × 234 kips GUTS); at the upper end the ratio is only 1.07 and the 1.33× proof test (173 kips) exceeds '
     'the 140-kip design strength. (d) Extending the anchors to reach the SW-GW would require a 74.6-ft total '
     'length with a 49.6-ft bond; at 6-in diameter and 20 psi that bond would give about 224 kips, which would be '
     'adequate in bond but would make the clearance problem in (e) worse and would penetrate the aquitard at a '
     'shallow angle without a seal detail. (e) Clearance: the anchor\'s 46.0-ft horizontal projection runs from '
     'the pit edge across the 48-pile group on the north side. On S-101 Rev.4 the nearest pile row is about 1 ft '
     'from the north pit edge (scaled), and the pile spacing is about 15.6 ft × 17.8 ft against an anchor spacing '
     'of 6 ft, so the minimum horizontal clearance to a pile centre is at most 3 ft and direct intersections are '
     'likely. On the east and south sides the pit outline is at or near the mat perimeter (about 3 ft from the '
     'east mat edge and about 1 ft beyond the south edge, scaled), so the anchors would cross the already-cast '
     'exterior basement wall (top El. 748.5) and its waterproofing. No clearance drawing or EOR acceptance is '
     'provided. RFI 048 requires 6 in clear from the tieback wale to wall reinforcement (SK-S-013); that is a '
     'minimum wale clearance, not a pile/mat/wall clearance design.', space_after=4)
para('4.5.5  Disposition. R2.5 cannot be carried forward. The anchor system must be redesigned either to develop '
     'a clay bond supported by Kelbrook and by a pull-out test, or to extend into the SW-GW with a sealed '
     'aquitard penetration; in either case the layout must be shown by drawing to clear the 48 existing piles, the '
     'pile caps, the mat, the exterior basement wall and the waterproofing. Anchor loads, tendon size, bearing '
     'plates and wale connections must be re-checked for the corrected demand.', space_after=5)

# ----------------------------------------------------------------
h2('4.6  Sheet-pile flexure (R2.6), global stability (Rev.1 §8) and differential head (GIR §8.2(3)) — none can be carried forward')
h3('(a) Sheet-pile flexure, R2.6')
para('4.6.1  Reproduction. R2.6 (p.4) reports Mmax = 62.4 kip-ft/ft at El. 733.1 and FS = 121/62.4 = 1.94 for the '
     'PZ-35 Grade 50 section (Mallow = 30 ksi × 48.5 in³/ft / 12 = 121.25 kip-ft/ft). Recomputing the wall moment '
     'from the R2.3 pressure distribution and the R2.5 anchor reaction of 8,803 lb/ft gives Mmax = 63.8 kip-ft/ft '
     'at El. 733.1 — within about 2% of the Rev.2 value, which validates the model. The small difference is '
     'consistent with rounding in the Rev.2 hand calculation.', space_after=3)
para('4.6.2  Re-run with the governing inputs. The moment is controlled by the anchor reaction, which rises when '
     'the passive resistance falls. Table 4-6 gives the re-run:', space_after=3)
rows_flex = [
 ['Rev.2 as stated (su 1,400, 118 pcf, D 6.5)', '62.4 (Rev.2) / 63.8 (this review)', '1.94 (Rev.2) / 1.90', 'Rev.2 only — not the governing case'],
 ['GIR high su 1,100, 118 pcf, D 6.5', '138.4', '0.88', 'Fail — below yield-level allowable'],
 ['Fill at 132 pcf (min. acceptance), su 1,400, D 6.5', '83.4', '1.45', 'Fail (FS < 1.50)'],
 ['Fill at 132 pcf (min. acceptance), GIR high su 1,100, D 6.5', '161.8', '0.75', 'Fail'],
 ['Fill at 132 pcf (min. acceptance), su 1,400, D 6.0, σv varying', '114.6', '1.06', 'Fail'],
 ['Fill at 132 pcf (min. acceptance), GIR high su 1,100, D 6.0, σv varying', '193.2', '0.63', 'Fail'],
]
table(['Case', 'Mmax (kip-ft/ft)', 'FSflex = 121.25 / Mmax', 'Result'], rows_flex,
      widths=[2.55, 1.55, 1.30, 1.35], font=8.0,
      caption_text='Table 4-6 — R2.6 flexure re-run. The PZ-35 section is adequate only on the exact Rev.2 combination (case 1); it is not adequate on any corrected case.')
para('4.6.3  Findings. (a) The R2.6 arithmetic is reproducible with the Rev.2 inputs. (b) The bending moment is '
     '138.4 kip-ft/ft at the GIR high su with 118 pcf and 161.8–193.2 kip-ft/ft at the GIR su with the 132 pcf '
     'minimum-acceptance fill; with su = 1,400 psf and the 132 pcf fill it is 83.4–114.6 kip-ft/ft. Against an '
     'allowable of 121.25 kip-ft/ft the section is overstressed (FS < 1.0) in the GIR-based cases and below FS 1.50 '
     'in every corrected case. (c) Rev.2 Table 1 (p.1) labels the section "Sheet-Pile Structural Bending & Shear '
     'Design", but Rev.1 §9 is the toe-embedment check and Rev.1 §11 is the sheet-pile structural section check; '
     'R2.6 checks bending only. No shear check is presented. (d) R2.6 depends on the same invalid Pp as R2.5: the '
     'anchor reaction of 8.8 kips/ft is derived from Pp = 16,211 lb/ft. (e) The PZ-35 section may yet prove '
     'adequate on a correct analysis, but its adequacy is not demonstrated by R2.6.', space_after=4)
h3('(b) Global stability, Rev.1 §8')
para('4.6.4  Rev.1 §8 (pp.13–14) reports FS_overturning = M_r / M_o = 365,799 / 177,576 = 2.06, based on '
     'P_A = 17,844 lb/ft and a design passive resistance of 2,490 lb/ft, with the toe at El. 722.0. Rev.2 Table 1 '
     'states that Rev.1 §8 "remains in force without modification". That cannot be correct:', space_after=3)
bullet('The driving load has changed from 17,844 lb/ft to 19,610 lb/ft (Rev.2 R2.3) or 20,705 lb/ft (132 pcf '
       'fill) — an increase of 9.9% or 16.0%.')
bullet('The driving moment about the toe has changed from 177,576 ft-lb/ft (Rev.1, about El. 722.0, no water) to '
       '272,569 ft-lb/ft at 118 pcf or 289,360 ft-lb/ft at 132 pcf (this review, about El. 719.5, including the '
       'hydrostatic load) — an increase of 53% or 63%.')
bullet('The toe has moved from El. 722.0 to El. 719.5, changing every moment arm.')
bullet('The passive resistance has changed from 2,490 lb/ft (Rev.1 §6, drained clay with c′ = 100 psf) to the '
       'R2.4 value of 16,211 lb/ft unfactored (10,807 lb/ft allowable) — and on the GIR su the allowable passive '
       'resistance is 2,141–5,607 lb/ft, below the Rev.1 value in the low case.')
bullet('Rev.1 §8 itself records a "wall-free" sliding FS of 0.28 (3,740 / 13,392), confirming that the tieback is '
       'essential to stability. A global check that depends on a tieback whose bond is not established (Finding '
       '4.5) cannot be carried forward.')
para('4.6.5  Result. Rev.1 §8 is based on superseded loads, a superseded toe elevation and a superseded passive '
     'basis. Rev.2 provides no replacement global stability check. The check must be re-run. It cannot "remain in '
     'force without modification".', space_after=4)
h3('(c) Differential head across the sheeting, GIR §8.2(3)')
para('4.6.6  Requirement. GIR §8.2 item 3 (p.16) requires that "any temporary sheeting extending into the clay '
     'must be designed for the differential head across the sheet, which is not the same as the shallow-aquifer '
     'head across the shoring above the clay." Rev.2 provides no such check. R2.3 carries only the shallow '
     'phreatic head from El. 742.0 to El. 726.0 (Pw = 7,987 lb/ft).', space_after=3)
para('4.6.7  Indicative calculation. The confined head outside the sheet is El. 738.0; the pit side is drained to '
     'El. 726.0 (R2.1). Over the clay embedment from El. 726.0 to the toe at El. 719.5, the outside water pressure '
     'ranges from u = (738.0 − 726.0) × 62.4 = 748.8 psf to u = (738.0 − 719.5) × 62.4 = 1,154.4 psf. The '
     'resultant is F = 0.5 × (748.8 + 1,154.4) × 6.5 = 6,185 lb/ft, acting 3.48 ft below subgrade (El. 722.52), '
     'with a moment arm of 22.98 ft about the anchor and a driving moment of 142,146 ft-lb/ft. Adding this to '
     'R2.4\'s MD = 237,275 ft-lb/ft gives 379,421 ft-lb/ft, against the Rev.2 resisting moment of 368,800 ft-lb/ft '
     '— FStoe = 368,800 / 379,421 = 0.97, below 1.50 and below 1.0. On the GIR high su the FS is 0.50. Even if only '
     'half the differential head is assumed to act over the embedment, the Rev.2 FS is 1.20. The calculation is '
     'indicative because a rigorous seepage analysis would distribute the head loss through the clay and around '
     'the toe; that analysis is exactly what GIR §8.2(3) requires and what Rev.2 omits.', space_after=4)
para('4.6.8  Interlock seals. Rev.2 R2.4 states that "the sheet interlocks are sealed over the aquitard interval '
     'in accordance with Geotechnical Report Section 9.6". No seal detail, material, installation procedure or '
     'test is provided. A sheet-pile interlock is not a reliable aquitard seal, and GIR §9.6 requires any activity '
     'that penetrates the clay — expressly including shoring elements — to be sealed at the aquitard elevation. '
     'This is an unsubstantiated assertion.', space_after=4)
para('4.6.9  Disposition. R2.6, Rev.1 §8 and the GIR §8.2(3) differential-head check cannot be carried forward. '
     'A revised sealed design must re-run the flexure and shear, the global stability and the differential-head / '
     'seepage checks with the governing loads and resistances, and must provide a sealed interlock detail with '
     'installation procedure and verification test.', space_after=5)

# ----------------------------------------------------------------
h2('4.7  Wall deflection and monitoring, R2.7 — cannot be carried forward')
para('4.7.1  Deflection. R2.7 (p.4) predicts a maximum lateral wall deflection of 1.3 in at El. 738.0 and compares '
     'it with H/200 = 288/200 = 1.44 in. The criterion is accepted; the result is not. The 1.3 in is computed by '
     'the Rev.1 §12.1 beam-on-elastic-foundation method using the same superseded lateral load and the same invalid '
     'passive resistance as R2.3–R2.6. With the governing load (20,705 lb/ft) and the corrected passive resistance, '
     'the deflection will be larger. No re-run is presented. A 1.3 in wall deflection is also not a small movement '
     'when the wall is within a few feet of an existing mat, pile group and basement wall (Finding 4.9).', space_after=4)
para('4.7.2  Stop-work trigger. The R2.7 piezometer trigger at El. 727.0 is inconsistent with the base-heave '
     'criterion (Finding 4.2): it permits FS 1.48. It must be set at or below El. 726.9, and this review recommends '
     'El. 726.5 to match the relief-well control.', space_after=4)
para('4.7.3  Adjacent-structure premise. Rev.1 §12.3 (p.18) states that behind-wall settlement decreases to zero '
     'at about 1.5H = 36 ft "— no adjacent structures fall within this zone." Rev.1 §4.4 (p.7) states that "the '
     'nearest permanent structure is the Blocks A/B basement mat, whose exterior face is beyond the 1H:1V '
     'influence line from the wall." Both statements are contradicted by S-101 Rev.4: the plant room is inside the '
     'continuous Blocks A/B basement mat, the 48-pile group is immediately north of the pit (nearest pile row about '
     '1 ft from the pit edge, scaled), and the mat perimeter and exterior basement wall are only a few feet from '
     'the east and south edges. The "no adjacent structures" premise is false.', space_after=4)
para('4.7.4  Monitoring. Rev.1 §13.2 (p.19) provides a generic monitoring table (optical targets, inclinometers, '
     'piezometers, anchor load cells, visual inspection) with action levels of 0.75 in / 1.20 in / 1.44 in. It '
     'contains no monitoring of the existing mat, pile caps, exterior basement wall or waterproofing, no vibration '
     'monitoring, no baseline reading programme, and no action levels tied to the permanent-work settlement '
     'tolerances of Specification 31 20 00 Art. 3.6.', space_after=4)
para('4.7.5  Disposition. R2.7 cannot be carried forward. A revised deflection analysis and a movement and '
     'vibration monitoring plan with baselines and action levels for the permanent work are required.', space_after=5)

# ----------------------------------------------------------------
h2('4.8  Remaining Rev.1 sections — what can and cannot remain')
para('Rev.2 Table 1 (p.1) states that Rev.1 §§1, 2, 3.1–3.3, 4.1, 4.2, 8, 11.3, 11.4, 12 and 13 "remain in force '
     'without modification". Table 4-7 assesses each of those sections. "Can remain" means the section may be '
     'carried into a revised submittal without substantive change; "cannot remain" means it must be revised.', space_after=4)
rows_rev1 = [
 ['§1 — Design basis and geometry', 'Remains', 'Partly', 'Scope, codes and general basis are acceptable (§1.4 codes are current). But §1.1 states a 68 ft × 44 ft plan (see Table 3-3 item 14, S-101 outline is about 80 ft × 77 ft), and §1.3 states a toe at El. 722.0, which Rev.2 R2.4 supersedes with El. 719.5. The geometry must be re-based on S-101/S-201 and on the actual construction condition (Table 3-3 item 15).'],
 ['§2 — Reference documents', 'Remains', 'Yes, with correction', 'The reference list may remain, but it must cite Section 31 50 00 (or the confirmed section), the current GIR Rev.2 and DBM Rev.2, and the actual as-built records. Rev.1 §3.2 cites a non-existent "Table 6.2" in the GIR.'],
 ['§3.1 — Stratigraphy', 'Remains', 'Yes', 'The stratigraphy is correct, including "Upper Sand — Absent beneath Block B". It must add that the 12 ft from El. 750.0 to El. 738.0 is engineered fill, not upper sand.'],
 ['§3.2 — Soil design parameters', 'Remains', 'No', 'su = 1,400 psf is not supported by the GIR (900–1,100 psf); φ′ = 32°/26° and c′ = 100 psf are not traceable to the GIR and the cited Table 6.2 does not exist; the fill unit weight of 118 pcf is the natural upper-sand value, not the minimum-acceptance engineered fill (≈132 pcf).'],
 ['§3.3 — Blended profile', 'Remains', 'No', 'Derived from §3.2; must be revised with the corrected parameters.'],
 ['§4.1 and §4.2 — Surcharge and lateral pressure from surcharge', 'Remains', 'Yes', 'The 250 psf construction surcharge is confirmed by RFI 058 (09/03/2025, answered 09/10/2025: "250 psf construction surcharge per Note 3, Sheet G-101; no revision"). The heavy-equipment exclusion within 10 ft of the wall must be enforced in the site logistics plan.'],
 ['§8 — Global overturning and sliding stability', 'Remains', 'No', 'Based on P_A = 17,844 lb/ft, Pp = 2,490 lb/ft and a toe at El. 722.0, all superseded; the driving moment about the toe increases by 53–63% under the current loads. No replacement check is provided (Finding 4.6).'],
 ['§11.3 — Driveability', 'Remains', 'No', 'Rev.1 specifies a 28-ft PZ-35 sheet as a single mill length; Rev.2 adopts a 30.5-ft sheet (El. 750.0 to 719.5). The driveability assessment, the hammer selection and the splice/drive-length statement must be redone for 30.5 ft and for driving through the existing mat if that is the intended sequence.'],
 ['§11.4 — Wale, bearing plate and anchor head details', 'Remains', 'Re-check required', 'The doubled MC 12×50 wale was re-checked at the corrected anchor loads: the wale demand at the corrected loads is 57.8–91.8 kip-ft (Tdesign 82.0–130.3 kips) against 70.7 kip-ft in Rev.1 (15,700 lb/ft), and against an allowable 223 kip-ft — the wale member itself remains adequate (FS 2.4–3.9). The bearing plates and anchor heads must be confirmed for the higher loads; the section cannot remain "without modification" on that basis.'],
 ['§12 — Wall deflection estimate', 'Remains', 'Method only', 'The BEF method may remain, but the result is superseded by R2.7 and neither is verified (Finding 4.7).'],
 ['§13 — Construction sequence and monitoring', 'Remains', 'No', 'The sequence (dewatering 14 days before excavation, drive to El. 722.0, excavate to El. 726.0) does not address the relief wells, the 72-hour hold, the revised toe El. 719.5, the existing mat, pile caps and wall, the aquitard seals, the permanent-work protection, or the movement/vibration monitoring. It cannot remain unchanged.'],
]
table(['Rev.1 section', 'Rev.2 status', 'Can it remain?', 'Basis'], rows_rev1,
      widths=[1.30, 0.75, 0.75, 3.95], font=7.6,
      caption_text='Table 4-7 — Assessment of the Rev.1 sections that Rev.2 states remain in force.')

# ----------------------------------------------------------------
h2('4.9  Geometry, constructibility and the permanent work already built at Block B')
h3('(a) What is already built')
para('4.9.1  The as-built record at Block B, on which the excavation would be imposed, is:', space_after=3)
bullet('Engineered structural fill: 12 ft in 14 lifts from the stripped clay surface El. 738.0 to working grade '
       'El. 750.0, placed 10/06/2025–11/02/2025, Larchwood Pit structural fill, accepted at ≥95% of ASTM D1557 '
       'maximum dry density and within the moisture window (RB-FPR-BB-2025; Proctor VMT-25-0918-P04; Field '
       'Observation Report §5.1).')
bullet('48 closed-end 16-in steel pipe piles, 62 ft nominal, driven 11/06/2025–11/21/2025 from working grade '
       'El. 750.0 to tips El. 686–690, design service load 180 kips (RBC-BB-PIR-2025; S-101 Rev.4; DBM §7.2). The '
       'pile layout is the 6 × 8 dot pattern shown on S-101 Rev.4.')
bullet('Block B pile caps: top El. 734.5, underside El. 732.0, pile cutoff El. 732.5 (S-201 Rev.4, Detail 2). The '
       'pile caps were cast in 12/2025 (Item 057 register text: "Block B pile caps cast 12/2025").')
bullet('Basement mat beneath Blocks A and B: 3.0 ft thick, underside El. 731.5, top El. 734.5, placed 01/12/2026 '
       '(S-101 Rev.4; S-201 Rev.4; DBM §7.1). The mat is continuous beneath Blocks A and B over grids B–L / 1–5; '
       'the plant-room outline lies within, or at the edge of, that mat footprint and S-101 does not show a blockout or opening over '
       'the plant room.')
bullet('Exterior basement wall: 16 in thick, cast to underside of podium slab at El. 748.5 (S-201 Rev.4, Detail 1; '
       'Item 057 register text records the exterior basement wall cast in 03/2026).')
bullet('Below-grade waterproofing at the three permitted wall-to-mat joints: B-2 (Detail 1, positive-side '
       'bentonite membrane, inspected and accepted 02/19/2026), F-2 (Detail 3, bituminous damp-proofing, inspected '
       'and accepted 03/04/2026) and K-5 (Detail 1, accepted 04/09/2026) (WIR-WP-001 to -003; A-501 Rev.3).')
h3('(b) Geometry from S-101 Rev.4 (scaled — to be confirmed by dimension string)')
rows_geom = [
 ['Plant-room outline, S-101 Rev.4', 'Approximately 79.7 ft × 77.3 ft (about 6,161 sf); grid-to-grid 85.7 ft × 75.3 ft between grids 3–5 and H–L', 'Rev.1 §1.1 gives 68 ft × 44 ft (2,992 sf). The perimeter is about 314 ft against 224 ft. At 6 ft anchor spacing this is about 52 anchors against 37.'],
 ['Nearest pile row to the pit', 'About 1 ft north of the pit edge (scaled); the 48-pile group is about 79 ft wide (east–west) × 126 ft long (north–south), so it extends about 126 ft north of the pit. The 78 ft dimension is the east–west width, not the north–south extent.', 'The sheet-pile line and the tieback free lengths pass through or immediately alongside the pile group.'],
 ['Pit east edge to mat east edge', 'About 3 ft (scaled)', 'The sheet line and the 46-ft anchor projections cross the exterior basement wall line and the installed waterproofing.'],
 ['Pit south edge to mat south edge', 'About 1 ft beyond the mat edge (scaled)', 'The pit outline reaches the mat perimeter; the exterior wall and waterproofing are immediately at the pit boundary.'],
 ['Pile spacing', 'About 15.6 ft × 17.8 ft (scaled from the S-101 dot pattern)', 'Against 6 ft anchor spacing, the minimum horizontal clearance from an anchor line to a pile centre is at most 3 ft and direct conflicts are likely.'],
 ['Mat top / underside', 'El. 734.5 / El. 731.5', 'Plant-room subgrade El. 726.0 is 5.5 ft below the mat underside and 8.5 ft below the mat top.'],
 ['Exterior wall top', 'El. 748.5', 'The tieback row at El. 745.5 is 3.0 ft below the wall top — inside the wall height.'],
]
table(['Item', 'S-101 Rev.4 / S-201 Rev.4 geometry', 'Consequence for the shoring design'], rows_geom,
      widths=[1.45, 2.50, 2.80], font=7.8,
      caption_text='Table 4-8 — As-built geometry relevant to the shoring design. Scaled values are for cross-check only; S-101 General Note 4 requires dimensions to govern over scale.')
h3('(c) What the excavation this item releases would do to the permanent work already built at Block B')
para('The following effects were assessed. They are consequences of the excavation and of the groundwater control '
     'that the shoring design requires; they are not within the shoring designer\'s sole responsibility, but they '
     'are permanent-work interfaces that must be resolved before the excavation can be released.', space_after=3)
numbered(1, 'Drawdown-induced consolidation settlement. Lowering the confined head from El. 738.0 to El. 726.5 '
         'reduces the pore pressure at the base of the 18-ft clay by Δu = 11.5 × 62.4 = 717.6 psf. Taking the '
         'average increase over the clay as half the base value (358.8 psf) and using the GIR parameters '
         'Cc = 0.28, e0 = 0.92, H = 18 ft and σ′0 = 1,850 psf, Sc = 0.28 × 18 / 1.92 × log10[(1,850 + 358.8) / '
         '1,850] = 2.43 in. Taking the full Δu at mid-depth gives 4.48 in. If the calculation is made from the '
         'fill-loaded effective stress at mid-clay (about 1,850 + 1,334 = 3,184 psf, using 8 ft of dry fill at '
         '132 pcf and 4 ft of submerged fill), the range is 1.46–2.78 in. The coefficient of consolidation is '
         'about 4.4 × 10−4 cm²/s = 0.041 ft²/day; with double drainage Hdr = 9 ft, U ≈ 48% after one year '
         '(Tv = 0.041 × 365 / 81 = 0.184). Even at that degree of completion, the settlement is 0.7–2.2 in. '
         'The Specification 31 20 00 Rev.3 Art. 3.6 tolerances are 1.0 in total and 0.5 in differential over '
         '30 ft. The drawdown-induced settlement exceeds or consumes the total tolerance on every basis and is '
         'additive to the fill-induced consolidation that is already in progress. It would affect the mat, the '
         'pile caps, the piles (as additional downdrag) and the wall-to-mat joints and waterproofing.')
numbered(2, 'Base-heave / blow risk if pumping is interrupted. At the initial confined head El. 738.0 the 6-ft '
         'clay plug has FS = 0.58 (El. 738.3: 0.57). Any loss of relief-well pumping — power failure, pump '
         'failure, blockage, or operator error — could cause the plug to heave or blow, with sudden ground loss '
         'beneath the adjacent mat and piles. Standby pumps, standby power, automatic alarms and a written '
         'response procedure are essential; the R2.1 provisions (four wells, 72-hour hold) do not by themselves '
         'constitute a reliable system.')
numbered(3, 'Physical interference. The sheet piles and tiebacks would be installed immediately adjacent to the 48 '
         'existing piles, the pile caps, the continuous 3-ft mat and the exterior basement wall. On S-101 Rev.4 '
         'the nearest pile row is about 1 ft from the pit edge and the pit is about 3 ft from the east mat edge. '
         'The 46-ft anchor projections cross the pile group on the north and the exterior wall / waterproofing on '
         'the east and south. Without a clearance drawing, a pile/mat/wall avoidance plan and a vibration '
         'assessment, the installation could damage the permanent work. RFI 048\'s 6-in wale-to-reinforcement '
         'clearance (SK-S-013) applies and is not addressed in Rev.2.')
numbered(4, 'Wall deflection and ground movement. The predicted 1.3 in wall deflection (unverified) and the '
         'associated behind-wall settlement would act on the adjacent mat, pile caps, wall and waterproofing. The '
         'Rev.1 §12.3 assumption that there are no adjacent structures within 1.5H = 36 ft is false. Movement of '
         'this order at the F-2 joint — which is damp-proofed only and is rated non-hydrostatic (A-501 Detail 3; '
         'Bitumex 200 data, "rated for non-hydrostatic conditions only") — is a risk to the envelope.')
numbered(5, 'Constructibility and sequence. Rev.2 is an open-cut design from working grade El. 750.0 with a 24-ft '
         'exposed height and a tieback row at El. 745.5. The as-built condition is different: the mat top is '
         'El. 734.5, the exterior wall is cast to El. 748.5, and S-101 states that the excavation follows '
         'completion of the mat above. To drive sheet piles from El. 750.0 the Contractor would have to penetrate '
         'the 3-ft mat and the pile caps; to excavate from inside the basement the retained height would be about '
         '8.5 ft (El. 734.5 to 726.0), not 24 ft, and the anchor row at El. 745.5 would be above the mat and '
         'inside the basement space. Rev.2 does not show a blockout, a mat break-out sequence, a wall penetration '
         'detail, temporary support of the mat, or how the anchors are installed through or around the wall. The '
         'design has not been based on the construction condition that will actually exist on 08/10/2026.')
numbered(6, 'Existing waterproofing nonconformance. The F-2 wall-to-mat joint at El. 734.5 is 7.5 ft below the '
         'design water table El. 742.0 but is protected by bituminous damp-proofing rated for non-hydrostatic '
         'conditions only (A-501 Rev.3 Detail 3; Ordvale Bitumex 200 data sheet). GIR §9.2 (p.17) expressly states '
         'that damp-proofing details "are not appropriate for use below the El. 742.0 design water table on this '
         'project." That is a permanent-work nonconformance under Item 056, not a shoring item, but it is directly '
         'relevant to what the excavation would do: the excavation must not be released on an assumption that this '
         'joint can absorb additional movement or a changed hydraulic regime.')
para('4.9.2  Conclusion. The excavation would impose a drawdown-induced settlement of about 1.5–4.5 in on the '
     'already-built Block B mat, pile caps, piles, wall and waterproofing; it would create a base-heave/blow risk '
     'of FS 0.58 if pumping stops; and it would require sheet piles and anchors to negotiate permanent work that '
     'is already in place and is not shown on the shoring design. None of these effects is addressed in Rev.2. '
     'They must be addressed by the EOR (Calloway Braddock) and the AOR (Keil & Draycott) before the excavation '
     'can be released.', space_after=5)

# ----------------------------------------------------------------
h2('4.10  Document control, submittal status and missing documents')
para('4.10.1  Rev.2 is a letter supplement, not a numbered reissue. It has a supersession statement and a seal, '
     'but no revision block for the submittal, no drawing list and no dimensioned drawings. The Submittal Register '
     '(last updated 07/13/2026) still records 31-SH-B as "Under review" at Rev.1; Rev.2 is not logged. A formal '
     'sealed resubmittal (Rev.3, or a sealed reissue of Rev.2) through the submittal process is required before '
     'the design can be verified.', space_after=4)
para('4.10.2  Section 31 50 00 is not in the review file set. The Submittal Register logs 31-SH-B under Section '
     '31 41 00. Specification 31 20 00 Rev.3 Art. 1.1.B.2 refers to Section 31 50 00. The design cannot be fully '
     'verified against an unidentified specification section; the Contract Administrator must confirm the '
     'applicable section and provide it.', space_after=4)
para('4.10.3  No Block B dewatering and groundwater control plan exists. Submittal 31-DW-A Rev.1 expressly '
     'excludes Block B (Art. 1.2) and states that any excavation approaching the confined aquifer requires a '
     'separately sealed dewatering and groundwater control analysis (Art. 1.2 and 4.2). Rev.2 R2.1 describes four '
     'relief wells, but no well design, pumping rate, drawdown analysis, discharge route, NPDES permit, standby '
     'arrangement or performance test is provided. GIR §9.4 requires the Contractor\'s dewatering plan and the '
     'shoring design together to demonstrate the base-heave factor of safety; only half of that pair exists.', space_after=4)
para('4.10.4  No shoring drawings, anchor schedule, relief-well layout, piezometer layout or interlock-seal detail '
     'accompanies Rev.2. The design cannot be constructed or checked for clearance from the documents provided.', space_after=5)

# ----------------------------------------------------------------
h2('4.11  Summary of verification status by check')
rows_status = [
 ['Groundwater model and stratigraphy (R2.1)', 'Yes — carried forward', 'Consistent with the 19-round record and the boring logs. One correction: the 12-ft fill is engineered fill at ≈132 pcf, not natural upper sand at 118 pcf.'],
 ['Surcharge 250 psf (Rev.1 §4.1/4.2)', 'Yes — carried forward', 'Confirmed by RFI 058.'],
 ['Base-heave arithmetic (R2.2) at El. 726.5', 'Conditional — only with corrected trigger', 'FS 1.60 at El. 726.5 is correct. The El. 727.0 trigger gives 1.48; maximum allowable is El. 726.9.'],
 ['Base-heave check as issued (with El. 727.0 trigger)', 'No — cannot be carried forward', 'Trigger inconsistent with DBM §6.2 FS 1.5.'],
 ['Lateral loading (R2.3)', 'No — cannot be carried forward', 'Arithmetically correct for 118 pcf but the fill is ≈132 pcf; effective-stress parameters not traceable to the GIR.'],
 ['Toe embedment (R2.4)', 'No — cannot be carried forward', 'Only the exact Rev.2 combination passes (FS 1.55); GIR su gives 0.19–0.81; 132 pcf minimum-acceptance fill gives ≤1.38.'],
 ['Tieback anchors (R2.5)', 'No — cannot be carried forward', 'Bond zone entirely in clay; 20 psi sand/gravel bond inapplicable; corrected demand 67.8–130.3 kips; clearance not shown.'],
 ['Sheet-pile flexure (R2.6)', 'No — cannot be carried forward', 'Reproducible for Rev.2 inputs, but corrected Mmax 83.4–193.2 kip-ft/ft vs 121.25 allowable. Shear not checked.'],
 ['Global stability (Rev.1 §8)', 'No — cannot be carried forward', 'Based on superseded loads, toe and passive; no replacement check in Rev.2.'],
 ['Differential head / seepage (GIR §8.2(3))', 'No — not provided', 'Indicative calculation gives FStoe 0.97 with the Rev.2 resistance; no seepage analysis or interlock seal detail.'],
 ['Deflection and monitoring (R2.7)', 'No — cannot be carried forward', 'Based on the unverified model; trigger wrong; adjacent-structure premise false; permanent-work monitoring absent.'],
 ['Construction sequence (Rev.1 §13)', 'No — cannot be carried forward', 'Does not address relief wells, revised toe, existing mat/piles/wall, seals or permanent-work protection.'],
 ['Relief-well concept (R2.1)', 'Concept only — not verified', 'No hydrogeologic design, pumping rate, discharge permit or performance test.'],
 ['Interlock / aquitard seal (R2.4)', 'No — not substantiated', 'Assertion only; no detail, material, procedure or test; GIR §9.6 requires sealing.'],
]
table(['Check', 'Can it be carried forward as it stands?', 'Basis'], rows_status,
      widths=[2.15, 1.55, 3.05], font=7.8,
      caption_text='Table 4-9 — Verification status of each design check.')

# =====================================================================
# 5. CONCLUSION AND RECOMMENDATION
# =====================================================================
h1('5.  CONCLUSION AND RECOMMENDATION')

h2('5.1  Determination')
para('The determination is NOT VERIFIED. Submittal 31-SH-B Rev.1 as supplemented by Rev.2 (KE-L-2026-0713) does '
     'not demonstrate that the Block B plant-room support of excavation is adequate for the logged groundwater and '
     'subsurface conditions of record. The design relies on an undrained shear strength of 1,400 psf that the GIR '
     'does not support (GIR su = 900–1,100 psf), on a fill unit weight of 118 pcf that is the natural upper-sand '
     'value and not the minimum-acceptance engineered fill (132 pcf), on a tieback bond zone that lies in the clay '
     'rather than the sand and gravel, and on a base-heave stop-work trigger that permits FS 1.48 against the DBM '
     '§6.2 minimum of 1.50. Kesterline\'s R2.6 flexure check was not re-run for the governing GIR su and 132 pcf '
     'minimum-acceptance fill; Thelbridge\'s re-run (Finding 4.6, Table 4-6) gives Mmax 83.4–193.2 kip-ft/ft and '
     'FS 0.63–1.45, failing every corrected case. Rev.1 §8 global stability and the full GIR §8.2(3) '
     'differential-head/seepage check were not re-run at all with the current loads. Item 048 remains Open. The Block B plant-room excavation scheduled for 08/10/2026 is not released.', space_after=4)

h2('5.2  Checks that can and cannot be carried forward as they stand')
para('This is the answer to the question "which of the design\'s checks can be carried forward as they stand and '
     'which, if any, cannot". It is deliberately restrictive: only the groundwater/stratigraphic model and the '
     '250 psf surcharge can be carried forward unconditionally; the base-heave arithmetic can be carried '
     'forward only with a corrected stop-work trigger.', space_after=4)
table(['Design check', 'Carry forward as it stands?', 'Condition / reason'],
      [['Groundwater and stratigraphic model (R2.1)', 'YES', 'Consistent with the 19-round record and B-04/B-06. One correction for the next revision: the 12-ft fill is engineered fill at ≈132 pcf, not natural upper sand at 118 pcf.'],
       ['Base-heave arithmetic at the controlled head El. 726.5 (R2.2)', 'YES, CONDITIONAL', 'FS 1.60 at El. 726.5 is arithmetically correct. The El. 727.0 trigger must be reduced to ≤ El. 726.9 (recommended El. 726.5), and the relief-well system must be proven to hold it.'],
       ['250 psf construction surcharge (Rev.1 §4.1/4.2)', 'YES', 'Confirmed by RFI 058. Operational restriction on heavy equipment within 10 ft must be enforced.'],
       ['Base-heave check as issued with the El. 727.0 trigger', 'NO', 'FS 1.48 at El. 727.0 < 1.50.'],
       ['Lateral loading R2.3', 'NO', '118 pcf is not the 132 pcf minimum-acceptance fill; φ′/c′ are not traceable to the GIR.'],
       ['Toe embedment R2.4', 'NO', 'FS 0.19–0.81 on GIR su; ≤1.38 with the 132 pcf minimum-acceptance fill.'],
       ['Tieback anchors R2.5', 'NO', 'Bond zone entirely in clay; 20 psi bond stress inapplicable; corrected demand 67.8–130.3 kips; clearance not shown.'],
       ['Sheet-pile flexure R2.6', 'NO', 'Corrected Mmax 83.4–193.2 kip-ft/ft vs 121.25 allowable; shear not checked.'],
       ['Global stability Rev.1 §8', 'NO', 'Based on superseded loads, toe and passive; not re-run.'],
       ['Differential head GIR §8.2(3)', 'NO', 'Not provided; indicative FS 0.97 with the Rev.2 resistance.'],
       ['Deflection and monitoring R2.7', 'NO', 'Unverified model; wrong trigger; adjacent-structure premise false; no permanent-work monitoring.'],
       ['Construction sequence Rev.1 §13', 'NO', 'Does not address relief wells, revised toe, existing mat/piles/wall, seals or permanent-work protection.'],
       ['Relief-well concept R2.1', 'NO — concept only', 'No hydrogeologic design, pumping rate, discharge permit or performance test.'],
       ['Interlock / aquitard seal R2.4', 'NO', 'Assertion only; no detail, material, procedure or test.']],
      widths=[2.05, 1.05, 3.65], font=7.8,
      caption_text='Table 5-1 — Checks that can and cannot be carried forward as they stand.')

h2('5.3  What must be produced before the excavation can start, and who must produce it')
para('Table 5-2 lists the products required before the Block B plant-room excavation can be released. A product is '
     'required unless the corresponding item is expressly waived in writing by the Owner. Each product must be '
     'sealed where it is a delegated design, and must be submitted through the Submittal Register so that it is '
     'logged and retrievable.', space_after=4)
rows_products = [
 ['1', 'Revised sealed SOE design — Rev.3, or a sealed reissue of Rev.2, with a complete revision block and supersession statement', 'Kesterline Engineering, PC (delegated designer, contracted to Rowan Bay Constructors)', 'Thelbridge verification; EOR review for the permanent-work interface', 'Must correct the su basis, fill unit weight, toe embedment, anchor geometry and bond, flexure, shear, global stability, differential head, trigger, seals and construction sequence'],
 ['2', 'Dimensioned shoring plans and sections, anchor schedule, relief-well and piezometer layouts, and pile/mat/pile-cap/wall clearance drawings', 'Kesterline Engineering, PC', 'Thelbridge; Calloway Braddock (EOR)', 'Must show the actual as-built geometry of S-101/S-201 and prove clearance to the 48 piles, pile caps, mat and exterior wall. RFI 048 6-in wale clearance to be shown'],
 ['3', 'Aquitard / interlock seal detail with material, installation procedure, and verification test', 'Kesterline Engineering, PC, with Kelbrook Geotechnical concurrence', 'Kelbrook Geotechnical; Thelbridge', 'GIR §9.6 requires any penetration of the clay (including shoring elements) to be sealed at the aquitard elevation'],
 ['4', 'Revised construction sequence and monitoring plan, including protection of the existing mat, pile caps, wall and waterproofing', 'Kesterline Engineering, PC and Rowan Bay Constructors', 'Thelbridge; Calloway Braddock; Keil & Draycott for waterproofing', 'Must reflect the as-built condition (mat top El. 734.5; wall to El. 748.5; excavation follows the mat) and include hold points'],
 ['5', 'Block B Dewatering and Groundwater Control Plan — Submittal 31-DW-A Rev.2 or a new sealed submittal', 'Rowan Bay Constructors, Inc., sealed by a Professional Engineer', 'Thelbridge, with Kelbrook Geotechnical', 'Must include relief-well design (4 × 8-in or otherwise justified), pumping rates and drawdown analysis, standby pumps and power, discharge route and Ohio EPA NPDES permit, monitoring plan, and the 72-hour performance test criteria'],
 ['6', 'Installation and 72-hour performance proof of the relief wells and vibrating-wire piezometers VW-B1 to VW-B3', 'Rowan Bay Constructors, Inc. (with its dewatering subcontractor)', 'Kelbrook Geotechnical; Thelbridge', 'Must demonstrate the confined head is held at or below El. 726.5 for 72 continuous hours before excavation below El. 732.0; piezometers to be sealed through the aquitard'],
 ['7', 'Written geotechnical concurrence on the su selection, the φ′/c′ parameters (or confirmation that effective-stress parameters cannot be supported), the relief-well hydrogeology, and the drawdown-induced settlement and downdrag', 'Kelbrook Geotechnical, Inc. (Owner\'s geotechnical consultant)', 'Thelbridge', 'The GIR is the controlling document for soil parameters (DBM §9); the delegated designer cannot substitute its own su'],
 ['8', 'Permanent-work interface review: mat opening/blockout or break-out, pile-cap and wall penetrations, waterproofing continuity at B-2, F-2 and K-5, settlement and downdrag evaluation, and structural adequacy of the mat with the plant-room opening', 'Calloway Braddock Structural Engineers, LLC (EOR), with Keil & Draycott Architects, LLC (AOR) for waterproofing', 'Thelbridge', 'Includes Items 049, 050 and 056 interfaces; the F-2 damp-proofing non-hydrostatic condition must be addressed'],
 ['9', 'Movement and vibration monitoring plan with baseline readings and action levels for the Block B mat, pile caps, exterior wall and waterproofing', 'Rowan Bay Constructors, Inc. with its surveyor', 'Calloway Braddock (EOR); Thelbridge', 'Action levels to be tied to Spec 31 20 00 Art. 3.6 (1.0 in total / 0.5 in differential over 30 ft) and to vibration limits agreed with the EOR'],
 ['10', 'Confirmation of the applicable specification section and provision of Sections 31 50 00 and 31 23 19', 'Contract Administrator, with Rowan Bay Constructors', 'Thelbridge', 'Resolves the 31 41 00 / 31 50 00 discrepancy and supplies the missing sections'],
 ['11', 'Re-verification and written hold-point release', 'A. Vance, Thelbridge Project Management Services', 'Owner (R. Marlbeck)', 'Issued only after items 1–10 are complete and the 72-hour proof test has passed'],
]
table(['#', 'Product required', 'Produced by', 'Reviewed / accepted by', 'Content / condition'], rows_products,
      widths=[0.25, 1.55, 1.25, 1.20, 2.50], font=7.2,
      caption_text='Table 5-2 — Products required before excavation, and responsible parties.')

h2('5.4  Effect of the disposition on the 08/10/2026 excavation start')
para('5.4.1  The Block B plant-room excavation scheduled to begin 08/10/2026 is NOT RELEASED. The Contractor may '
     'not mobilize for that excavation, may not drive sheet piles, may not install tiebacks and may not excavate '
     'on the basis of Submittal 31-SH-B Rev.1 as supplemented by Rev.2. Progress Meeting Minutes No. 26 item 26.5.2 '
     'already records that "mobilization for excavation may not commence in advance of Thelbridge written '
     'verification of the shoring package".', space_after=4)
para('5.4.2  Relief-well installation and testing may not start either until the sealed Block B dewatering and '
     'groundwater control plan has been submitted, reviewed and verified, and then only under a work plan that '
     'protects the existing mat, piles, wall and waterproofing. A 72-hour performance test must be completed and '
     'accepted before excavation below El. 732.0.', space_after=4)
para('5.4.3  The 08/10/2026 date cannot be achieved on the current record. The revised sealed design and the '
     'sealed Block B dewatering plan have not been submitted; each requires review, and the relief-well '
     'installation and 72-hour proof test must follow. On a minimum path of 10 working days for Thelbridge '
     'verification after complete sealed submissions, plus relief-well installation and a 72-hour proof test, the '
     'start cannot credibly occur before the end of August 2026 even if complete submissions are received by '
     '07/27/2026. The Contractor must provide a revised schedule showing the actual sequence and dates. Thelbridge '
     'will not fix a revised start date until the required products in Table 5-2 are received and verified.', space_after=4)
para('5.4.4  Even after Item 048 is re-verified, the 08/10/2026 excavation remains conditioned on Item 049 (Block B '
     'pile capacity and downdrag) and on the groundwater component of Item 056, per the Verification Register '
     'SCHEDULE sheet ("08/10/2026 — Block B plant-room excavation scheduled to begin — conditioned on closure of '
     'Items 048 and 049; groundwater component of Item 056"). The resolution of Item 048 alone does not release the '
     'excavation.', space_after=4)
para('5.4.5  The Owner\'s directive of 07/06/2026 is applied: "If any item cannot be verified in time, we would '
     'rather delay the pour than release non-conforming work." The same principle applies to the excavation. A '
     'delay to the excavation is the correct outcome where the shoring design does not demonstrate compliance with '
     'the logged conditions.', space_after=5)

h2('5.5  Register response recorded under A. Vance, dated 07/20/2026')
para('The following is the register response recorded for Item 048. It is to be entered in the Thelbridge Review '
     'Comment and Verification Register — Package A under A. Vance, response date 07/20/2026. The item remains Open '
     'and the verification date remains blank.', space_after=4)
register_text = ('NOT VERIFIED — Rev.2 supplement KE-L-2026-0713 does not demonstrate compliance with GIR '
 'KGI-2024-0417 Rev.2. R2.4 toe embedment uses su = 1,400 psf against the GIR su = 900–1,100 psf and a fill unit '
 'weight of 118 pcf against the minimum-acceptance engineered fill of approximately 132 pcf: FStoe = 0.19–0.81 on the GIR '
 'values and 1.38 or less with the 132 pcf minimum-acceptance fill, all below the required 1.50. R2.2 base-heave arithmetic is '
 'correct at the controlled head El. 726.5 (FS 1.60), but the stated stop-work trigger El. 727.0 gives FS 1.48 < '
 '1.50; maximum allowable head is El. 726.9 and the recommended control is El. 726.5. R2.3 is arithmetically '
 'correct for 118 pcf, but 118 pcf is the natural upper-sand value, not the minimum-acceptance engineered fill (132 pcf); the fill '
 'unit weight raises the total lateral load to 20,705 lb/ft and the driving moment to 248,973 ft-lb/ft. R2.5 '
 'anchor bond zone (49 ft at 20° from El. 745.5) terminates at El. 728.7 within the clay aquitard, not the SW-GW '
 'below El. 720.0, so the 20 psi sand/gravel bond stress is inapplicable; corrected anchor demand is 67.8–130.3 '
 'kips and the bond is not adequate at clay bond stresses. Kesterline\'s R2.6 flexure check was not re-run for the '
 'corrected loads; Thelbridge\'s re-run gives Mmax 83.4–193.2 kip-ft/ft and FS 0.63–1.45, failing every corrected '
 'case. Rev.1 §8 global stability and the full GIR §8.2(3) differential-head/seepage check were not re-run at all; '
 'the interlock/aquitard '
 'seal is an assertion with no detail, procedure or test. A separate sealed Block B dewatering and groundwater '
 'control plan has not been submitted; Submittal 31-DW-A Rev.1 expressly excludes Block B. The excavation would '
 'impose drawdown-induced consolidation settlement of about 1.5–4.5 in on the already-built Block B mat, pile '
 'caps, piles, basement wall and waterproofing, exceeding the Specification 31 20 00 Art. 3.6 tolerances of 1.0 in '
 'total / 0.5 in differential, and would create a base-heave/blow risk (FS approximately 0.58 at the initial '
 'confined head) if relief-well pumping is interrupted. Kesterline to revise and reseal the shoring design; Rowan '
 'Bay to submit a sealed Block B dewatering plan and 72-hour relief-well performance proof; Kelbrook to concur on '
 'the su, effective-stress parameters and relief-well hydrogeology; Calloway Braddock (EOR) to evaluate the '
 'permanent-work settlement, downdrag and mat/pile/wall/waterproofing interface. Block B plant-room excavation '
 '08/10/2026 is not released. See Thelbridge Verification Memorandum Item 048 dated 07/20/2026.')
table(['Register field', 'Entry'],
      [['Item #', '048'],
       ['Discipline / category', 'Geotechnical / Design'],
       ['Verification thread', 'Item 048'],
       ['Reference document', 'KGI-2024-0417 Rev.2; Boring Logs B-01 to B-09; Submittal 31-SH-B (Rev.1 + Rev.2 KE-L-2026-0713); Submittal 31-DW-A; Design Basis Memorandum CB-DBM-001 Rev.2; Verification Register — Package A; Sheet S-101 Rev.4; Field Observation Report — Excavation and Groundwater'],
       ['Comment / question', 'Verify the Block B plant-room shoring design (Kesterline Rev.1 sealed 06/11/2026, supplemented by Rev.2 KE-L-2026-0713 dated 07/13/2026) against logged site groundwater and subsurface conditions for Package A.'],
       ['Raised by / raised date', 'R. Nimkar (Thelbridge) / 07/10/2026'],
       ['Response / Disposition', register_text],
       ['Response by', 'A. Vance (Thelbridge) — item taken over by A. Vance'],
       ['Response date', '07/20/2026'],
       ['Status', 'Open'],
       ['Verification date', '— (not verified)']],
      widths=[1.25, 5.50], font=8.0, first_col_bold=True,
      caption_text='Table 5-3 — Register entry to be recorded. Status: Open; response by A. Vance; response date 07/20/2026; verification date blank.')

h2('5.6  Re-verification')
para('Item 048 remains Open. The determination may be revised only on the basis of new, sealed information: the '
     'revised sealed shoring design, the sealed Block B dewatering and groundwater control plan, Kelbrook\'s written '
     'geotechnical concurrence, the EOR\'s permanent-work review, and a successful 72-hour relief-well performance '
     'test. When those are received and verified, Thelbridge will issue a new verification memorandum and update '
     'the register to Closed or Closed-w-Comment with the verification date. No verbal direction, field '
     'instruction, meeting minute or interim e-mail may be relied on to release the excavation; the release must '
     'be in a written Thelbridge verification, as required by the Owner\'s directive of 07/06/2026.', space_after=6)

# ---------- signature block ----------
para('', size=6, space_after=2)
para('Respectfully submitted,', size=10, space_after=18)
para('Adrian Vance', size=10, bold=True, space_after=0)
para('Project Engineer (Structural/Geotechnical)', size=10, space_after=0)
para("Thelbridge Project Management Services — Owner's Representative", size=10, space_after=0)
para('Date: 07/20/2026', size=10, space_after=10)
para('Distribution: R. Marlbeck, Thornbury State University (Owner); S. Kendrow and M. Whitfield, Rowan Bay '
     'Constructors, Inc.; G. Nash, PE, Calloway Braddock Structural Engineers, LLC (EOR); A. Roscombe, PE, Kelbrook '
     'Geotechnical, Inc.; B. A. Halvard, PE, Kesterline Engineering, PC; Thelbridge Project Record File.',
     size=8.5, italic=True, space_after=6)

# ---------- core properties ----------
add_footer()
cp = doc.core_properties
cp.title = 'Thelbridge Verification Memorandum — Item 048 — Block B Plant-Room Shoring'
cp.subject = 'Item 048 — NOT VERIFIED — 07/20/2026'
cp.author = 'Adrian Vance, Thelbridge Project Management Services'
cp.last_modified_by = 'Adrian Vance'
cp.comments = 'Item 048 — NOT VERIFIED — 07/20/2026'
cp.category = 'Verification Memorandum'
cp.keywords = 'Item 048; 31-SH-B; Rev.2; KE-L-2026-0713; Block B; plant room; shoring; NOT VERIFIED'

doc.save(OUT)
print('SAVED', OUT)
