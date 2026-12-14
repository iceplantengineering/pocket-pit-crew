# -*- coding: utf-8 -*-
from memo_lib import *

def front_matter(doc):
    # Firm banner
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('SUNDIAL ENGINEERING & SURVEY')
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('4720 South Rainbow Boulevard, Suite 210  •  Las Vegas, Nevada 89103  •  (702) 555-0142  •  NV COA #C-3874')
    r.font.size = Pt(8.5)
    r.font.color.rgb = GREY
    p.paragraph_format.space_after = Pt(10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('MEMORANDUM')
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(2)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('PROFESSIONAL ENGINEERING REVIEW — FOR SIGNATURE')
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = ACCENT
    p.paragraph_format.space_after = Pt(8)

    add_rule(doc)

    # Document control table (no caption number; it is the memo header block)
    rows = [
        ('DATE', 'October 31, 2026'),
        ('TO', 'Garrett Nokes, Vice President — Land Development\nCallaway Land Partners, 8880 W. Sunset Road, Suite 400, Las Vegas, NV 89148'),
        ('FROM', 'Max Braddock, Project Manager\nSundial Engineering & Survey'),
        ('REVIEWED BY', 'Jonathan R. Kessler, PE, Principal-in-Charge (Nevada PE No. 14203)\nSundial Engineering & Survey'),
        ('CC', 'Priya Sarwal, Civil Design Lead; Project File 2201-03'),
        ('PROJECT', 'Desert Sage Ranch Phase 3 — Job No. 2201-03\nImprovement Plans IP-26-100288 • Final Map FM-26-100290 • Tentative Map TM-22-500041'),
        ('SUBJECT', 'CC-PW Comment G-4 — Emergency Spillway on Sheet C-9: Adequacy of the Current Sheet, Required Revisions, Overflow Path, and Master Drainage Study Amendment Determination'),
        ('STATUS', 'Final review memorandum for signature. Not a construction document. Not a sealed design.'),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.autofit = False
    set_table_borders(table, sz=4, color='BFBFBF')
    set_cell_margins(table, top=40, bottom=40, left=80, right=80)
    for label, value in rows:
        tr = table.add_row()
        set_cant_split(tr)
        c0, c1 = tr.cells
        c0.text = ''
        c1.text = ''
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(label)
        r0.bold = True
        r0.font.size = Pt(8.5)
        r0.font.color.rgb = NAVY
        p0.paragraph_format.space_after = Pt(0)
        c0.width = Inches(1.15)
        c1.width = Inches(5.35)
        for j, line in enumerate(value.split('\n')):
            p1 = c1.paragraphs[0] if j == 0 else c1.add_paragraph()
            r1 = p1.add_run(line)
            r1.font.size = Pt(9)
            p1.paragraph_format.space_after = Pt(0)
        set_cell_shading(c0, 'EDF2F9')

    add_para(doc, '', space_after=2)
    add_para(doc, 'This memorandum is prepared for the signature of the Project Manager and for the record of the Desert Sage Ranch Phase 3 plan-check response. It is organized so that the five determinations you asked for appear in Section 1 and are then supported, record by record, in Sections 2 through 9.', size=9.5, italic=True, color=GREY)

def contents(doc):
    add_heading(doc, 'Contents', level=1)
    items = [
        '1. Purpose and Bottom-Line Determinations',
        '2. Authority: Governing Records, Revisions and Order of Precedence',
        '3. Units, Datum, Scales and Definitions',
        '4. Requirements That Govern the G-4 Response',
        '5. Can G-4 Be Answered With What Is on Sheet C-9 Today?',
        '6. Does the Spillway as Drawn Hold Up?',
        '7. Where the Overflow Ends Up Once It Leaves the Berm',
        '8. Master Drainage Study Amendment Determination',
        '9. What the Revised C-9 Spillway Detail and Basin Notes Must Say',
        '10. Proposed G-4 Response for the Resubmittal Matrix',
        '11. Conclusions and Recommended Actions',
        '12. Limitations and Reliance; Signature',
        'Attachment A — Spillway Sizing, Riprap Stability, Apron, Swale and Outlet-Works Calculations',
        'Attachment B — Document Register and Authority Summary',
        'Attachment C — Revised C-9 Markup Checklist and Pre-Transmittal Checks',
    ]
    for it in items:
        p = doc.add_paragraph()
        r = p.add_run(it)
        r.font.size = Pt(9.5)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Inches(0.15)

def section1(doc):
    add_page_break(doc)
    add_heading(doc, '1. Purpose and Bottom-Line Determinations', level=1)
    add_para(doc, 'You asked for a professional engineering determination on Dale Yeoman\'s comment G-4 in the Clark County Public Works first-round plan check letter dated October 9, 2026. The comment concerns the emergency spillway shown on Sheet C-9 of the Desert Sage Ranch Phase 3 improvement plans (Application IP-26-100288). It reads:', size=10.0)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.right_indent = Inches(0.35)
    r = p.add_run('“The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual.”')
    r.italic = True
    r.font.size = Pt(10)
    r.font.color.rgb = DARK
    add_para(doc, 'Source: Clark County Public Works, Development Review, First-Round Plan Check Comments, IP-26-100288 / FM-26-100290, dated October 9, 2026 (the “G-4 Letter”), General Comment G-4, page 1. The same letter identifies Dale Yeoman, PE, as the Civil Plans Examiner.', size=9, color=GREY)
    add_para(doc, 'The memorandum answers five questions, in the order you asked them:', size=10.0)
    add_bullet(doc, '**Question 1 — Can G-4 be answered with what is on Sheet C-9 today?** No. The 08/21/2026 C-9 does not contain the freeboard dimensioning, the spillway sizing calculation, or the downstream apron detail that G-4 expressly requires. The spillway as drawn is also hydraulically undersized. A revised C-9 is required. See Section 5.')
    add_bullet(doc, '**Question 2 — Does the spillway as drawn hold up?** No. The 20.0-ft broad-crested weir shown on C-6 and C-9 passes 30.45442496584035 cfs at the maximum head available before the top of berm (0.70 ft) at the governing Cb = 2.6 (35.139721114431173 cfs at the upper-bound Cb = 3.0), which is 34.45070697493252 percent (39.750815740306756 percent at Cb = 3.0) of the Phase 3 design overflow of 88.4 cfs. The minimum required length is 58.0539610248134 ft at Cb = 2.6 (50.31343288817162 ft at Cb = 3.0). A 60.0-ft weir is not robust (it fails at Cb = 2.5 and leaves only 0.1826265636362004 in at Cb = 2.6); an 80.0-ft weir is adopted. At Cb = 2.6 the 80.0-ft weir passes 121.8176998633614 cfs at 0.70 ft and 88.4 cfs at a water surface of 2,859.065274359664 ft, 0.1347256403359895 ft (1.616707684031874 in) below the top of berm. The as-drawn system also includes the existing 12-in × 18-in orifice, which passes 20.04152688793945 cfs at the top of berm, giving an as-drawn combined capacity of 50.4959518537798 cfs (57.12211748165136 percent of 88.4 cfs); with the completed outlet works the combined is 92.09197833381091 cfs (104.1764460789716 percent). The governing emergency-spillway check is the blocked-outlet weir-only basis (30.45442496584035 cfs), which fails. See Section 6 and Attachment A.')
    add_bullet(doc, '**Question 3 — Do the G-4 revisions trigger an amendment to the accepted Master Drainage Study?** Yes. The G-4 spillway detail changes alone (80.0-ft weir, apron, riprap and swale) are detail-level, but the C-9 outlet works cannot reproduce the accepted MDS D-2 stage-discharge: the existing 12-in × 18-in orifice passes 13.511994671402146 cfs at 2,855.00 ft (MDS 12.6 cfs) and 16.938181720597993 cfs at 2,857.00 ft (MDS 23.1 cfs), and a complete multi-stage outlet that reproduces every D-2 point requires a resized low-flow orifice and additional weir stage(s), which changes the storage-indication input — an express amendment trigger under the FCD Letter. The amendment must rerun the 100-year 24-hour storage-indication routing with the complete outlet rating and confirm the 2,857.91-ft WSEL. The 6.4 acre-foot allocation, 40.0-acre / 42 percent tributary basis and 78 cfs shared outfall cap are unchanged. The 09/25/2026 preliminary detention calculation is not adopted; if it were adopted, it would also require an amendment. See Section 8.')
    add_bullet(doc, '**Question 4 — What must the spillway detail and the basin notes say on the revised C-9?** The revised Detail 4/C-9 must show an 80.0-ft broad-crested weir at crest 2,858.50 ft, capacity 121.8176998633614 cfs at 0.70 ft head (Cb = 2.6), the 1.29-ft / 0.59-ft / 0.70-ft freeboard and crest dimensions, an 80-ft-wide × 26-ft-long grouted-riprap apron with a 24-in D50 and 36-in blanket thickness, a section on the 3H:1V exterior berm, and a defined overflow swale to the Windmill Lane gutter line. The revised Basin Notes must state the same values, the 6.4 acre-foot allocation, the 6.401475 acre-feet provided at 2,857.91 ft, the 1.616707684031874-in spillway pass-check residual at the design overflow, the completed outlet works (orifice plus second-stage weir), and the amendment-required conclusion. The exact proposed text is in Section 9.')
    add_bullet(doc, '**Question 5 — Where does the overflow end up once it leaves the berm?** Over the east berm weir at 2,858.50 ft, down the apron to natural grade at 2,853.00 ft, and then, per the current C-9 note, “to downstream open swale in Common-Area Parcel ‘E’ and exits at Windmill Ln. gutter line.” The current record does not define, size, or legally establish that swale or its outlet. The overflow is not connected to the shared 30-in RCP outfall at the southwest corner. See Section 7.')

    add_para(doc, 'Table 1 is the bottom-line summary. Each determination is stated as a single disposition, not as a range of options.', size=10.0, keep_with_next=True)
    rows = [
        ('1. Can G-4 be answered with the 08/21/2026 C-9?',
         '**No.** C-9 lacks (i) freeboard dimensioning, (ii) a spillway sizing calculation, (iii) a spillway section, and (iv) a downstream apron detail. The 20.0-ft weir is also undersized. The internal QA/QC checklist and the transmittal log do not close G-4: the checklist is a presence check only, and “CLEARED” means released to the agency, not approved.',
         'G-4 Letter dated 10/09/2026; C-9 (08/21/2026); QA/QC Checklist dated 08/18/2026, items 27 and 29; Transmittal Clearance Log, legend and row DSR-Ph3-2026-08-21-01.'),
        ('2. Does the spillway as drawn hold up?',
         '**No.** The 20.0-ft broad-crested weir at the maximum head of 0.70 ft passes 30.45442496584035 cfs at Cb = 2.6 (35.139721114431173 cfs at Cb = 3.0), which is 34.45070697493252 percent (39.750815740306756 percent at Cb = 3.0) of the 88.4 cfs design overflow. The minimum required length is 58.0539610248134 ft at Cb = 2.6 (50.31343288817162 ft at Cb = 3.0). A 60.0-ft weir is not robust; an 80.0-ft weir is adopted. At Cb = 2.6 it passes 121.8176998633614 cfs at 0.70 ft and 88.4 cfs at H = 0.5652743596640105 ft, water surface 2,859.065274359664 ft, 0.1347256403359895 ft (1.616707684031874 in) below top of berm. The as-drawn combined capacity (weir plus existing orifice) is 50.4959518537798 cfs (57.12211748165136 percent); with the completed outlet works it is 92.09197833381091 cfs (104.1764460789716 percent). The governing blocked-outlet weir-only check is 30.45442496584035 cfs.',
         'C-6 and C-9 (weir length 20.0 ft, crest 2,858.50 ft, top of berm 2,859.20 ft); MDS Revision 1 dated February 2022, Appendix C-2 (88.4 cfs); calculation in Section 6 and Attachment A.'),
        ('3. Do the G-4 revisions trigger a Master Drainage Study amendment?',
         '**Yes.** The G-4 spillway details alone are detail-level, but the C-9 outlet works cannot reproduce the MDS D-2 stage-discharge. The existing 12-in × 18-in orifice passes 13.511994671402146 cfs at 2,855.00 ft (MDS 12.6 cfs) and 16.938181720597993 cfs at 2,857.00 ft (MDS 23.1 cfs); a complete multi-stage outlet requires a resized low-flow orifice and additional weir stage(s), changing the storage-indication input — an express amendment trigger. The amendment must rerun the 100-year 24-hour routing with the complete outlet rating and confirm 2,857.91 ft. The 6.4 acre-foot allocation, 40.0-acre / 42 percent tributary basis and 78 cfs cap are unchanged. The 09/25/2026 preliminary detention calculation is not adopted; if adopted, it would also require an amendment.',
         'MDS Sections 4.4 and 7.3; CCRFCD Acceptance Letter dated 02/28/2022; Conditions of Approval dated 03/14/2022, Conditions 2 and 3; C-1 General Notes 2 through 5; MDS Appendix D-2; C-9 Outlet Control Structure detail; Section 9.4.'),
        ('4. What must the revised C-9 spillway detail and basin notes say?',
         '**The detail must show:** 80.0-ft broad-crested weir; crest 2,858.50 ft; top of berm 2,859.20 ft; 100-year WSEL 2,857.91 ft; dimensions 1.29 ft, 0.59 ft and 0.70 ft; sizing block Q = 2.6 × 80.0 × (0.70)^1.5 = 121.8176998633614 cfs > 88.4 cfs; 80-ft-wide × 26-ft-long grouted-riprap apron with 24-in D50 and 36-in blanket thickness on a 3H:1V section (16.5-ft slope distance); toe at 2,853.00 ft; overflow swale to Windmill Lane gutter line; completed outlet works (orifice plus second-stage weir at crest 2,857.1306 ft, length 4.6577 ft) demonstrating 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft. **The notes must state:** required 6.4 acre-feet; provided 6.401475 acre-feet at 2,857.91 ft; 1.29-ft freeboard; 0.59-ft crest offset; 0.70-ft crest-to-berm; 80.0-ft weir and 121.8176998633614 cfs capacity; 1.616707684031874-in residual at the design overflow; apron, riprap and swale; complete multi-stage outlet works; Master Drainage Study amendment required.',
         'C-9 (current text and storage table); C-6; G-4 Letter; MDS Table 4-1 and Appendix D; calculation in Section 6 and Attachment A; Section 9 of this memorandum.'),
        ('5. Where does the overflow end up once it leaves the berm?',
         '**Over the east berm weir at 2,858.50 ft, down the apron to natural grade at 2,853.00 ft, then to the Windmill Lane gutter line via an undefined “open swale” in Common-Area Parcel “E.”** The record does not define, size, or legally establish the swale or its outlet. The overflow is not connected to the shared 30-in RCP outfall at the southwest corner. The revised C-9 must establish the overflow path, capacity, lining, easement/outlet agreement and County acceptance of the discharge.',
         'C-6 (spillway on east berm); C-9 (overflow note and apron toe); Final Map FM-26-100290 checkprint, Sheet 4 (Parcel E 2.04 acres; no overflow swale or drainage easement); Conditions of Approval Condition 3; CC&Rs recorded 12/23/2024.'),
    ]
    add_table(doc, ['Question', 'Determination', 'Governing record'], rows, widths=[1.35, 3.15, 2.0], font_size=8.2, caption='Bottom-line determinations')

    add_para(doc, 'One further point is material to the recommendation: the 09/25/2026 preliminary detention calculation in the Reports-Studies folder is not a substitute for the accepted Master Drainage Study. It is marked “PRELIMINARY — internal working file,” and it changes the impervious cover from 42 percent to 65 percent, the 100-year 6-hour rainfall from 2.38 in to 2.42 in, the tributary from 40.0 acres to a 66.5-acre composite, and the storage from 6.4 acre-feet to 8.1 acre-feet. It also adopts a 6.0 cfs phase-specific release rate, which the accepted study and the CCRFCD acceptance letter expressly prohibit at the phase level. It must not be transmitted to the County or CCRFCD as the G-4 basis. If the team wants to pursue that basis, it is a separate Master Drainage Study amendment, not a G-4 response.', size=10.0)
