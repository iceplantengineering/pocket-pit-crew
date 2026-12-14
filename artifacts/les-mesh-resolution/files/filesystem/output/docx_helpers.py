"""Formatting helpers for the CFDME resolution note (house style of the scoping memo)."""
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x0E, 0x2A, 0x47)
BODY = RGBColor(0x1F, 0x29, 0x37)
ACCENT = RGBColor(0x00, 0x66, 0x99)
GREY = RGBColor(0x55, 0x60, 0x70)

BODY_FONT = "Segoe UI"
HEAD_FONT = "Trebuchet MS"
MONO_FONT = "Consolas"


def _set_run_font(run, name=None, size=None, bold=None, italic=None, color=None):
    if name:
        run.font.name = name
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.append(rfonts)
        for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rfonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


_TOKEN = re.compile(r'(\*\*.+?\*\*)')


def add_rich_text(paragraph, text, size=10.5, color=BODY, font=BODY_FONT,
                  bold=False, italic=False):
    """Add text supporting **bold** and *italic* inline markup."""
    for token in _TOKEN.split(text):
        if not token:
            continue
        b, i = bold, italic
        if token.startswith('**') and token.endswith('**') and len(token) > 4:
            token = token[2:-2]
            b = True
        run = paragraph.add_run(token)
        _set_run_font(run, name=font, size=size, bold=b, italic=i, color=color)
    return paragraph


def set_para_spacing(paragraph, before=0, after=6, line=1.18):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def set_cell_margins(table, top=40, bottom=40, left=70, right=70):
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for side, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        node = OxmlElement('w:' + side)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        mar.append(node)
    tblPr.append(mar)


def set_table_borders(table, color='CBD5E1', top=6, bottom=6, insideH=4):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    spec = {'top': top, 'left': 0, 'bottom': bottom, 'right': 0,
            'insideH': insideH, 'insideV': 0}
    for side, sz in spec.items():
        node = OxmlElement('w:' + side)
        if sz:
            node.set(qn('w:val'), 'single')
            node.set(qn('w:sz'), str(sz))
            node.set(qn('w:space'), '0')
            node.set(qn('w:color'), color)
        else:
            node.set(qn('w:val'), 'nil')
        borders.append(node)
    # remove an existing border element if present
    for old in tblPr.findall(qn('w:tblBorders')):
        tblPr.remove(old)
    tblPr.append(borders)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement('w:tblHeader')
    node.set(qn('w:val'), 'true')
    trPr.append(node)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    node = OxmlElement('w:cantSplit')
    node.set(qn('w:val'), 'true')
    trPr.append(node)


def keep_with_next(paragraph):
    paragraph.paragraph_format.keep_with_next = True


def add_page_field(paragraph, kind='PAGE'):
    run = paragraph.add_run()
    fld1 = OxmlElement('w:fldChar')
    fld1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = f' {kind} '
    fld2 = OxmlElement('w:fldChar')
    fld2.set(qn('w:fldCharType'), 'separate')
    txt = OxmlElement('w:t')
    txt.text = '1'
    fld3 = OxmlElement('w:fldChar')
    fld3.set(qn('w:fldCharType'), 'end')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(txt)
    run._r.append(fld3)
    _set_run_font(run, name=BODY_FONT, size=8, color=GREY)


def para_bottom_border(paragraph, color='0E2A47', sz=8, space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(sz))
    bottom.set(qn('w:space'), str(space))
    bottom.set(qn('w:color'), color)
    pbdr.append(bottom)
    pPr.append(pbdr)


class Note:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11)
        for attr in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
            setattr(sec, attr, Inches(0.85))
        sec.header_distance = Inches(0.4)
        sec.footer_distance = Inches(0.4)
        # Normal style
        st = self.doc.styles['Normal']
        st.font.name = BODY_FONT
        st.font.size = Pt(10.5)
        st.font.color.rgb = BODY
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.18
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts')
            rpr.append(rfonts)
        for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rfonts.set(qn(attr), BODY_FONT)
        self._footer()

    def _footer(self):
        sec = self.doc.sections[0]
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=0, line=1.0)
        r = p.add_run('CFDME-2025-041  |  Resolution note rev A  |  10/09/2025  |  Page ')
        _set_run_font(r, name=BODY_FONT, size=8, color=GREY)
        add_page_field(p, 'PAGE')
        r2 = p.add_run(' of ')
        _set_run_font(r2, name=BODY_FONT, size=8, color=GREY)
        add_page_field(p, 'NUMPAGES')
        r3 = p.add_run('  |  Internal — peer-review record; no PE stamp.')
        _set_run_font(r3, name=BODY_FONT, size=8, color=GREY)

    def firm_line(self, text='THE CFD ME   |   Tucson, Arizona   |   AZ PE #48213   |   CFDME-2025-041 rev A'):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=10, line=1.0)
        r = p.add_run(text)
        _set_run_font(r, name=BODY_FONT, size=9.5, bold=True, color=NAVY)
        para_bottom_border(p, color='0E2A47', sz=8, space=4)
        return p

    def title(self, text, sub=None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=10, after=2, line=1.05)
        add_rich_text(p, text, size=19, color=NAVY, font=HEAD_FONT, bold=True)
        if sub:
            p2 = self.doc.add_paragraph()
            p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_para_spacing(p2, before=0, after=8, line=1.05)
            add_rich_text(p2, sub, size=13, color=NAVY, font=BODY_FONT, bold=True)

    def status(self, text):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_para_spacing(p, before=0, after=10, line=1.05)
        add_rich_text(p, text, size=9, color=ACCENT, font=BODY_FONT, bold=True)

    def h1(self, text):
        p = self.doc.add_paragraph()
        set_para_spacing(p, before=10, after=2, line=1.02)
        add_rich_text(p, text, size=14.0, color=NAVY, font=HEAD_FONT, bold=True)
        keep_with_next(p)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph()
        set_para_spacing(p, before=7, after=2, line=1.02)
        add_rich_text(p, text, size=12.5, color=NAVY, font=HEAD_FONT, bold=True)
        keep_with_next(p)
        return p

    def p(self, text, size=10.5, after=6.0, before=0, italic=False, color=BODY):
        q = self.doc.add_paragraph()
        set_para_spacing(q, before=before, after=after, line=1.18)
        add_rich_text(q, text, size=size, color=color, italic=italic)
        return q

    def bullet(self, text, size=10.5, level=0, after=3.0):
        q = self.doc.add_paragraph(style='List Bullet')
        set_para_spacing(q, before=0, after=after, line=1.15)
        q.paragraph_format.left_indent = Inches(0.22 + 0.22 * level)
        q.paragraph_format.first_line_indent = Inches(-0.16)
        add_rich_text(q, text, size=size)
        return q

    def code(self, text):
        q = self.doc.add_paragraph()
        set_para_spacing(q, before=3, after=6, line=1.05)
        for i, line in enumerate(text.split('\n')):
            if i:
                q.add_run().add_break()
            r = q.add_run(line)
            _set_run_font(r, name=MONO_FONT, size=9, color=NAVY)
        return q

    def callout(self, text, fill='EEF4FA', border='9DB8D2', size=9.5):
        """A shaded single-cell table used as a call-out box."""
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_table_borders(t, color=border, top=8, bottom=8, insideH=0)
        set_cell_margins(t, top=80, bottom=80, left=120, right=120)
        cant_split(t.rows[0])
        cell = t.rows[0].cells[0]
        shade(cell, fill)
        cell.width = Inches(6.8)
        q = cell.paragraphs[0]
        set_para_spacing(q, before=0, after=0, line=1.12)
        add_rich_text(q, text, size=size)
        self.spacer(2)
        return t

    def spacer(self, pts=3):
        q = self.doc.add_paragraph()
        set_para_spacing(q, before=0, after=pts, line=1.0)
        r = q.add_run('')
        _set_run_font(r, size=1)

    def table(self, headers, rows, widths, font_size=8.5, header_fill='E8EEF5',
              align_center=None, first_col_bold=False, zebra=False):
        """widths in inches. align_center: set of column indices to centre."""
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        set_table_borders(t)
        set_cell_margins(t, top=30, bottom=30, left=55, right=55)
        # fixed layout and explicit grid widths
        tblPr = t._tbl.tblPr
        layout = OxmlElement('w:tblLayout')
        layout.set(qn('w:type'), 'fixed')
        tblPr.append(layout)
        tblW = OxmlElement('w:tblW')
        tblW.set(qn('w:w'), str(int(sum(widths) * 1440)))
        tblW.set(qn('w:type'), 'dxa')
        for old in tblPr.findall(qn('w:tblW')):
            tblPr.remove(old)
        tblPr.append(tblW)
        grid = t._tbl.tblGrid
        for j, gc in enumerate(grid.findall(qn('w:gridCol'))):
            gc.set(qn('w:w'), str(int(widths[j] * 1440)))
        hdr = t.rows[0]
        repeat_header(hdr)
        cant_split(hdr)
        for j, h in enumerate(headers):
            c = hdr.cells[j]
            c.width = Inches(widths[j])
            shade(c, header_fill)
            q = c.paragraphs[0]
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER if (align_center and j in align_center) else WD_ALIGN_PARAGRAPH.LEFT
            set_para_spacing(q, before=0, after=0, line=1.0)
            add_rich_text(q, h, size=font_size, color=NAVY, bold=True)
        for i, row in enumerate(rows):
            r = t.add_row()
            cant_split(r)
            for j, val in enumerate(row):
                c = r.cells[j]
                c.width = Inches(widths[j])
                if zebra and i % 2 == 1:
                    shade(c, 'F8FAFC')
                q = c.paragraphs[0]
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER if (align_center and j in align_center) else WD_ALIGN_PARAGRAPH.LEFT
                set_para_spacing(q, before=0, after=0, line=1.0)
                bold = first_col_bold and j == 0
                add_rich_text(q, str(val), size=font_size, bold=bold)
        self.spacer(2)
        return t

    def page_break(self):
        self.doc.add_page_break()

    def save(self, path):
        self.doc.save(path)
