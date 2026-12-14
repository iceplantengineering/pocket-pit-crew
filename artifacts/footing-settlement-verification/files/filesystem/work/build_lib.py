# -*- coding: utf-8 -*-
"""Helpers for building the verification memo from the Thelbridge template."""
import copy
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BODY_PT = 10.0
HEAD_PT = 10.5
TABLE_PT = 8.5
DARK = RGBColor(0x1F, 0x1F, 0x1F)
GREY = RGBColor(0x59, 0x59, 0x59)
NAVY = RGBColor(0x1F, 0x3B, 0x63)

def set_run(run, size=BODY_PT, bold=False, italic=False, color=None, name='Calibri'):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.insert(0, rFonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rFonts.set(qn(a), name)

def fmt_para(p, before=0, after=4, line=0.98, keep_next=False, align=None,
             left=0.0, first=0.0, keep_lines=True):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_next
    pf.keep_together = keep_lines
    if align is not None:
        p.alignment = align
    if left:
        pf.left_indent = Inches(left)
    if first:
        pf.first_line_indent = Inches(first)

def add_para_before(anchor, parts, size=BODY_PT, before=0, after=3, line=0.98,
                    keep_next=False, align=None, left=0.0, first=0.0):
    """parts: str or list of (text, dict(bold=,italic=,size=,color=))."""
    p = anchor.insert_paragraph_before()
    if isinstance(parts, str):
        parts = [(parts, {})]
    for text, opts in parts:
        r = p.add_run(text)
        set_run(r, size=opts.get('size', size), bold=opts.get('bold', False),
                italic=opts.get('italic', False), color=opts.get('color'))
    fmt_para(p, before=before, after=after, line=line, keep_next=keep_next,
             align=align, left=left, first=first)
    return p

def add_heading_before(anchor, text, before=12, after=5):
    p = anchor.insert_paragraph_before()
    r = p.add_run(text)
    set_run(r, size=HEAD_PT, bold=True, color=DARK)
    rPr = r._element.get_or_add_rPr()
    sp = OxmlElement('w:spacing'); sp.set(qn('w:val'), '20'); rPr.append(sp)
    fmt_para(p, before=before, after=after, keep_next=True)
    return p

def add_subheading_before(anchor, text, before=8, after=3):
    p = anchor.insert_paragraph_before()
    r = p.add_run(text)
    set_run(r, size=BODY_PT, bold=True, color=NAVY)
    fmt_para(p, before=before, after=after, keep_next=True)
    return p

def add_bullet_before(anchor, parts, level=0, after=1.5, marker='•'):
    if isinstance(parts, str):
        parts = [(parts, {})]
    left = 0.22 + 0.22 * level
    p = anchor.insert_paragraph_before()
    r = p.add_run(marker + '\t')
    set_run(r, size=BODY_PT)
    for text, opts in parts:
        r = p.add_run(text)
        set_run(r, size=opts.get('size', BODY_PT), bold=opts.get('bold', False),
                italic=opts.get('italic', False), color=opts.get('color'))
    fmt_para(p, before=0, after=after, left=left, first=-0.18)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(left))
    return p

def add_caption_before(anchor, text, before=2, after=2):
    p = anchor.insert_paragraph_before()
    r = p.add_run(text)
    set_run(r, size=8.5, italic=True, color=GREY)
    fmt_para(p, before=before, after=after, keep_next=True)
    return p

def shade(cell, hexfill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexfill)
    tcPr.append(shd)

def set_cell_margins(table, top=28, bottom=28, left=70, right=70):
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for side, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = OxmlElement('w:' + side)
        el.set(qn('w:w'), str(val)); el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tblPr.append(mar)

def set_borders(table, sz=4, color='808080'):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(sz))
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)

def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader'); el.set(qn('w:val'), 'true'); trPr.append(el)

def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:cantSplit'); el.set(qn('w:val'), 'true'); trPr.append(el)

def set_col_widths(table, widths):
    """widths in inches; set tblW and each cell width + tblGrid."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    for e in tblPr.findall(qn('w:tblW')):
        tblPr.remove(e)
    tblW = OxmlElement('w:tblW'); tblW.set(qn('w:w'), str(int(sum(widths) * 1440)))
    tblW.set(qn('w:type'), 'dxa'); tblPr.append(tblW)
    grid = tbl.find(qn('w:tblGrid'))
    if grid is not None:
        for gc, w in zip(grid.findall(qn('w:gridCol')), widths):
            gc.set(qn('w:w'), str(int(w * 1440)))
    for row in table.rows:
        for cell, w in zip(row.cells, widths):
            cell.width = Inches(w)

def add_table_before(doc, anchor, headers, rows, widths, font=TABLE_PT,
                     header_fill='D9E2F3', bold_first_col=False, align_center_cols=(),
                     caption=None):
    if caption:
        add_caption_before(anchor, caption)
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_borders(table)
    set_cell_margins(table)
    hdr = table.rows[0]
    set_repeat_header(hdr); no_split(hdr)
    for j, h in enumerate(headers):
        cell = hdr.cells[j]
        cell.text = ''
        p = cell.paragraphs[0]
        r = p.add_run(str(h))
        set_run(r, size=font, bold=True, color=DARK)
        fmt_para(p, before=0, after=0, line=1.0)
        shade(cell, header_fill)
    for i, row in enumerate(rows):
        tr = table.rows[i + 1]
        no_split(tr)
        for j, val in enumerate(row):
            cell = tr.cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            if isinstance(val, list):
                for text, opts in val:
                    r = p.add_run(str(text))
                    set_run(r, size=opts.get('size', font), bold=opts.get('bold', False),
                            italic=opts.get('italic', False), color=opts.get('color'))
            else:
                r = p.add_run(str(val))
                set_run(r, size=font, bold=(bold_first_col and j == 0))
            fmt_para(p, before=0, after=0, line=1.0, keep_lines=True,
                     align=WD_ALIGN_PARAGRAPH.CENTER if j in align_center_cols else None)
    set_col_widths(table, widths)
    anchor._p.addprevious(table._tbl)
    # small spacer after table (2 pt paragraph mark)
    p = anchor.insert_paragraph_before()
    fmt_para(p, before=0, after=0)
    p.paragraph_format.line_spacing = Pt(3)
    pPr = p._p.get_or_add_pPr()
    rPr = OxmlElement('w:rPr')
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '4'); rPr.append(sz)
    szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), '4'); rPr.append(szcs)
    pPr.append(rPr)
    return table

def add_page_field(paragraph, instr):
    r = paragraph.add_run()
    fld1 = OxmlElement('w:fldChar'); fld1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr
    fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = '1'
    fld3 = OxmlElement('w:fldChar'); fld3.set(qn('w:fldCharType'), 'end')
    r._r.append(fld1); r._r.append(it); r._r.append(fld2); r._r.append(t); r._r.append(fld3)
    set_run(r, size=8, color=GREY)
