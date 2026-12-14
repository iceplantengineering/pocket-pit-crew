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
    add_bullet(doc, 'Crest offset above the 100-year water surface: **2,858.50 ft − 2,857.91 ft = 0.59 ft**. The C-9 Detail says **0.71 ft**; the C-9 Basin Notes say **0.60 ft**. The 0.71-ft value is wrong. The 0.60-ft value is a 0.01-ft error; the exact value is 0.59 ft.')
    add_bullet(doc, 'Crest below top of berm: **2,859.20 ft − 2,858.50 ft = 0.70 ft** (C-9 Detail and Basin Notes agree).')
    add_bullet(doc, 'Freeboard storage: the C-9 Storage Summary Table reports 6.40 acre-feet at 2,857.91 ft and 8.02 acre-feet at 2,859.20 ft. The exact average-end-area values from the table’s contour areas are **6.401475 acre-feet** and **8.021455 acre-feet**, so the freeboard storage is **8.021455 − 6.401475 = 1.619980 acre-feet**. The table rounds to 8.02 − 6.40 = 1.62 acre-feet. The difference is 0.000020 acre-feet (0.8712 cf), a rounding artifact, not a design discrepancy.')
    add_para(doc, '**Freeboard criterion — committed determination.** The applicable criterion in the record is **1.0 ft above the 100-year design HGL/water surface**, not 1.0 ft above the emergency-spillway design water surface. That is the criterion stated in the C-9 Basin Notes (“Freeboard between the 100-year water surface (2,857.91′) and the top of berm (2,859.20′) is 1.29′, meeting the CCRFCD minimum freeboard requirement of 1.0 foot”) and in Phase 2 Comment G-3 (“Freeboard shall be a minimum of 1.0 ft above the design HGL and shall be dimensioned”). On that criterion the basin complies at **1.29 ft**. The spillway design water surface at the 88.4 cfs design overflow is **2,859.065274359664 ft** with the 80.0-ft weir at Cb = 2.6, leaving **0.1347256403359895 ft (1.616707684031874 in)** to the top of berm; that is the spillway pass-check residual, not the freeboard criterion. The revised C-9 must dimension the 1.29-ft freeboard and separately state the spillway pass-check residual. No basin geometry change is required on the record criterion; the amendment required for the C-9 outlet works is addressed in Section 8. The record criterion is the 100-year WSEL criterion applied in this memorandum; no alternative criterion is proposed. The drainage lead should obtain RFCD’s written confirmation of the record criterion before resubmittal; that confirmation does not change the design basis.', size=10.0)
    add_para(doc, 'The C-9 Section A-A′ shows the top of berm and the 100-year water surface as elevations, but it does not dimension the 1.29-ft vertical distance between them. The spillway detail does not dimension the 0.59-ft crest offset or the 0.70-ft crest-to-berm distance. G-4 expressly requires freeboard dimensioning. A note stating the value is not a dimension; the revised C-9 must show the dimension lines and the three values on the section and on the spillway detail.', size=10.0)

    add_heading(doc, '5.3 Spillway sizing: the sheet gives no calculation, and the 20.0-ft weir is undersized', level=2)
    add_para(doc, 'C-9 gives a weir length of **20.0 ft along the berm** and a weir width of **6.0 ft in the direction of flow**, a crest elevation of **2,858.50 ft**, and a top of berm of **2,859.20 ft**. It does not give a design flow, a discharge coefficient, a capacity, a head calculation, or a freeboard check. The “Design overflow discharge” heading is followed by a routing-check narrative, not a number. G-4 requires sizing calculations; the sheet has none.', size=10.0)
    add_para(doc, 'The calculation in Section 6 and Attachment A uses **Cb = 2.6 (dimensionless)**, the lower end of the normal broad-crested weir range, as the governing coefficient. The 20.0-ft weir passes **30.45442496584035 cfs** at the maximum head of **0.70 ft**, which is **34.45070697493252 percent** of the **88.4 cfs** Phase 3 design overflow. Even at the upper-bound Cb = 3.0 it passes only **35.139721114431173 cfs (39.750815740306756 percent)**. The minimum required length is **58.0539610248134 ft at Cb = 2.6** (or **50.31343288817162 ft at Cb = 3.0**). The 20.0-ft weir does not hold up. A **80.0-ft** weir is adopted; at Cb = 2.6 it passes **121.8176998633614 cfs** at 0.70 ft and passes 88.4 cfs at a water surface of 2,859.065274359664 ft, leaving **0.1347256403359895 ft (1.616707684031874 in)** to the top of berm.', size=10.0)

    add_heading(doc, '5.4 Apron: the current one-line callout is not a detail, and the proposed length must fit the 3H:1V berm', level=2)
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
    add_para(doc, 'The callout is also ambiguous as to which dimension is along the weir: “15′ × 20′” could be 15 ft along the weir and 20 ft in the flow direction, or the reverse. With the existing 20.0-ft weir, a 20-ft-wide apron would match the weir; with the required 80.0-ft weir, neither dimension matches. The revised detail must state **80 ft wide × 26 ft long** (16.5 ft on the 3H:1V slope + 9.5 ft flat) and show both dimensions. The 20-ft flow-direction dimension of the current callout is retained and extended to 26 ft so that the flat apron contains the hydraulic jump.', size=10.0)
    add_para(doc, '**The 20-ft length is required by the 3H:1V exterior berm slope.** C-6 states the exterior berm slopes are 3H:1V. From the spillway crest at 2,858.50 ft to the apron toe at 2,853.00 ft is a **5.50-ft drop**, which requires **3 × 5.50 ft = 16.5 ft** of horizontal distance at 3H:1V. A 15-ft apron would end at **2,853.50 ft**, not 2,853.00 ft. The revised apron is therefore **80 ft wide × 26 ft long**: the first 16.5 ft lies on the 3H:1V exterior berm, and the remaining 9.5 ft lies flat at the toe at natural grade 2,853.00 ft. The section must show the 3H:1V berm, the crest, the 16.5-ft slope distance, the 26-ft apron, the 9.5-ft flat length, and the toe at 2,853.00 ft.', size=10.0)
    add_para(doc, 'The 9.5-ft flat apron length contains the estimated hydraulic jump for the 80.0-ft weir at the maximum head: the toe velocity is **19.98199189270179 fps**, the pre-jump depth is **0.07620467751506672 ft**, the Froude number is **12.756162051829185**, the conjugate depth is **1.3371531977128524 ft**, and the estimated jump length is **9.226357064218682 ft**, which is less than the 9.5-ft flat apron length. The riprap must be stable at **19.98199189270179 fps**. The current 12-in D50 callout has no velocity basis and no thickness; it cannot be accepted as the erosion-protection design. The revised detail must specify **24-in D50 grouted riprap with a 36-in blanket thickness**, for which the stability calculation in Section 6.5 gives a required D50 of **22.54545454545455 in (1.878787878787879 ft)**. The revised detail must include the stability calculation and must reference SD-402. See Section 6.5 and Attachment A, Table A-2.', size=10.0)

    add_heading(doc, '5.5 Spillway section: the sheet has callouts, not a section', level=2)
    add_para(doc, 'C-9 has a block titled “Detail — Emergency Spillway (Weir)” containing bullet callouts. It has no drawn section through the weir showing the crest, the upstream and downstream slopes, the articulated concrete block, the cutoff, the apron, the toe, and the freeboard dimensions. G-4 expressly requires a “spillway section.” The current block is not a section. The revised C-9 must add a drawn section (or a clearly dimensioned schematic section) through the weir and apron, keyed to Detail 4/C-9, showing the 3H:1V exterior berm and the 16.5-ft slope distance.', size=10.0)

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
    add_para(doc, 'The emergency spillway sizing in this memorandum uses the basis summarized in Table 6. Each input is either a record value or an engineering assumption stated with its basis; Table 6 identifies the basis of each assumption. The governing weir coefficient is **Cb = 2.6 (dimensionless)**, the lower end of the normal broad-crested weir range; the checks at Cb = 2.5, 3.0 and 3.33 (all dimensionless) are sensitivities.', size=10.0, keep_with_next=True)
    rows = [
        ('Design overflow Q', '88.4 cfs — Phase 3 100-year 6-hour peak inflow at the shared basin, after timing/routing across sub-basins.', 'MDS Revision 1 dated February 2022, Appendix C-2 (“Routed peak to basin” for Phase 3); Hydrology Worksheet, Peak Flows tab (“Combined Phase 3 peak inflow at shared basin”).'),
        ('Basis for using the 6-hour peak', 'The 6-hour storm governs peak discharge; the 24-hour storm governs detention volume. The 88.4 cfs is the Phase 3 routed peak inflow. It is not the highest peak on the record: MDS Appendix C-2 also reports 106.4 cfs for Phase 2 and 280.9 cfs site-wide. Those values are for other tributary areas and do not size the Phase 3 emergency spillway.', 'MDS Section 3.1; C-1 General Note 3; MDS Appendix C-2; Hydrology Worksheet, Inputs.'),
        ('24-hour peak inflow', 'The MDS does not tabulate a 100-year 24-hour peak inflow. It tabulates the 24-hour peak outflow (27.9 cfs, Appendix D-1) and the 6-hour peak inflow (88.4 cfs, Appendix C-2). The preliminary calculation’s 32.1 cfs is a 24-hour routed composite, not a direct inflow, and it is below 88.4 cfs. The 88.4 cfs 6-hour peak is therefore the governing spillway design flow on the record; any 24-hour inflow calculated by the drainage lead must be checked against it.', 'MDS Section 3.1; MDS Appendix C-2 and D-1; C-1 General Note 3; preliminary detention calculation (not adopted).'),
        ('Credit for the principal outlet', 'No credit is taken in the governing check. The principal outlet is assumed blocked, which is the conservative interpretation of the emergency-spillway duty. The outlet-credit check at the top of berm is made separately in Section 6.4 using the completed outlet works described in Section 9.4; the conclusion does not change.', 'This memorandum; MDS Appendix D-2 supplies the principal-outlet discharge at the spillway crest (41.5 cfs) for the crest-stage check only.'),
        ('Weir equation', 'Q = Cb × L × H^(3/2), where Q is in cfs, L is the weir length in ft, H is the head above the crest in ft, and Cb is the broad-crested weir coefficient in U.S. customary units (dimensionless).', 'Standard broad-crested weir equation. Governing Cb = 2.6 (dimensionless); sensitivity checks at 2.5, 3.0 and 3.33 (dimensionless).'),
        ('Maximum head H', '2,859.20 ft − 2,858.50 ft = 0.70 ft.', 'C-6; C-9 Section A-A′ and Detail — Emergency Spillway.'),
        ('Existing weir length L', '20.0 ft along the berm; 6.0 ft in the direction of flow.', 'C-6 plan callout (“20′ wide broad-crested weir”); C-9 Detail — Emergency Spillway (“Weir length: 20′ (along berm)”).'),
        ('Proposed weir length L', '80.0 ft along the berm; 6.0 ft in the direction of flow; fits within the 195-ft east berm dimension shown on C-6.', 'This memorandum; C-6 (basin width at top of berm 195 ft; emergency spillway on east berm).'),
    ]
    add_table(doc, ['Input', 'Value and unit', 'Source'], rows, widths=[1.25, 2.6, 2.65], font_size=7.8, caption='Spillway design basis')
    add_para(doc, 'Engineering assumptions and their bases:', size=10.0, keep_with_next=True)
    add_bullet(doc, '**Cb = 2.6 (dimensionless)** — lower end of the normal broad-crested weir coefficient range (approximately 2.6 to 3.33). Basis: standard broad-crested weir equation (Q = Cb L H^(3/2)); Chow, Open-Channel Hydraulics (1959), broad-crested weir coefficient range; USBR Water Measurement Manual. Sensitivity at Cb = 2.5, 3.0 and 3.33 is shown in Section 6.4 and Table 7; the 80.0-ft weir passes across the range.')
    add_bullet(doc, '**Blocked principal outlet** — the governing emergency-spillway check assumes the principal outlet is blocked. Basis: standard conservative emergency-spillway design practice (design the emergency spillway for the inflow with the principal outlet unavailable); USACE EM 1110-2-1601 emergency-spillway guidance. The outlet-credit check is shown separately in Section 6.4 for completeness.')
    add_bullet(doc, '**Cd = 0.6 (dimensionless)** — sharp-edged orifice discharge coefficient. Basis: standard orifice hydraulics; USACE EM 1110-2-1601; Hydraulic Institute standards. The MDS D-2 values are compared with this coefficient in Section 9.4; a different Cd would change the required low-flow orifice size and the amendment scope.')
    add_bullet(doc, '**n = 0.035 (dimensionless)** — Manning roughness for a riprap/vegetated drainage lining. Basis: Chow, Open-Channel Hydraulics (1959), Table 5-6; FHWA HEC-15. A smoother lining would increase capacity; a rougher lining would reduce it and require a wider/deeper swale.')
    add_bullet(doc, '**Swale geometry (12-ft bottom, 3H:1V, 2.5-ft depth)** — engineering assumption for a maintenance-access drainage swale consistent with the 3H:1V exterior berm. Basis: C-6 exterior berm slopes 3H:1V; standard drainage swale geometry. The 2.5-ft depth is adopted to provide 0.6369431180236071 ft (7.643317416283285 in) of freeboard at 121.8176998633614 cfs, above a 0.5-ft minimum.')
    add_bullet(doc, '**36-in blanket = 1.5 × D50** — standard riprap blanket thickness. Basis: USACE EM 1110-2-1601 minimum blanket thickness of 1.5 D50. The specified 24-in D50 gives a 36-in blanket.')


    add_heading(doc, '6.2 Capacity of the 20.0-ft weir as drawn', level=2)
    add_para(doc, 'At the maximum head available before the top of berm, H = 0.70 ft:', size=10.0, keep_with_next=True)
    add_bullet(doc, 'H^(3/2) = (0.70 ft)^1.5 = **0.5856620185738528** (dimensionless).')
    add_bullet(doc, '**At the governing Cb = 2.6:** Q₂₀ = 2.6 × 20.0 ft × 0.5856620185738528 = **30.45442496584035 cfs**. Capacity ratio = 30.45442496584035 cfs ÷ 88.4 cfs = **0.3445070697493252**, or **34.45070697493252 percent**. Shortfall = 88.4 cfs − 30.45442496584035 cfs = **57.94557503415965 cfs**.')
    add_bullet(doc, '**At the upper-bound Cb = 3.0:** Q₂₀ = 3.0 × 20.0 ft × 0.5856620185738528 = **35.139721114431173 cfs**, or **39.750815740306756 percent** of 88.4 cfs. Shortfall = **53.26027888556883 cfs**.')
    add_para(doc, 'The 20.0-ft weir passes only about 34.45 percent of the design overflow at the governing coefficient (39.75 percent at the upper-bound coefficient). It does not hold up.', size=10.0)

    add_heading(doc, '6.3 Minimum required length and the adopted 80.0-ft weir', level=2)
    add_para(doc, 'Solving the same equation for the length required to pass 88.4 cfs at H = 0.70 ft:', size=10.0, keep_with_next=True)
    add_bullet(doc, '**At the governing Cb = 2.6:** L_req = 88.4 cfs ÷ (2.6 × 0.5856620185738528) = **58.0539610248134 ft**.')
    add_bullet(doc, '**At the upper-bound Cb = 3.0:** L_req = 88.4 cfs ÷ (3.0 × 0.5856620185738528) = **50.31343288817162 ft**.')
    add_bullet(doc, '**At the lower-bound Cb = 2.5:** L_req = 88.4 cfs ÷ (2.5 × 0.5856620185738528) = **60.37611946580594 ft**.')
    add_bullet(doc, 'A 58.0540-ft weir at Cb = 2.6 would pass 88.4 cfs exactly at the top of berm, with zero residual depth. A 60.0-ft weir at Cb = 2.6 passes at H = 0.6847811196969833 ft, leaving only **0.01521888030301670 ft (0.1826265636362004 in)**; at Cb = 2.5 it passes only **87.84930278607793 cfs** and fails. The 60.0-ft length is therefore not robust across the normal coefficient range.')
    add_bullet(doc, 'The adopted length is **80.0 ft**. At the governing Cb = 2.6, Q₈₀ = 2.6 × 80.0 ft × 0.5856620185738528 = **121.8176998633614 cfs**.')
    add_bullet(doc, 'Margin over the design overflow at Cb = 2.6 = 121.8176998633614 cfs − 88.4 cfs = **33.4176998633614 cfs**, or **37.80282789973009 percent**.')
    add_bullet(doc, 'At Q = 88.4 cfs with L = 80.0 ft and Cb = 2.6, the head is H = (88.4 cfs ÷ (2.6 × 80.0 ft))^(2/3) = (0.425)^(2/3) = **0.5652743596640105 ft**.')
    add_bullet(doc, 'The corresponding water surface is 2,858.50 ft + 0.5652743596640105 ft = **2,859.065274359664 ft**.')
    add_bullet(doc, 'Residual depth below the top of berm = 2,859.20 ft − 2,859.065274359664 ft = **0.1347256403359895 ft**, or **1.616707684031874 in**.')
    add_bullet(doc, 'At the lower-bound Cb = 2.5, the 80.0-ft weir passes **117.13240371477058 cfs** at 0.70 ft and 88.4 cfs at H = **0.5802495953094001 ft**, leaving **0.1197504046905999 ft (1.437004856287198 in)**. At the upper-bound Cb = 3.0, it passes **140.5588844577247 cfs** at 0.70 ft and 88.4 cfs at H = **0.5138393372668969 ft**, leaving **0.1861606627331031 ft (2.233927952797237 in)**. The 80.0-ft weir passes across the full normal range.')
    add_para(doc, 'The 80.0-ft weir passes the 88.4 cfs design overflow before the top of berm at Cb = 2.6, 2.5 and 3.0. The residual at the governing coefficient is **1.616707684031874 in**, which is larger than the 0.93-in residual of the 60.0-ft weir at Cb = 3.0 and is not dependent on an upper-bound coefficient. The 80.0-ft length is the adopted design. On the record freeboard criterion (1.0 ft above the 100-year WSEL), the basin still complies at 1.29 ft; the 1.6167-in residual is the spillway pass-check margin, not the freeboard criterion. See Section 5.2.', size=10.0)

    add_heading(doc, '6.4 Sensitivity checks and outlet-credit check', level=2)
    add_para(doc, 'Table 7 summarizes the weir sizing across the normal coefficient range. The 20.0-ft weir fails at every coefficient. The 60.0-ft weir fails at Cb = 2.5 and has only 0.1826 in of residual at Cb = 2.6; it is not adopted. The 80.0-ft weir passes at Cb = 2.5, 2.6, 3.0 and 3.33 (dimensionless).', size=10.0, keep_with_next=True)
    rows = [
        ('Existing weir length', '20.0 ft', 'C-6; C-9 Detail', '—'),
        ('Maximum head before top of berm', '0.70 ft', '2,859.20 ft − 2,858.50 ft', 'C-6; C-9'),
        ('H^(3/2)', '0.5856620185738528 (dimensionless)', '(0.70)^1.5', 'Computed'),
        ('20.0-ft capacity at Cb = 2.6', '30.45442496584035 cfs (34.45070697493252 percent of 88.4 cfs)', '2.6 × 20.0 × 0.5856620185738528', 'Computed'),
        ('20.0-ft capacity at Cb = 3.0', '35.139721114431173 cfs (39.750815740306756 percent of 88.4 cfs)', '3.0 × 20.0 × 0.5856620185738528', 'Computed'),
        ('Minimum required length at Cb = 2.6', '58.0539610248134 ft', '88.4 ÷ (2.6 × 0.5856620185738528)', 'Computed'),
        ('Minimum required length at Cb = 3.0', '50.31343288817162 ft', '88.4 ÷ (3.0 × 0.5856620185738528)', 'Computed'),
        ('60.0-ft capacity at Cb = 2.6', '91.36327489752105 cfs; residual 0.01521888030301670 ft (0.1826265636362004 in)', '2.6 × 60.0 × 0.5856620185738528', 'Computed'),
        ('60.0-ft capacity at Cb = 2.5', '87.84930278607793 cfs < 88.4 cfs — fails', '2.5 × 60.0 × 0.5856620185738528', 'Computed'),
        ('Adopted weir length', '80.0 ft', 'Design choice, ≥ L_req at Cb = 2.6 and ≤ 195 ft east berm', 'This memorandum; C-6'),
        ('Adopted capacity at Cb = 2.6', '121.8176998633614 cfs', '2.6 × 80.0 × 0.5856620185738528', 'Computed'),
        ('Adopted capacity at Cb = 2.5', '117.13240371477058 cfs', '2.5 × 80.0 × 0.5856620185738528', 'Computed'),
        ('Adopted capacity at Cb = 3.0', '140.5588844577247 cfs', '3.0 × 80.0 × 0.5856620185738528', 'Computed'),
        ('Margin over 88.4 cfs at Cb = 2.6', '33.4176998633614 cfs (37.80282789973009 percent)', '121.8176998633614 − 88.4', 'Computed'),
        ('Head at 88.4 cfs, L = 80.0 ft, Cb = 2.6', '0.5652743596640105 ft', '(88.4 ÷ (2.6 × 80.0))^(2/3)', 'Computed'),
        ('Water surface at 88.4 cfs, L = 80.0 ft, Cb = 2.6', '2,859.065274359664 ft', '2,858.50 + 0.5652743596640105', 'Computed'),
        ('Residual below top of berm at Cb = 2.6', '0.1347256403359895 ft (1.616707684031874 in)', '2,859.20 − 2,859.065274359664', 'Computed'),
        ('Residual at Cb = 2.5', '0.1197504046905999 ft (1.437004856287198 in)', '2,859.20 − (2,858.50 + 0.5802495953094001)', 'Computed'),
        ('Residual at Cb = 3.0', '0.1861606627331031 ft (2.233927952797237 in)', '2,859.20 − (2,858.50 + 0.5138393372668969)', 'Computed'),
        ('As-drawn combined capacity at the top of berm', '20.0-ft weir at Cb = 2.6: 30.45442496584035 cfs; existing 12-in × 18-in orifice at 2,859.20 ft: 20.04152688793945 cfs; total 50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs. This is the as-drawn/completed-outlet basis; it is not the governing emergency-spillway check.', 'C-9 20.0-ft weir; C-9 12-in × 18-in orifice; computed', 'C-9; computed'),
        ('Completed-outlet combined capacity at the top of berm', '20.0-ft weir at Cb = 2.6: 30.45442496584035 cfs; completed outlet works (orifice + second-stage weir) at 2,859.20 ft: 61.63755336797056 cfs; total 92.09197833381091 cfs = 104.1764460789716 percent of 88.4 cfs. The 20.0-ft weir passes with the completed outlet; it fails the governing blocked-outlet check (30.45442496584035 cfs).', 'Orifice + second-stage weir (Section 9.4); 20.0-ft weir at Cb = 2.6', 'MDS Appendix D-2; computed'),
        ('Conclusion', 'The 20.0-ft weir fails the governing blocked-outlet check at every coefficient. The 60.0-ft weir is not robust (fails at Cb = 2.5; 0.1826-in residual at Cb = 2.6). The 80.0-ft weir passes across the normal range with a 1.6167-in residual at Cb = 2.6.', '—', '—'),
    ]
    add_table(doc, ['Item', 'Result', 'Equation / basis', 'Source'], rows, widths=[1.45, 2.4, 1.55, 1.1], font_size=7.2, caption='Spillway sizing results and sensitivity checks')

    add_heading(doc, '6.5 Apron, riprap stability and energy dissipation check', level=2)
    add_para(doc, 'The apron is sized for the 80.0-ft weir at the maximum head of 0.70 ft and the governing Cb = 2.6; Table 8 records the check. The calculation is a conservative ideal-energy check: the total head at the apron toe is the head over the crest plus the drop from the crest (2,858.50 ft) to the apron toe at natural grade (2,853.00 ft). Friction and entrance losses are neglected, which raises the estimated velocity and makes the check conservative.', size=10.0, keep_with_next=True)
    rows = [
        ('Crest to apron toe drop', '2,858.50 ft − 2,853.00 ft = 5.50 ft', 'C-9 Detail — Emergency Spillway'),
        ('Horizontal distance on 3H:1V exterior berm', '3 × 5.50 ft = 16.5 ft', 'C-6 (exterior berm slopes 3H:1V); computed'),
        ('Apron length provided', '26.0 ft = 16.5 ft on the 3H:1V slope + 9.5 ft flat at the toe; the flat length exceeds the 9.226357064218682-ft jump', 'C-9 current 15′ × 20′ callout; this memorandum'),
        ('Head over crest at maximum', '0.70 ft', 'C-9; computed'),
        ('Total energy head at toe', '0.70 ft + 5.50 ft = 6.20 ft', 'Computed'),
        ('Ideal toe velocity', 'V = √(2 × 32.2 ft/s² × 6.20 ft) = 19.98199189270179 fps', 'Computed; g = 32.2 ft/s²'),
        ('Discharge at 0.70 ft, Cb = 2.6, L = 80.0 ft', '121.8176998633614 cfs', 'Computed'),
        ('Unit discharge at 80.0-ft weir', 'q = 121.8176998633614 cfs ÷ 80.0 ft = 1.5227212482920175 cfs/ft', 'Computed'),
        ('Depth at toe', 'y₁ = q ÷ V = 1.5227212482920175 cfs/ft ÷ 19.98199189270179 fps = 0.07620467751506672 ft', 'Computed'),
        ('Froude number at toe', 'Fr₁ = V ÷ √(g × y₁) = 19.98199189270179 ÷ √(32.2 × 0.07620467751506672) = 12.756162051829185 (dimensionless)', 'Computed'),
        ('Conjugate depth', 'y₂ = 0.5 × y₁ × (√(1 + 8 × Fr₁²) − 1) = 1.3371531977128524 ft', 'Computed'),
        ('Estimated hydraulic jump length', 'L_j ≈ 6.9 × y₂ = 6.9 × 1.3371531977128524 ft = 9.226357064218682 ft', 'Computed; USBR rule of thumb L_j ≈ 6.9 y₂'),
        ('Jump-length check', '9.226357064218682 ft < 9.5 ft flat apron length — the flat apron contains the estimated jump', 'Computed'),
        ('Riprap stability — method', 'USACE EM 1110-2-1601 riprap sizing for a culvert/basin outlet: D50 = C_s × V² ÷ [2g(S − 1)], with C_s = 0.5 (dimensionless; stability coefficient including a safety factor of 2), S = 2.65 (dimensionless; specific gravity of the stone), g = 32.2 ft/s², and V = 19.98199189270179 fps.', 'USACE EM 1110-2-1601; this memorandum'),
        ('Riprap stability — required D50', 'D50 = 0.5 × (19.98199189270179 fps)² ÷ [2 × 32.2 ft/s² × (2.65 − 1)] = 0.5 × 399.2800000000001 ft²/s² ÷ 106.26 ft/s² = 1.878787878787879 ft = 22.54545454545455 in.', 'Computed'),
        ('Riprap specified', 'D50 = 24 in (2.0 ft); 24 in ÷ 22.54545454545455 in = 1.064516129 (6.45 percent margin). Blanket thickness = 1.5 × D50 = 36 in (3.0 ft).', 'This memorandum; C-6 (SD-402)'),
        ('Riprap check', '24 in > 22.54545454545455 in — the specified 24-in D50, 36-in blanket grouted riprap passes at V = 19.98199189270179 fps. Grouting provides additional conservatism over the ungrouted USACE method.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Value and unit', 'Source / basis'], rows, widths=[1.55, 3.15, 1.8], font_size=7.6, caption='Apron, riprap stability and energy dissipation check (80.0-ft weir, maximum head, Cb = 2.6)')
    add_para(doc, 'The 26.0-ft apron (16.5 ft on the 3H:1V exterior berm + 9.5 ft flat at the toe) contains the 9.226357064218682-ft estimated jump within the 9.5-ft flat length and provides the 16.5-ft horizontal distance required by the 3H:1V berm. The riprap design is now demonstrated: the required D50 is **22.54545454545455 in**, and the specified **24-in D50 with a 36-in blanket thickness** passes. The revised C-9 must state this calculation and reference SD-402. The current 12-in D50 callout is rejected.', size=10.0)

    add_heading(doc, '6.6 Answer to Question 2', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**No. The 20.0-ft spillway as drawn does not hold up.** At the maximum head of 0.70 ft before the top of berm, it passes 30.45442496584035 cfs at the governing Cb = 2.6 (35.139721114431173 cfs at the upper-bound Cb = 3.0), which is 34.45070697493252 percent (39.750815740306756 percent at Cb = 3.0) of the 88.4 cfs design overflow. The minimum required length is 58.0539610248134 ft at Cb = 2.6 (50.31343288817162 ft at Cb = 3.0). A 60.0-ft weir is not robust: it fails at Cb = 2.5 and has only 0.1826265636362004 in of residual at Cb = 2.6. An 80.0-ft broad-crested weir is adopted; at Cb = 2.6 it passes 121.8176998633614 cfs at 0.70 ft and 88.4 cfs at a water surface of 2,859.065274359664 ft, 0.1347256403359895 ft (1.616707684031874 in) below the top of berm. The same conclusion holds at Cb = 2.5, 3.0 and 3.33 (dimensionless).', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
