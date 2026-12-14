# -*- coding: utf-8 -*-
from memo_lib import *

def attachment_a(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment A — Spillway Sizing, Riprap Stability, Apron, Swale and Outlet-Works Calculations', level=1)
    add_para(doc, 'This attachment records the calculations used in Sections 5 through 9. All values are in U.S. customary units. Dimensions are in feet (ft); flows are in cubic feet per second (cfs); velocities are in feet per second (fps); storage is in acre-feet (ac-ft); rainfall is in inches (in). The calculations were performed with full precision and are reported here to 15 significant figures where the arithmetic produces a non-terminating decimal. Intermediate values are not rounded.', size=10)

    add_para(doc, '**A.1 Broad-crested weir sizing.** The equation is Q = Cb × L × H^(3/2), with Cb = 2.6 (dimensionless) as the governing coefficient (lower end of the normal broad-crested range), L in ft, H in ft and Q in cfs. Sensitivities at Cb = 2.5, 3.0 and 3.33 (dimensionless) are shown. No credit is taken for the principal outlet in the governing check; the outlet-credit check at the top of berm is shown separately using the completed outlet works of Section 9.4.', size=10)
    rows = [
        ('A.1', 'Basin bottom', '2,851.00 ft NAVD 88', 'C-9; C-6'),
        ('A.2', '100-year water surface', '2,857.91 ft NAVD 88', 'MDS Appendix D-2; C-9; HGL Workbook'),
        ('A.3', 'Emergency spillway crest', '2,858.50 ft NAVD 88', 'C-9; C-6; MDS Appendix D-2'),
        ('A.4', 'Top of berm', '2,859.20 ft NAVD 88', 'C-9; C-6; MDS Appendix D-2'),
        ('A.5', 'Freeboard = A.4 − A.2', '2,859.20 ft − 2,857.91 ft = 1.29 ft', 'Computed'),
        ('A.6', 'Crest offset = A.3 − A.2', '2,858.50 ft − 2,857.91 ft = 0.59 ft', 'Computed'),
        ('A.7', 'Maximum head H = A.4 − A.3', '2,859.20 ft − 2,858.50 ft = 0.70 ft', 'Computed'),
        ('A.8', 'Design overflow Q', '88.4 cfs', 'MDS Appendix C-2; Hydrology Worksheet, Peak Flows'),
        ('A.9', 'Governing broad-crested weir coefficient Cb', '2.6 (dimensionless)', 'Lower end of the normal broad-crested range; Section 6.1'),
        ('A.10', 'H^(3/2)', '(0.70 ft)^1.5 = 0.5856620185738528 (dimensionless)', 'Computed'),
        ('A.11', 'Existing weir length L', '20.0 ft', 'C-6; C-9 Detail — Emergency Spillway'),
        ('A.12', 'Existing capacity Q₂₀ at Cb = 2.6', '2.6 × 20.0 ft × 0.5856620185738528 = 30.45442496584035 cfs', 'Computed'),
        ('A.13', 'Capacity ratio at Cb = 2.6', '30.45442496584035 cfs ÷ 88.4 cfs = 0.3445070697493252 (dimensionless) = 34.45070697493252 percent', 'Computed'),
        ('A.14', 'Existing capacity Q₂₀ at Cb = 3.0', '3.0 × 20.0 ft × 0.5856620185738528 = 35.139721114431173 cfs = 39.750815740306756 percent', 'Computed'),
        ('A.15', 'Minimum required length at Cb = 2.6', '88.4 cfs ÷ (2.6 × 0.5856620185738528) = 58.0539610248134 ft', 'Computed'),
        ('A.16', 'Minimum required length at Cb = 3.0', '88.4 cfs ÷ (3.0 × 0.5856620185738528) = 50.31343288817162 ft', 'Computed'),
        ('A.17', 'Minimum required length at Cb = 2.5', '88.4 cfs ÷ (2.5 × 0.5856620185738528) = 60.37611946580594 ft', 'Computed'),
        ('A.18', '60.0-ft weir at Cb = 2.6', '2.6 × 60.0 ft × 0.5856620185738528 = 91.36327489752105 cfs; H at 88.4 cfs = 0.6847811196969833 ft; residual = 0.01521888030301670 ft = 0.1826265636362004 in', 'Computed'),
        ('A.19', '60.0-ft weir at Cb = 2.5', '2.5 × 60.0 ft × 0.5856620185738528 = 87.84930278607793 cfs < 88.4 cfs — fails', 'Computed'),
        ('A.20', 'Adopted weir length L', '80.0 ft', 'This memorandum'),
        ('A.21', 'Adopted capacity Q₈₀ at Cb = 2.6', '2.6 × 80.0 ft × 0.5856620185738528 = 121.8176998633614 cfs', 'Computed'),
        ('A.22', 'Margin above design overflow at Cb = 2.6', '121.8176998633614 cfs − 88.4 cfs = 33.4176998633614 cfs; 33.4176998633614 ÷ 88.4 = 37.80282789973009 percent', 'Computed'),
        ('A.23', 'Head at design overflow, L = 80.0 ft, Cb = 2.6', '(88.4 cfs ÷ (2.6 × 80.0 ft))^(2/3) = (0.425)^(2/3) = 0.5652743596640105 ft', 'Computed'),
        ('A.24', 'Water surface at design overflow', '2,858.50 ft + 0.5652743596640105 ft = 2,859.065274359664 ft', 'Computed'),
        ('A.25', 'Residual depth below top of berm', '2,859.20 ft − 2,859.065274359664 ft = 0.1347256403359895 ft = 1.616707684031874 in', 'Computed'),
        ('A.26', '80.0-ft weir at Cb = 2.5', '2.5 × 80.0 ft × 0.5856620185738528 = 117.13240371477058 cfs; H at 88.4 cfs = 0.5802495953094001 ft; residual = 0.1197504046905999 ft = 1.437004856287198 in', 'Computed'),
        ('A.27', '80.0-ft weir at Cb = 3.0', '3.0 × 80.0 ft × 0.5856620185738528 = 140.5588844577247 cfs; H at 88.4 cfs = 0.5138393372668969 ft; residual = 0.1861606627331031 ft = 2.233927952797237 in', 'Computed'),
        ('A.28', '80.0-ft weir at Cb = 3.33', '3.33 × 80.0 ft × 0.5856620185738528 = 156.0203617480744 cfs; H at 88.4 cfs = 0.4793050774761674 ft; residual = 0.2206949225238326 ft = 2.648339070285991 in', 'Computed'),
        ('A.29', 'As-drawn and completed-outlet checks at the top of berm, Cb = 2.6', 'As-drawn: 20.0-ft weir at Cb = 2.6 = 30.45442496584035 cfs; existing 12-in × 18-in orifice at 2,859.20 ft = 20.04152688793945 cfs; total = 50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs. Completed outlet: 61.63755336797056 cfs + 30.45442496584035 cfs = 92.09197833381091 cfs = 104.1764460789716 percent of 88.4 cfs. The 20.0-ft weir passes only with outlet credit at the top of berm; it fails the governing blocked-outlet check (30.45442496584035 cfs at Cb = 2.6).', 'MDS Appendix D-2; Section 9.4; computed'),
        ('A.30', 'Conclusion', 'The 20.0-ft weir fails the governing blocked-outlet check at every coefficient. The 60.0-ft weir is not robust (fails at Cb = 2.5; 0.1826265636362004-in residual at Cb = 2.6). The 80.0-ft weir passes at Cb = 2.5, 2.6, 3.0 and 3.33, with a 1.616707684031874-in residual at Cb = 2.6. Adopt 80.0 ft.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.5, 3.25, 1.3], font_size=7.1, caption='Broad-crested weir sizing (full calculation)', label='Table A-1')

    add_para(doc, '**A.2 Apron, riprap stability and energy dissipation check.** The total energy head at the apron toe is the head over the crest plus the drop from the crest to the apron toe. Friction and entrance losses are neglected, which raises the estimated velocity and makes the check conservative. The apron length must be at least the 3H:1V horizontal distance from the crest to the toe (16.5 ft) and at least the estimated hydraulic jump length. The riprap stability uses the USACE EM 1110-2-1601 equation with a stability coefficient C_s = 0.5 (dimensionless) that includes a safety factor of 2.', size=10)
    rows = [
        ('B.1', 'Crest to apron toe drop', '2,858.50 ft − 2,853.00 ft = 5.50 ft', 'C-9 Detail — Emergency Spillway'),
        ('B.2', 'Horizontal distance on 3H:1V exterior berm', '3 × 5.50 ft = 16.5 ft', 'C-6 (exterior berm slopes 3H:1V); computed'),
        ('B.3', 'Apron length provided', '26.0 ft = 16.5 ft on the 3H:1V slope + 9.5 ft flat at the toe; 9.5 ft ≥ 9.226357064218682 ft jump', 'C-9 current 15′ × 20′ callout; this memorandum'),
        ('B.4', 'Head over crest at maximum', '0.70 ft', 'C-9; computed'),
        ('B.5', 'Total energy head at toe', '0.70 ft + 5.50 ft = 6.20 ft', 'Computed'),
        ('B.6', 'Ideal toe velocity', 'V = √(2 × 32.2 ft/s² × 6.20 ft) = 19.98199189270179 fps', 'Computed; g = 32.2 ft/s²'),
        ('B.7', 'Discharge at 0.70 ft, Cb = 2.6, L = 80.0 ft', '121.8176998633614 cfs', 'Computed'),
        ('B.8', 'Unit discharge at 80.0-ft weir', 'q = 121.8176998633614 cfs ÷ 80.0 ft = 1.5227212482920175 cfs/ft', 'Computed'),
        ('B.9', 'Depth at toe', 'y₁ = q ÷ V = 1.5227212482920175 cfs/ft ÷ 19.98199189270179 fps = 0.07620467751506672 ft', 'Computed'),
        ('B.10', 'Froude number', 'Fr₁ = V ÷ √(g × y₁) = 19.98199189270179 ÷ √(32.2 × 0.07620467751506672) = 12.756162051829185 (dimensionless)', 'Computed'),
        ('B.11', 'Conjugate depth', 'y₂ = 0.5 × y₁ × (√(1 + 8 × Fr₁²) − 1) = 1.3371531977128524 ft', 'Computed'),
        ('B.12', 'Estimated hydraulic jump length', 'L_j ≈ 6.9 × y₂ = 6.9 × 1.3371531977128524 ft = 9.226357064218682 ft', 'Computed; USBR rule of thumb L_j ≈ 6.9 y₂'),
        ('B.13', 'Jump-length check', '9.226357064218682 ft < 9.5 ft flat apron length — the flat apron contains the estimated jump', 'Computed'),
        ('B.14', 'Riprap stability method', 'USACE EM 1110-2-1601: D50 = C_s × V² ÷ [2g(S − 1)], with C_s = 0.5 (dimensionless; includes a safety factor of 2), S = 2.65 (dimensionless; specific gravity of the stone), g = 32.2 ft/s², V = 19.98199189270179 fps', 'USACE EM 1110-2-1601; this memorandum'),
        ('B.15', 'Required D50', 'D50 = 0.5 × (19.98199189270179 fps)² ÷ [2 × 32.2 ft/s² × (2.65 − 1)] = 0.5 × 399.2800000000001 ft²/s² ÷ 106.26 ft/s² = 1.878787878787879 ft = 22.54545454545455 in', 'Computed'),
        ('B.16', 'Specified riprap', 'D50 = 24 in (2.0 ft); 24 in ÷ 22.54545454545455 in = 1.064516129 (6.45 percent margin). Blanket thickness = 1.5 × D50 = 36 in (3.0 ft).', 'This memorandum; C-6 (SD-402)'),
        ('B.17', 'Riprap check', '24 in > 22.54545454545455 in — the specified 24-in D50, 36-in blanket grouted riprap passes at V = 19.98199189270179 fps. Grouting provides additional conservatism over the ungrouted USACE method.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.5, 3.25, 1.3], font_size=7.1, caption='Apron, riprap stability and energy dissipation check (full calculation)', label='Table A-2')

    add_para(doc, '**A.3 Overflow swale capacity check.** The committed swale section is 12-ft bottom width, 3H:1V side slopes, 2.5-ft depth, Manning n = 0.035 (dimensionless) for a riprap/vegetated lining, and a minimum longitudinal slope of 0.5 percent. The capacity is computed with Manning’s equation in U.S. customary units: Q = (1.486/n) × A × R^(2/3) × S^(1/2).', size=10)
    rows = [
        ('C.1', 'Bottom width b', '12.0 ft', 'Committed design'),
        ('C.2', 'Side slope z', '3H:1V (z = 3, dimensionless)', 'Committed design'),
        ('C.3', 'Depth y', '2.5 ft', 'Committed design (2.5-ft depth provides 0.6369431180236071 ft freeboard at 121.8176998633614 cfs)'),
        ('C.4', 'Flow area A', 'b y + z y² = 12.0 ft × 2.5 ft + 3 × (2.5 ft)² = 48.75 ft²', 'Computed'),
        ('C.5', 'Wetted perimeter P', 'b + 2 y √(1 + z²) = 12.0 ft + 2 × 2.5 ft × √(10) = 27.8113883008419 ft', 'Computed'),
        ('C.6', 'Hydraulic radius R', 'A ÷ P = 48.75 ft² ÷ 27.8113883008419 ft = 1.752879053453231 ft', 'Computed'),
        ('C.7', 'Manning coefficient n', '0.035 (dimensionless)', 'Riprap/vegetated lining'),
        ('C.8', 'Longitudinal slope S', '0.5 percent = 0.005 ft/ft', 'Committed design'),
        ('C.9', 'Capacity at S = 0.5 percent', '(1.486 ÷ 0.035) × 48.75 ft² × (1.752879053453231 ft)^(2/3) × (0.005)^0.5 = 212.7706342443014 cfs', 'Computed'),
        ('C.9a', 'Top width at 2.5-ft depth', 'b + 2 z y = 12.0 ft + 2 × 3 × 2.5 ft = 27.0 ft (z = 3, dimensionless)', 'Computed'),
        ('C.10', 'Capacity check vs 121.8176998633614 cfs', '212.7706342443014 cfs > 121.8176998633614 cfs (80.0-ft weir maximum at 0.70 ft, Cb = 2.6) — OK', 'Computed'),
        ('C.11', 'Normal depth at Q = 121.8176998633614 cfs', '1.863056881976393 ft', 'Computed (Manning solution)'),
        ('C.12', 'Velocity at Q = 121.8176998633614 cfs', '121.8176998633614 cfs ÷ (12.0 ft × 1.863056881976393 ft + 3 × (1.863056881976393 ft)²) = 3.717396775259914 fps', 'Computed'),
        ('C.13', 'Freeboard at Q = 121.8176998633614 cfs', '2.5 ft − 1.863056881976393 ft = 0.6369431180236071 ft = 7.643317416283285 in (≥ 0.5 ft = 6 in)', 'Computed'),
        ('C.13a', 'Freeboard at the older 2.0-ft depth', '2.0 ft − 1.863056881976393 ft = 0.1369431180236071 ft = 1.643317416283285 in — insufficient; the 2.5-ft depth is adopted', 'Computed'),
        ('C.14', 'Minimum slope for 121.8176998633614 cfs at 2.5-ft depth', '0.005 × (121.8176998633614 ÷ 212.7706342443014)² = 0.001638956465973703 ft/ft = 0.1638956465973703 percent', 'Computed'),
        ('C.15', 'Conclusion', 'The 12-ft × 2.5-ft swale passes 121.8176998633614 cfs at any slope of 0.1638956465973703 percent or steeper; at the committed 0.5 percent it passes 212.7706342443014 cfs, with 0.6369431180236071 ft (7.643317416283285 in) of freeboard at the design flow. The revised C-9 must show the actual profile and verify the slope.', 'Computed'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.55, 3.2, 1.3], font_size=7.1, caption='Overflow swale capacity check (12-ft bottom, 3H:1V, 2.5-ft depth)', label='Table A-3')

    add_para(doc, '**A.4 C-9 storage summary reconciliation.** The C-9 contour areas and elevations are used to recompute the average-end-area storage. The C-9 table column reproduces the rounded values printed on the C-9; the exact column shows the unrounded average-end-area result. The exact 6.401475 acre-feet at 2,857.91 ft meets the 6.4 acre-foot allocation with a 0.001475 acre-foot (64.2 cf, 0.023 percent) margin.', size=10)
    rows = [
        ('2,851.00', '29,450', '—', '0.000000', '0.00', 'Basin bottom'),
        ('2,852.00', '32,380', '0.709711', '0.709711', '0.71', ''),
        ('2,853.00', '35,420', '0.778237', '1.487948', '1.49', ''),
        ('2,854.00', '38,600', '0.849633', '2.337580', '2.34', ''),
        ('2,855.00', '41,910', '0.924128', '3.261708', '3.26', ''),
        ('2,856.00', '45,340', '1.001492', '4.263200', '4.26', ''),
        ('2,857.00', '48,900', '1.081726', '5.344927', '5.34', ''),
        ('2,857.91', '52,250', '1.056548', '6.401475', '6.40', '100-year WSEL; allocation 6.4 acre-feet'),
        ('2,858.50', '54,480', '0.722804', '7.124279', '7.12', 'Emergency spillway crest'),
        ('2,859.20', '57,180', '0.897176', '8.021455', '8.02', 'Top of berm (total storage; freeboard storage 1.619980 acre-feet)'),
    ]
    add_table(doc, ['Elevation (ft)', 'Contour area (sf)', 'Incremental (acre-feet)', 'Exact cumulative (acre-feet)', 'C-9 table cumulative (acre-feet)', 'Condition'], rows, widths=[0.75, 0.85, 0.95, 1.15, 1.15, 1.65], font_size=7.2, caption='C-9 storage summary reconciliation by the average-end-area method', label='Table A-4')

    add_para(doc, '**A.5 Outlet works reconciliation to MDS D-2.** The orifice is 12 in × 18 in = 1.5 ft² with its center at 2,851.50 ft and Cd = 0.6 (dimensionless). The second-stage weir is sized to pass the difference between the MDS D-2 total and the orifice at 2,857.91 ft and 2,858.50 ft, with Cw = 3.0 (dimensionless). The resulting crest and length are 2,857.13062603536 ft and 4.657706516946905 ft.', size=10)
    rows = [
        ('D.1', 'Orifice area', '12 in × 18 in = 1.0 ft × 1.5 ft = 1.5 ft²', 'C-9 Outlet Control Structure detail'),
        ('D.2', 'Orifice center elevation', '2,851.50 ft', 'C-9 Outlet Control Structure detail'),
        ('D.3', 'Orifice discharge coefficient Cd', '0.6 (dimensionless)', 'Standard sharp-edged orifice'),
        ('D.4', 'Orifice discharge at 2,855.00 ft', 'H = 3.50 ft; Q = 0.6 × 1.5 ft² × √(2 × 32.2 ft/s² × 3.50 ft) = 13.511994671402146 cfs', 'MDS D-2 lists 12.6 cfs — mismatch'),
        ('D.5', 'Orifice discharge at 2,857.00 ft', 'H = 5.50 ft; Q = 0.6 × 1.5 ft² × √(2 × 32.2 ft/s² × 5.50 ft) = 16.938181720597993 cfs', 'MDS D-2 lists 23.1 cfs (“Orifice + weir”) — mismatch'),
        ('D.6', 'Orifice discharge at 2,857.91 ft', 'H = 6.41 ft; Q = 0.6 × 1.5 ft² × √(2 × 32.2 ft/s² × 6.41 ft) = 18.28582073629729 cfs', 'Computed'),
        ('D.7', 'Orifice discharge at 2,858.50 ft', 'H = 7.00 ft; Q = 0.6 × 1.5 ft² × √(2 × 32.2 ft/s² × 7.00 ft) = 19.108846119009907 cfs', 'Computed'),
        ('D.8', 'Orifice discharge at 2,859.20 ft', 'H = 7.70 ft; Q = 0.6 × 1.5 ft² × √(2 × 32.2 ft/s² × 7.70 ft) = 20.04152688793945 cfs', 'Computed'),
        ('D.9', 'Required second-stage weir flow at 2,857.91 ft', '27.9 cfs − 18.28582073629729 cfs = 9.614179263702709 cfs', 'MDS D-2; computed'),
        ('D.10', 'Required second-stage weir flow at 2,858.50 ft', '41.5 cfs − 19.108846119009907 cfs = 22.391153880990093 cfs', 'MDS D-2; computed'),
        ('D.11', 'Second-stage weir crest and length', 'Crest = 2,857.13062603536 ft; length = 4.657706516946905 ft; Cw = 3.0 (dimensionless)', 'Computed'),
        ('D.12', 'Check at 2,857.91 ft', 'H_w = 0.7793739646382919 ft; Q_w = 3.0 × 4.657706516946905 ft × (0.7793739646382919 ft)^1.5 = 9.614179263702709 cfs; total = 18.28582073629729 + 9.614179263702709 = 27.9 cfs', 'Computed; matches MDS D-2'),
        ('D.13', 'Check at 2,858.50 ft', 'H_w = 1.369373964638292 ft; Q_w = 3.0 × 4.657706516946905 ft × (1.369373964638292 ft)^1.5 = 22.391153880990093 cfs; total = 19.108846119009907 + 22.391153880990093 = 41.5 cfs', 'Computed; matches MDS D-2'),
        ('D.14', 'Check at 2,859.20 ft', 'H_w = 2.069373964638292 ft; Q_w = 3.0 × 4.657706516946905 ft × (2.069373964638292 ft)^1.5 = 41.5960264800311 cfs; total outlet = 20.04152688793945 + 41.5960264800311 = 61.63755336797056 cfs', 'Computed'),
        ('D.15', 'Intermediate MDS D-2 stages', 'At 2,857.00 ft the second-stage weir is not active; the outlet passes only the orifice 16.938181720597993 cfs, not 23.1 cfs. At 2,855.00 ft the orifice passes 13.511994671402146 cfs, not 12.6 cfs.', 'Mismatch; a complete multi-stage outlet requires a resized low-flow orifice and additional weir stage(s). The complete outlet rating changes the storage-indication input and requires an MDS amendment.'),
    ]
    add_table(doc, ['Step', 'Item', 'Value and unit', 'Source / basis'], rows, widths=[0.45, 1.55, 3.2, 1.3], font_size=7.1, caption='Outlet works reconciliation to MDS D-2', label='Table A-5')

def attachment_b(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment B — Document Register and Authority Summary', level=1)
    add_para(doc, 'The governing records are identified in Table 2 and the documents read but not followed are identified in Table 3. This attachment is the one-line authority summary for the project file and for the G-4 response. It is not a substitute for the full records.', size=10)
    rows = [
        ('Phase 3 Improvement Plans C-1 through C-9', 'Issued for First Submittal 08/21/2026; Revision ▲ blank; IP-26-100288', 'Design as drawn; C-9 is the sheet under review.'),
        ('CC-PW First-Round Plan Check Comments', '10/09/2026; IP-26-100288 / FM-26-100290', 'Binding; G-4 governs.'),
        ('Master Drainage Study — Desert Sage Ranch (140 acres)', 'Revision 1, February 2022; accepted 02/28/2022', 'Governing drainage basis; Appendix C-2 (88.4 cfs) and Appendix D-2 (2,857.91 ft, 27.9 and 41.5 cfs).'),
        ('CCRFCD Master Drainage Study Acceptance Letter', '02/28/2022', 'Governing acceptance and amendment terms.'),
        ('TM-22-500041 Conditions of Approval', '03/14/2022 final', 'Governing entitlement conditions 2 and 3.'),
        ('Phase 3 Storm Drain HGL Workbook', '07/2026', 'Supporting only; not an approved record.'),
        ('Phase 3 Hydrology Worksheet', '07/2026', 'Supporting only; source of 88.4 cfs.'),
        ('Phase 3 Plan Set QA/QC Checklist', '08/18/2026; QC-05 Rev. 4', 'Internal only; not agency approval; presence checks, not adequacy checks.'),
        ('Final Map FM-26-100290 checkprint', '08/21/2026; not recorded', 'Parcel E 2.04 acres; no overflow swale or drainage easement.'),
        ('CC&Rs Common Area Exhibit', 'Recorded 12/23/2024; Instrument 20241223-0004422', 'HOA maintenance obligations; Exhibit B lists Parcel B, not Parcel E. Conditions of Approval Condition 20 requires a Phase 3 Supplemental Declaration (CC&R Section 3.3) and an updated Exhibit B with the Final Map.'),
        ('Phase 2 Comments and response matrix', '09/28/2022 and 12/14/2022; response 11/07/2022', 'Precedent only; Phase 2 G-4 is not the spillway comment.'),
        ('Detailed Team Review draft conditions', '02/17/2022; “DRAFT — NOT FINAL — DO NOT CITE”', 'Not followed; superseded by the 03/14/2022 Conditions of Approval.'),
        ('Preliminary detention calculation', '09/25/2026; “PRELIMINARY — internal working file”', 'Not followed; inconsistent with the accepted MDS; would trigger an amendment if adopted.'),
        ('Transmittal clearance log', 'Opened 08/21/2026', 'Internal log; “CLEARED” is not approval.'),
        ('Resubmittal tracker', 'Working document 10/31/2026', 'Internal schedule; G-4 “In progress”; Outstanding Item 8 is an action item.'),
        ('Phase 2 acceptance and as-builts', '03/17/2025 and 02/2025', 'Reference only; not a Phase 3 design basis.'),
        ('Meeting notes', '03/28/2023; 06/22/2026; weekly through 10/30/2026', 'Context only; the 06/22/2026 Pre-App note records the District statement that no fresh hydrology submittal is required if the plans match the accepted MDS volumes and outfall configuration.'),
    ]
    add_table(doc, ['Document', 'Governing revision / date', 'Authority / use'], rows, widths=[2.0, 2.1, 2.4], font_size=7.8, caption='One-line authority summary', label='Table B-1')

def attachment_c(doc):
    add_page_break(doc)
    add_heading(doc, 'Attachment C — Revised C-9 Markup Checklist and Pre-Transmittal Checks', level=1)
    add_heading(doc, 'C.1 Markup checklist', level=2)
    add_para(doc, 'The following checklist is the line-by-line basis for the revised C-9. Each item states the current text/value, the required revised text/value and the reason. The drainage lead should mark up the sheet directly from this list and cloud/triangle each change as Revision 1.', size=10, keep_with_next=True)
    rows = [
        ('C-9', 'Detail — Emergency Spillway', '“Weir crest elevation 2,858.50′ (0.71′ above 100-year water surface).”', '“Weir crest 2,858.50 ft; 0.59 ft above the 100-year WSEL 2,857.91 ft (dimension shown).”', '2,858.50 − 2,857.91 = 0.59 ft; 0.71 ft is wrong.'),
        ('C-9', 'Detail — Emergency Spillway', '“Weir length: 20′ (along berm).”', '“Weir length: 80.0 ft (along berm); weir width 6.0 ft (in direction of flow).”', 'Sizing: 20.0 ft passes 30.45442496584035 cfs at Cb = 2.6; 80.0 ft passes 121.8176998633614 cfs at 0.70 ft.'),
        ('C-9', 'Detail — Emergency Spillway', 'No design overflow stated.', 'Add: “Design overflow: 88.4 cfs (Phase 3 100-year 6-hour peak inflow, Master Drainage Study Revision 1, Appendix C-2).”', 'G-4 requires sizing; 88.4 cfs is the Phase 3 value.'),
        ('C-9', 'Detail — Emergency Spillway', 'No capacity stated.', 'Add: “Capacity at maximum head 0.70 ft, Cb = 2.6: Q = 2.6 × 80.0 × (0.70)^1.5 = 121.8176998633614 cfs > 88.4 cfs.”', 'G-4 requires a sizing calculation.'),
        ('C-9', 'Detail — Emergency Spillway', 'No design water surface stated.', 'Add: “At Q = 88.4 cfs, H = 0.5652743596640105 ft; WSEL = 2,859.065274359664 ft; 0.1347256403359895 ft (1.616707684031874 in) below top of berm 2,859.20 ft.”', 'Shows the design flow passes before overtopping.'),
        ('C-9', 'Detail — Emergency Spillway', '“Weir surface: 12″ × 18″ articulated concrete block over geotextile filter fabric.”', 'Retain and add thickness, anchorage and upstream/downstream cutoff details.', 'Constructability and erosion resistance.'),
        ('C-9', 'Detail — Emergency Spillway', '“Downstream apron: 15′ × 20′ grouted rip-rap, D50 = 12″, extending from weir toe to natural grade ... elevation 2,853.00′.”', '“Apron: 80 ft wide × 26 ft long; 24-in D50 grouted riprap, 36-in blanket thickness, over geotextile filter fabric; first 16.5 ft on 3H:1V exterior berm, remaining 9.5 ft flat at toe; toe embedded 2 ft below natural grade at elev. 2,853.00 ft; side slopes 2H:1V; see section and SD-402.”', 'Match the 80.0-ft weir and the 3H:1V exterior berm; provide a real detail; G-4 and C-6/SD-402.'),
        ('C-9', 'Detail — Emergency Spillway', 'No apron hydraulics or riprap stability stated.', 'Add: “Toe velocity 19.98199189270179 fps; y₁ = 0.07620467751506672 ft; Fr₁ = 12.756162051829185; y₂ = 1.3371531977128524 ft; jump length ≈ 9.226357064218682 ft < 9.5 ft flat apron length. USACE EM 1110-2-1601 D50_req = 22.54545454545455 in; specify 24-in D50, 36-in blanket.”', 'G-4 requires erosion-protection design and riprap stability.'),
        ('C-9', 'Detail — Emergency Spillway', '“Design overflow discharge ... flow spreads to downstream open swale in Common-Area Parcel ‘E’ and exits at Windmill Ln. gutter line.”', 'Retain the destination and add: “Overflow swale shown on C-6/C-9: 12-ft bottom, 3H:1V side slopes, 2.5-ft depth, capacity 212.7706342443014 cfs at 0.5 percent, normal depth 1.863056881976393 ft and freeboard 0.6369431180236071 ft (7.643317416283285 in) at 121.8176998633614 cfs; 40-ft riprap-lined apron-to-swale transition; discharge to the Windmill Lane gutter line at the approved outlet; drainage easement/outlet agreement as required.”', 'G-4 and Condition 3; the current note does not define or size the path.'),
        ('C-9', 'Detail — Emergency Spillway', 'No record note on amendment.', 'Add: “Spillway crest and top of berm unchanged from the accepted Master Drainage Study; 100-year WSEL 2,857.91 ft and 6.4 acre-foot allocation unchanged. A Master Drainage Study amendment is required for the C-9 outlet works (complete multi-stage outlet rating and 100-year 24-hour reroute).”', 'Confirms the amendment-required basis for RFCD.'),
        ('C-9', 'Section A-A′', 'Top of berm 2,859.20′ and 100-year WSEL 2,857.91′ shown as elevations, no dimension.', 'Add dimension: “1.29 ft freeboard (2,859.20 − 2,857.91).”', 'G-4 requires freeboard dimensioning.'),
        ('C-9', 'Section B-B', 'No freeboard dimension; QA/QC calls it an outlet swale section.', 'Add dimension: “1.29 ft freeboard.” Label it “Transverse basin section.” Add a separate outlet swale section.', 'G-4; corrects the QA/QC mislabel.'),
        ('C-9', 'Basin Notes', '“0.60′ above the 100-year water surface.”', '“0.59 ft above the 100-year water surface.”', '2,858.50 − 2,857.91 = 0.59 ft.'),
        ('C-9', 'Basin Notes', '“Freeboard ... is 1.29′, meeting the CCRFCD minimum freeboard requirement of 1.0 foot.”', 'Retain and add: “The 1.29-ft dimension is shown on Section A-A′ and Detail 4/C-9. The spillway pass-check residual at 88.4 cfs is 1.616707684031874 in.”', 'G-4 requires dimensioning; the pass-check residual is separate.'),
        ('C-9', 'Basin Notes', 'No spillway capacity stated.', 'Add: “Emergency spillway 80.0-ft broad-crested weir; at Cb = 2.6, capacity 121.8176998633614 cfs at 0.70 ft head; design overflow 88.4 cfs.”', 'G-4 sizing.'),
        ('C-9', 'Basin Notes', 'Overflow note is one line in the detail only.', 'Add: “Overflow path: east berm → apron toe 2,853.00 ft → Parcel ‘E’ overflow swale → Windmill Lane gutter line; not connected to the shared 30-in RCP outfall.”', 'G-4; answers the overflow-path question.'),
        ('C-9', 'Basin Notes', 'No amendment statement (current sheet).', 'Add: “A Master Drainage Study amendment is required for the C-9 outlet works (complete multi-stage outlet rating and 100-year 24-hour reroute); the 6.4 acre-foot allocation, 40.0-acre / 42 percent tributary basis and 78 cfs cap are unchanged.”', 'RFCD amendment basis.'),
        ('C-9', 'Storage Summary Table', '7.12 acre-feet labeled “(freeboard reserve).”', '“7.12 acre-feet (emergency storage to spillway crest).” Add: “Emergency storage to crest = 7.124279 − 6.401475 = 0.722804 acre-feet. Freeboard storage to top of berm = 8.021455 − 6.401475 = 1.619980 acre-feet (table 8.02 − 6.40 = 1.62 acre-feet).”', 'Terminology correction.'),
        ('C-9', 'Outlet Control Structure Detail', '“4′ wide × 4′ tall”; wall top 2,859.20′; footing 2,850.00′. Only the 12-in × 18-in orifice is shown.', '“4 ft wide × 9.20 ft tall” (2,859.20 − 2,850.00 = 9.20 ft); widen the headwall to the width required by the complete multi-stage outlet. Design the complete multi-stage outlet (resized low-flow orifice and additional weir stage(s)) to reproduce every MDS D-2 point, including 4.9 cfs at 2,853.00 ft, 12.6 cfs at 2,855.00 ft, 23.1 cfs at 2,857.00 ft, 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft. An MDS amendment is required for the complete outlet rating and 100-year 24-hour reroute.', 'Internal consistency and the MDS D-2 reconciliation.'),
        ('C-9', 'Detail numbering', '“Detail — Emergency Spillway (Weir)”; “Detail — Outlet Control Structure and Orifice Plate.”', 'Label “Detail 4/C-9 — Emergency Spillway (Weir)” and “Detail 3/C-9 — Outlet Control Structure and Complete Multi-Stage Outlet.”', 'Matches QA/QC Checklist items 26 and 27.'),
        ('C-6', 'Plan callout', '“20′ wide broad-crested weir.”', '“80.0-ft-long broad-crested weir; crest 2,858.50 ft; see Detail 4/C-9.”', 'Cross-sheet consistency.'),
        ('CC&Rs / Final Map', 'Recorded CC&Rs and Exhibit B list Parcel B; no Phase 3 Supplemental Declaration or Parcel E maintenance exhibit is recorded.', 'Record a Phase 3 Supplemental Declaration under CC&R Section 3.3 and an updated Exhibit B (Parcel E) with FM-26-100290 per Conditions of Approval Condition 20; include the spillway, outlet works and overflow swale in the HOA maintenance obligation.', 'Condition 20 requires the CC&Rs and common-area maintenance exhibit to be recorded with the Final Map for the applicable phase.'),
        ('C-6/C-9 plan and section', 'No dimensioned layout of the 80.0-ft weir, 15-ft access ramp, 12-ft gate, 80-ft × 26-ft apron, 40-ft transition, 27-ft-top-width swale, Parcel E boundary, Line B corridor or 30-in RCP.', 'Provide a dimensioned plan and section with at least 10 ft clear between the weir and the ramp/gate, 5 ft from the apron/transition to the Parcel E boundary, and 5 ft horizontal / 2 ft vertical clearance at the Line B corridor and 30-in RCP crossing.', 'Physical fit and clash check required by Section 9.5.'),
        ('QA/QC Checklist', 'Items 27 and 29', 'Presence-only check; Section B-B mislabeled as outlet swale.', 'Require freeboard dimension, capacity calculation, spillway section, 3H:1V apron section, riprap stability, outlet-works reconciliation and actual overflow swale section; add RFCD criteria check.', 'Internal correction; not transmitted.'),
        ('HGL Workbook', 'Inputs tab, Sensitivity note', '“2,858.50 ft ... highest water surface the basin can physically hold.”', '“2,859.20 ft top of berm is the highest water surface the basin can physically hold; the emergency spillway crest is 2,858.50 ft.” Rerun the sensitivity at 2,859.20 ft if relied on.', 'Correct physical limit.'),
    ]
    add_table(doc, ['Sheet', 'Location', 'Current text/value', 'Required revised text/value', 'Reason / source'], rows, widths=[0.6, 1.0, 1.55, 2.3, 1.05], font_size=6.9, caption='Revised C-9 markup checklist', label='Table C-1', cant_split=False)

    add_heading(doc, 'C.2 Pre-transmittal checks', level=2)
    add_para(doc, 'Before the revised C-9 is transmitted, the drainage lead should confirm each of the following in writing:', size=10, keep_with_next=True)
    rows = [
        ('1', 'Revised C-9 is checked by the Engineer of Record and issued with a Revision 1 triangle and revision cloud.', 'C-9 title block; QA/QC sign-off.'),
        ('2', 'The C-6 spillway callout matches the revised C-9: 80.0-ft length, crest 2,858.50 ft, top of berm 2,859.20 ft.', 'C-6 and C-9.'),
        ('3', 'The overflow swale plan and section are on C-6/C-9, and the outlet to Windmill Lane is accepted by Clark County.', 'C-6; C-9; County correspondence.'),
        ('4', 'The Final Map or a separate instrument provides the drainage easement or outlet agreement for the overflow path.', 'FM-26-100290; recorded instrument.'),
        ('5', 'The MDS amendment is submitted to RFCD and re-accepted, including the complete multi-stage outlet rating and the 100-year 24-hour storage-indication reroute.', 'MDS amendment package; RFCD re-acceptance letter.'),
        ('6', 'The September 25, 2026 preliminary detention calculation is not included in the resubmittal package.', 'Transmittal package.'),
        ('7', 'The revised C-9 states the exact 6.401475 acre-foot provided value and the 0.59-ft / 1.29-ft / 0.70-ft dimensions with units, plus the 1.616707684031874-in pass-check residual.', 'C-9 Storage Summary Table and Basin Notes.'),
        ('8', 'The complete multi-stage outlet is shown on Detail 3/C-9 and reproduces every MDS D-2 point: 4.9 cfs at 2,853.00 ft, 12.6 cfs at 2,855.00 ft, 23.1 cfs at 2,857.00 ft, 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft.', 'C-9 Outlet Control Structure detail; Table A-5; MDS D-2.'),
        ('9', 'The QA/QC Checklist items 27 and 29 are updated and initialed before the revised sheet is released.', 'QA/QC Checklist.'),
        ('10', 'The Phase 3 CC&R Supplemental Declaration and updated Exhibit B (Parcel E) are recorded with FM-26-100290 per Condition 20.', 'Conditions of Approval Condition 20; recorded instrument.'),
        ('11', 'The dimensioned plan and section show the weir/ramp/gate, apron, transition, swale, Parcel E boundary, Line B corridor and 30-in RCP with the required clearances.', 'C-6/C-9 plan and section.'),
    ]
    add_table(doc, ['#', 'Check', 'Evidence'], rows, widths=[0.35, 4.55, 1.6], font_size=7.3, caption='Pre-transmittal checks', label='Table C-2')

def closing(doc):
    add_para(doc, '— End of Memorandum —', size=7.5, italic=True, color=GREY, align='center', space_after=0)
