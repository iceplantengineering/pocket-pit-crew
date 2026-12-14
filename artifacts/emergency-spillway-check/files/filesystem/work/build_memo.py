# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from memo_lib import *
from build_memo_part1 import front_matter, contents, section1
from build_memo_part2 import section2, section3, section4
from build_memo_part3 import section5, section6
from build_memo_part4 import section7, section8
from build_memo_part5 import section9, section10, section11, section12
from build_memo_part6 import attachment_a, attachment_b, attachment_c, closing

OUT = '/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx'

def main():
    doc = Document()
    style_document(doc)
    add_header_footer(doc,
        'Sundial Engineering & Survey  •  Desert Sage Ranch Phase 3  •  G-4 Emergency Spillway  •  October 31, 2026',
        'Memo to Callaway Land Partners — G-4 Spillway  •  Job No. 2201-03')
    # core properties
    cp = doc.core_properties
    cp.title = 'Memorandum to Callaway Land Partners — CC-PW Comment G-4 Emergency Spillway, Sheet C-9'
    cp.subject = 'Desert Sage Ranch Phase 3 — G-4 spillway adequacy, revised C-9 content, overflow path and Master Drainage Study amendment determination'
    cp.author = 'Sundial Engineering & Survey'
    cp.last_modified_by = 'Sundial Engineering & Survey'
    cp.category = 'Professional engineering memorandum'
    cp.comments = 'Dated October 31, 2026. Prepared for the signature of Max Braddock, reviewed by Jonathan R. Kessler, PE.'

    front_matter(doc)
    contents(doc)
    section1(doc)
    section2(doc)
    section3(doc)
    section4(doc)
    section5(doc)
    section6(doc)
    section7(doc)
    section8(doc)
    section9(doc)
    section10(doc)
    section11(doc)
    section12(doc)
    attachment_a(doc)
    attachment_b(doc)
    attachment_c(doc)
    closing(doc)

    doc.save(OUT)
    print('Saved', OUT)
    print('Paragraphs:', len(doc.paragraphs), 'Tables:', len(doc.tables))

if __name__ == '__main__':
    main()
