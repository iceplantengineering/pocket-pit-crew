# -*- coding: utf-8 -*-
from memo_lib import *

def attachment_a(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment A — Spillway Sizing and Apron/Swale Calculations', level=1)
    add_para(doc, 'This attachment records the calculations used in Sections 5 through 7. All values are in U.S. customary units. Dimensions are in feet (ft); flows are in cubic feet per second (cfs); velocities are in feet per second (fps); storage is in acre-feet (ac-ft); rainfall is in inches (in). The calculations were performed with full precision and are reported here to 15 significant figures where the arithmetic produces a non-terminating decimal. Intermediate values are not rounded.', size=10)
    add_para(doc, '**A.1 Broad-crested weir sizing.** The equation is Q = Cb × L × H^(3/2), with Cb = 3.0 (dimensionless), L in ft, H in ft and Q in cfs. The coefficient is the standard U.S. customary broad-crested weir coefficient; the critical-flow derivation gives Cb = √g × (2/3)^(3/2) ≈ 3.09 (dimensionless), so Cb = 3.0 is slightly conservative.', size=10)
    rows = [
        ('A.1', 'Basin bottom', '2,851.00 ft NAVD 88', 'C-9; C-6'),
        ('A.2', '100-year water surface', '2,857.91 ft NAVD 88', 'MDS Appendix D-2; C-9; HGL Workbook'),
        ('A.3', 'Emergency spillway crest', '2,858.50 ft NAVD 88', 'C-9; C-6; MDS Appendix D-2'),
        ('A.4', 'Top of berm', '2,859.20 ft NAVD 88', 'C-9; C-6; MDS Appendix D-2'),
        ('A.5', 'Freeboard = A.4 − A.2', '2,859.20 ft − 2,857.91 ft = 1.29 ft', 'Computed'),
        ('A.6', 'Crest offset = A.3 − A.2', '2,858.50 ft − 2,857.91 ft = 0.59 ft', 'Computed'),
        ('A.7', 'Maximum head H = A.4 − A.3', '2,859.20 ft − 2,858.50 ft = 0.70 ft', 'Computed'),
        ('A.8', 'Design overflow Q', '88.4 cfs', 'MDS Appendix C-2; Hydrology Worksheet, Peak Flows'),
        ('A.9', 'Broad-crested weir coefficient Cb', '3.0 (dimensionless)', 'Standard equation; Section 6.1'),
        ('A.10', 'H^(3/2)', '(0.70 ft)^1.5 = 0.5856620185738528 (dimensionless)', 'Computed'),
        ('A.11', 'Existing weir length L', '20.0 ft', 'C-6; C-9 Detail — Emergency Spillway'),
        ('A.12', 'Existing capacity Q₂₀', '3.0 × 20.0 ft × 0.5856620185738528 = 35.139721114431173 cfs', 'Computed'),
        ('A.13', 'Capacity ratio', '35.139721114431173 cfs ÷ 88.4 cfs = 0.39750815740306757 (dimensionless) = 39.750815740306756 percent', 'Computed'),
        ('A.14', 'Minimum required length L_req', '88.4 cfs ÷ (3.0 × 0.5856620185738528) = 50.313432888171618 ft', 'Computed'),
        ('A.15', 'Adopted weir length L', '60.0 ft', 'This memorandum'),
        ('A.16', 'Adopted capacity Q₆₀', '3.0 × 60.0 ft × 0.5856620185738528 = 105.41916334329352 cfs', 'Computed'),
        ('A.17', 'Margin above design overflow', '105.41916334329352 cfs − 88.4 cfs = 17.019163343293519 cfs; 17.019163343293519 ÷ 88.4 = 19.25244722092027 percent', 'Computed'),
        ('A.18', 'Head at design overflow, L = 60.0 ft', '(88.4 cfs ÷ (3.0 × 60.0 ft))^(2/3) = (0.4911111111111111)^(2/3) = 0.6224720274365983 ft', 'Computed'),
        ('A.19', 'Water surface at design overflow', '2,858.50 ft + 0.6224720274365983 ft = 2,859.1224720274366 ft', 'Computed'),
        ('A.20', 'Residual depth below top of berm', '2,859.20 ft − 2,859.1224720274366 ft = 0.07752797256340173 ft = 0.9303356707608208 in', 'Computed'),
        ('A.21', 'Principal-outlet discharge at crest', '41.5 cfs at 2,858.50 ft', 'MDS Appendix D-2'),
        ('A.22', 'Required spillway flow with outlet credit', '88.4 cfs − 41.5 cfs = 46.9 cfs', 'Computed'),
        ('A.23', 'Required length with outlet credit', '46.9 cfs ÷ (3.0 × 0.5856620185738528) = 26.693438941801458 ft', 'Computed'),
        ('A.24', '20.0-ft weir plus outlet at top of berm', '41.5 cfs + 35.139721114431173 cfs = 76.639721114431173 cfs < 88.4 cfs — overtopping', 'Computed'),
        ('A.25', '60.0-ft weir with outlet credit: head and residual', '(46.9 cfs ÷ (3.0 × 60.0 ft))^(2/3) = (0.2605555555555556)^(2/3) = 0.40794369483417864 ft; water surface 2,858.9079436948342 ft; residual 0.29205630516582136 ft', 'Computed'),
        ('A.26', 'Sensitivity: Cb = 3.33 (dimensionless)', 'Q₂₀ = 3.33 × 20.0 ft × 0.5856620185738528 = 39.005090437018602 cfs; L_req = 88.4 cfs ÷ (3.33 × 0.5856620185738528) = 45.327417016370827 ft', 'Computed'),
        ('A.27', 'Conclusion', 'The 20.0-ft weir fails under both flow bases and both coefficients. The 60.0-ft weir passes under all checks. Adopt 60.0 ft.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.5, 3.25, 1.3], font_size=7.2, caption='Broad-crested weir sizing (full calculation)', label='Table A-1')

    add_para(doc, '**A.2 Apron and energy dissipation check.** The total energy head at the apron toe is the head over the crest plus the drop from the crest to the apron toe. Friction and entrance losses are neglected, which raises the estimated velocity and makes the check conservative. The apron length is checked against the estimated hydraulic jump length; the riprap stability must be verified against the toe velocity.', size=10)
    rows = [
        ('B.1', 'Crest to apron toe drop', '2,858.50 ft − 2,853.00 ft = 5.50 ft', 'C-9 Detail — Emergency Spillway'),
        ('B.2', 'Head over crest at maximum', '0.70 ft', 'C-9; computed'),
        ('B.3', 'Total energy head at toe', '0.70 ft + 5.50 ft = 6.20 ft', 'Computed'),
        ('B.4', 'Ideal toe velocity', 'V = √(2 × 32.2 ft/s² × 6.20 ft) = 19.98199189270179 fps', 'Computed; g = 32.2 ft/s²'),
        ('B.5', 'Unit discharge at 60.0-ft weir, maximum head', 'q = 105.41916334329352 cfs ÷ 60.0 ft = 1.7569860557215584 cfs/ft', 'Computed'),
        ('B.6', 'Depth at toe', 'y₁ = q ÷ V = 1.7569860557215584 cfs/ft ÷ 19.98199189270179 fps = 0.08792847405584621 ft', 'Computed'),
        ('B.7', 'Froude number', 'Fr₁ = V ÷ √(g × y₁) = 19.98199189270179 ÷ √(32.2 × 0.08792847405584621) = 11.875340595263927 (dimensionless)', 'Computed'),
        ('B.8', 'Conjugate depth', 'y₂ = 0.5 × y₁ × (√(1 + 8 × Fr₁²) − 1) = 1.4333844052100673 ft', 'Computed'),
        ('B.9', 'Estimated hydraulic jump length', 'L_j ≈ 6.9 (dimensionless) × y₂ = 6.9 × 1.4333844052100673 ft = 9.890352395949465 ft', 'Computed; USBR rule of thumb L_j ≈ 6.9 (dimensionless) y₂'),
        ('B.10', 'Apron length provided', '15.0 ft', 'C-9 current callout; retained'),
        ('B.11', 'Jump-length check', '9.890352395949465 ft < 15.0 ft — the 15-ft apron contains the estimated jump', 'Computed'),
        ('B.12', 'Riprap requirement', 'Riprap must be stable at V = 19.98199189270179 fps. Provide 18-in grouted riprap, D50 = 12 in minimum, over geotextile filter fabric, with a site-specific stability calculation. The current one-line 12-in D50 callout has no velocity basis and no thickness.', 'This memorandum; C-6 (SD-402); G-4'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.5, 3.25, 1.3], font_size=7.2, caption='Apron and energy dissipation check (full calculation)', label='Table A-2')

    add_para(doc, '**A.3 Overflow swale capacity check.** The swale section is 12-ft bottom width, 3H:1V side slopes, 2.0-ft depth, Manning n = 0.035 (dimensionless) for a riprap/vegetated lining, and a minimum longitudinal slope of 0.5 percent. The capacity is computed with Manning’s equation in U.S. customary units: Q = (1.486/n) × A × R^(2/3) × S^(1/2).', size=10)
    rows = [
        ('C.1', 'Bottom width b', '12.0 ft', 'Design recommendation'),
        ('C.2', 'Side slope z', '3H:1V (z = 3, dimensionless)', 'Design recommendation'),
        ('C.3', 'Depth y', '2.0 ft', 'Design recommendation'),
        ('C.4', 'Flow area A', 'b y + z y² = 12.0 ft × 2.0 ft + 3 × (2.0 ft)² = 36.0 ft²', 'Computed'),
        ('C.5', 'Wetted perimeter P', 'b + 2 y √(1 + z²) = 12.0 ft + 2 × 2.0 ft × √(10) = 24.64911064067352 ft', 'Computed'),
        ('C.6', 'Hydraulic radius R', 'A ÷ P = 36.0 ft² ÷ 24.64911064067352 ft = 1.460498941515414 ft', 'Computed'),
        ('C.7', 'Manning coefficient n', '0.035 (dimensionless)', 'Riprap/vegetated lining'),
        ('C.8', 'Longitudinal slope S', '0.5 percent = 0.005 ft/ft', 'Design recommendation'),
        ('C.9', 'Capacity at S = 0.5 percent', '(1.486 ÷ 0.035) × 36.0 ft² × (1.460498941515414 ft)^(2/3) × (0.005)^0.5 = 139.1251884835393 cfs', 'Computed'),
        ('C.9a', 'Top width at 2.0-ft depth', 'b + 2 z y = 12.0 ft + 2 × 3 × 2.0 ft = 24.0 ft (z = 3, dimensionless)', 'Computed'),
        ('C.10', 'Capacity check vs 88.4 cfs and maximum weir discharge', '139.1251884835393 cfs > 88.4 cfs and > 105.41916334329352 cfs (60.0-ft weir maximum at 0.70 ft head) — OK', 'Computed'),
        ('C.11', 'Normal depth at Q = 88.4 cfs', '1.5665409457089967 ft', 'Computed (Manning solution)'),
        ('C.12', 'Velocity at Q = 88.4 cfs', '88.4 cfs ÷ (12.0 ft × 1.5665409457089967 ft + 3 × (1.5665409457089967 ft)²) = 3.3791218419719735 fps', 'Computed'),
        ('C.13', 'Freeboard at Q = 88.4 cfs', '2.0 ft − 1.5665409457089967 ft = 0.4334590542910033 ft', 'Computed'),
        ('C.14', 'Minimum slope for 88.4 cfs at 2.0-ft depth', '(88.4 cfs ÷ 1967.5272842113438 cfs)^2 = 0.002018659188545913 ft/ft = 0.20186591885459132 percent', 'Computed'),
        ('C.15', 'Conclusion', 'The 12-ft × 2.0-ft swale passes 88.4 cfs at any slope of 0.20186591885459132 percent or steeper; at the recommended 0.5 percent it passes 139.1251884835393 cfs. The revised C-9 must show the actual profile and verify the slope.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.55, 3.2, 1.3], font_size=7.2, caption='Overflow swale capacity check (12-ft bottom, 3H:1V, 2.0-ft depth)', label='Table A-3')

    add_para(doc, '**A.4 C-9 storage summary reconciliation.** The C-9 contour areas and elevations are used to recompute the average-end-area storage. The table values are rounded to 0.01 acre-foot; the exact values are shown here to demonstrate that the 6.4 acre-foot allocation is met without rounding.', size=10)
    rows = [
        ('2,851.00', '29,450', '—', '0.000000', '0.000000', 'Basin bottom'),
        ('2,852.00', '32,380', '0.709711', '0.709711', '0.709711', ''),
        ('2,853.00', '35,420', '0.778237', '1.487948', '1.487948', ''),
        ('2,854.00', '38,600', '0.849633', '2.337580', '2.337580', ''),
        ('2,855.00', '41,910', '0.924128', '3.261708', '3.261708', ''),
        ('2,856.00', '45,340', '1.001492', '4.263200', '4.263200', ''),
        ('2,857.00', '48,900', '1.081726', '5.344927', '5.344927', ''),
        ('2,857.91', '52,250', '1.056548', '6.401475', '6.40', '100-year WSEL; allocation 6.4 acre-feet'),
        ('2,858.50', '54,480', '0.722804', '7.124279', '7.12', 'Emergency spillway crest'),
        ('2,859.20', '57,180', '0.897176', '8.021455', '8.02', 'Top of berm'),
    ]
    add_table(doc, ['Elevation (ft)', 'Contour area (sf)', 'Incremental (acre-feet)', 'Exact cumulative (acre-feet)', 'C-9 table cumulative (acre-feet)', 'Condition'], rows, widths=[0.75, 0.85, 0.95, 1.15, 1.15, 1.65], font_size=7.2, caption='C-9 storage summary reconciliation by the average-end-area method', label='Table A-4')

def attachment_b(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment B — Document Register and Authority Summary', level=1)
    add_para(doc, 'The governing records are identified in Table 2 and the documents read but not followed are identified in Table 3. This attachment is the one-line authority summary for the project file and for the G-4 response. It is not a substitute for the full records.', size=10)
    rows = [
        ('Phase 3 Improvement Plans C-1 through C-9', 'Issued for First Submittal 08/21/2026; Revision ▲ blank; IP-26-100288', 'Design as drawn; C-9 is the sheet under review.'),
        ('CC-PW First-Round Plan Check Comments', '10/09/2026; IP-26-100288 / FM-26-100290', 'Binding; G-4 governs.'),
        ('Master Drainage Study — Desert Sage Ranch (140 acres)', 'Revision 1, February 2022; accepted 02/28/2022', 'Governing drainage basis.'),
        ('CCRFCD Master Drainage Study Acceptance Letter', '02/28/2022', 'Governing acceptance and amendment terms.'),
        ('TM-22-500041 Conditions of Approval', '03/14/2022 final', 'Governing entitlement conditions 2 and 3.'),
        ('Phase 3 Storm Drain HGL Workbook', '07/2026', 'Supporting only; not an approved record.'),
        ('Phase 3 Hydrology Worksheet', '07/2026', 'Supporting only; source of 88.4 cfs.'),
        ('Phase 3 Plan Set QA/QC Checklist', '08/18/2026; QC-05 Rev. 4', 'Internal only; not agency approval; presence checks, not adequacy checks.'),
        ('Final Map FM-26-100290 checkprint', '08/21/2026; not recorded', 'Parcel E 2.04 acres; no overflow swale or drainage easement.'),
        ('CC&Rs Common Area Exhibit', 'Recorded 12/23/2024; Instrument 20241223-0004422', 'HOA maintenance obligations; Exhibit B lists Parcel B, not Parcel E.'),
        ('Phase 2 Comments and response matrix', '09/28/2022 and 12/14/2022; response 11/07/2022', 'Precedent only; Phase 2 G-4 is not the spillway comment.'),
        ('Detailed Team Review draft conditions', '02/17/2022; “DRAFT — NOT FINAL — DO NOT CITE”', 'Not followed; superseded by the 03/14/2022 Conditions of Approval.'),
        ('Preliminary detention calculation', '09/25/2026; “PRELIMINARY — internal working file”', 'Not followed; inconsistent with the accepted MDS; would trigger an amendment if adopted.'),
        ('Transmittal clearance log', 'Opened 08/21/2026', 'Internal log; “CLEARED” is not approval.'),
        ('Resubmittal tracker', 'Working document 10/31/2026', 'Internal schedule; G-4 “In progress”; Outstanding Item 8 is an action item.'),
        ('Phase 2 acceptance and as-builts', '03/17/2025 and 02/2025', 'Reference only; not a Phase 3 design basis.'),
        ('Meeting notes', '03/28/2023; 06/22/2026; weekly through 10/30/2026', 'Context only; the 06/22/2026 Pre-App note records the District’s statement that no fresh hydrology submittal is required if the plans match the accepted MDS volumes and outfall configuration.'),
    ]
    add_table(doc, ['Document', 'Governing revision / date', 'Authority / use'], rows, widths=[2.0, 2.1, 2.4], font_size=7.8, caption='One-line authority summary', label='Table B-1')

def attachment_c(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment C — Revised C-9 Markup Checklist and Pre-Transmittal Checks', level=1)
    add_heading(doc, 'C.1 Markup checklist', level=2)
    add_para(doc, 'The following checklist is the line-by-line basis for the revised C-9. Each item states the current text/value, the required revised text/value and the reason. The drainage lead should mark up the sheet directly from this list and cloud/triangle each change as Revision 1.', size=10, keep_with_next=True)
    rows = [
        ('C-9', 'Detail — Emergency Spillway', '“Weir crest elevation 2,858.50′ (0.71′ above 100-year water surface).”', '“Weir crest 2,858.50 ft; 0.59 ft above the 100-year WSEL 2,857.91 ft (dimension shown).”', '2,858.50 − 2,857.91 = 0.59 ft; 0.71 ft is wrong.'),
        ('C-9', 'Detail — Emergency Spillway', '“Weir length: 20′ (along berm).”', '“Weir length: 60.0 ft (along berm); weir width 6.0 ft (in direction of flow).”', 'Sizing: 20.0 ft passes 35.139721114431173 cfs; 60.0 ft passes 105.41916334329352 cfs at 0.70 ft.'),
        ('C-9', 'Detail — Emergency Spillway', 'No design overflow stated.', 'Add: “Design overflow: 88.4 cfs (Phase 3 100-year 6-hour peak inflow, Master Drainage Study Revision 1, Appendix C-2).”', 'G-4 requires sizing; 88.4 cfs is the accepted value.'),
        ('C-9', 'Detail — Emergency Spillway', 'No capacity stated.', 'Add: “Capacity at maximum head 0.70 ft: Q = 3.0 × 60.0 × (0.70)^1.5 = 105.41916334329352 cfs > 88.4 cfs.”', 'G-4 requires a sizing calculation.'),
        ('C-9', 'Detail — Emergency Spillway', 'No design water surface stated.', 'Add: “At Q = 88.4 cfs, H = 0.6224720274365983 ft; WSEL = 2,859.1224720274366 ft; 0.07752797256340173 ft (0.9303356707608208 in) below top of berm 2,859.20 ft.”', 'Shows the design flow passes before overtopping.'),
        ('C-9', 'Detail — Emergency Spillway', '“Weir surface: 12″ × 18″ articulated concrete block over geotextile filter fabric.”', 'Retain and add thickness, anchorage and upstream/downstream cutoff details.', 'Constructability and erosion resistance.'),
        ('C-9', 'Detail — Emergency Spillway', '“Downstream apron: 15′ × 20′ grouted rip-rap, D50 = 12″, extending from weir toe to natural grade ... elevation 2,853.00′.”', '“Apron: 60 ft wide × 15 ft long; 18-in grouted riprap, D50 = 12 in minimum, over geotextile filter fabric; toe embedded 2 ft below natural grade at elev. 2,853.00 ft; side slopes 2H:1V; see section and SD-402.”', 'Match the 60.0-ft weir; provide a real detail; G-4 and C-6/SD-402.'),
        ('C-9', 'Detail — Emergency Spillway', 'No apron hydraulics stated.', 'Add: “Toe velocity 19.98199189270179 fps; y₁ = 0.08792847405584621 ft; Fr₁ = 11.875340595263927; y₂ = 1.4333844052100673 ft; jump length ≈ 9.890352395949465 ft < 15.0 ft.”', 'G-4 requires erosion-protection design.'),
        ('C-9', 'Detail — Emergency Spillway', '“Design overflow discharge ... flow spreads to downstream open swale in Common-Area Parcel ‘E’ and exits at Windmill Ln. gutter line.”', 'Retain the destination and add: “Overflow swale shown on C-6/C-9: 12-ft bottom, 3H:1V side slopes, 2.0-ft depth, capacity ≥ 88.4 cfs at the actual longitudinal slope; discharge to the Windmill Lane gutter line at the approved outlet; drainage easement/outlet agreement as required.”', 'G-4 and Condition 3; the current note does not define or size the path.'),
        ('C-9', 'Detail — Emergency Spillway', 'No record note on amendment.', 'Add: “Spillway crest and top of berm unchanged from the accepted Master Drainage Study; 100-year WSEL 2,857.91 ft and 6.4 acre-foot allocation unchanged; no Master Drainage Study amendment required.”', 'Confirms the no-change basis for RFCD.'),
        ('C-9', 'Section A-A′', 'Top of berm 2,859.20′ and 100-year WSEL 2,857.91′ shown as elevations, no dimension.', 'Add dimension: “1.29 ft freeboard (2,859.20 − 2,857.91).”', 'G-4 requires freeboard dimensioning.'),
        ('C-9', 'Section B-B', 'No freeboard dimension; QA/QC calls it an outlet swale section.', 'Add dimension: “1.29 ft freeboard.” Label it “Transverse basin section.” Add a separate outlet swale section.', 'G-4; corrects the QA/QC mislabel.'),
        ('C-9', 'Basin Notes', '“0.60′ above the 100-year water surface.”', '“0.59 ft above the 100-year water surface.”', '2,858.50 − 2,857.91 = 0.59 ft.'),
        ('C-9', 'Basin Notes', '“Freeboard ... is 1.29′, meeting the CCRFCD minimum freeboard requirement of 1.0 foot.”', 'Retain and add: “The 1.29-ft dimension is shown on Section A-A′ and Detail 4/C-9.”', 'G-4 requires dimensioning.'),
        ('C-9', 'Basin Notes', 'No spillway capacity stated.', 'Add: “Emergency spillway 60.0-ft broad-crested weir; capacity 105.41916334329352 cfs at 0.70 ft head; design overflow 88.4 cfs.”', 'G-4 sizing.'),
        ('C-9', 'Basin Notes', 'Overflow note is one line in the detail only.', 'Add: “Overflow path: east berm → apron toe 2,853.00 ft → Parcel ‘E’ overflow swale → Windmill Lane gutter line; not connected to the shared 30-in RCP outfall.”', 'G-4; answers the overflow-path question.'),
        ('C-9', 'Basin Notes', 'No amendment statement.', 'Add: “No Master Drainage Study amendment required; 6.4 acre-feet at 2,857.91 ft, 42 percent impervious, 40.0 acres, 78 cfs cap unchanged.”', 'RFCD no-change basis.'),
        ('C-9', 'Storage Summary Table', '7.12 acre-feet labeled “(freeboard reserve).”', '“7.12 acre-feet (emergency storage to spillway crest).” Add: “Freeboard storage to top of berm = 8.021455 − 6.401475 = 1.619980 acre-feet (table 8.02 − 6.40 = 1.62 acre-feet).”', 'Terminology correction.'),
        ('C-9', 'Outlet Control Structure Detail', '“4′ wide × 4′ tall”; wall top 2,859.20′; footing 2,850.00′.', '“4 ft wide × 9.20 ft tall” (2,859.20 − 2,850.00 = 9.20 ft).', 'Internal consistency; avoid a new comment.'),
        ('C-9', 'Detail numbering', '“Detail — Emergency Spillway (Weir)”; “Detail — Outlet Control Structure and Orifice Plate.”', 'Label “Detail 4/C-9 — Emergency Spillway (Weir)” and “Detail 3/C-9 — Outlet Control Structure and Orifice Plate.”', 'Matches QA/QC Checklist items 26 and 27.'),
        ('C-6', 'Plan callout', '“20′ wide broad-crested weir.”', '“60.0-ft-long broad-crested weir; crest 2,858.50 ft; see Detail 4/C-9.”', 'Cross-sheet consistency.'),
        ('QA/QC Checklist', 'Items 27 and 29', 'Presence-only check; Section B-B mislabeled as outlet swale.', 'Require freeboard dimension, capacity calculation, spillway section and actual overflow swale section; add RFCD criteria check.', 'Internal correction; not transmitted.'),
        ('HGL Workbook', 'Inputs tab, Sensitivity note', '“2,858.50 ft ... highest water surface the basin can physically hold.”', '“2,859.20 ft top of berm is the highest water surface the basin can physically hold; the emergency spillway crest is 2,858.50 ft.” Rerun the sensitivity at 2,859.20 ft if relied on.', 'Correct physical limit.'),
    ]
    add_table(doc, ['Sheet', 'Location', 'Current text/value', 'Required revised text/value', 'Reason / source'], rows, widths=[0.6, 1.0, 1.55, 2.3, 1.05], font_size=7.0, caption='Revised C-9 markup checklist', label='Table C-1', cant_split=False)

    add_heading(doc, 'C.2 Pre-transmittal checks', level=2)
    add_para(doc, 'Before the revised C-9 is transmitted, the drainage lead should confirm each of the following in writing:', size=10, keep_with_next=True)
    rows = [
        ('1', 'Revised C-9 is checked by the Engineer of Record and issued with a Revision 1 triangle and revision cloud.', 'C-9 title block; QA/QC sign-off.'),
        ('2', 'The C-6 spillway callout matches the revised C-9: 60.0-ft length, crest 2,858.50 ft, top of berm 2,859.20 ft.', 'C-6 and C-9.'),
        ('3', 'The overflow swale plan and section are on C-6/C-9, and the outlet to Windmill Lane is accepted by Clark County.', 'C-6; C-9; County correspondence.'),
        ('4', 'The Final Map or a separate instrument provides the drainage easement or outlet agreement for the overflow path.', 'FM-26-100290; recorded instrument.'),
        ('5', 'RFCD’s written no-change confirmation is in hand.', 'Resubmittal Tracker Outstanding Item 8; RFCD letter.'),
        ('6', 'The September 25, 2026 preliminary detention calculation is not included in the resubmittal package.', 'Transmittal package.'),
        ('7', 'The revised C-9 states the exact 6.401475 acre-foot provided value and the 0.59-ft / 1.29-ft / 0.70-ft dimensions with units.', 'C-9 Storage Summary Table and Basin Notes.'),
        ('8', 'The QA/QC Checklist items 27 and 29 are updated and initialed before the revised sheet is released.', 'QA/QC Checklist.'),
    ]
    add_table(doc, ['#', 'Check', 'Evidence'], rows, widths=[0.35, 4.55, 1.6], font_size=7.3, caption='Pre-transmittal checks', label='Table C-2')

def closing(doc):
    add_para(doc, '— End of Memorandum —', size=7.5, italic=True, color=GREY, align='center', space_after=0)
