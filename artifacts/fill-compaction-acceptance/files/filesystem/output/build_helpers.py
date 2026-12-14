# -*- coding: utf-8 -*-
"""Helper functions for building the Thelbridge materials acceptance record."""
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Calibri"
DARK = RGBColor(0x1F, 0x1F, 0x1F)
GREY = RGBColor(0x59, 0x59, 0x59)
MIDGREY = RGBColor(0x7F, 0x7F, 0x7F)
RED = RGBColor(0xC0, 0x00, 0x00)
DARKRED = RGBColor(0x9C, 0x00, 0x06)
BLUE = RGBColor(0x1F, 0x4E, 0x79)


def set_run(run, size=10, bold=False, italic=False, color=None, name=FONT, spacing=None, caps=False):
    """Set run formatting explicitly (Calibri, size, bold, italic, colour, optional letter spacing)."""
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rFonts.set(qn(attr), name)
    if spacing is not None:
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(spacing))
        rPr.append(sp)
    if caps:
        c = OxmlElement('w:caps')
        rPr.append(c)


def para_format(p, before=0, after=6, align=None, left=None, first=None, keep_next=False, line=None, keep_together=False):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if align is not None:
        p.alignment = align
    if left is not None:
        pf.left_indent = Inches(left)
    if first is not None:
        pf.first_line_indent = Inches(first)
    if keep_next:
        pf.keep_with_next = True
    if keep_together:
        pf.keep_together = True
    if line is not None:
        pf.line_spacing = line


def add_para(doc, text="", size=10, bold=False, italic=False, color=None, before=0, after=6,
             align=None, left=None, first=None, keep_next=False, line=None, style=None):
    p = doc.add_paragraph(style=style)
    para_format(p, before=before, after=after, align=align, left=left, first=first,
                keep_next=keep_next, line=line)
    if text:
        r = p.add_run(text)
        set_run(r, size=size, bold=bold, italic=italic, color=color)
    return p


def add_runs_para(doc, runs, size=10, before=0, after=6, align=None, left=None, first=None,
                  keep_next=False, line=None):
    """runs: list of (text, dict-of-run-kwargs) or (text, bold) or text."""
    p = doc.add_paragraph()
    para_format(p, before=before, after=after, align=align, left=left, first=first,
                keep_next=keep_next, line=line)
    for item in runs:
        if isinstance(item, str):
            r = p.add_run(item); set_run(r, size=size)
        elif isinstance(item, tuple):
            text, opts = item
            if isinstance(opts, bool):
                r = p.add_run(text); set_run(r, size=size, bold=opts)
            else:
                r = p.add_run(text); set_run(r, size=opts.get('size', size), bold=opts.get('bold', False),
                                             italic=opts.get('italic', False), color=opts.get('color'),
                                             spacing=opts.get('spacing'))
        else:
            raise ValueError(item)
    return p


def add_bottom_border(p, color="1F1F1F", sz="12", space="4"):
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = OxmlElement('w:pBdr')
        pPr.append(pBdr)
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), sz)
    bottom.set(qn('w:space'), space)
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)


def add_top_border(p, color="7F7F7F", sz="6", space="2"):
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = OxmlElement('w:pBdr')
        pPr.append(pBdr)
    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), sz)
    top.set(qn('w:space'), space)
    top.set(qn('w:color'), color)
    pBdr.append(top)


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    para_format(p, before=12, after=4, keep_next=True)
    r = p.add_run(text)
    set_run(r, size=10.5, bold=True, color=DARK)
    return p


def add_subheading(doc, text, before=8, after=3):
    p = doc.add_paragraph()
    para_format(p, before=before, after=after, keep_next=True)
    r = p.add_run(text)
    set_run(r, size=10, bold=True, color=DARK)
    return p


def add_bullet(doc, text, size=10, level=0, after=3):
    p = doc.add_paragraph()
    left = 0.22 + 0.22 * level
    para_format(p, before=0, after=after, left=left, first=-0.15)
    r = p.add_run("\u2022  " + text)
    set_run(r, size=size)
    return p


def add_numbered(doc, number, text, size=10, after=4):
    p = doc.add_paragraph()
    para_format(p, before=0, after=after, left=0.28, first=-0.22)
    r = p.add_run(f"{number}.  " + text)
    set_run(r, size=size)
    return p


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)


def set_cell_borders(cell, color="A6A6A6", sz="4", edges=("top", "left", "bottom", "right")):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn('w:tcBorders'))
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in edges:
        el = tcBorders.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge)
            tcBorders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)


def set_table_borders(table, color="A6A6A6", sz="4"):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = tblPr.find(qn('w:tblBorders'))
    if borders is None:
        borders = OxmlElement('w:tblBorders')
        tblPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = borders.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge)
            borders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)


def set_table_cell_margins(table, top=30, bottom=30, left=60, right=60):
    tbl = table._tbl
    tblPr = tbl.tblPr
    mar = tblPr.find(qn('w:tblCellMar'))
    if mar is None:
        mar = OxmlElement('w:tblCellMar')
        tblPr.append(mar)
    for edge, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = mar.find(qn('w:' + edge))
        if el is None:
            el = OxmlElement('w:' + edge)
            mar.append(el)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')


def set_table_fixed(table):
    table.autofit = False
    table.allow_autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)


def set_col_widths(table, widths):
    for row in table.rows:
        for idx, w in enumerate(widths):
            if idx < len(row.cells):
                row.cells[idx].width = Inches(w)
    # also set gridCol widths
    tbl = table._tbl
    grid = tbl.find(qn('w:tblGrid'))
    if grid is not None:
        cols = grid.findall(qn('w:gridCol'))
        for idx, w in enumerate(widths):
            if idx < len(cols):
                cols[idx].set(qn('w:w'), str(int(w * 1440)))


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement('w:cantSplit')
    cantSplit.set(qn('w:val'), 'true')
    trPr.append(cantSplit)


def add_table(doc, headers, rows, widths, font_size=8.0, header_fill="D9E2F3",
              align_center_cols=None, bold_first_col=False, header_size=None, row_fills=None):
    """Create a professional table with a repeating header row."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed(table)
    set_table_borders(table)
    set_table_cell_margins(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    set_row_cant_split(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        para_format(p, before=0, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(h)
        set_run(r, size=header_size or font_size, bold=True, color=DARK)
        shade_cell(cell, header_fill)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for ridx, row in enumerate(rows):
        tr = table.add_row()
        set_row_cant_split(tr)
        for i, val in enumerate(row):
            cell = tr.cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.CENTER if (align_center_cols and i in align_center_cols) else WD_ALIGN_PARAGRAPH.LEFT
            para_format(p, before=0, after=0, align=align)
            r = p.add_run(str(val))
            set_run(r, size=font_size, bold=(bold_first_col and i == 0))
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if row_fills and ridx in row_fills:
                shade_cell(cell, row_fills[ridx])
    set_col_widths(table, widths)
    return table


def add_page_number_field(paragraph, field):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = field
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = "1"
    fldChar3 = OxmlElement('w:fldChar'); fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2); run._r.append(t); run._r.append(fldChar3)
    return run
