# -*- coding: utf-8 -*-
"""Helper library for building the G-4 spillway memorandum."""
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x59, 0x59, 0x59)
ACCENT = RGBColor(0x8C, 0x1D, 0x18)

TABLE_COUNTER = [0]
NUMBER_COUNTER = [0]

def set_cell_shading(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)

def set_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement('w:cantSplit')
    trPr.append(cantSplit)

def set_cell_margins(table, top=30, bottom=30, left=60, right=60):
    tblPr = table._tbl.tblPr
    tblCellMar = OxmlElement('w:tblCellMar')
    for tag, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = OxmlElement('w:' + tag)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')
        tblCellMar.append(el)
    tblPr.append(tblCellMar)

def set_table_borders(table, sz=4, color='8EA9DB'):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)

def add_runs(paragraph, text, size=None, color=None, bold_all=False, italic_all=False):
    """Add text to a paragraph, parsing **bold** and *italic* inline markup."""
    tokens = re.split(r'(\*\*.*?\*\*|\*.*?\*)', text)
    for tok in tokens:
        if not tok:
            continue
        bold = bold_all
        italic = italic_all
        s = tok
        if tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            bold = True
            s = tok[2:-2]
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            italic = True
            s = tok[1:-1]
        run = paragraph.add_run(s)
        run.bold = bold
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color

def style_document(doc):
    # Page setup
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.header_distance = Inches(0.35)
        section.footer_distance = Inches(0.35)

    styles = doc.styles
    normal = styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(10.0)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.line_spacing = 1.03

    for lvl, size, color, before, after in ((1, 13, NAVY, 12, 5), (2, 11.5, NAVY, 9, 4), (3, 10.5, NAVY, 7, 3)):
        st = styles['Heading %d' % lvl]
        st.font.name = 'Calibri'
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True

    for name in ('List Bullet', 'List Number'):
        st = styles[name]
        st.font.name = 'Calibri'
        st.font.size = Pt(10.0)
        st.paragraph_format.space_after = Pt(1)
        st.paragraph_format.line_spacing = 1.05

def add_header_footer(doc, header_text, footer_left):
    section = doc.sections[0]
    # Header
    hp = section.header.paragraphs[0]
    hp.text = ''
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = hp.add_run(header_text)
    run.font.size = Pt(8)
    run.font.color.rgb = GREY
    # bottom border on header paragraph
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), 'BFBFBF')
    pBdr.append(bottom)
    pPr.append(pBdr)
    # Footer (centered, single line)
    fp = section.footer.paragraphs[0]
    fp.text = ''
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run(footer_left + '  •  Page ')
    run.font.size = Pt(8)
    run.font.color.rgb = GREY
    add_field(fp, 'PAGE')
    run2 = fp.add_run(' of ')
    run2.font.size = Pt(8)
    run2.font.color.rgb = GREY
    add_field(fp, 'NUMPAGES')
    # different first page header/footer
    section.different_first_page_header_footer = True

def add_field(paragraph, instr):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = ' %s ' % instr
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    run.font.size = Pt(8)
    run.font.color.rgb = GREY

def add_heading(doc, text, level=1):
    NUMBER_COUNTER[0] = 0
    p = doc.add_heading(text, level=level)
    # ensure font color and size applied by style
    return p

def add_para(doc, text, size=None, color=None, bold=False, italic=False, align=None, space_after=None, keep_with_next=False):
    p = doc.add_paragraph()
    add_runs(p, text, size=size, color=color, bold_all=bold, italic_all=italic)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'right':
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if keep_with_next:
        p.paragraph_format.keep_with_next = True
    return p

def add_bullet(doc, text, level=0):
    p = doc.add_paragraph()
    indent = 0.28 + 0.25 * level
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.03
    p.paragraph_format.tab_stops.add_tab_stop(Inches(indent))
    run = p.add_run('\u2022\t')
    run.font.size = Pt(10)
    run.font.color.rgb = NAVY
    add_runs(p, text)
    return p

def add_number(doc, text):
    NUMBER_COUNTER[0] += 1
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.32)
    p.paragraph_format.first_line_indent = Inches(-0.22)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.03
    p.paragraph_format.tab_stops.add_tab_stop(Inches(0.32))
    run = p.add_run('%d.\t' % NUMBER_COUNTER[0])
    run.font.size = Pt(10)
    run.font.color.rgb = NAVY
    add_runs(p, text)
    return p

def add_caption(doc, caption):
    p = doc.add_paragraph()
    run = p.add_run(caption)
    run.bold = True
    run.font.size = Pt(9.5)
    run.font.color.rgb = NAVY
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    return p

def add_table(doc, headers, rows, widths=None, font_size=8.5, caption=None, header_fill='1F3864', zebra=True, first_col_bold=False, label=None, cant_split=True):
    if caption:
        if label:
            add_caption(doc, '%s — %s' % (label, caption))
        else:
            TABLE_COUNTER[0] += 1
            add_caption(doc, 'Table %d — %s' % (TABLE_COUNTER[0], caption))
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    set_cell_margins(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_cell_shading(cell, header_fill)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for ri, row in enumerate(rows):
        tr = table.add_row()
        if cant_split:
            set_cant_split(tr)
        for ci, val in enumerate(row):
            cell = tr.cells[ci]
            cell.text = ''
            p = cell.paragraphs[0]
            add_runs(p, str(val), size=font_size)
            if first_col_bold and ci == 0:
                for r in p.runs:
                    r.bold = True
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            if zebra and ri % 2 == 1:
                set_cell_shading(cell, 'EDF2F9')
    if widths:
        for i, w in enumerate(widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)
    return table

def add_page_break(doc):
    doc.add_page_break()

def add_rule(doc):
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '1F3864')
    pBdr.append(bottom)
    pPr.append(pBdr)
    p.paragraph_format.space_after = Pt(6)
