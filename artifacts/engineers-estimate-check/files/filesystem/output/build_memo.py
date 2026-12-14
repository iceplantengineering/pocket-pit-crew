# -*- coding: utf-8 -*-
"""
Build Memo_to_Callaway_2026-10-31.docx
Section 2 storm drain & detention reconciliation, Desert Sage Ranch Phase 3.
"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

OUT = '/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx'

NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x66, 0x66, 0x66)
RED = RGBColor(0x9C, 0x00, 0x06)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BLUE = 'D9E2F3'
LIGHT_GREY = 'F2F2F2'
LIGHT_AMBER = 'FFF2CC'
LIGHT_RED = 'FCE4D6'
LIGHT_GREEN = 'E2EFDA'

# ----------------------------------------------------------------------------- helpers
def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)

def set_cell_margins(cell, top=40, start=60, bottom=40, end=60):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn('w:tcMar'))
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for tag, val in (('w:top', top), ('w:start', start), ('w:bottom', bottom), ('w:end', end)):
        node = tcMar.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            tcMar.append(node)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)

def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement('w:cantSplit')
    trPr.append(cantSplit)

def set_table_borders(table, color='7F7F7F', size=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(size))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)

def add_bottom_border(paragraph, color='1F3864', size=12, space=2):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(size))
    bottom.set(qn('w:space'), str(space))
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)
    pPr.append(pBdr)

def add_top_border(paragraph, color='1F3864', size=6, space=2):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), str(size))
    top.set(qn('w:space'), str(space))
    top.set(qn('w:color'), color)
    pBdr.append(top)
    pPr.append(pBdr)

def set_cell_text(cell, text, bold=False, size=8.5, color=None, align=None, italic=False):
    """Set cell text; split on newline into separate paragraphs."""
    cell.text = ''
    parts = str(text).split('\n')
    for i, part in enumerate(parts):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(part)
        run.bold = bold
        run.italic = italic
        run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
        if align == 'right':
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        elif align == 'center':
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == 'justify':
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT

def add_table(doc, headers, rows, widths, font_size=8.5, header_bg='1F3864',
              bold_rows=None, align=None, cell_bgs=None, header_font_size=None):
    """
    headers: list of strings
    rows: list of lists of strings
    widths: list of inches summing to <= usable width
    bold_rows: set/list of row indexes (0-based data rows) to bold
    align: list of 'left'/'right'/'center' per column
    cell_bgs: dict {(row_idx, col_idx): hex}
    """
    bold_rows = set(bold_rows or [])
    ncols = len(headers)
    table = doc.add_table(rows=1, cols=ncols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    # header
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    set_row_cant_split(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Inches(widths[i])
        set_cell_shading(c, header_bg)
        set_cell_margins(c)
        set_cell_text(c, h, bold=True, size=header_font_size or font_size, color=WHITE,
                      align='center')
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    # data
    for r_idx, row in enumerate(rows):
        tr = table.add_row()
        set_row_cant_split(tr)
        for i, val in enumerate(row):
            c = tr.cells[i]
            c.width = Inches(widths[i])
            set_cell_margins(c)
            a = align[i] if align else ('left' if i == 0 else 'left')
            set_cell_text(c, val, bold=(r_idx in bold_rows), size=font_size, align=a)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            fill = None
            if cell_bgs and (r_idx, i) in cell_bgs:
                fill = cell_bgs[(r_idx, i)]
            elif r_idx in bold_rows:
                fill = LIGHT_BLUE
            elif r_idx % 2 == 1:
                fill = 'F7F9FC'
            if fill:
                set_cell_shading(c, fill)
    # column widths on grid
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)
    return table

def para(doc, text='', bold=False, italic=False, size=None, color=None, align=None,
         space_before=0, space_after=4, line_spacing=1.08, style=None, keep_with_next=False):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'right':
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if keep_with_next:
        p.paragraph_format.keep_with_next = True
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        if size: run.font.size = Pt(size)
        if color: run.font.color.rgb = color
    return p

def rich_para(doc, parts, size=None, align=None, space_after=4, space_before=0, line_spacing=1.08):
    """parts: list of (text, bold, italic)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for text, bold, italic in parts:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        if size: r.font.size = Pt(size)
    return p

def bullet(doc, text, level=0, size=10.5):
    style = 'List Bullet' if level == 0 else 'List Bullet 2'
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(text)
    r.font.size = Pt(size)
    return p

def h1(doc, text, number=None):
    label = f'{number}.  {text}' if number else text
    p = doc.add_heading(label, level=1)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    return p

def h2(doc, text):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    return p

def h3(doc, text):
    p = doc.add_heading(text, level=3)
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    return p

def page_break(doc):
    doc.add_page_break()

def add_field(paragraph, instr, placeholder='1'):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = instr
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = placeholder
    fldChar3 = OxmlElement('w:fldChar'); fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2); run._r.append(t); run._r.append(fldChar3)
    return run

def setup_styles(doc):
    st = doc.styles['Normal']
    st.font.name = 'Calibri'
    st.font.size = Pt(10.5)
    st.font.color.rgb = DARK
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.08
    # East Asian font setting
    rPr = st.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'Calibri')
    for name, size, color in (('Heading 1', 13, NAVY), ('Heading 2', 11.5, NAVY), ('Heading 3', 10.5, NAVY)):
        s = doc.styles[name]
        s.font.name = 'Calibri'
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = color
        s.paragraph_format.keep_with_next = True
    for name in ('List Bullet', 'List Bullet 2', 'List Number'):
        s = doc.styles[name]
        s.font.name = 'Calibri'
        s.font.size = Pt(10.5)
        s.paragraph_format.space_after = Pt(2)

def setup_page(doc):
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(0.8)
    sec.right_margin = Inches(0.8)
    sec.top_margin = Inches(0.7)
    sec.bottom_margin = Inches(0.7)
    sec.header_distance = Inches(0.35)
    sec.footer_distance = Inches(0.35)

def setup_footer(doc):
    sec = doc.sections[0]
    footer = sec.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    # tab stops: right
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Inches(6.90), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run('Sundial Engineering & Survey · Job No. 2201-03 · Desert Sage Ranch Phase 3')
    r.font.size = Pt(7.5); r.font.color.rgb = GREY
    p.add_run('\t')
    r = p.add_run('Page ')
    r.font.size = Pt(7.5); r.font.color.rgb = GREY
    r = add_field(p, 'PAGE', '1')
    r.font.size = Pt(7.5); r.font.color.rgb = GREY
    r = p.add_run(' of ')
    r.font.size = Pt(7.5); r.font.color.rgb = GREY
    r = add_field(p, 'NUMPAGES', '1')
    r.font.size = Pt(7.5); r.font.color.rgb = GREY
    add_top_border(p, color='BFBFBF', size=4, space=2)

def letterhead(doc):
    p = para(doc, 'SUNDIAL ENGINEERING & SURVEY', bold=True, size=19, color=NAVY,
             align='center', space_after=0)
    p.paragraph_format.character_spacing = None
    para(doc, '4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, Nevada 89103',
         size=9, color=GREY, align='center', space_after=0)
    para(doc, 'Telephone (702) 555-0142  ·  NV COA #C-3874',
         size=9, color=GREY, align='center', space_after=0)
    para(doc, 'Professional Engineering  ·  Land Surveying',
         size=8, italic=True, color=GREY, align='center', space_after=2)
    line = para(doc, '', space_after=6)
    add_bottom_border(line, color='1F3864', size=16, space=1)

def memo_block(doc):
    para(doc, 'MEMORANDUM', bold=True, size=14, color=NAVY, align='center', space_before=2, space_after=8)
    data = [
        ('Date:', 'October 31, 2026  (10/31/2026)'),
        ('To:', 'Garrett Nokes, Vice President — Land Development\nCallaway Land Partners\n8880 W. Sunset Road, Suite 400, Las Vegas, NV 89148'),
        ('From:', 'Max Braddock, Project Manager\nSundial Engineering & Survey'),
        ('CC:', 'Jonathan R. Kessler, PE, Principal-in-Charge\nProject File 2201-03'),
        ('Re:', 'Desert Sage Ranch Phase 3 — Section 2 Storm Drain and Detention Reconciliation and Revised Performance Bond Amount'),
        ('Project:', 'Desert Sage Ranch Phase 3  ·  Job No. 2201-03  ·  APN 177-27-201-001 (portion)\nRainbow Blvd. & Windmill Ln., Las Vegas, NV 89178'),
        ('Applications:', 'TM-22-500041 (Tentative Map)  ·  IP-26-100288 (Improvement Plans)  ·  FM-26-100290 (Final Map)'),
        ('Reference:', "Engineer's Estimate of Probable Cost, Estimate Revision 0 — Initial Issue, dated 10/10/2026"),
    ]
    t = doc.add_table(rows=0, cols=2)
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for label, value in data:
        row = t.add_row()
        c0, c1 = row.cells
        c0.width = Inches(1.00); c1.width = Inches(5.90)
        set_cell_margins(c0, top=20, bottom=20, start=0, end=40)
        set_cell_margins(c1, top=20, bottom=20, start=0, end=0)
        set_cell_text(c0, label, bold=True, size=9.2, color=NAVY)
        set_cell_text(c1, value, size=9.2)
    t.columns[0].width = Inches(1.00); t.columns[1].width = Inches(5.90)
    line = para(doc, '', space_before=2, space_after=8)
    add_bottom_border(line, color='1F3864', size=8, space=1)

def callout(doc, label, text, fill=LIGHT_AMBER, border='BF8F00'):
    t = doc.add_table(rows=1, cols=1)
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    cell.width = Inches(6.9)
    set_cell_shading(cell, fill)
    set_cell_margins(cell, top=80, bottom=80, start=100, end=100)
    # borders
    tbl = t._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '8'); el.set(qn('w:space'), '0'); el.set(qn('w:color'), border)
        borders.append(el)
    tblPr.append(borders)
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(label + '  ')
    r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.size = Pt(9.5)
    para(doc, '', space_after=2)
    return t

def source_note(doc, text):
    p = para(doc, text, italic=True, size=8, color=GREY, space_before=1, space_after=7)
    return p


# ============================================================================= CONTENT
def build():
    doc = Document()
    setup_styles(doc)
    setup_page(doc)
    setup_footer(doc)
    letterhead(doc)
    memo_block(doc)

    # ------------------------------------------------------------------ 1. PURPOSE
    h1(doc, 'Purpose and Bottom Line', 1)
    para(doc,
         "At your request, Sundial has checked Section 2 — Storm Drain and Detention of the Phase 3 "
         "Engineer's Estimate against the drainage sheets C-6, C-8 and C-9 of the Phase 3 Improvement "
         "Plans (First Submittal, 08/21/2026) and against the pipe reaches scheduled in "
         "DSR_Ph3_StormDrain_HGL (issued 07/2026). Every Section 2 quantity has been traced to a plan "
         "dimension, a station, or a scheduled reach; every Section 2 unit price has been checked against "
         "the Clark County Uniform Unit Cost Schedule effective 01/01/2026, as supplemented by "
         "Addendum No. 1 effective 03/01/2026. The results are as follows.",
         align='justify')

    add_table(doc,
              ['Bottom-line item', 'Amount'],
              [
                  ['Section 2 subtotal as carried in Estimate Revision 0', '$1,276,934.00'],
                  ['Net Section 2 corrections (this memo)', '+$29,956.00'],
                  ['Corrected Section 2 subtotal', '$1,306,890.00'],
                  ['Revised construction subtotal, Sections 1–8', '$4,886,521.75'],
                  ['Section 9 allowances, unchanged', '$500,000.00'],
                  ['Revised estimate total', '$5,386,521.75'],
                  ['Revised performance bond, rounded up to the next $1,000', '$5,387,000.00'],
              ],
              widths=[5.05, 1.85], font_size=10,
              bold_rows={2, 6}, align=['left', 'right'])
    para(doc, '', space_after=2)

    para(doc,
         "The revised bond of $5,387,000.00 supersedes the $5,357,000 figure stated in the Estimate "
         "Revision 0 Summary and in prior correspondence. The $30,000 increase in the rounded bond is the "
         "Section 2 net change of $29,956.00 carried through the construction subtotal and rounded up to the "
         "next $1,000 under Schedule §12.02.",
         align='justify')

    para(doc,
         "The net change is made up of four line-item corrections: (i) addition of 100 LF of 30-inch RCP, "
         "item 2.03 (+$13,800.00); (ii) replacement of the 14 EA 48-inch manholes, item 2.35, with 10 EA "
         "60-inch manholes, item 2.36 (−$2,100.00); (iii) addition of 22.02 VF of manhole additional depth, "
         "item 2.38 (+$15,084.00); and (iv) correction of detention basin excavation, item 2.44, from "
         "10,000 CY to 10,325.33 CY (+$3,172.00). No other Section 2 quantity or unit price changes. The "
         "detailed takeoff and the full corrected Section 2 schedule follow in Sections 4 and 5.",
         align='justify')

    add_table(doc,
              ['Item', 'Change', 'Amount'],
              [
                  ['2.03', 'Add 30-inch RCP, Class III — 100 LF at $138.00', '+$13,800.00'],
                  ['2.35 → 2.36', 'Replace 48-inch manholes with 60-inch manholes — 14 EA → 10 EA', '−$2,100.00'],
                  ['2.38', 'Add manhole additional depth over 10 ft — 22.02 VF at $685.00', '+$15,084.00'],
                  ['2.44', 'Correct basin excavation — 10,000 CY → 10,325.33 CY at $9.75', '+$3,172.00'],
                  ['Net', 'Section 2 corrections', '+$29,956.00'],
              ],
              widths=[0.85, 4.45, 1.60], font_size=9.5,
              bold_rows={4}, align=['left', 'left', 'right'])
    para(doc, '', space_after=2)

    para(doc,
         "Three items are flagged and retained at their carried amounts because the published schedule has "
         "no item matching what the plans show: item 2.30 (Type G curb inlets versus schedule Type A), item "
         "2.42 (grouted D50 = 12-inch riprap versus schedule ungrouted D50 = 12-inch or grouted D50 = 18-inch), "
         "and item 2.99 (field connections; no schedule item). These flags total $103,500.00 of carried "
         "Section 2 value and are described in Section 6. Plan features not priced in Section 2 — the basin "
         "access ramp, emergency-spillway articulated concrete block, vehicle gate, maintenance path and "
         "S-15 basin inflow structure — are listed in Section 7; none is included in the $1,306,890.00.",
         align='justify')

    para(doc,
         "This memo is issued as an interim Section 2 reconciliation in support of the surety-broker "
         "conversation. It is based on the 08/21/2026 First Submittal plans, which do not incorporate the "
         "County's 10/09/2026 first-round comments. The Section 2 figures will be rechecked against the "
         "resubmittal plans and the County's final comment responses before the bond is posted.",
         align='justify')

    # ------------------------------------------------------------------ 2. DOCUMENTS
    h1(doc, 'Documents and Governing Revisions', 2)
    para(doc,
         "The following documents were used to set the quantities and prices in this memo. The governing "
         "revision and date are stated for each.", align='justify')

    add_table(doc,
              ['Document', 'Governing revision / date', 'Use in this reconciliation'],
              [
                  ['DSR_Ph3_Improvement_Plans_C1-C9.pdf\n(Design-Drafting/Phase 3)',
                   'First Submittal 08/21/2026; Revision 0 — no revision triangles issued; unsigned review set',
                   'Governs plan quantities. Sheets C-6, C-8 and C-9 are the Section 2 sources.'],
                  ['DSR_Ph3_StormDrain_HGL.xlsx\n(Reports-Studies)',
                   'Issued 07/2026 in support of the 08/21/2026 first submittal',
                   'Governs pipe-reach lengths and structure stations; reaches R1–R14.'],
                  ['CC_Unit_Cost_Schedule.pdf\n(Cost Estimates)',
                   'Effective 01/01/2026; supersedes the 01/01/2025 schedule; Addendum No. 1 effective 03/01/2026',
                   'Governs unit prices, Section 11 allowances, rounding and alternate-price procedure.'],
                  ["DSR_Ph3_Engineers_Estimate.xlsx\n(Cost Estimates)",
                   'Estimate Revision 0 — Initial Issue, dated 10/10/2026',
                   'Baseline being corrected.'],
                  ['DSR_Master_Drainage_Study.pdf\n(Reports-Studies)',
                   'Revision 1, February 2022; accepted by CCRFCD 02/28/2022',
                   'Governs the Phase 3 detention allocation of 6.4 acre-feet (Table 4-1).'],
                  ['TM-22-500041_Conditions_of_Approval_03142022.pdf\n(Correspondence/Agency)',
                   'Approved 03/14/2022',
                   "Condition 8 requires the bond in the full amount of the engineer's estimate."],
                  ['CC-PW_1stReview_Comments_10092026.pdf\n(Correspondence/Agency)',
                   'First-round comments dated 10/09/2026',
                   'Binding for resubmittal, but not incorporated in the 08/21/2026 plan quantities. G-4, G-5, G-6 and G-7 are follow-up items that may affect future quantities.'],
              ],
              widths=[2.15, 1.65, 3.10], font_size=8.2,
              align=['left', 'left', 'left'])
    para(doc, '', space_after=2)

    para(doc,
         "Precedence applied in this memo: Clark County Code and the tentative-map conditions, together with "
         "the published unit-cost schedule, govern over the accepted Master Drainage Study; the Master "
         "Drainage Study and CCRFCD criteria govern over the current Phase 3 plans; the plans govern over the "
         "HGL workbook; the HGL workbook governs over Estimate Revision 0; and Estimate Revision 0 governs "
         "over internal or preliminary working documents.", align='justify')

    h3(doc, 'Documents read but not used as authority')
    bullet(doc, "DSR_Ph3_Detention_Calc_prelim.xlsx — marked “PRELIMINARY — internal working file,” dated "
                "09/25/2026. It gives 8.1 ac-ft required storage, a 2-acre footprint, 5.05-ft total depth and a "
                "66.5-acre composite tributary. It conflicts with C-9 and the accepted Master Drainage Study "
                "(6.4 ac-ft) and is not a design authority. See Section 9.")
    bullet(doc, "DSR_Ph3_QAQC_Checklist.xlsx — internal pre-submittal checklist dated 08/18/2026, not a design "
                "authority. Its Type A/Type B catch-basin detail references conflict with C-8's Type G note.")
    bullet(doc, "TM-22-500041_DetailedTeamReview_draft_conditions.pdf — marked “DRAFT — NOT FINAL — DO NOT "
                "CITE.” The approved 03/14/2022 conditions were used instead.")
    bullet(doc, "DSR_Ph2_SIA_and_Bond.pdf, DSR_Ph2_AsBuilts.pdf and other Phase 2 documents — another phase. "
                "Read for format and for the existing stub record only; the Phase 2 bond amount is not used.")
    bullet(doc, "DSR_Ph1-2_Landscape_APPROVED_2022.pdf — prior-phase landscape approval; not Phase 3.")
    bullet(doc, "Health and Safety documents named “*_original.pdf” and NOT_NVR100000_Ph1-2.pdf — original or "
                "terminated documents; not Section 2 authority.")
    bullet(doc, "Landscape, irrigation, dry utility, street/fire-access, traffic, geotechnical, water-budget, "
                "title and survey documents — current or prior documents outside Section 2; read for context only.")
    para(doc,
         "Two documents require particular mention. First, the 10/09/2026 County comment letter is binding on "
         "the resubmittal but post-dates the 08/21/2026 plans; its General Comments G-4 (emergency spillway "
         "freeboard and apron), G-5 (pipe cover at Sta. 4+80), G-6 (inlet capacity) and G-7 (Phase 2 temporary "
         "stub tie-in) may affect future quantities but are not reflected in the quantities in this memo. "
         "Second, the preliminary detention calculation dated 09/25/2026 has not been used; the accepted "
         "Master Drainage Study allocation of 6.4 acre-feet and the C-9 Storage Summary Table govern.",
         align='justify', space_before=3)

    # ------------------------------------------------------------------ 3. CONVENTIONS
    h1(doc, 'Conventions and Takeoff Basis', 3)
    bullet(doc, "Units and currency: U.S. survey feet (LF for pipe, EA for structures, VF for additional "
                "manhole depth, CY for excavation, SF/SY for areas, acre-feet for detention storage); U.S. "
                "dollars (USD), unit prices to the cent as published, line extensions to the dollar.")
    bullet(doc, "Datum and coordinate system: NAVD 88 elevations; Nevada State Plane, NAD 83/94 HARN, East "
                "Zone; basis of bearings N 89°57′42″ E per C-1 General Note 7; ground-to-grid combined factor "
                "1.00006428.")
    bullet(doc, "Scales: C-6 and C-8 plan views 1″ = 40′; C-8 profile 1″ = 40′ horizontal / 1″ = 4′ vertical; "
                "C-9 as noted on the sheet.")
    bullet(doc, "Takeoff method: quantities are computed from dimensions and stationing, not scaled "
                "measurements, except HGL reach R14, which is identified in the HGL workbook as the 240-LF "
                "plan-view length scaled from Sheet C-6.")
    bullet(doc, "Stationing: Line A begins at STA 0+00.00 at S-1; S-14 is STA 26+49.65 = 2,649.65 LF. Line B "
                "begins at 0+00 at S-14; HGL R14 is 240 LF.")
    bullet(doc, "Definitions: “curb inlet” means a catch basin/inlet structure; “curb inlet + junction manhole” "
                "denotes a combined structure counted as both a curb-inlet component and a manhole component; "
                "all manholes are 5-ft inside diameter unless noted; “Actual” means the schedule publishes no "
                "unit price; “additional depth” is depth beyond the schedule base depth, measured from rim to "
                "invert.")
    bullet(doc, "Rounding: pipe lengths are rounded up to the next whole foot per the instruction for this "
                "check; line extensions are rounded to the dollar; the final bond is rounded up to the next "
                "$1,000 per Schedule §12.02.")
    bullet(doc, "Extraction and document control: the plan sheets were extracted with pdftotext -layout; the "
                "C-6, C-8 and C-9 text, the C-8 Structure Schedule and the C-9 Storage Summary Table all "
                "extract cleanly. pdfimages -list reports no raster images in the plan set, so no OCR was "
                "required. The schedule and storage tables were spot-checked against a 300-dpi rendering "
                "before any number was used.")

    # ------------------------------------------------------------------ 4. RECONCILIATION
    h1(doc, 'Section 2 Reconciliation', 4)
    para(doc,
         "Section 2 of the estimate contains 13 line items in Estimate Revision 0. Each is addressed below. "
         "The takeoff is organized by pipe, structure/manhole and basin excavation, followed by the "
         "line-by-line change table.", align='justify')

    # 4.1 pipes
    h2(doc, '4.1  Pipe lengths — confirmed, no change')
    para(doc,
         "The HGL workbook schedules 14 reaches (R1–R14). Reaches R1 through R13 comprise the Line A trunk "
         "from S-1 at STA 0+00.00 to S-14 at STA 26+49.65; reach R14 is the 60-inch RCP outfall segment from "
         "S-14 south along Line B to S-15, 240 LF. Summing the reaches by pipe diameter and rounding each "
         "total up to the next whole foot reproduces the three pipe quantities carried in Estimate "
         "Revision 0. No pipe length changes.", align='justify')

    add_table(doc,
              ['Item', 'Reach / segment', 'Calculation from HGL reaches (LF)', 'Rounded (LF)', 'Rev. 0 (LF)', 'Result'],
              [
                  ['2.04 — 36″ RCP', 'R1–R4; S-1 to S-5', '213.58 + 183.07 + 213.58 + 259.35 = 869.58', '870', '870', 'No change'],
                  ['2.06 — 48″ RCP', 'R5–R7; S-5 to S-8', '259.35 + 183.07 + 244.09 = 686.51', '687', '687', 'No change'],
                  ['2.08 — 60″ RCP', 'R8–R14; S-8 to S-14 plus Line B', '205.95 + 213.58 + 133.49 + 194.51 + 198.33 + 147.70 + 240.00 = 1,333.56', '1,334', '1,334', 'No change'],
              ],
              widths=[0.95, 1.25, 2.55, 0.70, 0.65, 0.80], font_size=8.3,
              align=['left', 'left', 'left', 'right', 'right', 'center'])
    source_note(doc,
                "Sources: DSR_Ph3_StormDrain_HGL.xlsx, Pipe Schedule, reaches R1–R14; DSR_Ph3_Improvement_Plans_C1-C9.pdf, "
                "Sheet C-8 Structure Schedule and profile; Estimate Revision 0, items 2.04, 2.06 and 2.08. "
                "C-8's narrative gives the Line A total run as 2,649.67 LF while the station table gives 26+49.65 = "
                "2,649.65 LF; the 0.02-ft difference is immaterial and the station table was used.")

    # 4.2 new 30-inch
    h2(doc, '4.2  New 30-inch RCP — item 2.03')
    para(doc,
         "Sheet C-9's Outlet Control Structure detail shows a 30-inch RCP downstream of the detention basin "
         "outlet headwall. The invert at the headwall face is 2,851.00 ft, and the pipe is sloped at 0.25% to "
         "the existing shared outfall stub. Sheet C-6 identifies the existing 30-inch outfall stub at the "
         "southwest corner of the parent parcel with an invert of 2,850.75 ft (per the Phase 2 as-builts). "
         "The fall is 0.25 ft over a 0.25% slope, giving 100.0 LF. The 30-inch RCP is shown on the plans and "
         "is within Section 2, but it is not carried in Estimate Revision 0. It is added as item 2.03 at the "
         "published price of $138.00/LF.", align='justify')

    add_table(doc,
              ['Step', 'Value', 'Source'],
              [
                  ['Invert at basin outlet headwall face', '2,851.00 ft', 'C-9, Detail — Outlet Control Structure and Orifice Plate'],
                  ['Invert at existing shared outfall stub', '2,850.75 ft', 'C-6, Detention Basin — Plan View callouts'],
                  ['Fall', '0.25 ft', '2,851.00 − 2,850.75'],
                  ['Slope', '0.25%', 'C-9, Detail — Outlet Control Structure and Orifice Plate'],
                  ['Calculated length', '0.25 ÷ 0.0025 = 100.0 LF', 'Calculation'],
                  ['Rounded length', '100 LF', 'Round up to the next whole foot'],
                  ['Unit price', '$138.00 / LF', 'Schedule item 2.03 — 30-inch RCP'],
                  ['Extension', '$13,800.00', '100 LF × $138.00'],
              ],
              widths=[2.35, 1.75, 2.80], font_size=8.8,
              align=['left', 'left', 'left'])
    source_note(doc,
                "The 30-inch RCP is a plan feature missing from Estimate Revision 0. It is added to Section 2, "
                "not carried as an unpriced reconciliation item.")

    # 4.3 structures and manholes
    h2(doc, '4.3  Storm drain structures and manhole depth — C-8')
    para(doc,
         "The C-8 Structure Schedule contains 14 structures, S-1 through S-14. Reading each “curb inlet + "
         "junction manhole” as both a curb-inlet component and a manhole component gives 9 curb-inlet "
         "components (S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12 and S-13) and 10 manhole components (S-1, S-2, "
         "S-4, S-6, S-7, S-8, S-10, S-11, S-12 and S-14). S-1 is the 5-ft manhole / headwall / cleanout at the "
         "upstream end; the second headwall is the C-9 outlet headwall. All manholes are 5-ft (60-inch) inside "
         "diameter per the C-8 Storm Drain Design Notes (“All manholes are 5-foot inside diameter unless noted "
         "otherwise”).", align='justify')
    para(doc,
         "Estimate Revision 0 carries item 2.35 as 14 EA of 48-inch manholes at depth ≤ 8 ft. That item does "
         "not match the plans: the plan count is 10 manholes, the diameter is 60 inches, and several depths "
         "exceed the 10-ft base depth of schedule item 2.36. The correct pricing is item 2.36 (storm drain "
         "manhole, 60-inch diameter, depth ≤ 10 ft) for 10 EA, plus item 2.38 (additional depth beyond the "
         "schedule base, per foot) for the depth over 10 ft at S-6, S-7, S-8, S-10, S-11, S-12 and S-14.",
         align='justify')

    manhole_rows = [
        ['S-1', "5′ dia. manhole (headwall / cleanout)", '0+00.00', '2,879.10', '—', '2,872.10', '7.00', '0.00', 'Yes'],
        ['S-2', 'Curb inlet + junction manhole', '2+13.58', '2,878.60', '2,871.05', '2,870.83', '7.77', '0.00', 'Yes'],
        ['S-3', 'Curb inlet', '3+96.65', '2,878.05', '2,869.94', '2,869.74', '8.31', '0.00', 'No'],
        ['S-4', 'Curb inlet + junction manhole', '6+10.23', '2,877.42', '2,868.69', '2,868.47', '8.95', '0.00', 'Yes'],
        ['S-5', 'Curb inlet', '8+69.58', '2,876.78', '2,867.13', '2,866.93', '9.85', '0.00', 'No'],
        ['S-6', 'Curb inlet + junction manhole', '11+28.93', '2,876.10', '2,865.61', '2,865.39', '10.71', '0.71', 'Yes'],
        ['S-7', 'Junction manhole', '13+12.00', '2,875.60', '2,864.53', '2,864.31', '11.29', '1.29', 'Yes'],
        ['S-8', 'Curb inlet + junction manhole', '15+56.09', '2,874.94', '2,863.12', '2,862.86', '12.08', '2.08', 'Yes'],
        ['S-9', 'Curb inlet', '17+62.04', '2,874.40', '2,861.83', '2,861.63', '12.77', '2.77', 'No'],
        ['S-10', 'Junction manhole (PC curve area)', '19+75.62', '2,873.85', '2,860.58', '2,860.36', '13.49', '3.49', 'Yes'],
        ['S-11', 'Junction manhole (PT curve area)', '21+09.11', '2,873.60', '2,859.79', '2,859.57', '14.03', '4.03', 'Yes'],
        ['S-12', 'Curb inlet + junction manhole', '23+03.62', '2,873.10', '2,858.64', '2,858.42', '14.68', '4.68', 'Yes'],
        ['S-13', 'Curb inlet', '25+01.95', '2,872.55', '2,857.46', '2,857.24', '15.31', '5.31', 'No'],
        ['S-14', 'Junction manhole (tie to Line B)', '26+49.65', '2,872.10', '2,856.58', '2,856.36', '15.74', '5.74', 'Yes'],
    ]
    manhole_totals = [
        ['Manhole-only', 'total — 10 manhole components; 9 curb-inlet components excluded', '', '', '', '', '115.74', '22.02', '10'],
        ['All structures', '14 structures — depth and additional-depth columns include all 14', '', '', '', '', '161.98', '30.10', '10 of 14'],
    ]
    add_table(doc,
              ['Struct.', 'Type per C-8', 'Station', 'Rim (ft)', 'Invert in (ft)', 'Invert out (ft)', 'Depth (ft)', 'Addl. depth > 10 ft (VF)', 'Manhole?'],
              manhole_rows + manhole_totals,
              widths=[0.85, 1.35, 0.62, 0.60, 0.60, 0.60, 0.60, 0.80, 0.68], font_size=7.4,
              bold_rows={14, 15}, align=['left', 'left', 'center', 'right', 'right', 'right', 'right', 'right', 'center'])
    source_note(doc,
                "Source: DSR_Ph3_Improvement_Plans_C1-C9.pdf, Sheet C-8, Structure Schedule — Line A (S-1 through S-14). "
                "Depth is rim elevation minus invert-out elevation (the lower invert); S-1 has no invert-in. S-3, S-5, "
                "S-9 and S-13 are curb inlets only and are not counted as manhole components; their depths are shown for "
                "completeness but are not included in the 115.74 ft / 22.02 VF manhole-only totals for items 2.36/2.38. "
                "All 14 structures total 161.98 ft and 30.10 VF; the manhole-only totals are 115.74 ft and 22.02 VF.")

    add_table(doc,
              ['Manhole correction', 'Quantity', 'Unit price', 'Amount'],
              [
                  ['Item 2.36 — 60-inch storm drain manhole, depth ≤ 10 ft', '10 EA', '$8,750.00', '$87,500.00'],
                  ['Item 2.38 — additional depth beyond 10 ft', '22.02 VF', '$685.00', '$15,084.00'],
                  ['Less: item 2.35 carried in Revision 0 — 48-inch manhole, depth ≤ 8 ft', '14 EA', '$6,400.00', '−$89,600.00'],
                  ['Net manhole correction', '', '', '+$12,984.00'],
              ],
              widths=[4.25, 0.70, 0.80, 1.15], font_size=8.6,
              bold_rows={3}, align=['left', 'center', 'right', 'right'])
    source_note(doc,
                "22.02 VF = 0.71 (S-6) + 1.29 (S-7) + 2.08 (S-8) + 3.49 (S-10) + 4.03 (S-11) + 4.68 (S-12) + "
                "5.74 (S-14). The unrounded extension of item 2.38 is $15,083.70; rounded to the dollar per "
                "Schedule §12.02 it is $15,084.00.")
    para(doc,
         "S-1 is intentionally counted in both item 2.36 and item 2.40. The C-8 Structure Schedule types S-1 as "
         "“5′ dia. manhole (headwall / cleanout)”; the HGL Junction Losses tab treats S-1 as a 5-ft manhole with an "
         "entrance loss; and the C-8 profile shows the headwall/cleanout at the upstream terminus. Item 2.36 prices "
         "the precast 5-ft manhole, frame and cover; item 2.40 prices the cast-in-place headwall/cleanout. The dual "
         "classification is not a double count of the same work and is retained in the primary figure. Sensitivities "
         "for either single classification are shown in Section 6.", align='justify')

    # 4.4 basin excavation
    h2(doc, '4.4  Detention basin excavation — item 2.44')
    para(doc,
         "The C-9 Storage Summary Table computes storage by the average-end-area method between contours at "
         "1-foot intervals from the basin bottom (elevation 2,851.00) to the 100-year water surface (elevation "
         "2,857.91). The cumulative storage at the 100-year water surface is 6.40 acre-feet, and the table is "
         "keyed to the accepted Master Drainage Study allocation. The Master Drainage Study, Revision 1 "
         "(February 2022), Table 4-1, assigns Phase 3 a detention volume of 6.4 acre-feet, consistent with "
         "C-9. Estimate Revision 0 describes item 2.44 as the “6.4 ac-ft allocation” but carries a rounded "
         "quantity of 10,000 CY. Converting the 6.40 acre-foot storage volume to cubic yards gives 10,325.33 CY. "
         "The quantity is corrected; the unit price of $9.75/CY is unchanged.", align='justify')

    add_table(doc,
              ['Step', 'Value', 'Source'],
              [
                  ['Phase 3 detention allocation', '6.40 acre-feet', 'C-9 Storage Summary Table at 100-yr WSEL 2,857.91; MDS Rev. 1 Table 4-1'],
                  ['Conversion', '6.40 × 43,560 ÷ 27 = 10,325.33 CY', 'Calculation (43,560 SF/acre; 27 CF/CY)'],
                  ['Unit price', '$9.75 / CY', 'Schedule item 2.44 — detention basin excavation'],
                  ['Calculated extension', '$100,671.97 → $100,672.00', '10,325.33 CY × $9.75; round to dollar'],
                  ['Carried in Revision 0', '10,000 CY / $97,500.00', 'Estimate Revision 0, item 2.44'],
                  ['Change', '+325.33 CY / +$3,172.00', 'Calculation'],
              ],
              widths=[2.25, 1.85, 2.80], font_size=8.8,
              align=['left', 'left', 'left'])
    source_note(doc,
                "The preliminary detention calculation (DSR_Ph3_Detention_Calc_prelim.xlsx) shows 8.1 ac-ft and a "
                "2-acre footprint with 5.05-ft total depth. It is marked “PRELIMINARY — internal working file,” is "
                "dated 09/25/2026, and includes a 66.5-acre composite tributary; it is not consistent with C-9 or "
                "the accepted MDS and was not used. See Section 9.")

    # 4.5 line-by-line changes
    h2(doc, '4.5  Line-by-line quantity and unit-price changes')
    para(doc,
         "The following table lists every Section 2 quantity or unit-price change from Estimate Revision 0, "
         "with the sheet or schedule basis for each. No other Section 2 line changes.", align='justify')

    add_table(doc,
              ['Item', 'Change and description', 'Sheet basis', 'Revision 0\n(quantity @ unit price = amount)', 'Corrected\n(quantity @ unit price = amount)', 'Change'],
              [
                  ['2.03', 'Add 30-inch RCP, Class III, complete in place. The 30-inch outfall from the basin outlet headwall is shown on C-9 but is not in Revision 0.',
                   'C-9 Outlet Control Structure detail (invert at headwall 2,851.00; 0.25% slope); C-6 Plan View (existing 30-inch stub invert 2,850.75)',
                   '0 LF @ — = $0.00', '100 LF @ $138.00 = $13,800.00', '+$13,800.00'],
                  ['2.35 → 2.36', 'Replace 48-inch storm drain manholes, depth ≤ 8 ft, with 60-inch storm drain manholes, depth ≤ 10 ft; correct quantity from 14 to 10.',
                   'C-8 Structure Schedule (10 manhole components); C-8 Storm Drain Design Notes (“All manholes are 5-foot inside diameter unless noted otherwise”)',
                   '14 EA @ $6,400.00 = $89,600.00', '10 EA @ $8,750.00 = $87,500.00', '−$2,100.00'],
                  ['2.38', 'Add storm drain manhole additional depth beyond the 10-ft schedule base.',
                   'C-8 Structure Schedule rim and invert-out elevations (S-6, S-7, S-8, S-10, S-11, S-12, S-14)',
                   '0 VF @ — = $0.00', '22.02 VF @ $685.00 = $15,084.00', '+$15,084.00'],
                  ['2.44', 'Correct detention basin excavation quantity from 10,000 CY to the 6.40 acre-foot storage conversion; unit price unchanged.',
                   'C-9 Storage Summary Table (6.40 ac-ft at 100-yr WSEL 2,857.91); C-6 basin plan; MDS Rev. 1 Table 4-1',
                   '10,000 CY @ $9.75 = $97,500.00', '10,325.33 CY @ $9.75 = $100,672.00', '+$3,172.00'],
                  ['Net', 'Total Section 2 change', '', '', '', '+$29,956.00'],
              ],
              widths=[0.60, 1.60, 1.65, 1.05, 1.10, 0.90], font_size=7.8,
              bold_rows={4}, align=['left', 'left', 'left', 'right', 'right', 'right'])
    source_note(doc,
                "All other Section 2 items are unchanged or are flagged and retained; see Sections 5 and 6. "
                "The unrounded corrected Section 2 total is $1,306,889.70; line extensions rounded to the dollar give "
                "$1,306,890.00.")

    # 4.6 arithmetic proof
    h2(doc, '4.6  Arithmetic proof of the corrected subtotal')
    add_table(doc,
              ['Reconciliation step', 'Amount'],
              [
                  ['Section 2 subtotal, Estimate Revision 0', '$1,276,934.00'],
                  ['Less: item 2.35 — 14 EA 48-inch manholes', '−$89,600.00'],
                  ['Add: item 2.36 — 10 EA 60-inch manholes', '+$87,500.00'],
                  ['Add: item 2.38 — 22.02 VF additional depth', '+$15,084.00'],
                  ['Add: item 2.03 — 100 LF 30-inch RCP', '+$13,800.00'],
                  ['Add: item 2.44 — 325.33 CY additional excavation', '+$3,172.00'],
                  ['Corrected Section 2 subtotal (sum of rounded line extensions)', '$1,306,890.00'],
                  ['Memo only: unrounded corrected Section 2 total', '$1,306,889.70'],
              ],
              widths=[5.05, 1.85], font_size=9.2,
              bold_rows={6}, align=['left', 'right'])
    source_note(doc,
                "The $1,276,934.00 starting subtotal is the sum of the 13 Section 2 line extensions in the "
                "Estimate workbook (items 2.04 through 2.99). The $1,306,890.00 result is the sum of the 15 "
                "corrected line extensions in Section 5.")

    # ------------------------------------------------------------------ 5. CORRECTED SCHEDULE
    h1(doc, 'Corrected Section 2 Schedule', 5)
    para(doc,
         "The complete corrected Section 2 is reproduced below so that the subtotal can be checked line by "
         "line. The “Status / basis” column identifies whether the line is unchanged, revised, added, or "
         "flagged and retained at the carried amount. The subtotal is the sum of the extended amounts shown.",
         align='justify')

    sched_rows = [
        ['2.03', '30-inch RCP, Class III, complete in place', '100', 'LF', '$138.00', '$13,800.00', 'Added — C-9 outlet detail; C-6 stub invert'],
        ['2.04', '36-inch RCP, Class III, in trench, complete in place', '870', 'LF', '$172.00', '$149,640.00', 'Unchanged — C-8 / HGL R1–R4'],
        ['2.06', '48-inch RCP, Class III, in trench, complete in place', '687', 'LF', '$258.00', '$177,246.00', 'Unchanged — C-8 / HGL R5–R7'],
        ['2.08', '60-inch RCP, Class III, in trench, complete in place', '1,334', 'LF', '$372.00', '$496,248.00', 'Unchanged — C-8 / HGL R8–R14'],
        ['2.30', 'Catch basin, Type A, standard curb inlet, depth ≤ 6 ft', '12', 'EA', '$4,850.00', '$58,200.00', 'Flagged — C-8 specifies Type G; no Type G schedule item; carried amount retained'],
        ['2.34', 'Drop inlet, area drain', '2', 'EA', '$3,900.00', '$7,800.00', 'Retained — no plan dimension or stationing'],
        ['2.36', 'Storm drain manhole, 60-inch dia., depth ≤ 10 ft', '10', 'EA', '$8,750.00', '$87,500.00', 'Revised — C-8 Structure Schedule'],
        ['2.38', 'Storm drain manhole additional depth beyond 10 ft', '22.02', 'VF', '$685.00', '$15,084.00', 'Added — C-8 rim/invert elevations'],
        ['2.39', 'Junction structure, cast-in-place, sized per plan', '60', 'CY', '$1,150.00', '$69,000.00', 'Retained — no plan dimension'],
        ['2.40', 'Headwall, cast-in-place, up to 48-inch pipe', '2', 'EA', '$5,400.00', '$10,800.00', 'Unchanged — C-8 S-1 and C-9 outlet'],
        ['2.42', 'Riprap, D50 = 12 inches, on filter fabric', '500', 'SY', '$86.00', '$43,000.00', 'Flagged — C-9 specifies grouted D50 = 12 in.; no exact schedule item; carried amount retained'],
        ['2.44', 'Detention basin excavation, unclassified material', '10,325.33', 'CY', '$9.75', '$100,672.00', 'Revised — C-9 storage 6.40 ac-ft'],
        ['2.45', 'Detention basin outlet structure, per plan', '1', 'LS', '$28,000.00', '$28,000.00', 'Unchanged — schedule “Actual”; carried amount stands'],
        ['2.46', 'Detention basin fencing, 6-ft chain link with 3-strand barbed', '1,400', 'LF', '$34.00', '$47,600.00', 'Retained — no plan length'],
        ['2.99', 'Field connections to Phase 2 storm outfall and adjustments, allowance', '1', 'LS', '$2,300.00', '$2,300.00', 'Flagged — no schedule item; carried amount retained'],
        ['', 'Section 2 subtotal — Storm Drain and Detention', '', '', '', '$1,306,890.00', 'Sum of the 15 line extensions above'],
    ]
    add_table(doc,
              ['Item', 'Description', 'Qty', 'Unit', 'Unit price', 'Extended', 'Status / basis'],
              sched_rows,
              widths=[0.45, 1.62, 0.75, 0.36, 0.80, 1.00, 1.92], font_size=7.4,
              bold_rows={15}, align=['left', 'left', 'right', 'center', 'right', 'right', 'left'])
    source_note(doc,
                "Unit prices are from CC_Unit_Cost_Schedule.pdf effective 01/01/2026 (item numbers as shown). "
                "The removed item 2.35 (14 EA × $6,400.00 = $89,600.00) is not carried; its replacement is item "
                "2.36 plus item 2.38. Line extensions are rounded to the dollar; the sum of the rounded extensions "
                "is $1,306,890.00.")

    # ------------------------------------------------------------------ 6. FLAGGED
    h1(doc, 'Flagged and Retained Items', 6)
    para(doc,
         "The following items remain in the corrected Section 2 subtotal at the amounts carried in Estimate "
         "Revision 0. They are identified so that the surety broker and the County can see what is unresolved. "
         "Each is either (i) an item for which the published schedule has no matching item for what the plans "
         "show, (ii) an item for which the 08/21/2026 plans give no dimension or stationing, or (iii) an item "
         "the schedule prices as “Actual” for which the carried amount stands. None has been deleted or repriced.", align='justify')

    add_table(doc,
              ['Item', 'Issue and plan basis', 'Schedule status', 'Disposition', 'Amount carried'],
              [
                  ['2.30\nCatch basin, Type A, 12 EA',
                   'C-8 Storm Drain Design Notes: “Curb inlets are Type G with 8-foot opening per Clark County Standard Drawing SD-305.” C-8 Structure Schedule shows 9 curb-inlet components (S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12, S-13). Estimate carries 12 EA of Type A.',
                   'Schedule 2.30 is Type A, standard curb inlet, depth ≤ 6 ft; 2.31 is Type A additional depth; 2.32 is Type B; 2.33 is a combination inlet. No Type G item exists.',
                   'Flagged. No exact schedule item. The carried 12 EA / $58,200.00 is retained. The 9-versus-12 count difference and the Type G configuration are unresolved pending County direction or an approved alternate price.',
                   '$58,200.00'],
                  ['2.42\nRiprap, D50 = 12 in., 500 SY',
                   'C-9 Emergency Spillway detail: downstream apron is 15′ × 20′ grouted riprap, D50 = 12 in.; C-6 notes riprap protection at the outfall pipe invert and at the spillway discharge point per SD-402. The outfall riprap quantity is not dimensioned.',
                   'Schedule 2.42 is ungrouted riprap D50 = 12 in. at $86.00/SY; 2.43 is grouted riprap D50 = 18 in. at $128.00/SY. No grouted D50 = 12 in. item exists.',
                   'Flagged. No exact schedule item. The carried 500 SY / $43,000.00 is retained. The grouted D50 = 12 in. specification is not priced; an approved alternate would be required.',
                   '$43,000.00'],
                  ['2.99\nField connections, 1 LS',
                   'No schedule item for field connections to the Phase 2 storm outfall structure and adjustments. C-8 requires the contractor to expose and verify the existing Phase 2 stub at Sta. 3+60 prior to the Line B tie-in at S-14.',
                   'No matching schedule item.',
                   'Flagged. The carried $2,300.00 allowance is retained.',
                   '$2,300.00'],
                  ['2.34\nDrop inlet, 2 EA',
                   'The 08/21/2026 plans give no dimension or stationing for a drop inlet / area drain.',
                   'Schedule 2.34 matches the description.',
                   'Retained. The carried 2 EA / $7,800.00 stands under the no-dimension rule.',
                   '$7,800.00'],
                  ['2.39\nJunction structure, 60 CY',
                   'The 08/21/2026 plans give no dimension for a cast-in-place junction structure. S-15 is shown as a basin inflow structure but has no type or dimensions.',
                   'Schedule 2.39 matches the description.',
                   'Retained. The carried 60 CY / $69,000.00 stands under the no-dimension rule; it is the allowance used to absorb S-15 pending confirmation.',
                   '$69,000.00'],
                  ['2.46\nDetention basin fencing, 1,400 LF',
                   'The 08/21/2026 plans identify basin appurtenances and HOA ownership but give no fence length or stationing.',
                   'Schedule 2.46 matches the description.',
                   'Retained. The carried 1,400 LF / $47,600.00 stands under the no-dimension rule.',
                   '$47,600.00'],
                  ['2.45\nDetention basin outlet structure, 1 LS',
                   'C-9 shows a 4′ × 4′ reinforced concrete headwall with a 12″ × 18″ orifice plate and trash rack at the basin outlet.',
                   'Schedule 2.45 is “Actual, ≥ $18,000.”',
                   'Carried amount stands. The $28,000.00 lump sum is retained per the “Actual” rule.',
                   '$28,000.00'],
              ],
              widths=[0.85, 2.10, 1.65, 1.55, 0.75], font_size=7.6,
              align=['left', 'left', 'left', 'left', 'right'])
    source_note(doc,
                "Flagged total: $58,200.00 + $43,000.00 + $2,300.00 = $103,500.00. Retained total (2.34, 2.39, "
                "2.46 and 2.45): $152,400.00. All of these amounts are included in the $1,306,890.00 subtotal.")

    para(doc,
         "Flag rule applied. The instructions for this check were: price off the published schedule; where the "
         "schedule gives an “Actual,” the amount already carried stands; flag an item only where the schedule "
         "has nothing matching what the plans show, and leave the amount already carried in the subtotal for "
         "anything flagged; and where the plans give no dimension or stationing for a line item already in the "
         "estimate, the quantity already carried stands. Items 2.30, 2.42 and 2.99 meet the flag test; items "
         "2.34, 2.39 and 2.46 meet the no-dimension test; item 2.45 meets the “Actual” test. All are retained at "
         "the carried amounts shown.", align='justify', space_before=3)

    h3(doc, 'Sensitivity — not part of the $5,387,000 primary figure')
    para(doc,
         "For information only, the following outcomes would change the Section 2 subtotal if the County or the "
         "design team resolves a flag differently. They are not included in the primary bond figure and are "
         "not a recommendation.", align='justify')
    add_table(doc,
              ['Scenario', 'Change to Section 2', 'Indicative Section 2', 'Indicative bond'],
              [
                  ['Primary figure in this memo', '—', '$1,306,890.00', '$5,387,000'],
                  ['Type G inlets accepted and priced as Type A with additional depth (9 EA + 46.43 VF under 2.31)', '+$7,504.25', '$1,314,394.25', '$5,395,000'],
                  ['Access ramp approved under item 2.47 (227.78 SY × $32.00)', '+$7,288.89', '$1,314,178.89', '$5,394,000'],
                  ['Type G + access ramp (both of the above)', '+$14,793.14', '$1,321,683.14', '$5,402,000'],
                  ['S-1 treated solely as a headwall, not a manhole (removes 1 EA from 2.36)', '−$8,750.00', '$1,298,140.00', '$5,378,000'],
                  ['S-1 treated solely as a manhole, not a headwall (removes 1 EA from 2.40)', '−$5,400.00', '$1,301,490.00', '$5,382,000'],
              ],
              widths=[3.20, 1.20, 1.30, 1.20], font_size=8.2,
              align=['left', 'right', 'right', 'right'])
    source_note(doc,
                "Sensitivity calculations: Type G as Type A = 9 × $4,850 + 46.43 VF × $475 = $65,704.25 versus "
                "$58,200.00 carried, a difference of +$7,504.25. Access ramp = (2,859.20 − 2,851.00) ÷ 0.06 = "
                "136.67 LF × 15 ft = 2,050 SF = 227.78 SY × $32.00 = $7,288.89. Type G + access ramp = $7,504.25 + "
                "$7,288.89 = $14,793.14. S-1 removed from 2.36 = 1 EA × $8,750.00 = $8,750.00; S-1 removed from 2.40 "
                "= 1 EA × $5,400.00 = $5,400.00. Changes are shown to the cent; the indicative bonds are rounded up "
                "to the next $1,000.")

    # ------------------------------------------------------------------ 7. PLAN FEATURES
    h1(doc, 'Plan Features Shown but Not Priced in Section 2', 7)
    para(doc,
         "The plans show the following physical features within Section 2 scope that are not priced in "
         "Estimate Revision 0 and for which the published schedule has no exact item. They are not included in "
         "the corrected Section 2 subtotal. They are recorded here for the reconciliation and for the surety "
         "broker's awareness; if any is later priced under an approved alternate or a schedule item, the bond "
         "will need to be revised.", align='justify')

    add_table(doc,
              ['Feature', 'Plan basis', 'Why not priced', 'Potential treatment / note'],
              [
                  ['Basin access ramp — 15′ wide, 6% grade, 6″ aggregate base',
                   'C-6 Notes (“Maintenance access ramp … ramp surface to be 6-inch aggregate base course”); C-9 Detail — Access Ramp (15′ wide; 6% grade; 6″ aggregate base over compacted subgrade; ramp within east berm).',
                   'Schedule 2.47 is an access ramp of 4″ AC over 6″ aggregate base — a different surface section. No exact schedule match; no alternate price has been approved.',
                   'If approved under 2.47: ramp length = 8.20 ft ÷ 0.06 = 136.67 LF; area = 15 ft × 136.67 LF = 2,050 SF = 227.78 SY; 227.78 SY × $32.00 = $7,288.89. Not included.'],
                  ['Emergency spillway — 20′ × 6′ articulated concrete block over geotextile; 15′ × 20′ grouted riprap apron, D50 = 12″',
                   'C-9 Detail — Emergency Spillway (Weir): crest 2,858.50; weir length 20′; weir width 6′; 12″ × 18″ ACB over geotextile; downstream apron 15′ × 20′ grouted riprap D50 = 12″.',
                   'No ACB schedule item. Grouted D50 = 12″ riprap has no exact schedule item (see item 2.42 flag).',
                   'Unpriced. ACB area = 120 SF; apron = 300 SF = 33.33 SY. The grouted apron is addressed only by the item 2.42 flag; no separate amount is added.'],
                  ['Vehicle gate — 12′ chain-link swing gate with privacy slats',
                   'C-9 Detail — Access Ramp: “Vehicle gate at top of ramp: 12′ wide swing gate, chain-link with privacy slats, locked with HOA maintenance padlock.”',
                   'Schedule 10.06 is a 12′ tubular-steel vehicular gate with hardware — a different material and type. Section 10 is outside Section 2.',
                   'Unpriced. If a gate is later approved under 10.06, the schedule price is $3,850.00 per EA; not included in Section 2.'],
                  ['Perimeter maintenance path — 12′ wide, 6″ aggregate base',
                   'C-9 Cross-Section B–B′: “Perimeter maintenance path at top of north berm, 12′ wide, 6″ aggregate base.”',
                   'No length dimension is given, and there is no schedule item for an aggregate-base-only path.',
                   'Unpriced. Length to be confirmed; the path is on the north berm only.'],
                  ['S-15 basin inflow structure',
                   'C-6 / C-8 narrative: Line B carries the outfall reach to basin inflow structure S-15 (shown on Sheet C-6). HGL worksheet: rim 2,859.20; invert 2,852.50.',
                   'No structure type or dimensions are shown on C-6 or C-8; S-15 is not in the C-8 Structure Schedule. No schedule item can be selected with confidence.',
                   'Retained within the item 2.39 junction-structure allowance pending confirmation; no separate addition.'],
                  ['Orifice plate, trash rack and 4′ × 4′ reinforced concrete headwall',
                   'C-9 Detail — Outlet Control Structure and Orifice Plate.',
                   'Covered by the item 2.45 “Detention basin outlet structure, per plan” lump sum (schedule “Actual”).',
                   'No separate addition; included in the $28,000.00 item 2.45 amount.'],
                  ['Basin side-slope topsoil/hydroseed and 6″ compacted native soil basin bottom',
                   'C-9 Cross-Section B–B′: “12″ topsoil / hydroseed on side slopes; basin bottom lined with 6″ compacted native soil.”',
                   'Landscape and earthwork scope outside Section 2.',
                   'Not in Section 2; to be addressed under Sections 1 and 6 if required.'],
                  ['S-1 headwall / cleanout',
                   'C-8 Structure Schedule, S-1; C-8 profile.',
                   'Priced under item 2.40 headwall.',
                   'Included in 2.40; no separate addition.'],
                  ['Existing Phase 2 stub at Sta. 3+60 on Chuckwalla Way and S-14 tie-in',
                   'C-8 Storm Drain Design Notes; C-8 Structure Schedule S-14.',
                   'Connection/adjustment allowance.',
                   'Included in item 2.99; no separate addition.'],
              ],
              widths=[1.35, 1.70, 1.75, 2.10], font_size=7.6,
              align=['left', 'left', 'left', 'left'])
    source_note(doc,
                "The 30-inch RCP is not listed here because it is priced in the corrected subtotal as item 2.03. "
                "The basin outlet headwall, orifice plate and trash rack are covered by item 2.45; the S-1 "
                "headwall/cleanout is covered by item 2.40; the Phase 2 stub connection is covered by item 2.99.")

    # ------------------------------------------------------------------ 8. BOND
    h1(doc, 'Revised Bond Calculation', 8)
    para(doc,
         "The revised bond is computed from the corrected Section 2 subtotal and the unchanged balances of "
         "Sections 1 through 9. Sections 1, 3, 4, 5, 6, 7 and 8 are carried exactly as issued in Estimate "
         "Revision 0; only Section 2 changes.", align='justify')

    add_table(doc,
              ['Sec.', 'Description', 'Rev. 0', 'Corrected', 'Change'],
              [
                  ['1', 'Earthwork', '$504,191.75', '$504,191.75', '$0.00'],
                  ['2', 'Storm Drain and Detention', '$1,276,934.00', '$1,306,890.00', '+$29,956.00'],
                  ['3', 'Streets and Paving', '$1,037,800.00', '$1,037,800.00', '$0.00'],
                  ['4', 'Wet Utilities (Water and Sanitary Sewer)', '$1,031,100.00', '$1,031,100.00', '$0.00'],
                  ['5', 'Dry Utilities (Joint Trench and Appurtenances)', '$517,200.00', '$517,200.00', '$0.00'],
                  ['6', 'Landscape and Irrigation (Common Areas)', '$389,340.00', '$389,340.00', '$0.00'],
                  ['7', 'Monumentation and Survey', '$40,000.00', '$40,000.00', '$0.00'],
                  ['8', 'Traffic Control and Signage', '$60,000.00', '$60,000.00', '$0.00'],
                  ['', 'Construction subtotal, Sections 1–8', '$4,856,565.75', '$4,886,521.75', '+$29,956.00'],
                  ['9', 'Mobilization, bonds and insurance ($350,000) plus contingency ($150,000)', '$500,000.00', '$500,000.00', '$0.00'],
                  ['', 'Revised estimate total', '$5,356,565.75', '$5,386,521.75', '+$29,956.00'],
                  ['', 'Bond — rounded up to the next $1,000 (Schedule §12.02)', '$5,357,000.00', '$5,387,000.00', '+$30,000.00'],
              ],
              widths=[0.50, 2.55, 1.30, 1.30, 1.25], font_size=8.6,
              bold_rows={8, 10, 11}, align=['center', 'left', 'right', 'right', 'right'])
    source_note(doc,
                "Sources: Estimate Revision 0, Estimate and Summary sheets (original section subtotals and "
                "$5,357,000 bond); corrected Section 2 subtotal from Section 5 of this memo; Section 9 per "
                "Addendum No. 1 §§11.05 and 11.06.")

    para(doc,
         "Calculation: revised construction subtotal $4,886,521.75 + Section 9 allowances $500,000.00 = "
         "$5,386,521.75. Rounded up to the next $1,000: $5,387,000.00. The $30,000 increase over the "
         "Revision 0 bond is the $29,956.00 Section 2 net change rounded up at the final step.", align='justify')

    para(doc,
         "Per TM-22-500041 Condition 8, the performance bond is furnished in the full amount of the engineer's "
         "estimate of probable cost of the public improvements associated with the phase. Per Schedule §12.02, "
         "the final bonded amount is rounded up to the next $1,000. Section 9 allowances are unchanged: "
         "$350,000 mobilization, demobilization, bonds and contractor's insurance plus $150,000 contingency = "
         "$500,000, as agreed under Addendum No. 1 §§11.05 and 11.06. Item 11.02 (design, survey and "
         "construction inspection) is owner-carried and is not applied.", align='justify')

    callout(doc, 'Bond statement:',
            'The $5,357,000 bond statement in the Estimate Revision 0 Summary is superseded for surety-broker '
            'purposes by $5,387,000. If a labor-and-material bond is separately required, it is posted at the '
            'same amount per the estimate Summary.')

    # ------------------------------------------------------------------ 9. CONFLICTS
    h1(doc, 'Conflicts and Precedence', 9)
    para(doc,
         "The following conflicts were identified in the source documents. For each, the governing source and "
         "the resolution used in this memo are stated.", align='justify')

    add_table(doc,
              ['Topic', 'Source A', 'Source B', 'Governing source and resolution'],
              [
                  ['Phase 3 detention storage / geometry',
                   'C-6 Plan View, C-9 Storage Summary Table and MDS Rev. 1 Table 4-1 / Appendix D: 6.4 ac-ft; 293′ × 195′ top of berm; 129′ bottom width; 8.2-ft depth.',
                   'DSR_Ph3_Detention_Calc_prelim.xlsx (09/25/2026): 8.1 ac-ft; 2-acre footprint; 5.05-ft total depth; 66.5-acre composite tributary.',
                   'C-9 / MDS governs. The preliminary calculation is explicitly preliminary and includes offsite tributary; 6.4 ac-ft is used.'],
                  ['Catch-basin type',
                   'C-8 Storm Drain Design Notes: curb inlets are Type G with 8-foot opening per SD-305.',
                   'DSR_Ph3_QAQC_Checklist.xlsx: Type A and Type B catch-basin detail references.',
                   'C-8 current plan sheet governs; the QAQC checklist is an internal checklist, not design authority. Type G governs the specification, but no Type G schedule item exists (see item 2.30 flag).'],
                  ['Catch-basin quantity',
                   'C-8 Structure Schedule: 9 curb-inlet components (S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12, S-13).',
                   'Estimate item 2.30: 12 EA Type A.',
                   'C-8 governs the plan count, but because the schedule has no Type G item, the carried 12 EA / $58,200.00 is retained per the flag rule. The unresolved 9-versus-12 count difference is recorded.'],
                  ['Manhole diameter and depth',
                   'C-8 Storm Drain Design Notes and Structure Schedule: all manholes 5-ft (60-in) inside diameter; rim-to-invert-out depths 7.00–15.74 ft; 10 manhole components.',
                   'Estimate item 2.35: 14 EA, 48-inch diameter, depth ≤ 8 ft.',
                   'C-8 governs. Item 2.35 is replaced by item 2.36 (60-inch, depth ≤ 10 ft) for 10 EA plus item 2.38 additional depth for 22.02 VF.'],
                  ['Riprap material',
                   'C-6 / C-9: grouted riprap D50 = 12″ at the emergency-spillway apron; outfall riprap quantity not dimensioned.',
                   'Schedule 2.42: ungrouted D50 = 12″ at $86.00/SY; 2.43: grouted D50 = 18″ at $128.00/SY.',
                   'C-9 governs the material. No exact schedule item; item 2.42 is flagged and the carried 500 SY / $43,000.00 is retained.'],
                  ['Emergency-spillway freeboard',
                   'C-9 Detail: crest 2,858.50 − 100-yr WSEL 2,857.91 = 0.59 ft.',
                   'C-9 detail text says 0.71 ft above the 100-year water surface; the Basin Notes say 0.60 ft.',
                   'The elevations and arithmetic (0.59 ft) are used for geometry. The text discrepancy is noted for correction; no Section 2 quantity effect.'],
                  ['C-8 total run',
                   'C-8 Structure Schedule: S-14 at STA 26+49.65 = 2,649.65 LF.',
                   'C-8 narrative: Line A total run 2,649.67 LF.',
                   'The station table is used; the 0.02-ft difference is immaterial to pipe quantities.'],
                  ['Access ramp',
                   'C-6 / C-9: 15′ wide, 6% grade, 6″ aggregate base.',
                   'Schedule 2.47: access ramp, 4″ AC over 6″ aggregate base.',
                   'C-9 governs the scope. No exact schedule match; the ramp is flagged as unpriced, with potential 2.47 pricing only if approved.'],
                  ['Vehicle gate',
                   'C-9: 12′ chain-link swing gate with privacy slats.',
                   'Schedule 10.06: 12′ tubular-steel vehicular gate with hardware.',
                   'C-9 governs; no exact match, and 10.06 is outside Section 2. Flagged as unpriced.'],
                  ['Pipe cover at Sta. 4+80',
                   'C-8 profile note: minimum 4.0-ft clearance below finish grade.',
                   'CC-PW comment G-5: approximately 2.6 ft at Sta. 4+80 against a 3.0-ft minimum for the pipe class shown.',
                   'Design-review item, not a quantity change in this memo. To be resolved in the comment response / resubmittal; if the profile changes, pipe quantities will be rechecked.'],
              ],
              widths=[1.05, 2.05, 1.95, 1.85], font_size=7.6,
              align=['left', 'left', 'left', 'left'])
    source_note(doc,
                "Conflict resolution follows the precedence stated in Section 2: codes and conditions and the "
                "published schedule; then the accepted Master Drainage Study / CCRFCD criteria; then the current "
                "Phase 3 plans; then the HGL workbook; then Estimate Revision 0; then internal/preliminary documents.")

    # ------------------------------------------------------------------ 10. REQUIREMENTS
    h1(doc, 'Requirements and Exclusions', 10)
    bullet(doc, "Scope discipline: this memo stays strictly in Section 2. No changes are made to Sections 1, 3, "
                "4, 5, 6, 7 or 8. The corrected Section 2 subtotal simply flows into the construction subtotal.")
    bullet(doc, "Section 9 allowances: unchanged at $350,000 mobilization/bonds/insurance plus $150,000 "
                "contingency = $500,000. Addendum No. 1 §§11.05 and 11.06 governs; item 11.02 is owner-carried "
                "and is not applied.")
    bullet(doc, "Pricing source: only the effective 01/01/2026 Uniform Unit Cost Schedule, as supplemented by "
                "Addendum No. 1 effective 03/01/2026. No project-specific pricing and no alternate prices have "
                "been approved. Schedule §12.04 requires an “A” suffix and County approval for alternate prices.")
    bullet(doc, "“Actual” items: where the schedule says “Actual,” the amount already carried stands. Item 2.45, "
                "detention basin outlet structure, remains $28,000.00.")
    bullet(doc, "No matching schedule item: items 2.30 (Type G catch basins), 2.42 (grouted D50 = 12″ riprap) "
                "and 2.99 (field connections) are flagged, and the carried amounts remain in the subtotal.")
    bullet(doc, "No plan dimension or stationing: items 2.34 (drop inlet, 2 EA), 2.39 (junction structure, 60 CY) "
                "and 2.46 (fencing, 1,400 LF) are retained at the carried quantities. Item 2.99 (1 LS) is also "
                "retained at the carried allowance.")
    bullet(doc, "Rounding: pipe lengths are rounded up to the next whole foot; line extensions are rounded to "
                "the dollar; the final bond is rounded up to the next $1,000 per Schedule §12.02.")
    bullet(doc, "Exclusions: offsite and prior-phase work; Phase 2 bond items; landscape and irrigation; wet and "
                "dry utilities; streets and paving; traffic control and signage; survey and monumentation; "
                "geotechnical; and all other non-Section 2 scope. The estimate covers Phase 3 improvements only.")
    bullet(doc, "Escalation: no escalation reserve is included. Schedule §11.04 would add 3% per year beyond a "
                "24-month bond term if applicable; a term of 24 months or less is assumed in this memo.")
    bullet(doc, "County comments: the 10/09/2026 first-round comments are binding for the resubmittal but are not "
                "incorporated in the 08/21/2026 plan quantities. This memo is an interim Section 2 check, not a "
                "substitute for the comment response or a revised plan set.")

    # ------------------------------------------------------------------ 11. QUALIFICATIONS
    h1(doc, 'Qualifications and Limitations', 11)
    bullet(doc, "This memo is based on the Phase 3 Improvement Plans, First Submittal dated 08/21/2026 (Revision "
                "0, no revision triangles issued), and the supporting HGL workbook issued 07/2026. Those plans do "
                "not incorporate the County's 10/09/2026 comments. Comments G-4, G-5, G-6 and G-7 may affect "
                "quantities on the resubmittal; the bond should be re-verified against the revised plans before "
                "posting.")
    bullet(doc, "No field verification of quantities was performed. Existing ground was not provided for a basin "
                "cut/fill takeoff; the basin excavation quantity is derived from the 6.40 acre-foot storage "
                "allocation and the C-9 Storage Summary Table, not from a survey-based cut/fill calculation.")
    bullet(doc, "No project-specific or alternate pricing has been approved or used. The unit prices are the "
                "published Clark County Uniform Unit Cost Schedule prices effective 01/01/2026; no escalation "
                "reserve is included.")
    bullet(doc, "The bond term is assumed to be 24 months or less; if the term exceeds 24 months, Schedule §11.04 "
                "would add 3% per year and the bond would increase.")
    bullet(doc, "Quantities are from dimensions and stationing, not scaled measurements, except HGL reach R14 "
                "(240 LF), which the HGL workbook identifies as the scaled plan-view length from C-6.")
    bullet(doc, "This memo addresses Section 2 only. The other sections of the estimate were not independently "
                "rechecked and are carried as issued in Estimate Revision 0.")
    bullet(doc, "The flagged items remain in the subtotal at the carried amounts. If the County or the design team "
                "resolves any flag differently, the Section 2 subtotal and the bond will change. The sensitivities "
                "in Section 6 are for information only and are not part of the $5,387,000 primary figure.")
    bullet(doc, "This memo is provided to Callaway Land Partners for the surety-broker conversation and is not a "
                "substitute for the County's plan review, comment response or approval.")

    # ------------------------------------------------------------------ 12. SIGNATURE
    page_break(doc)
    h1(doc, 'Signature', 12)
    para(doc, "Respectfully submitted,", space_before=2, space_after=2)
    para(doc, "SUNDIAL ENGINEERING & SURVEY", bold=True, color=NAVY, space_after=18)
    para(doc, "________________________________________", space_after=1)
    para(doc, "Max Braddock", bold=True, space_after=0)
    para(doc, "Project Manager", space_after=0)
    para(doc, "Direct (702) 555-0144  ·  mbraddock@sundialensv.com", size=9, color=GREY, space_after=0)
    para(doc, "Date: 10/31/2026", space_after=16)
    para(doc, "Reviewed and approved for release:", space_after=2)
    para(doc, "SUNDIAL ENGINEERING & SURVEY", bold=True, color=NAVY, space_after=18)
    para(doc, "________________________________________", space_after=1)
    para(doc, "Jonathan R. Kessler, PE", bold=True, space_after=0)
    para(doc, "Principal-in-Charge", space_after=0)
    para(doc, "Nevada P.E. License No. 14203", space_after=0)
    para(doc, "Date: 10/31/2026", space_after=6)
    # seal block
    t = doc.add_table(rows=1, cols=1)
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = t.rows[0].cells[0]
    cell.width = Inches(2.6)
    set_cell_margins(cell, top=80, bottom=80, start=80, end=80)
    tblPr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'dashed'); el.set(qn('w:sz'), '6'); el.set(qn('w:space'), '0'); el.set(qn('w:color'), '7F7F7F')
        borders.append(el)
    tblPr.append(borders)
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run('[Nevada P.E. Seal]\nJonathan R. Kessler, P.E.\nNevada License No. 14203')
    r.font.size = Pt(8); r.font.color.rgb = GREY
    para(doc, '', space_after=4)
    para(doc, "This memo and the quantities in it are for the Phase 3 performance bond and the surety-broker "
              "conversation. The Section 2 subtotal is $1,306,890.00; the revised bond is $5,387,000.00.",
         italic=True, size=9, color=GREY, align='center')

    # ------------------------------------------------------------------ APPENDIX A
    page_break(doc)
    h1(doc, 'Appendix A — Structure and Depth Takeoff (Sheet C-8)', None)
    para(doc,
         "This appendix records the full C-8 Structure Schedule as transcribed for the Section 2 check, with "
         "the component classification and depth calculation used in Section 4.3. Dimensions and elevations are "
         "from Sheet C-8 of the Phase 3 Improvement Plans (First Submittal 08/21/2026).", align='justify')

    app_a_rows = []
    for r in manhole_rows:
        s, typ, sta, rim, ii, io, d, extra, is_m = r
        is_m = (is_m == 'Yes')          # the source cell is a string ('Yes'/'No')
        is_c = 'curb inlet' in typ.lower()
        is_hw = 'headwall' in typ.lower()
        if is_c and is_m:
            cls = 'Curb inlet + manhole'
        elif is_c:
            cls = 'Curb inlet'
        elif is_hw:
            cls = 'Manhole + headwall'
        else:
            cls = 'Manhole'
        app_a_rows.append([s, typ, sta, rim, ii, io, d, cls, extra])
    app_a_rows.append(['Manhole-only', 'total — 10 manhole components; 9 curb-inlet components excluded',
                       '', '', '', '', '115.74', '—', '22.02'])
    app_a_rows.append(['All structures', '14 structures — depth and additional depth include all 14',
                       '', '', '', '', '161.98', '—', '30.10'])
    add_table(doc,
              ['Struct.', 'Type per C-8', 'Station', 'Rim (ft)', 'Invert in (ft)', 'Invert out (ft)', 'Depth (ft)', 'Component classification', 'Addl. depth > 10 ft (VF)'],
              app_a_rows,
              widths=[0.65, 1.34, 0.62, 0.58, 0.58, 0.58, 0.50, 1.10, 0.95], font_size=7.0,
              bold_rows={14, 15}, align=['left', 'left', 'center', 'right', 'right', 'right', 'right', 'left', 'right'])
    source_note(doc,
                "Depth = rim − invert out. Additional depth = max(0, depth − 10.00). S-3, S-5, S-9 and S-13 are curb "
                "inlets without manhole components; their depths (8.31, 9.85, 12.77 and 15.31 ft) and additional depths "
                "(0.00, 0.00, 2.77 and 5.31 VF) are shown for completeness but are not included in the 115.74 ft / "
                "22.02 VF manhole-only totals used for items 2.36/2.38. All 14 structures total 161.98 ft of depth and "
                "30.10 VF of additional depth; the manhole-only totals are 115.74 ft and 22.02 VF; the four curb-inlet-only "
                "components total 46.24 ft and 8.08 VF. S-1 is a 5-ft manhole / headwall / cleanout and is intentionally "
                "counted as both a manhole component (item 2.36) and a headwall structure (item 2.40); see Section 4.3.")
    page_break(doc)
    add_table(doc,
              ['Component summary', 'Count', 'Structure numbers'],
              [
                  ['Total structures in C-8 Structure Schedule', '14', 'S-1 through S-14'],
                  ['Curb-inlet components', '9', 'S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12, S-13'],
                  ['  of which curb inlet only (no manhole)', '4', 'S-3, S-5, S-9, S-13'],
                  ['Manhole components', '10', 'S-1, S-2, S-4, S-6, S-7, S-8, S-10, S-11, S-12, S-14'],
                  ['Headwall structures', '2', 'S-1 (headwall/cleanout); C-9 detention basin outlet headwall'],
                  ['Manhole-only depth total (rim to invert out)', '115.74 ft', 'Sum of the 10 manhole-component depths'],
                  ['Manhole-only additional depth beyond 10 ft', '22.02 VF', 'S-6, S-7, S-8, S-10, S-11, S-12, S-14'],
                  ['All-structure depth total (14 structures)', '161.98 ft', 'All 14 structures, including the 4 curb-inlet-only components'],
                  ['All-structure additional depth (14 structures)', '30.10 VF', 'Includes S-3, S-5, S-9 and S-13 (0.00, 0.00, 2.77 and 5.31 VF)'],
                  ['Curb-inlet-only depth total (4 structures)', '46.24 ft', 'S-3, S-5, S-9, S-13'],
                  ['Curb-inlet-only additional depth (4 structures)', '8.08 VF', 'S-9 (2.77 VF) + S-13 (5.31 VF)'],
              ],
              widths=[2.45, 1.00, 3.45], font_size=8.0,
              align=['left', 'center', 'left'])

    # ------------------------------------------------------------------ APPENDIX B
    page_break(doc)
    h1(doc, 'Appendix B — Plan Features Not Priced: Detail and Calculations', None)
    para(doc,
         "This appendix expands Section 7. None of the amounts below is included in the $1,306,890.00 "
         "Section 2 subtotal or the $5,387,000.00 bond. The calculations are provided so the design team and "
         "the surety broker can see the potential magnitude if a feature is later authorized.", align='justify')

    h3(doc, 'B.1  Basin access ramp')
    add_table(doc,
              ['Step', 'Value', 'Source / calculation'],
              [
                  ['Ramp width', '15 ft', 'C-9 Detail — Access Ramp'],
                  ['Ramp grade', '6%', 'C-6 Notes; C-9 Detail — Access Ramp'],
                  ['Top of berm', '2,859.20 ft', 'C-6 Plan View; C-9 Cross-Section A–A′'],
                  ['Basin bottom', '2,851.00 ft', 'C-6 Plan View; C-9 Cross-Section A–A′'],
                  ['Vertical drop', '8.20 ft', '2,859.20 − 2,851.00'],
                  ['Ramp length', '8.20 ÷ 0.06 = 136.67 LF', 'Calculation'],
                  ['Ramp area', '15 × 136.67 = 2,050 SF = 227.78 SY', 'Calculation (9 SF/SY)'],
                  ['Surface section', '6″ aggregate base over compacted subgrade', 'C-6 Notes; C-9 Detail — Access Ramp'],
                  ['Schedule closest item', '2.47 — access ramp, 4″ AC over 6″ aggregate base, $32.00/SY', 'CC_Unit_Cost_Schedule.pdf'],
                  ['Potential amount if 2.47 approved', '227.78 SY × $32.00 = $7,288.89', 'Calculation'],
              ],
              widths=[1.75, 2.15, 3.00], font_size=8.6,
              align=['left', 'left', 'left'])

    h3(doc, 'B.2  Emergency spillway and apron')
    add_table(doc,
              ['Item', 'Dimension', 'Area / quantity', 'Schedule status'],
              [
                  ['Articulated concrete block, 12″ × 18″ over geotextile', '20′ long × 6′ wide', '120 SF', 'No ACB schedule item; unpriced'],
                  ['Downstream grouted riprap apron, D50 = 12″', '15′ × 20′', '300 SF = 33.33 SY', 'No grouted D50 = 12″ item; item 2.42 flag'],
                  ['Weir crest', '2,858.50 ft; 20′ long; 6′ wide', '—', 'C-9 Detail — Emergency Spillway (Weir)'],
                  ['Freeboard above 100-yr WSEL', '2,858.50 − 2,857.91 = 0.59 ft', '—', 'Elevations/arithmetic; C-9 text says 0.71 ft and Basin Notes say 0.60 ft — note discrepancy'],
              ],
              widths=[2.25, 1.55, 1.25, 1.85], font_size=8.4,
              align=['left', 'left', 'left', 'left'])

    h3(doc, 'B.3  Vehicle gate')
    add_table(doc,
              ['Item', 'Plan / schedule description', 'Qty', 'Status'],
              [
                  ['Vehicle gate at top of access ramp', '12′ wide swing gate, chain-link with privacy slats, HOA maintenance padlock (C-9)', '1 EA', 'Unpriced; no exact schedule item'],
                  ['Closest schedule item', '10.06 — vehicular gate, tubular steel, 12-ft wide with hardware, $3,850.00/EA', '1 EA', 'Different material/type; Section 10 outside Section 2; not included'],
              ],
              widths=[1.65, 3.15, 0.55, 1.55], font_size=8.2,
              align=['left', 'left', 'center', 'left'])

    h3(doc, 'B.4  Perimeter maintenance path and S-15')
    add_table(doc,
              ['Feature', 'Plan basis', 'Dimension / quantity', 'Status'],
              [
                  ['Perimeter maintenance path', 'C-9 Cross-Section B–B′', '12′ wide, 6″ aggregate base; length not given (north berm only)', 'Unpriced; length to be confirmed'],
                  ['S-15 basin inflow structure', 'C-6 / C-8 narrative; HGL worksheet', 'Rim 2,859.20; invert 2,852.50; no type or dimensions', 'Retained within item 2.39 allowance; no separate addition'],
              ],
              widths=[1.45, 1.65, 2.10, 1.70], font_size=8.4,
              align=['left', 'left', 'left', 'left'])

    # ------------------------------------------------------------------ APPENDIX C
    page_break(doc)
    h1(doc, 'Appendix C — Document Register', None)
    para(doc,
         "The following documents were opened and reviewed for this memo. The status column records whether the "
         "document was used as authority, used for context, or not used, and why.", align='justify')
    add_table(doc,
              ['Document', 'Status', 'Basis / use'],
              [
                  ['Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf', 'Governing', 'First Submittal 08/21/2026; Revision 0. Sheets C-6, C-8 and C-9 govern Section 2 quantities.'],
                  ['Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx', 'Governing', 'Issued 07/2026. Pipe reaches R1–R14 and structure stations.'],
                  ['Cost Estimates/CC_Unit_Cost_Schedule.pdf', 'Governing', 'Effective 01/01/2026; Addendum No. 1 effective 03/01/2026. Unit prices, Section 11, rounding, alternate-price procedure.'],
                  ['Cost Estimates/DSR_Ph3_Engineers_Estimate.xlsx', 'Baseline', 'Estimate Revision 0 — Initial Issue 10/10/2026. Corrected by this memo.'],
                  ['Reports-Studies/DSR_Master_Drainage_Study.pdf', 'Governing', 'Revision 1, February 2022; accepted by CCRFCD 02/28/2022. Phase 3 allocation 6.4 ac-ft (Table 4-1).'],
                  ['Correspondence/Agency/TM-22-500041_Conditions_of_Approval_03142022.pdf', 'Governing', 'Approved 03/14/2022. Condition 8 — bond in full amount of the engineer’s estimate.'],
                  ['Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf', 'Binding for resubmittal; not incorporated in plan quantities', 'First-round comments 10/09/2026. G-4 through G-7 are follow-ups that may affect future quantities.'],
                  ['Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx', 'Not used', 'PRELIMINARY internal working file 09/25/2026; 8.1 ac-ft, 2-acre footprint, 5.05-ft depth, 66.5-acre composite tributary — conflicts with C-9/MDS 6.4 ac-ft.'],
                  ['Design-Drafting/Phase 3/DSR_Ph3_QAQC_Checklist.xlsx', 'Not used as design authority', 'Internal pre-submittal checklist 08/18/2026; Type A/B references conflict with C-8 Type G.'],
                  ['Correspondence/Agency/TM-22-500041_DetailedTeamReview_draft_conditions.pdf', 'Not used', 'Marked “DRAFT — NOT FINAL — DO NOT CITE.” Approved 03/14/2022 conditions used instead.'],
                  ['Tenders-Contracts/DSR_Ph2_SIA_and_Bond.pdf', 'Not used', 'Prior phase (Phase 2) agreement and bond; not Section 2 authority; bond amount not used.'],
                  ['Design-Drafting/Phase 2 As-Builts/DSR_Ph2_AsBuilts.pdf', 'Context only', 'Prior-phase as-builts; the existing 30-inch outfall stub invert 2,850.75 is cited on C-6.'],
                  ['Design-Drafting/Landscape/DSR_Ph1-2_Landscape_APPROVED_2022.pdf', 'Not used', 'Prior-phase landscape approval; not Phase 3.'],
                  ['Design-Drafting/Landscape/DSR_Ph3_Landscape_L1-L4.pdf', 'Context only', 'Landscape scope outside Section 2.'],
                  ['Design-Drafting/Phase 3/DSR_Ph3_DryUtility_Composite.pdf', 'Context only', 'Dry utility scope outside Section 2.'],
                  ['Design-Drafting/Phase 3/DSR_Ph3_Street_FireAccess_Plan.pdf', 'Context only', 'Street and fire access scope outside Section 2.'],
                  ['Reports-Studies/DSR_Ph3_Traffic_Impact_Statement.pdf', 'Context only', 'Traffic scope outside Section 2.'],
                  ['Reports-Studies/DSR_Geotechnical_Report.pdf', 'Context only', 'Geotechnical context; no Section 2 quantity.'],
                  ['Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx', 'Context only', 'Hydrology supporting the storm drain; quantities from C-8/HGL.'],
                  ['Reports-Studies/DSR_Ph3_Water_Budget.xlsx / DSR_Irrigation_Demand_Worksheet.xlsx', 'Context only', 'Landscape/irrigation outside Section 2.'],
                  ['Reference/Title/DSR_Ph3_Preliminary_Title_Report.pdf', 'Context only', 'Title/entitlement; outside Section 2.'],
                  ['Design-Drafting/Survey/DSR_Ph1-2_FinalMap_recorded_12232024.pdf', 'Context only', 'Recorded prior-phase final map; boundary reference.'],
                  ['Health and Safety/*_original.pdf, NOT_NVR100000_Ph1-2.pdf, NOI_and_Authorization_original.pdf', 'Not used', 'Original or terminated documents; not Section 2 authority.'],
                  ['Health and Safety/NVR100000_General_Permit_current.pdf, DSR_Ph3_DustControl_Permit.pdf, DSR_Ph3_Grading_Permit_Application.pdf, DSR_SWPPP_original.pdf', 'Not used', 'Health and safety / permit documents; not Section 2 quantity authority.'],
                  ['Meeting Notes/DSR_Ph3_Weekly_Meeting_Notes.docx, DSR_Ph3_PreApp_Meeting_Notes.docx, DSR_Ph2_Precon_Meeting_Notes.docx', 'Context only', 'Project record; no Section 2 quantity authority.'],
                  ['Correspondence/Client/*.eml and Correspondence/Agency/*.pdf (other than the two listed above)', 'Context only', 'Project correspondence; no Section 2 quantity authority.'],
              ],
              widths=[2.65, 1.10, 3.15], font_size=7.2,
              align=['left', 'left', 'left'])

    # ------------------------------------------------------------------ APPENDIX D
    h1(doc, 'Appendix D — Source Arithmetic and Cross-Checks', None)
    para(doc,
         "This appendix records the arithmetic behind the principal figures. All amounts are U.S. dollars.", align='justify')

    h3(doc, 'D.1  Estimate Revision 0 Section 2 — line items as carried')
    orig_rows = [
        ['2.04', '36-inch RCP, Class III', '870', 'LF', '$172.00', '$149,640.00'],
        ['2.06', '48-inch RCP, Class III', '687', 'LF', '$258.00', '$177,246.00'],
        ['2.08', '60-inch RCP, Class III', '1,334', 'LF', '$372.00', '$496,248.00'],
        ['2.30', 'Catch basin, Type A', '12', 'EA', '$4,850.00', '$58,200.00'],
        ['2.34', 'Drop inlet, area drain', '2', 'EA', '$3,900.00', '$7,800.00'],
        ['2.35', 'Storm drain manhole, 48-inch, depth ≤ 8 ft', '14', 'EA', '$6,400.00', '$89,600.00'],
        ['2.39', 'Junction structure, cast-in-place', '60', 'CY', '$1,150.00', '$69,000.00'],
        ['2.40', 'Headwall, cast-in-place, up to 48-inch pipe', '2', 'EA', '$5,400.00', '$10,800.00'],
        ['2.42', 'Riprap, D50 = 12 inches, on filter fabric', '500', 'SY', '$86.00', '$43,000.00'],
        ['2.44', 'Detention basin excavation', '10,000', 'CY', '$9.75', '$97,500.00'],
        ['2.45', 'Detention basin outlet structure', '1', 'LS', '$28,000.00', '$28,000.00'],
        ['2.46', 'Detention basin fencing', '1,400', 'LF', '$34.00', '$47,600.00'],
        ['2.99', 'Field connections and adjustments, allowance', '1', 'LS', '$2,300.00', '$2,300.00'],
        ['', 'Section 2 subtotal — Revision 0', '', '', '', '$1,276,934.00'],
    ]
    add_table(doc,
              ['Item', 'Description', 'Qty', 'Unit', 'Unit price', 'Extended'],
              orig_rows,
              widths=[0.50, 3.05, 0.65, 0.42, 0.90, 1.05], font_size=8.0,
              bold_rows={13}, align=['left', 'left', 'right', 'center', 'right', 'right'])

    h3(doc, 'D.2  Corrected Section 2 — line items')
    corr_rows = [[r[0], r[1], r[2], r[3], r[4], r[5]] for r in sched_rows[:-1]]
    corr_rows.append(['', 'Section 2 subtotal — corrected', '', '', '', '$1,306,890.00'])
    add_table(doc,
              ['Item', 'Description', 'Qty', 'Unit', 'Unit price', 'Extended'],
              corr_rows,
              widths=[0.50, 3.05, 0.70, 0.42, 0.90, 1.05], font_size=8.0,
              bold_rows={15}, align=['left', 'left', 'right', 'center', 'right', 'right'])

    h3(doc, 'D.3  Cross-checks')
    add_table(doc,
              ['Check', 'Value', 'Result'],
              [
                  ['Original Section 2 sum of 13 line extensions', '$1,276,934.00', 'Agrees with Estimate Revision 0'],
                  ['Corrected Section 2 sum of 15 rounded line extensions', '$1,306,890.00', 'Agrees with Section 5'],
                  ['Corrected Section 2 unrounded total', '$1,306,889.70', 'Rounds to $1,306,890.00'],
                  ['Section 2 net change', '$1,306,890.00 − $1,276,934.00 = $29,956.00', 'Agrees with change table'],
                  ['Construction subtotal, Sections 1–8', '$4,886,521.75', 'Sum of section subtotals'],
                  ['Revised estimate total', '$4,886,521.75 + $500,000.00 = $5,386,521.75', 'Calculation'],
                  ['Revised bond', 'CEILING($5,386,521.75, $1,000) = $5,387,000.00', 'Schedule §12.02'],
                  ['Revision 0 bond', 'CEILING($5,356,565.75, $1,000) = $5,357,000.00', 'Agrees with Summary sheet'],
                  ['Pipe quantities', '870 / 687 / 1,334 LF', 'Agree with HGL reaches R1–R14'],
                  ['Manhole additional depth', '22.02 VF', 'Sum of seven depth overruns'],
                  ['Basin storage', '6.40 ac-ft', 'C-9 table and MDS Table 4-1'],
              ],
              widths=[2.55, 2.75, 1.60], font_size=8.2,
              align=['left', 'left', 'left'])

    # ------------------------------------------------------------------ closing
    para(doc, '', space_after=2)
    para(doc, '— End of memo —', italic=True, size=8, color=GREY, align='center')

    cp = doc.core_properties
    cp.title = 'Desert Sage Ranch Phase 3 - Section 2 Storm Drain and Detention Reconciliation and Revised Performance Bond Amount'
    cp.subject = 'Memo to Callaway Land Partners - Section 2 reconciliation, corrected subtotal and revised bond'
    cp.author = 'Max Braddock, Sundial Engineering & Survey'
    cp.last_modified_by = 'Max Braddock'
    cp.category = 'Correspondence - Client'
    cp.comments = 'Memo dated 10/31/2026. Corrected Section 2 subtotal $1,306,890.00; revised bond $5,387,000.00.'
    doc.save(OUT)
    print('Saved', OUT)

if __name__ == '__main__':
    build()
