# -*- coding: utf-8 -*-
from memo_lib import *

def section5(doc):
    add_page_break(doc)
    add_heading(doc, '5. Can G-4 Be Answered With What Is on Sheet C-9 Today?', level=1)
    add_heading(doc, '5.1 The governing G-4 is the Phase 3 comment, not the Phase 2 comment', level=2)
    add_para(doc, 'The comment that matches your description is G-4 in the Phase 3 first-round letter dated October 9, 2026: “The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual.”', size=10.0)
    add_para(doc, 'The Phase 2 letter dated September 28, 2022 also has a G-4, but it is a different comment: “Sheet C-3: Add cross-lot drainage arrows on Lots 22–31 where finish-floor differentials exceed 2.5 ft. Provide swale sections at typical locations and reference the swale detail on Sheet C-8.” That Phase 2 G-4 was resolved in the second-round dispositions dated December 14, 2022. It does not apply to Sheet C-9 or to the Phase 3 spillway. The Phase 2 comments are relevant only as precedent: G-2 required the basin outlet detail to be reconciled with the drainage study, and G-3 required freeboard of at least 1.0 ft above the design HGL, dimensioned.', size=10.0)

    add_heading(doc, '5.2 Freeboard: the value is compliant, but it is not dimensioned', level=2)
    add_para(doc, 'The record values are:', size=10.0, keep_with_next=True)
    add_bullet(doc, '100-year water surface: **2,857.91 ft NAVD 88** (MDS Revision 1, Appendix D-2; C-9 Section A-A′ and Basin Notes; HGL Workbook, Inputs and HGL Summary).')
    add_bullet(doc, 'Top of berm: **2,859.20 ft NAVD 88** (C-6 plan callout; C-9 Section A-A′ and Basin Notes; MDS Appendix D-2).')
    add_bullet(doc, 'Freeboard: **2,859.20 ft − 2,857.91 ft = 1.29 ft**. This exceeds the 1.0-ft minimum stated in the Phase 2 G-3 precedent and in the C-9 Basin Notes.')
    add_bullet(doc, 'Spillway crest: **2,858.50 ft NAVD 88** (C-6 plan callout; C-9 Detail — Emergency Spillway).')
    add_bullet(doc, 'Crest offset above the 100-year water surface: **2,858.50 ft − 2,857.91 ft = 0.59 ft**. The C-9 Detail says **0.71 ft**; the C-9 Basin Notes say **0.60 ft**. The 0.71-ft value is wrong. The 0.60-ft value is a rounded presentation; the exact value is 0.59 ft.')
    add_bullet(doc, 'Crest below top of berm: **2,859.20 ft − 2,858.50 ft = 0.70 ft** (C-9 Detail and Basin Notes agree).')
    add_bullet(doc, 'Freeboard storage: the C-9 Storage Summary Table reports 6.40 acre-feet at 2,857.91 ft and 8.02 acre-feet at 2,859.20 ft. The exact average-end-area values from the table’s contour areas are **6.401475 acre-feet** and **8.021455 acre-feet**, so the freeboard storage is **8.021455 − 6.401475 = 1.619980 acre-feet**. The table rounds to 8.02 − 6.40 = 1.62 acre-feet. The difference is 0.000020 acre-feet (0.85 cf), a rounding artifact, not a design discrepancy.')
    add_para(doc, 'The C-9 Section A-A′ shows the top of berm and the 100-year water surface as elevations, but it does not dimension the 1.29-ft vertical distance between them. The spillway detail does not dimension the 0.59-ft crest offset or the 0.70-ft crest-to-berm distance. G-4 expressly requires freeboard dimensioning. A note stating the value is not a dimension; the revised C-9 must show the dimension lines and the three values on the section and on the spillway detail.', size=10.0)

    add_heading(doc, '5.3 Spillway sizing: the sheet gives no calculation, and the 20.0-ft weir is undersized', level=2)
    add_para(doc, 'C-9 gives a weir length of **20.0 ft along the berm** and a weir width of **6.0 ft in the direction of flow**, a crest elevation of **2,858.50 ft**, and a top of berm of **2,859.20 ft**. It does not give a design flow, a discharge coefficient, a capacity, a head calculation, or a freeboard check. The “Design overflow discharge” heading is followed by a routing-check narrative, not a number. G-4 requires sizing calculations; the sheet has none.', size=10.0)
    add_para(doc, 'The calculation in Section 6 and Attachment A shows that the 20.0-ft weir passes **35.1397 cfs** at the maximum head of **0.70 ft** before the top of berm, which is **39.7508 percent** of the **88.4 cfs** Phase 3 design overflow. The minimum required length at 0.70 ft is **50.3134 ft**. The 20.0-ft weir does not hold up. A **60.0-ft** weir is adopted for the revised C-9; it passes **105.4192 cfs** at 0.70 ft.', size=10.0)

    add_heading(doc, '5.4 Apron: the current one-line callout is not a detail', level=2)
    add_para(doc, 'C-9 currently says: “Downstream apron: 15′ × 20′ grouted rip-rap, D50 = 12″, extending from weir toe to natural grade beyond the berm at elevation 2,853.00′.” That is a single callout, not a detail. It does not give:', size=10.0, keep_with_next=True)
    for b in [
        'a plan or a section;',
        'apron thickness;',
        'geotextile filter fabric requirements;',
        'toe embedment or cutoff;',
        'riprap gradation, grout mix, or blanket thickness;',
        'side slopes or flare;',
        'the hydraulic basis (unit discharge, toe velocity, Froude number, hydraulic jump, or riprap stability);',
        'the transition to the downstream swale.',
    ]:
        add_bullet(doc, b)
    add_para(doc, 'The callout is also ambiguous as to which dimension is along the weir: “15′ × 20′” could be 15 ft along the weir and 20 ft in the flow direction, or the reverse. With the existing 20.0-ft weir, a 20-ft-wide apron would match the weir; with the required 60.0-ft weir, neither dimension matches. The revised detail must state **60 ft wide × 15 ft long** and show both dimensions.', size=10.0)
    add_para(doc, 'The 15-ft apron length is sufficient to contain the estimated hydraulic jump for the 60.0-ft weir at the maximum head: the toe velocity is **19.981992 fps**, the pre-jump depth is **0.087928 ft**, the Froude number is **11.875341**, the conjugate depth is **1.433384 ft**, and the estimated jump length is **9.890352 ft**, which is less than 15 ft. The riprap, however, must be stable at **19.981992 fps**. The current 12-in D50 callout has no velocity basis and no thickness; it cannot be accepted as the erosion-protection design. The revised detail must include a riprap stability calculation and must reference SD-402. See Section 6.5 and Attachment A, Table A-2.', size=10.0)

    add_heading(doc, '5.5 Spillway section: the sheet has callouts, not a section', level=2)
    add_para(doc, 'C-9 has a block titled “Detail — Emergency Spillway (Weir)” containing bullet callouts. It has no drawn section through the weir showing the crest, the upstream and downstream slopes, the articulated concrete block, the cutoff, the apron, the toe, and the freeboard dimensions. G-4 expressly requires a “spillway section.” The current block is not a section. The revised C-9 must add a drawn section (or a clearly dimensioned schematic section) through the weir and apron, keyed to Detail 4/C-9.', size=10.0)

    add_heading(doc, '5.6 The QA/QC checklist and the transmittal log do not close G-4', level=2)
    add_para(doc, 'The QA/QC Checklist dated 08/18/2026 is an internal pre-submittal check under Sundial Procedure QC-05 Rev. 4. It does not check the content G-4 requires:', size=10.0, keep_with_next=True)
    add_bullet(doc, '**Item 27 — “Weir crest details — emergency spillway — C-9 → Detail 4/C-9 — Detail present; crest elevation matches basin section.”** This is a presence-only check. It does not check freeboard dimensioning, sizing, or apron adequacy. It also did not catch the 0.71-ft versus 0.60-ft mismatch, and C-9 does not actually label the block “Detail 4” — the block is titled “Detail — Emergency Spillway (Weir).”')
    add_bullet(doc, '**Item 29 — “Basin outlet swale section — C-9 → Section B-B/C-9 — Section present.”** C-9’s Section B-B is titled “Transverse (North-South), Through Basin Midpoint.” It is the basin cross-section, not an outlet swale section. There is no outlet swale section on C-9.')
    add_bullet(doc, '**The checklist’s statement “No open items in Tab 3.”** That is an internal pre-submittal conclusion. It is not an agency determination and does not override the County’s G-4 comment.')
    add_para(doc, 'The Transmittal and Agency Clearance Log’s “CLEARED” status for the Storm Sewer row means the package was assembled, internally QC-checked, and released to the agency of record (log legend). It does not mean the County approved C-9. The only agency action on C-9 on the record is the October 9, 2026 comment letter, which keeps G-4 open. The Resubmittal Tracker dated October 31, 2026 also lists G-4 as “In progress,” not closed.', size=10.0)

    add_heading(doc, '5.7 Answer to Question 1', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**No. G-4 cannot be answered with what is on Sheet C-9 today.** The August 21, 2026 C-9 does not contain the freeboard dimensioning, the spillway sizing calculation, the spillway section, or the downstream apron detail that G-4 expressly requires. The 20.0-ft weir is also hydraulically undersized. A revised C-9 is required.', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)


def section6(doc):
    add_page_break(doc)
    add_heading(doc, '6. Does the Spillway as Drawn Hold Up?', level=1)
    add_heading(doc, '6.1 Design basis', level=2)
    add_para(doc, 'The emergency spillway sizing in this memorandum uses the basis summarized in Table 6. Each input is traceable to a record; no value is assumed.', size=10.0, keep_with_next=True)
    rows = [
        ('Design overflow Q', '88.4 cfs — Phase 3 100-year 6-hour peak inflow at the shared basin, after timing/routing across sub-basins.', 'MDS Revision 1 dated February 2022, Appendix C-2 (“Routed peak to basin” for Phase 3); Hydrology Worksheet, Peak Flows tab (“Combined Phase 3 peak inflow at shared basin”).'),
        ('Basis for using the 6-hour peak', 'The 6-hour storm governs peak discharge; the 24-hour storm governs detention volume. The 88.4 cfs is the highest accepted numeric peak inflow on the record. The C-9 note’s “storm exceeding 100-year, 24-hour input” gives no flow value and cannot be used for sizing.', 'MDS Section 3.1; C-1 General Note 3; Hydrology Worksheet, Inputs.'),
        ('24-hour routing check', 'MDS Appendix D-1 reports the Phase 3 100-year 24-hour peak outflow as 27.9 cfs at the 100-year water surface 2,857.91 ft. That is far below the 88.4 cfs 6-hour peak inflow used here, so the 88.4 cfs basis is conservative for the 24-hour event. The 24-hour storm governs volume, not peak inflow.', 'MDS Section 3.1; MDS Appendix D-1; C-1 General Note 3.'),
        ('Credit for the principal outlet', 'No credit is taken in the governing check. The principal outlet is assumed blocked, which is the conservative interpretation of the emergency-spillway duty. A check with principal-outlet credit is also made in Section 6.4; the conclusion does not change.', 'This memorandum; MDS Appendix D-2 supplies the principal-outlet outflow at the crest (41.5 cfs) for the credit check only.'),
        ('Weir equation', 'Q = Cb × L × H^(3/2), where Q is in cfs, L is the weir length in ft, H is the head above the crest in ft, and Cb is the broad-crested weir coefficient in U.S. customary units (dimensionless).', 'Standard broad-crested weir equation; Cb = 3.0 used (dimensionless). The critical-flow derivation gives Cb ≈ 3.09 (dimensionless); 3.0 is slightly conservative.'),
        ('Maximum head H', '2,859.20 ft − 2,858.50 ft = 0.70 ft.', 'C-6; C-9 Section A-A′ and Detail — Emergency Spillway.'),
        ('Existing weir length L', '20.0 ft along the berm; 6.0 ft in the direction of flow.', 'C-6 plan callout (“20′ wide broad-crested weir”); C-9 Detail — Emergency Spillway (“Weir length: 20′ (along berm)”).'),
        ('Proposed weir length L', '60.0 ft along the berm; 6.0 ft in the direction of flow; fits within the 195-ft east berm dimension shown on C-6.', 'This memorandum; C-6 (basin width at top of berm 195 ft; emergency spillway on east berm).'),
    ]
    add_table(doc, ['Input', 'Value and unit', 'Source'], rows, widths=[1.25, 2.6, 2.65], font_size=7.8, caption='Spillway design basis')

    add_heading(doc, '6.2 Capacity of the 20.0-ft weir as drawn', level=2)
    add_para(doc, 'At the maximum head available before the top of berm, H = 0.70 ft:', size=10.0, keep_with_next=True)
    add_bullet(doc, 'H^(3/2) = (0.70 ft)^1.5 = **0.5856620185738528** (dimensionless).')
    add_bullet(doc, 'Q₂₀ = 3.0 × 20.0 ft × 0.5856620185738528 = **35.139721114431173 cfs**.')
    add_bullet(doc, 'Capacity ratio = 35.139721114431173 cfs ÷ 88.4 cfs = **0.39750815740306757**, or **39.750815740306756 percent**.')
    add_bullet(doc, 'Shortfall = 88.4 cfs − 35.139721114431173 cfs = **53.26027888556883 cfs**.')
    add_para(doc, 'The 20.0-ft weir therefore passes only about 39.75 percent of the design overflow at the maximum head before overtopping. It does not hold up.', size=10.0)

    add_heading(doc, '6.3 Minimum required length and the adopted 60.0-ft weir', level=2)
    add_para(doc, 'Solving the same equation for the length required to pass 88.4 cfs at H = 0.70 ft:', size=10.0, keep_with_next=True)
    add_bullet(doc, 'L_req = 88.4 cfs ÷ (3.0 × 0.5856620185738528) = **50.313432888171618 ft**.')
    add_bullet(doc, 'A 50.3134-ft weir would pass 88.4 cfs exactly at the top of berm, with zero residual depth. That is not an acceptable design because any construction tolerance or flow above 88.4 cfs would overtop the berm.')
    add_bullet(doc, 'The adopted length is **60.0 ft**. Its capacity at H = 0.70 ft is Q₆₀ = 3.0 × 60.0 ft × 0.5856620185738528 = **105.41916334329352 cfs**.')
    add_bullet(doc, 'Margin over the design overflow = 105.41916334329352 cfs − 88.4 cfs = **17.019163343293519 cfs**, or **19.25244722092027 percent**.')
    add_bullet(doc, 'At Q = 88.4 cfs with L = 60.0 ft, the head is H = (88.4 cfs ÷ (3.0 × 60.0 ft))^(2/3) = (0.4911111111111111)^(2/3) = **0.6224720274365983 ft**.')
    add_bullet(doc, 'The corresponding water surface is 2,858.50 ft + 0.6224720274365983 ft = **2,859.1224720274366 ft**.')
    add_bullet(doc, 'Residual depth below the top of berm = 2,859.20 ft − 2,859.1224720274366 ft = **0.07752797256340173 ft**, or **0.9303356707608208 in**.')
    add_para(doc, 'The 60.0-ft weir passes the 88.4 cfs design overflow before the top of berm. The residual is positive but small (0.93 in). It is a pass-check, not freeboard; the 1.29-ft freeboard is measured from the 100-year water surface to the top of berm, as described in Section 5.2. On the record freeboard criterion (1.0 ft above the 100-year WSEL), the basin complies at 1.29 ft. The 0.93-in residual is the spillway pass-check margin; it is not a freeboard criterion in the record. If RFCD applies a 1.0-ft freeboard criterion above the spillway design water surface, the current crest/top-of-berm geometry cannot meet it without raising the top of berm, which would change the accepted stage-storage basis and require RFCD confirmation or an amendment. The revised C-9 must show both values and must state that the 60.0-ft length is the adopted design, not the theoretical minimum.', size=10.0)

    add_heading(doc, '6.4 Sensitivity checks: principal-outlet credit and weir coefficient', level=2)
    add_para(doc, 'Two sensitivity checks confirm that the conclusion does not depend on the conservative assumptions.', size=10.0, keep_with_next=True)
    add_para(doc, '**(a) Principal-outlet credit.** MDS Appendix D-2 gives a principal-outlet discharge of **41.5 cfs** at the emergency spillway crest stage 2,858.50 ft (the spillway itself passes zero at its own crest). If the principal outlet is assumed to remain fully operational, the spillway only has to pass the difference between the 88.4 cfs peak inflow and the 41.5 cfs principal-outlet discharge:', size=10.0)
    add_bullet(doc, 'Required spillway flow = 88.4 cfs − 41.5 cfs = **46.9 cfs**.')
    add_bullet(doc, 'Required length at H = 0.70 ft = 46.9 cfs ÷ (3.0 × 0.5856620185738528) = **26.693438941801458 ft**.')
    add_bullet(doc, 'The 20.0-ft weir at 0.70 ft passes 35.139721114431173 cfs, which is less than 46.9 cfs. The combined principal-outlet plus 20.0-ft weir capacity at the top of berm is 41.5 cfs + 35.139721114431173 cfs = **76.639721114431173 cfs**, which is still less than the 88.4 cfs peak inflow. The basin would overtop.')
    add_bullet(doc, 'The 60.0-ft weir passes 46.9 cfs at H = (46.9 cfs ÷ (3.0 × 60.0 ft))^(2/3) = (0.2605555555555556)^(2/3) = **0.40794369483417864 ft**; the water surface is **2,858.9079436948342 ft**, leaving **0.29205630516582136 ft** below the top of berm. The 60.0-ft weir passes with outlet credit as well.')
    add_para(doc, '**(b) Weir coefficient.** Using Cb = 3.33 (dimensionless), an upper-bound broad-crested/sharp-crested coefficient, the 20.0-ft weir passes 3.33 × 20.0 ft × 0.5856620185738528 = **39.005090437018602 cfs**, and the required length is 88.4 cfs ÷ (3.33 × 0.5856620185738528) = **45.327417016370827 ft**. The 20.0-ft weir still fails; the 60.0-ft weir still passes. The conclusion is not sensitive to the coefficient within the normal range.', size=10.0)
    add_para(doc, 'Table 7 summarizes the sizing results and the sensitivity checks. The full calculation is in Attachment A, Table A-1.', size=10.0, keep_with_next=True)
    rows = [
        ('Existing weir length', '20.0 ft', 'C-6; C-9 Detail', '—'),
        ('Maximum head before top of berm', '0.70 ft', '2,859.20 ft − 2,858.50 ft', 'C-6; C-9'),
        ('H^(3/2)', '0.5856620185738528 (dimensionless)', '(0.70)^1.5', 'Computed'),
        ('Existing capacity at 0.70 ft', '35.139721114431173 cfs', '3.0 × 20.0 × 0.5856620185738528', 'Computed'),
        ('Capacity ratio vs 88.4 cfs', '0.39750815740306757 (dimensionless; 39.750815740306756 percent)', '35.139721114431173 ÷ 88.4', 'Computed'),
        ('Minimum required length at 0.70 ft', '50.313432888171618 ft', '88.4 ÷ (3.0 × 0.5856620185738528)', 'Computed'),
        ('Adopted weir length', '60.0 ft', 'Design choice, ≥ L_req and ≤ 195 ft east berm', 'This memorandum; C-6'),
        ('Adopted capacity at 0.70 ft', '105.41916334329352 cfs', '3.0 × 60.0 × 0.5856620185738528', 'Computed'),
        ('Margin over 88.4 cfs', '17.019163343293519 cfs (19.25244722092027 percent)', '105.41916334329352 − 88.4', 'Computed'),
        ('Head at 88.4 cfs, L = 60.0 ft', '0.6224720274365983 ft', '(88.4 ÷ (3.0 × 60.0))^(2/3)', 'Computed'),
        ('Water surface at 88.4 cfs, L = 60.0 ft', '2,859.1224720274366 ft', '2,858.50 + 0.6224720274365983', 'Computed'),
        ('Residual below top of berm', '0.07752797256340173 ft (0.9303356707608208 in)', '2,859.20 − 2,859.1224720274366', 'Computed'),
        ('Check with principal-outlet credit', 'Required spillway flow 46.9 cfs; L_req 26.693438941801458 ft; 20.0-ft weir plus 41.5 cfs outlet = 76.639721114431173 cfs < 88.4 cfs; 60.0-ft weir passes with H = 0.40794369483417864 ft and 0.29205630516582136 ft residual.', '88.4 − 41.5 = 46.9; 46.9 ÷ (3.0 × 0.5856620185738528); (46.9 ÷ 180)^(2/3)', 'MDS Appendix D-2; computed'),
        ('Check with Cb = 3.33 (dimensionless)', '20.0-ft capacity 39.005090437018602 cfs; L_req 45.327417016370827 ft; 20.0-ft still fails; 60.0-ft still passes.', '3.33 × 20.0 × 0.5856620185738528; 88.4 ÷ (3.33 × 0.5856620185738528)', 'Computed'),
        ('Conclusion', 'The 20.0-ft weir does not hold up under either flow basis or either coefficient. The 60.0-ft weir holds up under all checks.', '—', '—'),
    ]
    add_table(doc, ['Item', 'Result', 'Equation / basis', 'Source'], rows, widths=[1.55, 2.2, 1.65, 1.1], font_size=7.4, caption='Spillway sizing results and sensitivity checks')

    add_heading(doc, '6.5 Apron and energy dissipation check', level=2)
    add_para(doc, 'The apron is sized for the 60.0-ft weir at the maximum head of 0.70 ft; Table 8 records the check. The calculation is a conservative ideal-energy check: the total head at the apron toe is the head over the crest plus the drop from the crest (2,858.50 ft) to the apron toe at natural grade (2,853.00 ft). Friction and entrance losses are neglected, which raises the estimated velocity and makes the check conservative.', size=10.0, keep_with_next=True)
    rows = [
        ('Crest to apron toe drop', '2,858.50 ft − 2,853.00 ft = 5.50 ft', 'C-9 Detail — Emergency Spillway'),
        ('Head over crest at maximum', '0.70 ft', 'C-9; computed'),
        ('Total energy head at toe', '0.70 ft + 5.50 ft = 6.20 ft', 'Computed'),
        ('Ideal toe velocity', 'V = √(2 × 32.2 ft/s² × 6.20 ft) = 19.98199189270179 fps', 'Computed; g = 32.2 ft/s²'),
        ('Unit discharge at 60.0-ft weir, maximum head', 'q = 105.41916334329352 cfs ÷ 60.0 ft = 1.7569860557215584 cfs/ft', 'Computed'),
        ('Depth at toe', 'y₁ = q ÷ V = 1.7569860557215584 cfs/ft ÷ 19.98199189270179 fps = 0.08792847405584621 ft', 'Computed'),
        ('Froude number at toe', 'Fr₁ = V ÷ √(g × y₁) = 19.98199189270179 ÷ √(32.2 × 0.08792847405584621) = 11.875340595263927 (dimensionless)', 'Computed'),
        ('Conjugate depth', 'y₂ = 0.5 × y₁ × (√(1 + 8 × Fr₁²) − 1) = 0.5 × 0.08792847405584621 × (√(1 + 8 × 141.0237...) − 1) = 1.4333844052100673 ft', 'Computed'),
        ('Estimated hydraulic jump length', 'L_j ≈ 6.9 (dimensionless) × y₂ = 6.9 × 1.4333844052100673 ft = 9.890352395949465 ft', 'Computed; USBR rule of thumb L_j ≈ 6.9 (dimensionless) y₂'),
        ('Apron length provided in this memorandum', '15.0 ft', 'C-9 current callout (15 ft × 20 ft); retained'),
        ('Check', '9.890352395949465 ft < 15.0 ft — the 15-ft apron length contains the estimated jump', 'Computed'),
        ('Riprap stability requirement', 'The riprap must be stable at V = 19.98199189270179 fps. Provide 18-in grouted riprap with D50 = 12 in minimum over geotextile filter fabric, with a site-specific stability calculation; the current one-line 12-in D50 callout has no velocity basis and no thickness.', 'This memorandum; C-6 (SD-402); G-4'),
    ]
    add_table(doc, ['Step', 'Value and unit', 'Source / basis'], rows, widths=[1.55, 3.15, 1.8], font_size=7.8, caption='Apron and energy dissipation check (60.0-ft weir, maximum head)')
    add_para(doc, 'The 15.0-ft apron length is adequate for the estimated jump, but the riprap design is not. A 12-in D50 stone at a 19.98 fps toe velocity is at the edge of, or beyond, the range for ungrouted riprap; the grout and the 18-in blanket thickness are what make the design work. The revised C-9 must either (i) demonstrate by calculation that the specified grouted riprap is stable at 19.98199189270179 fps, or (ii) increase the stone size/thickness until it is. The current callout does neither.', size=10.0)

    add_heading(doc, '6.6 Answer to Question 2', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**No. The 20.0-ft spillway as drawn does not hold up.** At the maximum head of 0.70 ft before the top of berm, it passes 35.139721114431173 cfs, which is 39.750815740306756 percent of the 88.4 cfs design overflow. The minimum required length is 50.313432888171618 ft. A 60.0-ft broad-crested weir is adopted; it passes 105.41916334329352 cfs at 0.70 ft and 88.4 cfs at a water surface of 2,859.1224720274366 ft, 0.07752797256340173 ft below the top of berm. The same conclusion holds with principal-outlet credit and with Cb = 3.33 (dimensionless).', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
