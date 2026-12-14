# -*- coding: utf-8 -*-
import sys, copy, json
sys.path.insert(0, '/filesystem/work')
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from build_lib import *

R = json.load(open('/filesystem/work/calcs.json'))
TEMPLATE = '/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v1.docx'
OUT = '/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx'

doc = docx.Document(TEMPLATE)
paras = doc.paragraphs
# ---------- header block ----------
def fill_field(p, value, add_tab=True):
    # p begins with bold label run; append tab (unless the template already has one) + value
    if add_tab:
        r = p.add_run('\t')
        set_run(r, size=10)
    r2 = p.add_run(value)
    set_run(r2, size=10)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(0.833), WD_TAB_ALIGNMENT.LEFT)

fill_field(paras[3], 'Adrian Vance, Project Engineer, Thelbridge Project Management Services', add_tab=False)
fill_field(paras[4], 'Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services')
fill_field(paras[5], '07/20/2026')
fill_field(paras[6], 'Item 051 — Block C Spread Footings: Long-Term Settlement Verification')

# insert Cc line after To (paras[3]) by copying the From paragraph structure
from copy import deepcopy
cc_xml = deepcopy(paras[4]._p)
paras[3]._p.addnext(cc_xml)
cc = docx.text.paragraph.Paragraph(cc_xml, paras[3]._parent)
# clear all runs and rebuild
for r in list(cc.runs):
    r._r.getparent().remove(r._r)
r = cc.add_run('Cc:'); set_run(r, size=10, bold=True)
r = cc.add_run('\t'); set_run(r, size=10)
r = cc.add_run('Rachel Marlbeck, University Program Director, Thornbury State University'); set_run(r, size=10)
cc.paragraph_format.tab_stops.add_tab_stop(Inches(0.833), WD_TAB_ALIGNMENT.LEFT)
fmt_para(cc, before=0, after=0)

# re-read paragraphs list after insertion
paras = doc.paragraphs
# locate anchor = the empty paragraph with bottom border before 'Name'
anchor = None
for p in paras:
    if p.text.strip() == '' and p._p.find(qn('w:pPr')) is not None:
        pPr = p._p.find(qn('w:pPr'))
        if pPr.find(qn('w:pBdr')) is not None:
            nxt = p._p.getnext()
            if nxt is not None and ''.join(nxt.itertext()).strip().startswith('Name'):
                anchor = p; break
assert anchor is not None, 'signature anchor not found'
anchor.paragraph_format.space_before = Pt(4)
all_paras = doc.paragraphs
a_idx = [i for i, p in enumerate(all_paras) if p._p is anchor._p][0]
sig_paras = all_paras[a_idx + 1: a_idx + 5]
print('signature paras:', [p.text for p in sig_paras])
assert [p.text for p in sig_paras] == ['Name', 'Title', "Thelbridge Project Management Services - Owner's Representative", 'Date']

# delete existing section content between 'Subject' paragraph and anchor
subject_p = None
for p in doc.paragraphs:
    if p.text.strip().startswith('Subject:'):
        subject_p = p; break
assert subject_p is not None
# remove every element after subject_p up to (not incl.) anchor
el = subject_p._p.getnext()
while el is not None and el is not anchor._p:
    nxt = el.getnext()
    el.getparent().remove(el)
    el = nxt
print('cleared body; remaining paragraphs:', len(doc.paragraphs))

# ---------- status box ----------
status = doc.add_table(rows=1, cols=1)
status.autofit = False
set_borders(status, sz=8, color='1F3B63'); set_cell_margins(status, top=80, bottom=80, left=110, right=110)
c = status.rows[0].cells[0]
c.text = ''
p = c.paragraphs[0]
r = p.add_run('DETERMINATION: '); set_run(r, size=10.5, bold=True, color=RGBColor(0x9C,0x00,0x06))
r = p.add_run('NOT VERIFIED (design review)'); set_run(r, size=10.5, bold=True, color=RGBColor(0x9C,0x00,0x06))
r = p.add_run('  ·  Item 051 remains OPEN'); set_run(r, size=10.5, bold=True, color=DARK)
fmt_para(p, before=0, after=0)
shade(c, 'FDE9E9')
set_col_widths(status, [6.75])
anchor._p.addprevious(status._tbl)
sp = anchor.insert_paragraph_before(); fmt_para(sp, before=0, after=2)

# =====================================================================
# 1. PURPOSE
# =====================================================================
add_heading_before(anchor, '1.  PURPOSE', before=6)
add_para_before(anchor, [('1.1  ', {'bold': True}),
 ('This memorandum records the verification by Thelbridge Project Management Services of ', {}),
 ('Item 051', {'bold': True}),
 (' on the Thelbridge Review Comment and Verification Register — Package A (Register last updated 07/15/2026; Item 051, Discipline Geotechnical, Category Design, Status Open). Item 051 requires verification of the Block C spread-footing foundations for long-term settlement over the compressible CL clay aquitard between El. 738.0 and El. 720.0 (18 ft thick; Cc = 0.28, e\u2080 = 0.92, \u03c3\u2032p = 1,900 psf), with a stress increase \u0394\u03c3 of 900 psf at mid-layer, against the project settlement tolerances of 1.0 in total and 0.5 in differential over 30 ft, and correlation with the monitoring reading of 0.61 in cumulative on 06/26/2026.', {})],
 after=5)
add_para_before(anchor, [('1.2  ', {'bold': True}),
 ('The verification determines whether Calculation CB-GEO-007 Rev.0 (Calloway Braddock Structural Engineers, LLC, 09/30/2025) is a complete and correct settlement analysis, and whether the Block C foundations satisfy the project serviceability criteria. This is a ', {}),
 ('design review', {'italic': True}),
 ('. It is not a construction acceptance of the Block C footings or subgrade and it is not a bearing-capacity verification of the upper sand.', {})], after=5)
add_para_before(anchor, [('1.3  ', {'bold': True}),
 ('The memorandum is the written verification disposition for Item 051, issued for the 07/20/2026 verification package and copied to the Owner. It responds to the Owner\u2019s directive of 07/06/2026 (R. Marlbeck to A. Vance) that no permanent work on Package A proceed without Thelbridge written verification and that each open item be reported as cleared or not cleared by 07/20/2026. The directive is the context for the written-verification requirement; it is not a technical basis for the settlement determination in this memorandum.', {})], after=5)
add_para_before(anchor, [('1.4  ', {'bold': True}),
 ('The determination is ', {}), ('NOT VERIFIED (design review)', {'bold': True}),
 ('. Item 051 is recommended to remain ', {}), ('Open', {'bold': True}),
 ('. The controlling reason is that CB-GEO-007 Rev.0 does not compute long-term consolidation settlement of the clay \u2014 the mechanism that governs Block C settlement \u2014 and the omitted consolidation settlement, computed with the GIR\u2019s own equation and the project-record parameters, is about 5.42 in at \u0394\u03c3 = 900 psf against a 1.0 in total-settlement tolerance. The findings and the products required before closure are set out in Sections 4 and 5.', {})], after=8)

# =====================================================================
# 2. DOCUMENTS REVIEWED
# =====================================================================
add_heading_before(anchor, '2.  DOCUMENTS REVIEWED', before=9)
add_para_before(anchor, [('2.1  Documents relied upon. ', {'bold': True}),
 ('The following documents were reviewed and relied upon. Revision and date are taken from the document itself, not from the file name.', {})], after=4)
docs_rows = [
 ['Geotechnical Investigation Report, Birchwood Village Expansion Program — Package A; Kelbrook Geotechnical, Inc., Report KGI-2024-0417',
  'Rev.2\n02/14/2025',
  '§§4.2, 5.1, 5.2, 6.1, 6.3, 7.1, 8.1, 9.1; Tables 5-1, 6-1 and 8-1',
  'Governing geotechnical report. Supersedes Rev.1 dated 12/12/2024.'],
 ['Boring Logs and Groundwater Monitoring, Borings B-01 through B-09 (Appendix A to GIR Rev.2); Kelbrook Geotechnical, Inc.',
  'Drilling 10/28–11/22/2024; compilation issued 06/30/2026; readings through 06/28/2026',
  'Boring logs B-06 (p. 9), B-08 (p. 11) and B-09 (p. 12); sample elevations; groundwater readings',
  'Governing subsurface and groundwater record.'],
 ['Laboratory Consolidation Test Report — ASTM D2435, Vantree Materials Testing, LLC, Report VMT-2025-0109-CON',
  'Rev.0\n01/09/2025',
  'Cover; sheets B-06 U3 and B-08 U2; Summary — Design Params',
  'Governing source of Cc, Cr, e\u2080, \u03c3\u2032\u2080, \u03c3\u2032p and cv.'],
 ['Geotechnical Laboratory Index Test Data, Vantree Materials Testing, LLC, Report VMT-2024-0917-PkgA-INDEX',
  'Report date 01/09/2025',
  'INDEX TESTS; SUMMARY — Package A Design Unit Weights',
  'Governing classification, Atterberg limits and design unit weights.'],
 ['Calculation CB-GEO-007, Block C Spread Footing Settlement, Calloway Braddock Structural Engineers, LLC',
  'Rev.0\n09/30/2025',
  'Cover; Sheet 2 (Input); Sheet 3 (Schmertmann); Sheet 4 (Consolidation); Sheet 5 (Input Parameters)',
  'The calculation under verification. Subordinate to the Contract Documents, the DBM and the GIR.'],
 ['Specification Section 31 20 00 — Earth Moving',
  'Rev.3\n03/06/2026',
  'Article 3.6.A, 3.6.B and 3.6.C',
  'Governing settlement tolerance and notification/stop-load requirement. Supersedes Rev.2 dated 11/14/2025.'],
 ['Design Basis Memorandum CB-DBM-001, Calloway Braddock Structural Engineers, LLC',
  'Rev.2\n11/14/2025',
  '§7.3 (shallow foundations — Block C); §8 (serviceability); §9 (geotechnical parameters); §10 (referenced documents)',
  'Governing structural design basis. Supersedes Rev.1 dated 07/18/2025.'],
 ['Sheet S-101, Foundation Plan — Blocks A / B / C',
  'Rev.4\n05/29/2026',
  'Block C — Spread Footings note; General Foundation Notes; Reference Notes',
  'Governing foundation plan. Supersedes Rev.0 (08/22/2025), Rev.1 (10/03/2025), Rev.2 (12/12/2025) and Rev.3 (03/06/2026).'],
 ['Sheet S-201, Foundation Sections and Details',
  'Rev.4\n05/29/2026',
  'Detail 3/S-201 — Typical Spread Footing, Block C',
  'Governing typical Block C spread footing. Supersedes Rev.1 (06/13/2025), Rev.2 (09/26/2025) and Rev.3 (02/20/2026).'],
 ['Settlement Monitoring Records — Block C Spread Footings, workbook SM-BLKC-2026-Rev14; Rowan Bay Constructors, Inc., Survey Crew 3',
  'Baseline 12/12/2025; latest Round 15 on 06/26/2026',
  'Cover; Monitoring Points; Readings; Trend Chart; Notes',
  'Governing settlement monitoring record, points MP-1 through MP-12.'],
 ['Thelbridge Review Comment and Verification Register — Package A',
  'Last updated 07/15/2026',
  'REGISTER Item 051; REVIEWER ASSIGNMENTS; REFERENCE VALUES; SCHEDULE',
  'Governs Item 051 scope, status and schedule.'],
 ['Project Directory and Distribution List',
  'Rev.4\n06/30/2026',
  'ORGANIZATIONS; PEOPLE; DISTRIBUTION LISTS',
  'Names, roles and distribution confirmation.'],
 ['Email, R. Marlbeck (Thornbury State University) to A. Vance (Thelbridge), "Package A — Written Verification Required Before Permanent Work — Level-3 Pour and Related Items"',
  '07/06/2026',
  'Whole message',
  'Context for the written-verification requirement; not a technical basis for this determination.'],
 ['Progress Meeting Minutes No. 26, Thelbridge Project Management Services',
  'Issued 07/10/2026',
  'Items 26.2.1, 26.4.1 and 26.7.1',
  'Informational. Corroborates the 0.61 in reading and the 07/20/2026 verification schedule.'],
 ['Monthly Progress Report No. 14 — June 2026, Thelbridge Project Management Services',
  'Issued 07/06/2026',
  '§5.5 (Settlement Monitoring); §9 and Figure 9-5',
  'Informational. Corroborates the 0.61 in reading; contains the SM-3 designation error noted in Finding 9.'],
]
add_table_before(doc, anchor, ['Document (number / title, issuer)', 'Revision / date', 'Portions used', 'Status in this review'],
                 docs_rows, [2.05, 0.95, 1.75, 2.0], font=8.0,
                 caption='Table 2-1 — Documents relied upon')

add_para_before(anchor, [('2.2  Read but not followed. ', {'bold': True}),
 ('The following were read for background, traceability or completeness only. They are not a basis for the determination.', {})], after=4)
notfollowed_rows = [
 ['Geotechnical Investigation Report KGI-2024-0417, Rev.1', '12/12/2024', 'Superseded by GIR Rev.2 (02/14/2025). Not a basis.'],
 ['Design Basis Memorandum CB-DBM-001, Rev.1', '07/18/2025', 'Superseded by DBM Rev.2 (11/14/2025). Not a basis.'],
 ['Specification Section 31 20 00, Rev.0, Rev.1 and Rev.2', '04/28/2025, 07/29/2025 and 11/14/2025', 'Superseded by Spec 31 20 00 Rev.3 (03/06/2026). Not a basis.'],
 ['Sheet S-101, Rev.0, Rev.1, Rev.2 and Rev.3', '08/22/2025, 10/03/2025, 12/12/2025 and 03/06/2026', 'Superseded by S-101 Rev.4 (05/29/2026). Not a basis.'],
 ['Sheet S-201, Rev.1, Rev.2 and Rev.3', '06/13/2025, 09/26/2025 and 02/20/2026', 'Superseded by S-201 Rev.4 (05/29/2026). Not a basis.'],
 ['Calculation CB-GEO-007 Rev.0, Sheet 4 (Consolidation)', '09/30/2025', 'A stub. Read only to establish that consolidation settlement was omitted. The blank parameter table and the statement "Not computed" are not a result and are not used as one.'],
 ['Calculation CB-GEO-004, Block B Pile Design', 'Sealed 08/22/2025', 'Other verification item (Item 049) and other scope (Block B piles). Not relied on.'],
 ['Calculations CB-STR-011 (basement mat) and CB-STR-018 (podium slab deflection)', '—', 'Other verification items (Items 050 and 055) and other scope. Not relied on.'],
 ['Specification Sections 03 20 00, 03 30 00 and 09 21 16', 'Rev.3 / current issues', 'Other verification items (Items 052–055 and 057). Not relied on.'],
 ['Proctor D1557 — Package A Structural Fill; Field Density Report SF-26-0708', '09/18/2025; 07/09/2026', 'Item 054 (slab-on-grade fill acceptance). Not relied on.'],
 ['MTRs heats 4L2287, 4L2288 and 4L2290; Receiving Log; Level-2 Ready-Mix Delivery Tickets; Concrete Break Reports; Concrete Placement Records; Memo — Level-2 Concrete Non-Conformance 07/14/2026', 'Jun–Jul 2026', 'Items 052 and 053 (materials acceptance). Not relied on.'],
 ['Pile Installation Records — Block B; Fill Placement Records — Block B', '2025', 'Item 049 and Block B scope. Not relied on.'],
 ['Submittal 31-SH-B, Shoring Calculations Rev.1; Submittal 31-DW-A, Dewatering Plan Rev.1', '06/11/2026; 06/04/2025', 'Item 048 (Block B shoring and dewatering). Not relied on.'],
 ['Sheet S-102 (basement levels and drainage joint layout); Sheet A-501 (below-grade waterproofing); Waterproofing Installation Inspection Reports; Daily Field Reports 06/28–07/02/2026; Leak Report C-4 07/02/2026', '2025–2026', 'Item 056 (waterproofing and seepage). Not relied on.'],
 ['Submittal 03-SD-L3 (rebar shop drawings); Submittal 03-CD-A (concrete mix design)', '2026', 'Items 052, 053 and 057 (materials and cover). Not relied on.'],
 ['Sheet S-310, Podium Framing Plan', 'Rev.4', 'Item 055 (podium deflection). Not relied on.'],
]
add_table_before(doc, anchor, ['Document', 'Revision / date', 'Reason read / treatment'],
                 notfollowed_rows, [2.55, 1.35, 2.85], font=8.0,
                 caption='Table 2-2 — Documents read but not followed')

add_para_before(anchor, [('2.3  Text-extraction and readability check. ', {'bold': True}),
 ('All PDF documents were extracted with ', {}), ('pdftotext -layout', {'italic': True}),
 (' and with PyMuPDF, and the XLSX workbooks were inspected with openpyxl for both formulas and cached values. The critical pages were rendered at 300 dpi and checked with Tesseract OCR. The following values were confirmed on both the extracted text and the rendered image: GIR Rev.2 Table 5-1 (report p. 11) Cc = 0.28, e\u2080 = 0.92, \u03c3\u2032\u2080 = 1,850 psf and \u03c3\u2032p = 1,900 psf; GIR Rev.2 Table 8-1 (report p. 15) q = 1,000 psf \u2192 Sc = 5.9 in; and S-201 Rev.4 Detail 3/S-201 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033 footing, 2\u2032-0\u2033 thick, underside El. 746.0 and 4,000 psf net allowable bearing pressure.', {})], after=4)
add_para_before(anchor, [('The "Allowable bearing pressure . . . 4,000 psf net" line on S-201 Rev.4 is placed at the sheet margin in the PDF and is returned at the end of the text stream rather than in its visual position; it was confirmed on the rendered image and by OCR. Sheet S-101 Rev.4 is a vector drawing whose graphical content does not OCR reliably; its notes were read from the extracted text, which was legible, and confirmed against the rendered image. No critical page in this review was unreadable, and no value in this memorandum was taken from an unverified OCR rendering. CB-GEO-007 Sheet 3\u2019s arithmetic is internally correct (Finding 3) and Sheet 4 is blank (Finding 1).', {})], after=8)

# =====================================================================
# 3. BASIS OF REVIEW
# =====================================================================
add_heading_before(anchor, '3.  BASIS OF REVIEW', before=9)
add_subheading_before(anchor, '3.1  Governing criteria and precedence')
add_para_before(anchor, 'The governing settlement criteria are those of Specification Section 31 20 00 Rev.3 Article 3.6, adopted for Block C by Design Basis Memorandum CB-DBM-001 Rev.2 §7.3:', after=3)
add_bullet_before(anchor, [('Specification 31 20 00 Rev.3, Article 3.6.A (p. 5 of 6): ', {'bold': True}),
 ('"Total settlement 1.0 in maximum; differential settlement 0.5 in maximum over 30 ft."', {'italic': True})])
add_bullet_before(anchor, [('Specification 31 20 00 Rev.3, Article 3.6.B: ', {'bold': True}),
 ('"Where predicted or monitored settlements exceed the tolerances of Paragraph A, the Structural Engineer of Record shall be notified in writing and no additional load shall be applied until a written disposition is issued."', {'italic': True})])
add_bullet_before(anchor, [('Specification 31 20 00 Rev.3, Article 3.6.C: ', {'bold': True}),
 ('"Cumulative settlement approaching either tolerance of Paragraph A shall be reported immediately."', {'italic': True})])
add_bullet_before(anchor, [('DBM CB-DBM-001 Rev.2, §7.3 (p. 8): ', {'bold': True}),
 ('Block C settlement of the clay layer is a serviceability consideration and is checked in CB-GEO-007; settlement is checked under service-level combinations with the tolerances established in Spec 31 20 00 Article 3.6 (total 1.0 in, differential 0.5 in).', {})])
add_bullet_before(anchor, [('GIR KGI-2024-0417 Rev.2, §8.1 (report pp. 14\u201315): ', {'bold': True}),
 ('the 18-ft CL clay aquitard is normally consolidated; for any net stress increase greater than (\u03c3\u2032p \u2212 \u03c3\u2032\u2080) \u2248 50 psf, virgin compression governs and the standard one-dimensional consolidation equation applies.', {})])
add_bullet_before(anchor, [('GIR KGI-2024-0417 Rev.2, §9.1 (report pp. 16\u201317): ', {'bold': True}),
 ('the Structural Engineer of Record must explicitly compute consolidation settlement of the clay under the stress increase at mid-depth caused by each governing Block C footing, using the Table 5-1 parameters, and reconcile the result against the total and differential settlement tolerances. If the computed settlement exceeds tolerance, footing sizes may be adjusted, footings combined into a mat, or a deep-foundation alternative considered.', {})], after=6)

add_para_before(anchor, [('Order of precedence. ', {'bold': True}),
 ('The following order of precedence has been applied: (1) ', {}), ('Contract Documents', {'bold': True}),
 (' \u2014 current sealed Drawings S-101 Rev.4 and S-201 Rev.4 and Specification Section 31 20 00 Rev.3; (2) ', {}),
 ('Design Basis Memorandum CB-DBM-001 Rev.2', {'bold': True}),
 (', which establishes the Package A design basis and adopts the Specification settlement tolerance; (3) ', {}),
 ('GIR KGI-2024-0417 Rev.2', {'bold': True}),
 (', incorporated by reference for subsurface conditions, groundwater, geotechnical parameters and analysis requirements; and (4) ', {}),
 ('Calculation CB-GEO-007 Rev.0', {'bold': True}),
 (', the subordinate calculation under review. Where CB-GEO-007 conflicts with the current drawings or the Specification, the Contract Documents govern. Where it conflicts with the GIR parameters or method, the GIR governs unless the EOR provides a sealed justification.', {})], after=6)
add_para_before(anchor, [('Definitions applied. ', {'bold': True}),
 ('"Total settlement" means the cumulative vertical movement of a footing from its constructed elevation, including both the immediate (elastic) component and the long-term consolidation component. "Differential settlement 0.5 in maximum over 30 ft" means a maximum change of 0.5 in between two points 30 ft apart \u2014 an average angular distortion of about 1/720 \u2014 and is not a footing-to-footing limit independent of spacing. The 1/500 angular-distortion limit stated in CB-GEO-007 is not the contract criterion and is less stringent than the Specification.', {})], after=8)

add_subheading_before(anchor, '3.2  Geotechnical method and parameters')
add_para_before(anchor, 'Consolidation settlement of the clay is computed by the standard one-dimensional equation given in GIR Rev.2 §8.1:', after=3)
add_para_before(anchor, [('S', {}), ('c', {'size': 7}), (' = C', {}), ('c', {'size': 7}), (' \u00b7 H / (1 + e', {}), ('0', {'size': 7}), (') \u00b7 log', {}), ('10', {'size': 7}), ('[(\u03c3\u2032', {}), ('0', {'size': 7}), (' + \u0394\u03c3) / \u03c3\u2032', {}), ('0', {'size': 7}), (']', {})],
                align=WD_ALIGN_PARAGRAPH.CENTER, after=5)
add_para_before(anchor, 'The parameters adopted for this review are those of GIR Rev.2 Table 5-1 and the Vantree Summary, with the stress increase recorded in CB-GEO-007 and the register:', after=3)
param_rows = [
 ['Compression index (virgin branch, log\u2081\u2080 base)', 'Cc', '0.28', 'GIR Rev.2 Table 5-1 (p. 11); Vantree VMT-2025-0109-CON, Summary — Design Params'],
 ['Recompression index', 'Cr', '0.045', 'GIR Rev.2 Table 5-1; Vantree Summary (B-06 U3 0.045; B-08 U2 0.044)'],
 ['Initial void ratio', 'e\u2080', '0.92', 'GIR Rev.2 Table 5-1; Vantree Summary (both specimens 0.92)'],
 ['In-situ vertical effective stress at mid-clay (El. 729)', '\u03c3\u2032\u2080', '1,850 psf', 'GIR Rev.2 Table 5-1; Vantree Summary. Derivation checked in Finding 8.'],
 ['Preconsolidation pressure', '\u03c3\u2032p', '1,900 psf', 'GIR Rev.2 Table 5-1; Vantree Summary (Casagrande)'],
 ['Overconsolidation ratio', 'OCR', '1.03', 'GIR Rev.2 Table 5-1 (\u03c3\u2032p \u2212 \u03c3\u2032\u2080 \u2248 50 psf)'],
 ['Layer thickness (El. 738.0 to El. 720.0)', 'H', '18 ft', 'GIR Rev.2 §6.3 (p. 12) and Table 6-1; Vantree Summary'],
 ['Total unit weight of clay', '\u03b3', '120 pcf', 'GIR Rev.2 Table 5-1; Vantree Index Test Data Summary'],
 ['Coefficient of consolidation, virgin range (design mean)', 'cv', '4.4 \u00d7 10\u207b\u2074 cm\u00b2/s (\u2248 0.041 ft\u00b2/day)', 'Vantree Summary (B-06 U3 4.5 \u00d7 10\u207b\u2074; B-08 U2 4.3 \u00d7 10\u207b\u2074)'],
 ['Maximum drainage path, double drainage', 'Hdr', '9 ft', 'Vantree Summary; GIR Rev.2 §6.3'],
 ['Net stress increase at mid-clay under service loads', '\u0394\u03c3', '900 psf', 'CB-GEO-007 Rev.0 Sheet 2 (F12); Register Item 051'],
]
add_table_before(doc, anchor, ['Parameter', 'Symbol', 'Value', 'Source'], param_rows,
                 [2.05, 0.7, 1.35, 2.65], font=8.0, caption='Table 3-1 — Adopted geotechnical parameters')
add_para_before(anchor, [('Virgin-compression trigger. ', {'bold': True}),
 ('Because \u03c3\u2032p exceeds \u03c3\u2032\u2080 by only about 50 psf, any net stress increase of more than about 50 psf produces virgin compression along the Cc slope. A \u0394\u03c3 of 900 psf is more than an order of magnitude above that threshold, so the Cr (recompression) index is relevant only over the small 50 psf range between \u03c3\u2032\u2080 and \u03c3\u2032p.', {})], after=4)
add_para_before(anchor, [('Requirement to compute each governing footing. ', {'bold': True}),
 ('GIR §9.1 requires the calculation for each governing footing, with the stress increase at mid-depth of the clay computed for that footing\u2019s size, elevation and load, including the superposition of adjacent footings where stress bulbs overlap. The calculation under review uses a single representative \u0394\u03c3 of 900 psf described as a Boussinesq/Newmark superposition of four adjacent footings at a grid centre (CB-GEO-007 Sheet 2, rows 39\u201341), and does not present the calculation for each footing.', {})], after=4)
add_para_before(anchor, [('Time rate. ', {'bold': True}),
 ('The time for a given degree of consolidation is t = Tv \u00b7 Hdr\u00b2 / cv. With Hdr = 9 ft and the design cv = 0.0409 ft\u00b2/day, t\u2085\u2080 \u2248 390 days (about 1.1 years) and t\u2089\u2080 \u2248 1,679 days (about 4.6 years). This is consistent with the GIR statement (p. 15) that primary consolidation is expected to require "on the order of several years" to reach substantial completion.', {})], after=8)

add_subheading_before(anchor, '3.3  Conventions and document readability')
add_bullet_before(anchor, 'Dates are written MM/DD/YYYY.')
add_bullet_before(anchor, 'Elevations are U.S. Survey Feet, NAVD 88, reported to one decimal foot.')
add_bullet_before(anchor, 'Settlement is reported in inches, with negative = downward.')
add_bullet_before(anchor, 'Stresses are in psf; unit weights in pcf; concrete strength in psi; depths and layer thicknesses in feet.')
add_bullet_before(anchor, 'Compression and recompression indices are log\u2081\u2080 base.')
add_bullet_before(anchor, 'Disposition terms are VERIFIED / VERIFIED WITH COMMENT / NOT VERIFIED for design review, and ACCEPTED / REJECTED for materials acceptance. Thelbridge does not use the EOR\u2019s release terminology; release terminology belongs to the EOR.')
add_bullet_before(anchor, 'The text-extraction and OCR checks described in Section 2.3 were performed before any number was relied upon; no critical page was unreadable. Both formulas and cached values were inspected in the XLSX files.', after=8)

add_subheading_before(anchor, '3.4  Conflicts and governing source')
add_para_before(anchor, 'The following conflicts were identified. Both values and both sources are recorded, together with the governing source and the reason.', after=3)
conflict_rows = [
 ['Differential-settlement criterion',
  'CB-GEO-007 Rev.0, Cover B24\u2013B25 and Sheet 3 row 67: 0.5 in between adjacent footings; angular-distortion limit 1/500. (Sheet 3 F61 records the computed 1/2,150 distortion, not the criteria.)',
  'Spec 31 20 00 Rev.3, Art. 3.6.A: 0.5 in maximum over 30 ft (equivalent angular distortion about 1/720).',
  'Spec 31 20 00 Rev.3 Art. 3.6.A governs; DBM Rev.2 §7.3 adopts it. The 1/500 value is not the contract criterion and is less stringent.'],
 ['Block C footing geometry \u2014 calculation versus drawings',
  'CB-GEO-007 Sheet 2: design underside El. 740.5; representative footings 8.5 \u00d7 8.5 ft to 10.5 \u00d7 10.5 ft; q_net 3,450\u20133,730 psf; note citing "S-101 Rev.2 (09/12/2025)".',
  'Sheet S-201 Rev.4, Detail 3/S-201: typical interior footing 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033, 2\u2032-0\u2033 thick, top El. 748.0, underside El. 746.0, 4,000 psf net allowable. Sheet S-101 Rev.4 refers to S-201/3 and provides no individual footing schedule.',
  'The current sealed drawings govern construction geometry. The EOR must reconcile CB-GEO-007 to them or revise the drawings. The calculation\u2019s \u0394\u03c3 = 900 psf is not demonstrated to correspond to the current geometry.'],
 ['Block C footing geometry \u2014 field record versus drawings',
  'Settlement Monitoring Records — Block C, "Monitoring Points" sheet: footings 8.5 ft \u00d7 8.5 ft \u00d7 30 in, 9.5 ft \u00d7 9.5 ft \u00d7 30 in and 10.5 ft \u00d7 10.5 ft \u00d7 36 in \u2014 consistent with the CB-GEO-007 size range, not with Detail 3/S-201.',
  'Sheet S-201 Rev.4, Detail 3/S-201: 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033 \u00d7 2\u2032-0\u2033 typical, underside El. 746.0.',
  'The drawings govern the design, but the field record does not match them. An as-built survey of Block C footing sizes, locations and underside elevations is required (Section 5 action 4) before the geometry can be treated as resolved.'],
 ['Sample elevations',
  'CB-GEO-007 Sheet 5: B-06 U3 at El. 727.5; B-08 U2 at El. 731.0.',
  'Vantree VMT-2025-0109-CON, cover sheet and specimen sheets; GIR Rev.2 §4.2 and §5.2; Boring Logs B-06 (p. 9) and B-08 (p. 11); Vantree Index Test Data rows B-06 U3 and B-08 U2: nominal El. 729.5 and El. 728.7.',
  'The Vantree/GIR primary records govern. The calculation contains transcription errors. The parameter values themselves are correctly taken from Vantree; the error affects traceability, not the adopted Cc, e\u2080 or \u03c3\u2032p values.'],
 ['In-situ effective stress \u03c3\u2032\u2080',
  'GIR Rev.2 Table 5-1 and Vantree Summary: 1,850 psf at El. 729, stated as "computed from profile, water table El. 742.0".',
  'Independent check using GIR design unit weights (118 pcf sand, 120 pcf clay) and the design water table El. 742.0: about 1,685 psf hydrostatically; about 1,810 psf with linear head interpolation from El. 742.0 at the clay top to El. 738.0 at the clay base. Neither reproduces 1,850 psf.',
  '1,850 psf is the adopted geotechnical design value and governs the current calculation unless Kelbrook clarifies otherwise. Kelbrook should confirm the basis. Even at 1,685 psf the two-stage calculation gives about 4.47 in, still far above 1.0 in.'],
 ['Criteria source',
  'CB-GEO-007 Cover B26: "AISC Design Guide 3; Bjerrum limits; Owner\u2019s Basis of Design memo (Rev.1, 06/12/2025)".',
  'DBM CB-DBM-001 Rev.2, §7.3 (p. 8): settlement checked in CB-GEO-007 under service-level combinations, with tolerances established in Spec 31 20 00 Article 3.6. No Owner\u2019s Basis of Design memo Rev.1 dated 06/12/2025 is in the record; DBM Rev.1 is dated 07/18/2025 and is superseded by Rev.2.',
  'Spec 31 20 00 Rev.3 Art. 3.6 and DBM Rev.2 §7.3 govern. AISC Design Guide 3 and Bjerrum are not the contract criteria.'],
 ['Allowable bearing citation',
  'CB-GEO-007 Sheet 2 notes: 4,000 psf "per Kelbrook GIR Rev.2, §5.4".',
  'GIR Rev.2 has no §5.4 and states no 4,000 psf value. Sheet S-201 Rev.4 Detail 3 states 4,000 psf net; DBM Rev.2 §9 states 4,000 psf net at El. 748 \u00b1 2 ft.',
  'S-201 Rev.4 Detail 3 governs the stated value; DBM Rev.2 §9 corroborates it. The GIR section citation is a documentation error.'],
 ['Drawing reference \u2014 S-101 revision',
  'CB-GEO-007 Sheet 2 note: "S-101 Foundation Plan Rev.2 (09/12/2025)".',
  'Record S-101 Rev.2 is dated 12/12/2025 and is superseded by Rev.4 dated 05/29/2026.',
  'S-101 Rev.4 governs. The calculation cites a drawing revision and date that do not exist in the record.'],
 ['Soil modulus sources for the immediate-settlement check',
  'CB-GEO-007 Sheet 3 A14: sand Es \u2248 130 tsf "from Kelbrook GIR §5.2"; A15: clay Es \u2248 150 tsf "from Vantree CU-triaxial back-figured Eu".',
  'GIR §5.2 is one-dimensional consolidation testing and reports no soil modulus. The Vantree report VMT-2025-0109-CON contains D2435 consolidation and index testing only, with no CU triaxial testing; GIR §6.3 reports UU triaxial Su = 900\u20131,100 psf, not a CU modulus.',
  'The GIR governs soil parameters. The source of both moduli must be documented or the immediate settlement re-evaluated. This does not change the conclusion, because consolidation alone exceeds the tolerance.'],
 ['Coefficient of consolidation cv',
  'CB-GEO-007 Sheet 5: cv = 4.5 \u00d7 10\u207b\u2074 cm\u00b2/s \u2248 0.042 ft\u00b2/day.',
  'Vantree Summary: design mean 4.4 \u00d7 10\u207b\u2074 cm\u00b2/s (B-06 U3 4.5 \u00d7 10\u207b\u2074; B-08 U2 4.3 \u00d7 10\u207b\u2074) \u2248 0.041 ft\u00b2/day.',
  'Vantree Summary governs for the design mean. cv affects the rate of consolidation, not its ultimate magnitude; the difference is not material.'],
 ['Monitoring point designation',
  'Monthly Progress Report No. 14, §9, Figure 9-5: "Block C settlement monitoring station SM-3".',
  'Settlement Monitoring Records — Block C: points MP-1 through MP-12; maximum \u22120.61 in at MP-7.',
  'The Settlement Monitoring Records govern. The 0.61 in value corresponds to MP-7; the designation in the next progress report should be corrected.'],
 ['Atterberg limits',
  'GIR Rev.2 §5.1: LL 34\u201339, PL 17\u201320, PI 15\u201319.',
  'Vantree Index Test Data, B-06 U3 and B-08 U2 and the CL samples generally: LL 40\u201341, PL 19\u201320, PI 21.',
  'The Vantree primary laboratory data govern. Not used in the settlement calculation; record correction only.'],
 ['Register source for the settlement tolerance',
  'Thelbridge Verification Register — Package A, REFERENCE VALUES rows 27\u201328: total 1 in and differential 0.5 in, each recorded "from Calculation CB-GEO-007".',
  'Spec 31 20 00 Rev.3 Art. 3.6.A and DBM Rev.2 §7.3 (p. 8).',
  'The Specification governs. The register should cite Spec 31 20 00 Rev.3 Article 3.6.A as the source of the tolerance, not the calculation being verified.'],
 ['Submittal record for CB-GEO-007',
  'CB-GEO-007 Rev.0 is dated 09/30/2025 and is referenced in DBM Rev.2 §10 (p. 10).',
  'Submittal Register — Package A (last updated 07/13/2026) contains no entry for CB-GEO-007.',
  'The calculation should be transmitted and logged as a record submittal with its next revision. This is a document-control observation, not a technical basis.'],
]
add_table_before(doc, anchor, ['Subject', 'Source A value', 'Source B value', 'Governing source and reason'],
                 conflict_rows, [1.05, 1.95, 2.0, 1.75], font=7.6,
                 caption='Table 3-2 — Conflicts recorded and governing source')

add_subheading_before(anchor, '3.5  Exclusions and limitations')
add_para_before(anchor, 'This memorandum is limited to the long-term settlement verification of the Block C spread footings and reconciliation with the Block C monitoring record. It is not:', after=3)
add_bullet_before(anchor, 'a bearing-capacity verification of the upper sand;')
add_bullet_before(anchor, 'a construction acceptance of the Block C footings or subgrade;')
add_bullet_before(anchor, 'a review of Block B pile design (Item 049), basement mat buoyancy (Item 050), podium deflection (Item 055), waterproofing or seepage (Item 056), or concrete and reinforcing acceptance (Items 052\u2013054 and 057);')
add_bullet_before(anchor, 'a review of the Contractor\u2019s means and methods or temporary works;')
add_bullet_before(anchor, 'a finding of structural life-safety deficiency. The issue is a serviceability exceedance; it requires a design disposition before additional Block C load is applied.', after=5)
add_para_before(anchor, 'The following standards are incorporated by reference to the extent cited in the governing documents: ASTM D2435/D2435M-11 (reaffirmed 2020) for one-dimensional consolidation testing; ASTM D1587 for thin-walled Shelby-tube sampling; ASTM D2487, D4318, D2216, D854 and D7263 for classification, index testing and unit-weight determination; and ACI 318-19 and ASCE 7-16 for structural design basis and loads per DBM Rev.2. The foundation settlement tolerance itself is set by Specification 31 20 00 Rev.3 Article 3.6.', after=8)

# =====================================================================
# 4. FINDINGS
# =====================================================================
add_heading_before(anchor, '4.  FINDINGS', before=9)
add_para_before(anchor, 'Nine findings are recorded. Each cites the document and the page, sheet or row on which it rests. The findings are summarised below and then set out in full.', after=3)
summary_rows = [
 ['1', 'Consolidation settlement omitted from CB-GEO-007', 'The calculation is incomplete. It does not address the mechanism that governs Block C settlement and cannot demonstrate compliance with the total-settlement criterion.'],
 ['2', 'Omitted consolidation settlement at \u0394\u03c3 = 900 psf', 'About 5.42 in using the GIR equation and the project-record parameters. The computation reproduces GIR Table 8-1. The two-stage Cr/Cc result is about 5.12 in.'],
 ['3', 'Comparison with the total-settlement tolerance', 'About 5.4 times the 1.0 in tolerance on consolidation alone; about 6.3 times combined with the 0.90 in immediate settlement. The calculation\u2019s "SATISFACTORY" conclusion is invalid.'],
 ['4', 'Monitoring record', '0.61 in at MP-7 on 06/26/2026, with the rate increasing. Consistent with ongoing primary consolidation; it does not validate a 0.9 in total and does not show that the 1.0 in criterion will be met.'],
 ['5', 'Differential settlement', 'Not verified. The calculation\u2019s 0.20 in differential considers immediate settlement only; the 0.5 in over 30 ft criterion is not demonstrated and the calculation\u2019s 1/500 limit is not the contract criterion.'],
 ['6', 'Calculation geometry against the current sealed drawings', 'Unreconciled: the calculation uses underside El. 740.5 and 8.5\u201310.5 ft footings; S-201 Rev.4 Detail 3 shows 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033 at underside El. 746.0. \u0394\u03c3 = 900 psf is not shown to represent the current design.'],
 ['7', 'Parameter-transcription and document-control errors', 'Sample elevations, section citations, drawing revision and criteria source are incorrect. The adopted Cc, Cr, e\u2080 and \u03c3\u2032p values are correct; the errors must be corrected in the revision.'],
 ['8', 'Derivation of \u03c3\u2032\u2080 = 1,850 psf', 'Not reproducible from the GIR profile and design water table (independent check 1,685 psf hydrostatic, 1,810 psf with head interpolation). Kelbrook should clarify; the disposition is unaffected.'],
 ['9', 'Data limitations and record corrections', 'No undisturbed consolidation sample from Block C; secondary compression not quantified; Atterberg and monitoring-point designation corrections required.'],
]
add_table_before(doc, anchor, ['Finding', 'Subject', 'Result'], summary_rows, [0.7, 1.75, 4.3],
                 font=8.0, align_center_cols=(0,), caption='Table 4-1 — Summary of findings')

# ---------------- Finding 1 ----------------
add_subheading_before(anchor, 'Finding 1 \u2014 The settlement calculation is incomplete; it omits the controlling long-term consolidation mechanism.', before=8)
add_para_before(anchor, [('CB-GEO-007 Rev.0, Sheet 4 (Consolidation)', {'bold': True}),
 (' contains a parameter table in which every value is shown as "\u2014" (in-situ effective stress \u03c3\u2032\u2080 at B7, stress increase \u0394\u03c3 at B8, preconsolidation \u03c3\u2032p at B9, layer thickness H at B10, compression index Cc at B11, initial void ratio e\u2080 at B12 and Result at B13) and a single statement at cell B15:', {})], after=4)
add_para_before(anchor, [('"Not computed. Serviceability taken from the immediate settlement result on Sheet 3."', {'italic': True})],
                left=0.35, after=4)
add_para_before(anchor, 'The sheet therefore records no consolidation calculation and no consolidation result. It is a stub, not a computation.', after=4)
add_para_before(anchor, [('GIR Rev.2 §8.1 (report pp. 14\u201315)', {'bold': True}),
 (' prescribes the one-dimensional consolidation equation and states that any net stress increase greater than about 50 psf produces virgin compression of the normally-consolidated clay. ', {}),
 ('GIR Rev.2 §9.1 (report pp. 16\u201317)', {'bold': True}),
 (' then requires the Structural Engineer of Record to "explicitly compute consolidation settlement of the clay under the stress increase q at mid-depth of the clay caused by each governing footing, using the parameters in Table 5-1" and to reconcile the result against the total and differential settlement tolerances. ', {}),
 ('DBM Rev.2 §7.3 (p. 8)', {'bold': True}),
 (' identifies "settlement of the clay layer" as the serviceability consideration checked in CB-GEO-007.', {})], after=4)
add_para_before(anchor, [('The calculation is also internally inconsistent about its own scope. Its Cover (B20) describes the scope as "Verify serviceability settlement of Block C spread footings founded on Stratum 2 (CL clay, El. 738.0 \u2013 El. 720.0)", and Sheet 5 (A21) states that the "Governing serviceability check is presented on Sheet 3". The calculation therefore recognises that the clay governs, yet it does not compute the clay consolidation.', {})], after=4)
add_para_before(anchor, [('Finding 1. ', {'bold': True}),
 ('CB-GEO-007 Rev.0 does not address the controlling settlement mechanism and cannot demonstrate compliance with the 1.0 in total-settlement criterion. This finding alone is sufficient for a determination of NOT VERIFIED.', {})], after=8)

# ---------------- Finding 2 ----------------
add_subheading_before(anchor, 'Finding 2 \u2014 Using the GIR\u2019s own formula and the project-record parameters, the omitted consolidation settlement is about 5.42 in at \u0394\u03c3 = 900 psf.', before=8)
add_para_before(anchor, 'The calculation has been performed independently using the GIR Rev.2 §8.1 equation, the GIR Table 5-1 parameters and the stress increase recorded in CB-GEO-007 and in Item 051 of the register:', after=3)
f2_rows = [
 ['Compression index', 'Cc = 0.28', 'GIR Rev.2 Table 5-1 (p. 11); Vantree VMT-2025-0109-CON, Summary'],
 ['Layer thickness', 'H = 18 ft', 'GIR Rev.2 §6.3 (p. 12) and Table 6-1; Vantree Summary'],
 ['Initial void ratio', 'e\u2080 = 0.92', 'GIR Rev.2 Table 5-1; Vantree Summary'],
 ['In-situ effective stress at El. 729', '\u03c3\u2032\u2080 = 1,850 psf', 'GIR Rev.2 Table 5-1; Vantree Summary'],
 ['Stress increase at mid-layer', '\u0394\u03c3 = 900 psf', 'CB-GEO-007 Sheet 2 (F12); Register Item 051'],
 ['Computed consolidation settlement', [('S',{}),('c',{'size':6}),(' = 5.42 in',{'bold':True})], 'Computed from the GIR equation'],
]
add_table_before(doc, anchor, ['Parameter', 'Value', 'Source'], f2_rows, [2.0, 1.5, 3.25], font=8.5,
                 caption='Table 4-2 — Consolidation settlement at \u0394\u03c3 = 900 psf')
add_para_before(anchor, 'Working:', after=2, keep_next=True)
add_bullet_before(anchor, [('C', {}), ('c', {'size': 7}), ('\u00b7H/(1+e', {}), ('0', {'size': 7}), (') = 0.28 \u00d7 18 / 1.92 = ', {}), ('2.625 ft', {'bold': True})])
add_bullet_before(anchor, [('(\u03c3\u2032', {}), ('0', {'size': 7}), (' + \u0394\u03c3)/\u03c3\u2032', {}), ('0', {'size': 7}), (' = (1,850 + 900)/1,850 = 2,750/1,850 = ', {}), ('1.48649', {'bold': True})])
add_bullet_before(anchor, [('log', {}), ('10', {'size': 7}), ('(1.48649) = ', {}), ('0.17216', {'bold': True})])
add_bullet_before(anchor, [('S', {}), ('c', {'size': 7}), (' = 2.625 \u00d7 0.17216 = 0.45192 ft = ', {}), ('5.42 in', {'bold': True})], after=5)
add_para_before(anchor, [('Cross-check against GIR Rev.2 Table 8-1. ', {'bold': True}),
 ('The same equation, evaluated over the stress increases tabulated in GIR Table 8-1, reproduces the published values within their 0.1 in rounding:', {})], after=3)
f2b_rows = [
 ['100', '0.7', '0.72'],
 ['300', '2.1', '2.06'],
 ['600', '3.8', '3.84'],
 ['900', 'not tabulated', [('5.42', {'bold': True})]],
 ['1,000', '5.9', '5.91'],
 ['1,200', '6.8', '6.84'],
]
add_table_before(doc, anchor, ['q at mid-clay (psf)', 'GIR Table 8-1 Sc (in)', 'Computed Sc (in)'], f2b_rows,
                 [2.0, 2.1, 2.1], font=8.5, align_center_cols=(0,1,2),
                 caption='Table 4-3 — Reproduction of GIR Rev.2 Table 8-1 (report p. 15)')
add_para_before(anchor, 'At q = 900 psf the computed value of 5.42 in lies between the tabulated 3.8 in at 600 psf and 5.9 in at 1,000 psf. Linear interpolation between those points would give 5.38 in, close to the exact result over this narrow interval; the exact equation governs, as GIR Table 8-1 notes that the relationship scales with log\u2081\u2080 of the stress ratio and that linear interpolation is not appropriate in general.', after=4)
add_para_before(anchor, [('Two-stage C', {'bold': True}), ('r', {'size': 7}), ('/C', {'bold': True}), ('c', {'size': 7}), (' check. ', {'bold': True}),
 ('A more rigorous calculation applies Cr = 0.045 over the small recompression range from \u03c3\u2032\u2080 = 1,850 psf to \u03c3\u2032p = 1,900 psf and Cc = 0.28 above \u03c3\u2032p: stage 1 = 0.421875 \u00d7 log\u2081\u2080(1,900/1,850) = 0.00489 ft = 0.06 in; stage 2 = 2.625 \u00d7 log\u2081\u2080(2,750/1,900) = 0.42152 ft = 5.06 in; total = ', {}),
 ('5.12 in', {'bold': True}),
 ('. This is not materially different from the 5.42 in result, and the GIR\u2019s direct Cc formula is the governing method because \u03c3\u2032p is only about 50 psf above \u03c3\u2032\u2080.', {})], after=4)
add_para_before(anchor, [('Finding 2. ', {'bold': True}),
 ('The long-term consolidation settlement omitted from CB-GEO-007 is about 5.42 in at \u0394\u03c3 = 900 psf using the GIR\u2019s own equation and the project-record parameters. The result is confirmed by the GIR Table 8-1 cross-check and is not sensitive to the choice between the direct Cc and two-stage Cr/Cc methods.', {})], after=8)

# ---------------- Finding 3 ----------------
add_subheading_before(anchor, 'Finding 3 \u2014 The computed settlement exceeds the total-settlement tolerance by a wide margin; the calculation\u2019s "SATISFACTORY" conclusion is invalid.', before=8)
add_para_before(anchor, [('CB-GEO-007 Rev.0, Sheet 3, row 70', {'bold': True}),
 (' concludes:', {})], after=3)
add_para_before(anchor, [('"Immediate elastic settlement of Block C spread footings computed by the Schmertmann method yields a maximum total settlement of 0.9 in and a maximum differential of 0.2 in between adjacent footings. Both values lie within the 1.0 in total / 0.5 in differential tolerance established in the Owner\u2019s Basis of Design. Block C spread footing serviceability \u2014 SATISFACTORY."', {'italic': True})],
                left=0.35, after=4)
add_para_before(anchor, [('Specification 31 20 00 Rev.3, Article 3.6.A', {'bold': True}),
 (' sets the total settlement at 1.0 in maximum. Comparing that criterion with the calculation\u2019s immediate settlement and the omitted consolidation settlement:', {})], after=3)
f3_rows = [
 ['Immediate settlement (CB-GEO-007 Sheet 3, cell F34 and row 50 maximum)', '0.90 in'],
 ['Long-term consolidation (GIR Rev.2 §8.1 method, \u0394\u03c3 = 900 psf)', [('5.42 in', {'bold': True})]],
 ['Combined total (order of magnitude; some overlap possible between immediate and initial consolidation)', [('about 6.32 in', {'bold': True})]],
 ['Total-settlement tolerance (Spec 31 20 00 Rev.3 Art. 3.6.A)', '1.0 in'],
 ['Utilisation \u2014 consolidation alone', [('about 5.4\u00d7', {'bold': True})]],
 ['Utilisation \u2014 combined total', [('about 6.3\u00d7', {'bold': True})]],
]
add_table_before(doc, anchor, ['Component', 'Value'], f3_rows, [4.6, 2.15], font=8.5,
                 caption='Table 4-4 — Settlement compared with the total-settlement tolerance')
add_para_before(anchor, 'The consolidation component alone is more than five times the tolerance. Even if part of the 0.90 in immediate settlement overlaps with the initial consolidation \u2014 the Schmertmann sublayers 3 to 6 lie within the clay (CB-GEO-007 Sheet 3, rows 22\u201325) \u2014 the consolidation alone governs the failure of the criterion. Deducting the entire 0.90 in immediate settlement from the combined total would still leave 5.42 in, or 5.4 times the tolerance.', after=4)
add_para_before(anchor, [('Stress increase that would satisfy the tolerance. ', {'bold': True}),
 ('Solving the GIR equation for the mid-clay stress increase that produces 1.0 in of consolidation settlement gives \u0394\u03c3 \u2248 140 psf: 1.0/12 = 0.08333 ft = 2.625 \u00d7 log\u2081\u2080(1 + \u0394\u03c3/1,850), so log\u2081\u2080(1 + \u0394\u03c3/1,850) = 0.031746, 1 + \u0394\u03c3/1,850 = 1.0757 and \u0394\u03c3 = 140.3 psf. No practicable spread-footing arrangement at Block C can reduce the mid-clay stress increase from 900 psf to 140 psf; GIR Table 8-1 gives 2.1 in at 300 psf and 0.7 in at 100 psf. This is why adjusting footing sizes alone is unlikely to cure the issue and why the EOR must evaluate the alternatives identified in GIR §9.1 (footing resizing or combining, a mat, or a deep-foundation alternative).', {})], after=4)
add_para_before(anchor, [('Supplementary check within the calculation\u2019s own Schmertmann method. ', {'bold': True}),
 ('Sheet 3 (row 8) uses C\u2082 = 1.00, the short-term value corresponding to t = 0.1 yr. At the 6.4-month interval represented by the latest monitoring round (0.537 yr), C\u2082 = 1 + 0.2 log\u2081\u2080(0.537/0.1) = 1.146, so the calculation\u2019s own immediate settlement becomes 0.90 \u00d7 1.146 = 1.03 in \u2014 already above the 1.0 in tolerance before any consolidation is counted. The use of C\u2082 = 1.00 is therefore not a serviceability-relevant value, and the 0.90 in figure understates even the immediate component at the time of the monitoring record.', {})], after=4)
add_para_before(anchor, [('Reliability of the 0.90 in immediate settlement. ', {'bold': True}),
 ('CB-GEO-007 Sheet 3 attributes the clay modulus (Es \u2248 150 tsf) to "Vantree CU-triaxial back-figured Eu" (A15) and the sand modulus (Es \u2248 130 tsf) to "Kelbrook GIR §5.2" (A14). The Vantree report VMT-2025-0109-CON contains D2435 consolidation and index testing only; it reports no CU-triaxial modulus. GIR §5.2 is the one-dimensional consolidation testing section and reports no soil modulus; GIR §6.3 reports UU triaxial Su = 900\u20131,100 psf, not a CU modulus. The source of the clay modulus should be documented or the immediate settlement re-evaluated. This affects the reliability of the 0.90 in immediate value but does not affect the conclusion, because consolidation alone exceeds the tolerance.', {})], after=4)
add_para_before(anchor, [('The internal arithmetic of Sheet 3 is correct. ', {'bold': True}),
 ('For F-C6 the sublayer sum \u03a3(Iz\u00b7\u0394z/Es) = 0.046808 ft/tsf over 21 ft, C\u2081 = 0.86 (from \u03c3\u2032\u2080 = 1,027 psf at the assumed footing base), C\u2082 = 1.00 and \u0394q = 3,730 psf = 1.865 tsf, giving S\u1d62 = 0.86 \u00d7 1.00 \u00d7 1.865 \u00d7 0.046808 = 0.07507 ft = 0.90 in. The problem is not the arithmetic of Sheet 3; it is that Sheet 3 computes only the immediate component and that Sheet 4 computes nothing.', {})], after=4)
add_para_before(anchor, [('Finding 3. ', {'bold': True}),
 ('The computed settlement exceeds the 1.0 in total-settlement tolerance by about 5.4 times on consolidation alone and by about 6.3 times on the combined total. The "SATISFACTORY" conclusion on Sheet 3 is invalid because it is based only on the immediate component and, even then, uses a short-term C\u2082 factor.', {})], after=8)

# ---------------- Finding 4 ----------------
add_subheading_before(anchor, 'Finding 4 \u2014 The monitoring record is consistent with ongoing primary consolidation and inconsistent with a total settlement limited to the immediate component.', before=8)
add_para_before(anchor, [('Settlement Monitoring Records \u2014 Block C, "Readings" sheet, Round 15, 06/26/2026', {'bold': True}),
 (' records a maximum cumulative settlement of ', {}), ('\u22120.61 in at MP-7', {'bold': True}),
 (' (interior footing FTG-C7, column C-7, recorded as the heaviest tributary load). The "Readings" sheet, rows 24\u201337, gives the round-to-round increments at MP-7; the early and recent intervals are:', {})], after=3)
f4_rows = [
 ['12/12/2025 \u2192 12/26/2025', '14', '\u22120.03', '\u22120.00214'],
 ['12/26/2025 \u2192 01/09/2026', '14', '\u22120.03', '\u22120.00214'],
 ['01/09/2026 \u2192 01/23/2026', '14', '\u22120.03', '\u22120.00214'],
 ['\u2026', '\u2026', '\u2026', '\u2026'],
 ['05/15/2026 \u2192 05/29/2026', '14', '\u22120.06', '\u22120.00429'],
 ['05/29/2026 \u2192 06/12/2026', '14', '\u22120.06', '\u22120.00429'],
 ['06/12/2026 \u2192 06/26/2026', '14', '\u22120.07', [('\u22120.00500', {'bold': True})]],
]
add_table_before(doc, anchor, ['Interval', 'Days', '\u0394 settlement (in)', 'Rate (in/day)'], f4_rows,
                 [2.5, 0.8, 1.6, 1.85], font=8.5, align_center_cols=(1,2,3),
                 caption='Table 4-5 — MP-7 round-to-round settlement rate (Readings sheet, rows 24\u201337)')
add_para_before(anchor, [('The "Trend Chart" sheet annotation', {'bold': True}),
 (' records: "Slope increasing over the observation window; rate not decreasing. Curvature is downward (concave). Curve has not entered a decelerating (concave-up) phase through the latest reading of 06/26/2026." The "Cover" sheet (A34\u2013A36) records that round-to-round settlement has not stabilized and that the incremental settlement in the most recent three rounds is equal to or greater than that in the first three rounds. The "Notes" sheet records that the baseline round of 12/12/2025 was established with pins in finished column pedestals ', {}),
 ('after the footings were complete and backfilled', {'italic': True}), ('.', {})], after=4)
add_para_before(anchor, 'Working:', after=2, keep_next=True)
add_bullet_before(anchor, '0.61 in is 61% of the 1.0 in total tolerance.')
add_bullet_before(anchor, '0.61 in is 68% of the 0.90 in maximum immediate settlement computed for F-C6, and 74% of the 0.82 in immediate settlement computed for F-C7 (CB-GEO-007 Sheet 3, rows 43\u201344) \u2014 the footing at MP-7.')
add_bullet_before(anchor, 'At the current rate of 0.0050 in/day, the remaining 0.39 in to 1.0 in would be consumed in about 78 days, around 09/12/2026, even before the much larger computed consolidation is realised. This is an indicative linear projection, not a prediction; the actual curve depends on load and on consolidation.')
add_bullet_before(anchor, 'At the same constant rate, reaching the computed 5.42 in would take about 963 days (about 2.6 years) from 06/26/2026. That is consistent with the GIR statement (p. 15) that primary consolidation should require "on the order of several years".')
add_bullet_before(anchor, 'The 0.61 in is only about 11% of the computed ultimate consolidation settlement of 5.42 in \u2014 an early stage of the process. The staged loading recorded in the "Notes" sheet (Level-1 column and Level-2 slab framing 01\u201302/2026; Level-2 CMU partitions and Level-3/roof framing 03\u201305/2026; podium slab-on-grade 06/2026) means the full Block C load had not been applied at the time of the reading.')
add_bullet_before(anchor, [('The 0.61 in is post-baseline only. ', {'bold': True}),
 ('Because the baseline was set after the footings were complete and backfilled, any immediate settlement that occurred before 12/12/2025 is additional. The record does not quantify that pre-baseline settlement, so the 0.61 in is a lower bound on total movement.', {})], after=5)
add_para_before(anchor, [('Time-rate context. ', {'bold': True}),
 ('With cv = 0.0409 ft\u00b2/day (the Vantree design mean of 4.4 \u00d7 10\u207b\u2074 cm\u00b2/s) and a double-drainage path Hdr = 9 ft, t\u2085\u2080 \u2248 0.197 \u00d7 81/0.0409 \u2248 390 days (about 1.1 years) and t\u2089\u2080 \u2248 0.848 \u00d7 81/0.0409 \u2248 1,679 days (about 4.6 years). The 06/26/2026 record is 196 days (about 6.4 months) after baseline, or about 0.50 t\u2085\u2080. The record is therefore early in primary consolidation, and the measured settlements are consistent with a consolidation process that has not yet run its course.', {})], after=4)
add_para_before(anchor, [('Reliability of the record. ', {'bold': True}),
 ('The record is of good quality: readings were taken by precise closed-loop differential leveling with a Leica LS15 and Invar staff; all 15 rounds closed on BM-SITE-A1 within the 0.004 ft\u221aK tolerance; independent recovery from BM-SITE-A2 varied by not more than 0.003 ft (Cover, A31); and no pin disturbance was observed (Notes, A6). The readings are therefore suitable for trend assessment. The differential precision of \u00b10.01 in should be borne in mind when considering small point-to-point differences.', {})], after=4)
add_para_before(anchor, [('Finding 4. ', {'bold': True}),
 ('The monitoring record is consistent with ongoing primary consolidation and inconsistent with a total settlement limited to the immediate component. It does not validate the calculation\u2019s 0.9 in total settlement, and it does not show that the 1.0 in criterion will be met; the 0.61 in is an intermediate, still-accelerating reading in a process expected to run for several years.', {})], after=8)

# ---------------- Finding 5 ----------------
add_subheading_before(anchor, 'Finding 5 \u2014 Differential settlement is not verified; the calculation\u2019s 0.20 in differential considers only immediate settlement.', before=8)
add_para_before(anchor, [('CB-GEO-007 Rev.0, Sheet 3, rows 55\u201367', {'bold': True}),
 (' computes a maximum differential of 0.20 in for the F-C6 to F-C12 diagonal pair, with an angular distortion of 1/2,150, and compares it to 0.5 in and to an angular-distortion limit of 1/500 (Cover B24\u2013B25; Sheet 3 row 67). ', {}),
 ('Specification 31 20 00 Rev.3 Art. 3.6.A (p. 5 of 6)', {'bold': True}),
 (' requires differential settlement of 0.5 in maximum over 30 ft, equivalent to an angular distortion of about 1/720 \u2014 more stringent than the calculation\u2019s 1/500, which corresponds to 0.72 in over 30 ft.', {})], after=4)
add_para_before(anchor, [('Because consolidation settlement is logarithmic in stress increase, the footing-to-footing variation in \u0394\u03c3 will produce a consolidation differential that the calculation never computes. ', {}),
 ('GIR Table 8-1', {'bold': True}),
 (' shows the sensitivity: 300 psf gives 2.1 in and 600 psf gives 3.8 in \u2014 a 1.7 in spread for a 300 psf difference in stress increase. A Block C footing layout with the same 8.5\u201310.5 ft size range and varying edge, corner and interior loads will have a comparable variation in \u0394\u03c3 at mid-clay, so a consolidation differential of the same order as the total settlement is plausible. The calculation does not demonstrate otherwise.', {})], after=4)
add_para_before(anchor, [('The current monitoring differential is small: MP-6 records \u22120.58 in and MP-7 \u22120.61 in on 06/26/2026, a difference of about 0.03 in over the 26 ft grid spacing between columns C-6 and C-7. That is close to the \u00b10.01 in differential precision of the survey and, more importantly, it is an early reading. The record does not demonstrate that the differential will remain within 0.5 in over 30 ft as consolidation proceeds, particularly because the differential between an interior footing and a corner or edge footing is driven by the difference in \u0394\u03c3, not by the difference in immediate settlement.', {})], after=4)
add_para_before(anchor, [('Finding 5. ', {'bold': True}),
 ('Differential settlement is not verified. The calculation\u2019s 0.20 in differential considers only immediate settlement, and its 1/500 angular-distortion limit is not the contract criterion. The 0.5 in over 30 ft criterion is not demonstrated, either by calculation or by the early monitoring record.', {})], after=8)

# ---------------- Finding 6 ----------------
add_subheading_before(anchor, 'Finding 6 \u2014 The calculation geometry is not reconciled with the current sealed drawings.', before=8)
add_para_before(anchor, [('CB-GEO-007 Rev.0, Sheet 2', {'bold': True}),
 (' uses a design footing underside of El. 740.5 (F6), representative footings from 8.5 \u00d7 8.5 ft to 10.5 \u00d7 10.5 ft, and net bearing pressures of 3,450\u20133,730 psf (G20\u2013G31). Its note at A37 references "structural drawing S-101 Foundation Plan Rev.2 (09/12/2025)". ', {}),
 ('Sheet S-201 Rev.4, Detail 3/S-201', {'bold': True}),
 (' shows the typical interior Block C spread footing as 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033 in plan, 2\u2032-0\u2033 thick, with top of footing El. 748.0, underside El. 746.0 and allowable bearing pressure 4,000 psf net. DBM Rev.2 \u00a79 (p. 9) independently records the 4,000 psf net allowable bearing pressure at El. 748 \u00b1 2 ft. ', {}),
 ('Sheet S-101 Rev.4', {'bold': True}),
 (' states in its Block C note that the "Bottom-of-footing elevation: varies \u2014 see typical spread footing S-201/3" and that the design bearing pressure is "see typical spread footing S-201/3"; it provides no individual footing schedule.', {})], after=4)
add_para_before(anchor, [('The current sealed drawings govern construction geometry, but the calculation uses a different footing elevation (El. 740.5 against El. 746.0, a difference of 5.5 ft) and a different size range (8.5\u201310.5 ft against 7\u2032-6\u2033). The calculation\u2019s \u0394\u03c3 = 900 psf is therefore not shown to represent the current design. ', {}),
 ('The field record does not resolve the conflict: the "Monitoring Points" sheet of the Settlement Monitoring Records lists the Block C footings as 8.5 ft \u00d7 8.5 ft \u00d7 30 in, 9.5 ft \u00d7 9.5 ft \u00d7 30 in and 10.5 ft \u00d7 10.5 ft \u00d7 36 in \u2014 matching the CB-GEO-007 size range, not Detail 3/S-201.', {'bold': True}),
 (' An as-built survey is required (Section 5, action 4).', {})], after=4)
add_para_before(anchor, [('The calculation\u2019s own C\u2081 factor confirms that it is built on the El. 740.5 geometry. ', {'bold': True}),
 ('Sheet 3 (A7) states C\u2081 = 1 \u2212 0.5(\u03c3\u2032\u2080 at footing base 1,027 psf / \u0394q 3,730 psf) = 0.86. A \u03c3\u2032\u2080 of 1,027 psf corresponds to El. 740.5 (9.5 ft below the El. 750.0 grade, 1.5 ft below the water table): 9.5 \u00d7 118 \u2212 1.5 \u00d7 62.4 = 1,121 \u2212 94 = 1,027 psf. At the S-201 Rev.4 underside of El. 746.0 (4 ft below grade and 4 ft above the design water table El. 742.0), no pore-pressure deduction applies: \u03c3\u2032\u2080 = 4 \u00d7 118 = 472 psf and C\u2081 = 1 \u2212 0.5(472/3,730) = 0.94. The calculated immediate settlement would rise by about 9%, from 0.90 in to about 0.98 in \u2014 still below the 1.0 in tolerance. This is a secondary point; the controlling issue remains the omitted consolidation. For completeness, if the C\u2082 = 1.146 time factor from Finding 3 is also applied to the current-geometry C\u2081, the immediate component becomes 0.98 \u00d7 1.146 \u2248 1.12 in.', {})], after=4)
add_para_before(anchor, [('Order-of-magnitude check on the current geometry. ', {'bold': True}),
 ('Using a 2:1 stress distribution for a single 7\u2032-6\u2033 \u00d7 7\u2032-6\u2033 footing at underside El. 746.0 carrying the F-C6 service load of 432 kips (CB-GEO-007 Sheet 2, E25), the load spreads to a 24.5 ft \u00d7 24.5 ft area at mid-clay El. 729 (17 ft below the footing base), giving \u0394\u03c3 \u2248 432,000/(24.5\u00b2) \u2248 720 psf. The GIR equation then gives Sc \u2248 2.625 \u00d7 log\u2081\u2080(2,570/1,850) \u00d7 12 \u2248 4.50 in, still about 4.5 times the tolerance. This is an order-of-magnitude check only and is not a verified result: it ignores adjacent-footing superposition, which would increase \u0394\u03c3, and it assumes the full service load is applied to the typical footing. The EOR must perform the actual calculation for each governing footing.', {'italic': False})], after=4)
add_para_before(anchor, [('Finding 6. ', {'bold': True}),
 ('The calculation geometry is not reconciled with the current sealed drawings, and the field record does not match the drawings either. The EOR must reconcile the calculation to S-101/S-201 Rev.4 or revise the drawings. Even if a more favourable current geometry reduces \u0394\u03c3, the threshold for 1.0 in is only about 140 psf and GIR Table 8-1 gives 2.1 in at 300 psf, so the deficiency is not cured by geometry alone.', {})], after=8)

# ---------------- Finding 7 ----------------
add_subheading_before(anchor, 'Finding 7 \u2014 The calculation contains parameter-transcription and document-control errors that must be corrected in the revision.', before=8)
add_para_before(anchor, 'The following errors were identified:', after=3)
f7_rows = [
 ['1', 'Sample elevation B-06 U3: "El. 727.5" (Sheet 5, A3)',
  'Nominal El. 729.5 \u2014 GIR Rev.2 §4.2 (p. 10) and §5.2 (p. 11); Boring Log B-06 (p. 9); Vantree Index Test Data row 47; Vantree consolidation cover sheet',
  'Transcription error. Affects traceability of the sample, not the adopted parameter values.'],
 ['2', 'Sample elevation B-08 U2: "El. 731.0" (Sheet 5, A3)',
  'Nominal El. 728.7 \u2014 GIR Rev.2 §4.2 and §5.2; Boring Log B-08 (p. 11); Vantree Index Test Data row 56; Vantree consolidation cover sheet',
  'Transcription error. Affects traceability, not the adopted parameter values.'],
 ['3', 'Allowable bearing pressure "per Kelbrook GIR Rev.2, §5.4" (Sheet 2, A36)',
  'GIR Rev.2 has no §5.4 (its laboratory testing sections are §5.1 and §5.2) and states no 4,000 psf value. The 4,000 psf net value is stated on S-201 Rev.4 Detail 3 and in DBM Rev.2 §9.',
  'Incorrect section citation. The 4,000 psf value itself is correct.'],
 ['4', 'Criteria source: "AISC Design Guide 3; Bjerrum limits; Owner\u2019s Basis of Design memo (Rev.1, 06/12/2025)" (Cover, B26)',
  'No Owner\u2019s Basis of Design memo Rev.1 dated 06/12/2025 exists in the record. DBM Rev.1 is dated 07/18/2025 and is superseded by DBM Rev.2 dated 11/14/2025, whose §7.3 adopts Spec 31 20 00 Art. 3.6.',
  'Incorrect and superseded criteria source.'],
 ['5', 'Drawing reference "S-101 Foundation Plan Rev.2 (09/12/2025)" (Sheet 2, A37)',
  'The record S-101 Rev.2 is dated 12/12/2025; the current issue is Rev.4 dated 05/29/2026.',
  'Incorrect revision and date.'],
 ['6', 'Sand modulus source "Kelbrook GIR §5.2" (Sheet 3, A14)',
  'GIR §5.2 is one-dimensional consolidation testing and reports no modulus.',
  'Unsupported source. The modulus must be documented or the immediate settlement re-evaluated.'],
 ['7', 'Clay modulus source "Vantree CU-triaxial back-figured Eu" (Sheet 3, A15)',
  'Vantree report VMT-2025-0109-CON contains D2435 consolidation and index testing only; GIR §6.3 reports UU triaxial Su = 900\u20131,100 psf, not a CU modulus.',
  'Unsupported source. As above.'],
 ['8', 'Coefficient of consolidation cv = 4.5 \u00d7 10\u207b\u2074 cm\u00b2/s \u2248 0.042 ft\u00b2/day (Sheet 5, C12)',
  'Vantree Summary design mean 4.4 \u00d7 10\u207b\u2074 cm\u00b2/s (B-06 U3 4.5; B-08 U2 4.3) \u2248 0.041 ft\u00b2/day',
  'Minor. Affects rate only, not ultimate magnitude.'],
 ['9', 'Sheet cross-reference: S-101 Rev.4 Block C note directs reinforcement to "S-201/5"',
  'S-201 Rev.4 Detail 5 is the basement mat edge thickening at column. The Block C typical spread footing is Detail 3/S-201. S-101 Rev.4\u2019s Reference Notes also cite S-201/1 as the mat section and S-201/2 as mat reinforcement, whereas the S-201 index assigns those titles to Details 1 and 2.',
  'Drawing cross-reference correction required by the EOR; does not affect the settlement result.'],
 ['10', 'CB-GEO-007 Rev.0 has no entry in the Submittal Register (last updated 07/13/2026)',
  'CB-GEO-007 Rev.0 is referenced in DBM Rev.2 §10 (p. 10) and is the subject of this verification.',
  'Document-control observation. The revised calculation should be transmitted and logged as a record submittal.'],
]
add_table_before(doc, anchor, ['#', 'CB-GEO-007 Rev.0 statement', 'Governing record', 'Effect'], f7_rows,
                 [0.3, 2.0, 2.55, 1.9], font=7.6, align_center_cols=(0,),
                 caption='Table 4-6 — Parameter-transcription and document-control errors')
add_para_before(anchor, [('The parameter values themselves are correct. ', {'bold': True}),
 ('Cc = 0.28, Cr = 0.045, e\u2080 = 0.92 and \u03c3\u2032p = 1,900 psf are taken correctly from Vantree VMT-2025-0109-CON, and \u03c3\u2032\u2080 = 1,850 psf is the value recorded in both GIR Table 5-1 and the Vantree Summary. The sample-elevation errors affect traceability, not the adopted values. The unsupported modulus sources (items 6 and 7) affect the reliability of the 0.90 in immediate settlement, but not the conclusion, because consolidation alone exceeds the tolerance.', {})], after=4)
add_para_before(anchor, [('Finding 7. ', {'bold': True}),
 ('The calculation contains multiple transcription and document-control errors. None of them changes the adopted Cc, Cr, e\u2080 or \u03c3\u2032p values, but all of them must be corrected in the revision, and the unsupported soil-modulus sources must be documented or the immediate settlement re-evaluated.', {})], after=8)

# ---------------- Finding 8 ----------------
add_subheading_before(anchor, 'Finding 8 \u2014 The stated \u03c3\u2032\u2080 of 1,850 psf is not reproducible from the GIR profile and design water table; Kelbrook should clarify the basis, although the disposition is unaffected.', before=8)
add_para_before(anchor, [('GIR Rev.2 Table 5-1 (p. 11)', {'bold': True}),
 (' and the ', {}), ('Vantree Summary — Design Params', {'bold': True}),
 (' both record \u03c3\u2032\u2080 = 1,850 psf at El. 729, described as "computed from profile, water table El. 742.0"; CB-GEO-007 Sheet 2 (F11) and Sheet 5 (C9) repeat the same value. An independent check using the GIR design unit weights (118 pcf for the SP-SM sand, 120 pcf for the CL clay) gives the following:', {})], after=3)
f8_rows = [
 ['Total vertical stress at El. 729', '8 ft \u00d7 118 pcf (sand above water) + 4 ft \u00d7 118 pcf (sand below water) + 9 ft \u00d7 120 pcf (clay)', '2,496 psf'],
 ['Pore pressure at El. 729, hydrostatic from water table El. 742.0', '13 ft \u00d7 62.4 pcf', '811 psf'],
 ['Effective stress \u2014 hydrostatic case', '2,496 \u2212 811', [('1,685 psf', {'bold': True})]],
 ['Pore pressure at El. 729, linear head interpolation from El. 742.0 at the clay top to El. 738.0 at the clay base', 'Head at El. 729 = 742.0 \u2212 4.0 \u00d7 9/18 = 740.0 ft; (740.0 \u2212 729.0) \u00d7 62.4 pcf', '686 psf'],
 ['Effective stress \u2014 interpolated-head case', '2,496 \u2212 686', [('1,810 psf', {'bold': True})]],
 ['Adopted design value', 'GIR Rev.2 Table 5-1; Vantree Summary', [('1,850 psf', {'bold': True})]],
]
add_table_before(doc, anchor, ['Quantity', 'Computation', 'Result'], f8_rows, [2.1, 3.1, 1.55], font=8.0,
                 caption='Table 4-7 — Independent check of \u03c3\u2032\u2080 at El. 729')
add_para_before(anchor, 'Neither the hydrostatic value of 1,685 psf nor the interpolated-head value of 1,810 psf reproduces the recorded 1,850 psf. The 1,850 psf is the adopted geotechnical design value in GIR Table 5-1 and the Vantree Summary and governs the current calculation; Kelbrook should provide a written clarification of its derivation.', after=4)
add_para_before(anchor, [('Robustness. ', {'bold': True}),
 ('If 1,685 psf is used with the two-stage Cr/Cc calculation, the settlement is about 4.47 in (stage 1, Cr from 1,685 to 1,900 psf: 0.42 \u00d7 log\u2081\u2080(1.1276) = 0.0220 ft = 0.26 in; stage 2, Cc from 1,900 to 2,585 psf: 2.625 \u00d7 log\u2081\u2080(1.3605) = 0.3510 ft = 4.21 in). The single-stage Cc formula at 1,685 psf gives 5.86 in. Either way the result remains more than four times the 1.0 in tolerance, so the conclusion is not sensitive to this issue.', {})], after=4)
add_para_before(anchor, [('Finding 8. ', {'bold': True}),
 ('The stated \u03c3\u2032\u2080 = 1,850 psf is not reproducible from the GIR profile and design water table; the independent check gives 1,685 psf hydrostatically or 1,810 psf with a linear head interpolation. Kelbrook should clarify the derivation. The disposition is unaffected because the settlement remains far above the tolerance at any of these values.', {})], after=8)

# ---------------- Finding 9 ----------------
add_subheading_before(anchor, 'Finding 9 \u2014 Data limitations and minor record corrections.', before=8)
add_bullet_before(anchor, [('No undisturbed consolidation sample from Block C. ', {'bold': True}),
 ('Boring B-09, at the approximate centre of the Block C footprint, was sampled by SPT and completed as a shallow standpipe piezometer; no Shelby-tube sample was recovered from Block C. The D2435 parameters come from samples B-06 U3 and B-08 U2 in Block B. The Vantree Summary states that the parameters apply to the full 18-ft clay aquitard across the Package A footprint, and the GIR adopts them site-wide, but Block C ground is at El. 749.9 compared with El. 738.1 at B-06 and El. 738.6 at B-08, so the clay beneath Block C carries about 12 ft more sand overburden and may have a different stress history. Kelbrook should confirm in writing that the B-06 U3/B-08 U2 parameters are applicable to Block C, or provide additional testing.', {})])
add_bullet_before(anchor, [('Secondary compression is not quantified. ', {'bold': True}),
 ('The computed 5.42 in is primary consolidation only. Secondary compression of the clay is not quantified anywhere in the record and would add to the total. The 5.42 in is therefore not an upper bound.', {})])
add_bullet_before(anchor, [('Atterberg limits. ', {'bold': True}),
 ('GIR Rev.2 §5.1 (p. 11) reports LL 34\u201339, PL 17\u201320 and PI 15\u201319. The Vantree Index Test Data for the B-06 U3 and B-08 U2 samples, and for the CL samples generally, record LL 40\u201341, PL 19\u201320 and PI 21. The primary laboratory data govern. This does not affect the settlement calculation but should be corrected in the record.', {})])
add_bullet_before(anchor, [('Monitoring point designation. ', {'bold': True}),
 ('Monthly Progress Report No. 14 (issued 07/06/2026), §9 and Figure 9-5, refers to "Block C settlement monitoring station SM-3". The Settlement Monitoring Records identify the 0.61 in point as MP-7. The designation should be corrected in the next progress report.', {})])
add_bullet_before(anchor, [('B-06 U-3 depth interval. ', {'bold': True}),
 ('The B-06 boring log (p. 9) records U-3 over the depth interval 10.0\u201312.5 ft below ground El. 738.1, which corresponds to elevations El. 728.1\u2013725.6 (mid-sample about El. 726.9), while the same log, the GIR (§4.2 and §5.2) and the Vantree records assign the sample a nominal El. 729.5. The nominal elevation is the value carried in the governing records and is used in this review; Kelbrook should reconcile the log depth interval in the record. This does not change the adopted parameters.', {})])
add_bullet_before(anchor, [('Design unit weight. ', {'bold': True}),
 ('The Vantree specimens give total unit weights of 118.3 pcf (B-06 U3) and 118.5 pcf (B-08 U2), while GIR Table 5-1 and the Vantree Summary adopt a design value of 120 pcf. The difference is small; because a higher unit weight raises the computed \u03c3\u2032\u2080 and therefore slightly reduces the computed settlement, the adopted value is marginally unconservative. \u03c3\u2032\u2080 is, however, an independent adopted input (Finding 8), so this does not alter the calculated settlement.', {})])
add_bullet_before(anchor, [('Completeness of the record. ', {'bold': True}),
 ('All 15 monitoring rounds, all 12 points and all three benchmark checks are present in the workbook, and the CB-GEO-007 calculation includes all five sheets. No data gaps were found in the records relied upon. The limitation is one of content, not completeness: the consolidation calculation and the Block C-specific consolidation parameters are absent.', {})], after=5)
add_para_before(anchor, [('Finding 9. ', {'bold': True}),
 ('The data have limitations that should be addressed by Kelbrook and the Contractor, but none of them changes the controlling finding: CB-GEO-007 omits the consolidation settlement, and that settlement is far above the tolerance.', {})], after=8)

# =====================================================================
# 5. CONCLUSION AND RECOMMENDATION
# =====================================================================
add_heading_before(anchor, '5.  CONCLUSION AND RECOMMENDATION', before=9)
add_subheading_before(anchor, '5.1  Determination')
add_para_before(anchor, [('Determination: ', {'bold': True}), ('NOT VERIFIED (design review)', {'bold': True, 'color': RGBColor(0x9C,0x00,0x06)}),
 ('. Item 051 is ', {}), ('not verified', {'bold': True}),
 ('. The Structural Engineer of Record\u2019s current calculation does not demonstrate compliance with Specification 31 20 00 Rev.3 Article 3.6.', {})], after=4)
add_para_before(anchor, 'The principal reasons are:', after=2, keep_next=True)
add_bullet_before(anchor, 'CB-GEO-007 Rev.0 does not compute long-term consolidation settlement of the clay (Sheet 4: "Not computed"), which is the mechanism that governs Block C settlement (GIR Rev.2 §§8.1 and 9.1; DBM Rev.2 §7.3).')
add_bullet_before(anchor, 'Using the GIR\u2019s own equation and the project-record parameters, the omitted consolidation settlement is about 5.42 in at \u0394\u03c3 = 900 psf, against a total-settlement tolerance of 1.0 in \u2014 about 5.4 times the tolerance on consolidation alone and about 6.3 times when the calculation\u2019s 0.90 in immediate settlement is added.')
add_bullet_before(anchor, 'The monitoring record of 0.61 in at MP-7 on 06/26/2026 is an intermediate, still-accelerating reading in a consolidation process expected to run for several years; it is not evidence that the 1.0 in criterion will be met, and it does not validate the calculation\u2019s 0.9 in total settlement.')
add_bullet_before(anchor, 'Differential settlement is not verified, the calculation geometry is not reconciled with the current sealed drawings, and the calculation contains transcription and document-control errors that must be corrected.', after=5)

add_subheading_before(anchor, '5.2  Register disposition')
add_para_before(anchor, [('Recommended register disposition: ', {'bold': True}),
 ('Item 051 remains ', {}), ('Open', {'bold': True}),
 ('. Do not close it. The following entry should be recorded in the Register:', {})], after=3)
f5_rows = [
 ['Item', '051 — Block C spread footings: long-term settlement'],
 ['Discipline / category', 'Geotechnical / Design'],
 ['Verification date', '07/20/2026'],
 ['Determination', [('NOT VERIFIED (design review)', {'bold': True})]],
 ['Status', [('Open', {'bold': True})]],
 ['Register entry', '"NOT VERIFIED \u2014 see Thelbridge Verification Memorandum Item 051 dated 07/20/2026; revised CB-GEO-007 and EOR disposition required."'],
 ['Response required from', 'Gregory Nash, PE, Calloway Braddock Structural Engineers, LLC (EOR)'],
 ['Response target date', '08/03/2026 (recommended; the 07/20/2026 verification due date has been met by this memorandum, but the item cannot close until the revised package is received and reviewed)'],
]
add_table_before(doc, anchor, ['Field', 'Entry'], f5_rows, [1.8, 4.95], font=8.5, bold_first_col=True,
                 caption='Table 5-1 — Register disposition for Item 051')

add_subheading_before(anchor, '5.3  Products required before Item 051 can be closed')
add_para_before(anchor, 'The following products are required before Item 051 can be re-verified and closed. Each is assigned to the party that must produce it.', after=3)
action_rows = [
 ['1', [('Revised CB-GEO-007 Rev.1 (or replacement), sealed', {'bold': True}),
        (', containing: a complete one-dimensional consolidation settlement calculation for each governing Block C footing; explicit \u0394\u03c3 at mid-clay including adjacent-footing superposition; total settlement (immediate + consolidation, and secondary compression if applicable); differential settlement over 30 ft; correction of the sample elevations and all citations listed in Finding 7; resolution of the \u03c3\u2032\u2080 basis in Finding 8; reconciliation of the calculation geometry to S-101/S-201 Rev.4 or a sealed revision of those drawings; and a point-by-point response to each finding in this memorandum.', {})],
  'Gregory Nash, PE — Calloway Braddock Structural Engineers, LLC (EOR)',
  'Before Item 051 can be re-verified and before any additional load is applied to Block C. Recommended target 08/03/2026.'],
 ['2', [('Mitigation or redesign package, if the revised analysis confirms an exceedance', {'bold': True}),
        (' \u2014 revised sealed drawings and calculations for the selected alternative (footing resizing or combining, mat, ground improvement, deep foundations or other).', {})],
  'EOR (Gregory Nash, PE), with Owner review',
  'Before any construction or loading beyond the present Block C condition.'],
 ['3', [('Written clarification of the \u03c3\u2032\u2080 derivation', {'bold': True}),
        (' and written confirmation that the B-06 U3 and B-08 U2 consolidation parameters are applicable to Block C, with additional testing and parameters if they are not.', {})],
  'Kelbrook Geotechnical, Inc. — Alden Roscombe, PE (Principal-in-Charge)',
  'With the EOR\u2019s revised submission.'],
 ['4', [('Continued settlement monitoring', {'bold': True}),
        (' at the established 14-day frequency, transmitted to Thelbridge and the EOR; and an ', {}),
        ('as-built survey/record of Block C footing sizes, locations and underside elevations', {'bold': True}),
        (' to resolve the calculation-versus-drawing geometry conflict.', {})],
  'Rowan Bay Constructors, Inc. — Steven Kendrow (Project Executive) / Marcus Whitfield (Superintendent)',
  'Monitoring ongoing; survey with the EOR\u2019s revised submission.'],
 ['5', [('Re-review and closure of Item 051', {'bold': True}),
        (' upon receipt of a satisfactory revised package.', {})],
  'Rahul Nimkar (Geotechnical Reviewer) / Adrian Vance (Project Engineer), Thelbridge',
  'Upon receipt of actions 1\u20133.'],
 ['6', [('Owner decision on mitigation or change order', {'bold': True}), (', if required.', {})],
  'Rachel Marlbeck — University Program Director, Thornbury State University',
  'Upon the EOR\u2019s mitigation proposal.'],
 ['7', [('Record corrections', {'bold': True}),
        (': Atterberg limits in GIR §5.1 and the B-06 U-3 depth interval (Kelbrook); the SM-3 designation in the next Monthly Progress Report (Thelbridge); the S-101 Rev.4 cross-references to S-201 details (EOR).', {})],
  'Kelbrook / Thelbridge / EOR, respectively',
  'With the next revision or report.'],
]
add_table_before(doc, anchor, ['#', 'Product required', 'Responsible party', 'Required before'], action_rows,
                 [0.3, 3.55, 1.65, 1.25], font=7.8, align_center_cols=(0,),
                 caption='Table 5-2 — Products required before Item 051 can be closed')

add_subheading_before(anchor, '5.4  Interim requirements and hold-point status')
add_bullet_before(anchor, [('No additional load on Block C. ', {'bold': True}),
 ('No additional load is to be applied to Block C \u2014 including finishes, MEP, occupancy or other loading \u2014 until the EOR issues the written disposition required by Spec 31 20 00 Article 3.6.B and Thelbridge re-verifies Item 051.', {})])
add_bullet_before(anchor, [('Notification thresholds. ', {'bold': True}),
 ('The Contractor should continue monitoring at the established 14-day frequency and immediately report any reading approaching 0.75 in total or 0.375 in differential (75% of the respective tolerances). At 1.0 in total or 0.5 in differential, the Specification 31 20 00 Article 3.6.B notification and stop-load provisions apply.', {})])
add_bullet_before(anchor, [('EOR notification. ', {'bold': True}),
 ('Because the predicted settlement of about 5.42 in exceeds the tolerances of Article 3.6.A, the EOR is on notice under Article 3.6.B. This memorandum is to be transmitted to the EOR with the verification package, and the Contractor and EOR are copied for action.', {})])
add_bullet_before(anchor, [('Construction of further Block C footings. ', {'bold': True}),
 ('Should any Block C footings remain to be constructed, they should not proceed on the present S-201 Rev.4 Detail 3 until the geometry conflict in Finding 6 is resolved by the EOR.', {})], after=5)
add_para_before(anchor, [('Hold-point clarification. ', {'bold': True}),
 ('Item 051 is a Block C serviceability item. According to the Register SCHEDULE, it is not one of the items conditioning the 07/22/2026 Level-3 Block A/B placement (Items 052, 053 and 057 at minimum; Items 050 and 055 supporting). This memorandum therefore does not, by itself, withhold that placement. It does mean that the Package A verification set is not fully cleared by 07/20/2026 and that Item 051 must be reported to the Owner as ', {}),
 ('not verified', {'bold': True}),
 ('. The overall hold-point status is to be confirmed by Adrian Vance.', {})], after=6)

add_subheading_before(anchor, '5.5  Re-verification and closure')
add_para_before(anchor, 'On receipt of actions 1 to 3, Rahul Nimkar will re-review the revised calculation and clarifications against this memorandum and the GIR and record the revised determination. Adrian Vance will issue the final register closure and any hold-point release on Thelbridge letterhead. Until then Item 051 remains Open and this memorandum stands as its written verification disposition.', after=2)
add_para_before(anchor, [('Copies: ', {'bold': True}),
 ('G. Nash (EOR) and S. Kendrow / M. Whitfield (Rowan Bay) for action; project file.', {})], after=6)

# ---------- signature block ----------
sig_texts = ['Rahul Nimkar', 'Geotechnical Reviewer',
             "Thelbridge Project Management Services - Owner's Representative", '07/20/2026']
for i, p in enumerate(sig_paras):
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run(sig_texts[i])
    set_run(r, size=10, bold=(i == 0))
    fmt_para(p, before=(6 if i == 0 else 0), after=0, keep_next=(i < 3))

# ---------- footer with page numbers ----------
section = doc.sections[0]
footer = section.footer
fp = footer.paragraphs[0]
fp.text = ''
r = fp.add_run('Thelbridge  |  Item 051 \u2014 Block C Long-Term Settlement  |  07/20/2026  |  Page ')
set_run(r, size=8, color=GREY)
add_page_field(fp, ' PAGE ')
r = fp.add_run(' of '); set_run(r, size=8, color=GREY)
add_page_field(fp, ' NUMPAGES ')
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fmt_para(fp, before=0, after=0)

# core properties
cp = doc.core_properties
cp.title = 'Thelbridge Verification Memorandum — Item 051: Block C Spread Footings, Long-Term Settlement'
cp.subject = 'Item 051 — Package A Verification Register — Block C long-term settlement'
cp.author = 'Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services'
cp.comments = 'NOT VERIFIED (design review). Item 051 remains Open.'
cp.category = 'Verification Memorandum'

doc.save(OUT)
print('saved', OUT)
