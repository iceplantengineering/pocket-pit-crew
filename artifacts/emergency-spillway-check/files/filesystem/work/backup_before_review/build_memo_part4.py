# -*- coding: utf-8 -*-
from memo_lib import *

def section7(doc):
    add_page_break(doc)
    add_heading(doc, '7. Where the Overflow Ends Up Once It Leaves the Berm', level=1)
    add_heading(doc, '7.1 The path stated on C-9', level=2)
    add_para(doc, 'The emergency spillway is on the east berm of the Phase 3 detention basin in Common-Area Parcel “E” (C-6). The current C-9 describes the path in a single note under the “Design overflow discharge” heading:', size=10.0)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.right_indent = Inches(0.35)
    r = p.add_run('“Design overflow discharge (routing check under storm exceeding 100-year, 24-hour input): flow spreads to downstream open swale in Common-Area Parcel ‘E’ and exits at Windmill Ln. gutter line.”')
    r.italic = True
    r.font.size = Pt(10)
    add_para(doc, 'Source: C-9, Detail — Emergency Spillway (Weir), last callout.', size=9, color=GREY)

    add_heading(doc, '7.2 What the record shows, step by step', level=2)
    add_para(doc, 'Tracing the path against the record:', size=10.0, keep_with_next=True)
    add_number(doc, '**The overflow crests the broad-crested weir at 2,858.50 ft NAVD 88** and crosses the 6.0-ft-wide crest in the direction of flow (C-9 Detail — Emergency Spillway).')
    add_number(doc, '**It drops to the downstream apron.** C-9 gives the apron as “15′ × 20′ grouted rip-rap, D50 = 12″, extending from weir toe to natural grade beyond the berm at elevation 2,853.00′.” The apron toe is therefore at **2,853.00 ft NAVD 88**. The details missing from this callout are described in Section 5.4.')
    add_number(doc, '**Beyond the apron, the C-9 note says the flow “spreads to downstream open swale in Common-Area Parcel ‘E’ and exits at Windmill Ln. gutter line.”** That is the only statement of the downstream path on the record. There is no plan, section, alignment, stationing, width, depth, slope, lining, capacity, or easement for the swale on C-9.')
    add_number(doc, '**C-6 shows the basin and the spillway but no overflow swale.** C-6 identifies the basin footprint (approximately 293 ft × 195 ft at top of berm; surface area about 1.31 acres), the east-berm spillway at crest 2,858.50 ft, and “rip-rap protection to grade below.” It does not show a swale leaving the basin, a flow arrow to Windmill Lane, or a drainage easement. Its note requires riprap at the emergency spillway discharge point per Clark County Standard Drawing SD-402, but SD-402 is an erosion-protection standard, not an overflow-swale design.')
    add_number(doc, '**The Final Map FM-26-100290 shows Parcel E as 2.04 acres, HOA-maintained, but does not show an overflow swale or a drainage easement for the overflow path.** Sheet 4 lists the common-area parcels: Parcel “D” (HOA park) 1.85 acres, Parcel “E” (detention facility) 2.04 acres, both maintained by the Desert Sage Ranch Community Association. The only drainage easement shown on the Final Map is a **15-ft drainage easement on the west line of Parcel “D”** (the park), which is unrelated to the basin overflow. The Line B storm drain corridor is shown as a pipe corridor to the basin inflow, not as an open-channel overflow path.')
    add_number(doc, '**The CC&Rs establish HOA ownership/maintenance of Common Area Improvements but do not schedule Parcel E.** Article V and Section 5.1(e) make the Association responsible for all Common Area and all Improvements located thereon, including “all other Improvements installed within the Common Area from time to time.” That is broad enough to cover a Parcel E spillway and overflow swale once Parcel E is created by the Phase 3 final map. However, Exhibit B’s schedule currently lists **Parcel “B”** as the “Detention Facility” with “Basin structure, outlet control, spillway, access ramp and maintenance path.” It does not list Parcel “E.” The maintenance obligation should be made unambiguous by adding Parcel E to Exhibit B (or recording a supplemental exhibit) at Phase 3 recordation. The CC&Rs apply automatically to the Phase 3 final map parcels under Section 3.2(c), so no new declaration is required; the exhibit schedule is the gap.')
    add_number(doc, '**Condition 3 requires drainage easements shown on the tentative map to be granted by the recorded final map.** The tentative map exhibit shows Parcel E as the detention parcel but does not show an overflow swale or a drainage easement from Parcel E to Windmill Lane. No such easement is granted by the Final Map. If the overflow swale leaves Parcel E — for example, to cross a lot or the Line B corridor — an easement or other legal outlet right is required and is not on the record.')
    add_number(doc, '**The shared 30-in RCP outfall at the southwest corner is a separate system.** C-9 shows a 30-in RCP from the outlet control structure to the existing shared outfall stub at the southwest corner of the parent parcel (invert at basin outlet 2,851.00 ft; invert at existing stub 2,850.75 ft; slope 0.25 percent). That outfall conveys the basin’s principal outlet discharge to the downstream CCRFCD regional facility under the 78 cfs cap (MDS Section 5). The emergency spillway is on the opposite (east) berm and does not connect to that 30-in outfall. The spillway overflow and the 30-in outfall are two separate discharge paths.')

    add_heading(doc, '7.3 Determination: the overflow path is not defined, sized or legally established', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**Once the overflow leaves the east berm and the apron toe at 2,853.00 ft, the only defined endpoint on the record is the Windmill Lane gutter line. The path from the apron toe to that gutter line is not defined, sized, or legally established.** The overflow enters Parcel E, but the record does not show how it crosses Parcel E, whether it stays in Parcel E, or how it reaches Windmill Lane. It is not connected to the shared 30-in RCP outfall. The revised C-9 must define the path before G-4 can be closed.', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

    add_heading(doc, '7.4 Sizing check for the overflow swale the revised C-9 must show', level=2)
    add_para(doc, 'The revised C-9 should show a continuous overflow swale from the apron toe to the Windmill Lane gutter line. A practical section that fits the Parcel E area and the design flow is: **12-ft bottom width, 3H:1V side slopes, 2.0-ft depth, riprap/vegetated lining with Manning n = 0.035 (dimensionless), and a minimum longitudinal slope of 0.5 percent.** At those values the swale capacity is:', size=10.0, keep_with_next=True)
    add_bullet(doc, 'Flow area A = b y + z y² = 12 ft × 2.0 ft + 3 × (2.0 ft)² = **36.0 ft²**.')
    add_bullet(doc, 'Wetted perimeter P = b + 2 y √(1 + z²) = 12 ft + 2 × 2.0 ft × √(1 + 3²) = **24.64911064067352 ft**.')
    add_bullet(doc, 'Hydraulic radius R = A ÷ P = 36.0 ft² ÷ 24.64911064067352 ft = **1.460498941515414 ft**.')
    add_bullet(doc, 'Top width = b + 2 z y = 12 ft + 2 × 3 × 2.0 ft = **24.0 ft** (dimensionless z = 3).')
    add_bullet(doc, 'Manning capacity at S = 0.5 percent (0.005 ft/ft): Q = (1.486 ÷ 0.035) × 36.0 ft² × (1.460498941515414 ft)^(2/3) × (0.005)^0.5 = **139.1251884835393 cfs**.')
    add_bullet(doc, 'The capacity of **139.1251884835393 cfs** exceeds both the **88.4 cfs** design overflow and the 60.0-ft weir maximum discharge at the top of berm (**105.41916334329352 cfs**), so the swale can pass the full spillway discharge without overtopping its banks. At Q = 88.4 cfs, the normal depth is **1.5665409457089967 ft**, the velocity is **3.3791218419719735 fps**, and the freeboard is **2.0 ft − 1.5665409457089967 ft = 0.4334590542910033 ft**.')
    add_bullet(doc, 'The minimum slope at which the 12-ft × 2.0-ft swale passes 88.4 cfs is **0.002018659188545913 ft/ft (0.20186591885459132 percent)**. If the actual profile from the apron toe to the Windmill Lane gutter is flatter than that, the swale must be widened, deepened, or lined more smoothly. The revised C-9 must show the actual profile and demonstrate the capacity; a note that says “open swale” is not enough.')
    add_para(doc, 'The swale sizing is a design recommendation for the revised C-9; the drainage lead must verify the actual Windmill Lane gutter elevation, the available right-of-way or easement width, and the receiving storm drain inlet capacity. The point for G-4 is that the path and capacity must be shown, not assumed.', size=10)

    add_heading(doc, '7.5 Answer to Question 5', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**The overflow leaves the east berm over the 2,858.50-ft weir, drops across the apron to natural grade at 2,853.00 ft, and is intended to follow an open swale in Common-Area Parcel “E” to the Windmill Lane gutter line.** The current record does not define, size, or legally establish that swale or its outlet. The overflow is not connected to the shared 30-in RCP outfall. Until the revised C-9 shows a continuous path with a plan, section, capacity, lining, and drainage easement/outlet agreement — and Clark County accepts the discharge to the Windmill Lane right-of-way — the overflow disposition is incomplete and G-4 cannot be closed.', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)


def section8(doc):
    add_page_break(doc)
    add_heading(doc, '8. Master Drainage Study Amendment Determination', level=1)
    add_heading(doc, '8.1 The rule', level=2)
    add_para(doc, 'The FCD Letter dated February 28, 2022 states that changes to the accepted detention allocations, outfall allowance, or tributary area assumptions require a formal amendment and district re-review prior to construction plan approval. It expressly includes “any proposed revision of phase tributary area, impervious cover assumption, hydrologic methodology, storage-indication input, phase boundary, detention basin location, or shared outfall discharge cap.” It adds that phase-level improvement plans that propose to depart from the accepted allocations or allowance “shall be preceded by an accepted amendment; no phase-level plan set will be approved by CCRFCD on the basis of a departure that has not been separately submitted to and accepted by the District.”', size=10.0)
    add_para(doc, 'MDS Sections 4.4 and 7.3 impose the same requirement for changes to the Table 4-1 allocations, the Section 5 outfall allowance, or the Sections 3 and 6 tributary breakdown and phase boundaries. Condition 2 of the Conditions of Approval repeats the requirement: any proposed deviation from district-accepted parameters shall be resubmitted for district re-review prior to improvement plan approval.', size=10.0)

    add_heading(doc, '8.2 Application to the G-4 revisions', level=2)
    add_para(doc, 'The G-4 revisions specified in this memorandum make only the following changes:', size=10.0, keep_with_next=True)
    add_bullet(doc, 'The emergency spillway weir length above the 100-year water surface changes from **20.0 ft to 60.0 ft**.')
    add_bullet(doc, 'The spillway detail, apron and overflow swale are added or clarified.')
    add_bullet(doc, 'The C-9 freeboard, crest-offset and capacity dimensions/notes are corrected and added.')
    add_para(doc, 'They do **not** change any of the following accepted parameters:', size=10.0, keep_with_next=True)
    add_bullet(doc, '**100-year water surface:** 2,857.91 ft NAVD 88 (MDS Appendix D-2; C-9 Section A-A′ and Basin Notes; HGL Workbook).')
    add_bullet(doc, '**Phase 3 detention allocation:** 6.4 acre-feet (MDS Table 4-1; FCD Letter; C-9 Storage Summary Table reports 6.40 acre-feet at 2,857.91 ft; exact average-end-area value 6.401475 acre-feet, which is 0.001475 acre-feet (64.2 cf, 0.023 percent) above the allocation—the allocation is met).')
    add_bullet(doc, '**Phase 3 tributary area and impervious cover:** 40.0 acres gross parcel and 42 percent impervious (MDS Table 4-1 and Appendix B; C-1 General Note 4; Hydrology Worksheet).')
    add_bullet(doc, '**Basin location:** Common-Area Parcel “E” (C-6; Final Map FM-26-100290, Sheet 4).')
    add_bullet(doc, '**Basin bottom and top of berm:** 2,851.00 ft and 2,859.20 ft NAVD 88 (C-6; C-9 Section A-A′ and Basin Notes; MDS Appendix D-2).')
    add_bullet(doc, '**Emergency spillway crest:** 2,858.50 ft NAVD 88 (C-6; C-9; MDS Appendix D-2).')
    add_bullet(doc, '**Shared outfall cap:** Q100 ≤ 78 cfs at the shared outfall for the full 140-acre site (MDS Section 5.2; FCD Letter; C-1 General Note 5).')
    add_bullet(doc, '**30-in RCP basin outlet configuration:** 30-in RCP from the outlet control structure to the existing shared outfall stub, invert 2,851.00 ft at the basin and 2,850.75 ft at the stub, slope 0.25 percent (C-9 Section A-A′ and Outlet Control Structure detail).')

    add_heading(doc, '8.3 Why the weir-length change does not change the accepted 100-year result', level=2)
    add_para(doc, 'The accepted 100-year, 24-hour storage-indication routing terminates at 2,857.91 ft, which is **0.59 ft below the emergency spillway crest at 2,858.50 ft**. The emergency spillway is therefore not active during the 100-year storm; it is an above-100-year safety feature. The spillway crest elevation, the top of berm, the basin contours and the 100-year water surface are unchanged. Lengthening the weir from 20.0 ft to 60.0 ft changes only the stage-discharge relationship above 2,858.50 ft, which is above the accepted 100-year operating range. It does not change the 6.4 acre-foot allocation, the 78 cfs outfall cap, the tributary area, the impervious assumption, the hydrologic methodology, the phase boundary, or the basin location.', size=10.0)
    add_para(doc, 'The MDS Appendix D-1 reports the Phase 3 100-year 24-hour peak outflow as 27.9 cfs at the 100-year water surface 2,857.91 ft, far below the 88.4 cfs 6-hour peak inflow. Using 88.4 cfs for the spillway is therefore conservative for the 24-hour event. Flow balance check: the MDS Appendix C-2 phase sums are 92.7 + 114.3 + 96.8 = 303.8 cfs (arithmetic) and 86.1 + 106.4 + 88.4 = 280.9 cfs (routed); the MDS Appendix D-1 phase peak outflows are 21.4 + 28.7 + 27.9 = 78.0 cfs, matching the 78 cfs shared outfall cap. The Phase 3 routed peak of 88.4 cfs is the value carried into the spillway design. The accepted MDS does not tabulate an emergency spillway length or a spillway capacity. It identifies the crest elevation (2,858.50 ft) and the principal-outlet discharge at that stage (41.5 cfs, Appendix D-2). The weir length is a detail design parameter, not an accepted MDS parameter. Changing it is not a change to an accepted allocation or allowance.', size=10.0)

    add_heading(doc, '8.4 No-change reconciliation for RFCD', level=2)
    add_para(doc, 'Table 9 is the no-change reconciliation that should accompany the resubmittal. It shows, parameter by parameter, that the G-4 revision stays on the accepted basis. It also supports Outstanding Item 8 in the October 31, 2026 Resubmittal Tracker (“RFCD confirmation of no changes to accepted Phase 3 detention allocation”).', size=10.0, keep_with_next=True)
    rows = [
        ('Phase 3 tributary area (acres)', '40.0 acres', '40.0 acres gross parcel; 42.05 acres storm drain sub-basin total includes 2.05 acres adjacent half-width ROW, not a boundary change.', 'MDS Table 4-1; C-1 General Note 4; Hydrology Worksheet note.'),
        ('Phase 3 impervious cover (percent)', '42 percent', '42 percent', 'MDS Table 4-1 and Appendix B; C-1 General Note 4.'),
        ('100-year 6-hour rainfall (in)', '2.38 in', '2.38 in', 'MDS Section 3.1; C-1 General Note 3.'),
        ('100-year 24-hour rainfall (in)', '3.18 in', '3.18 in', 'MDS Section 3.1; C-1 General Note 3.'),
        ('Phase 3 detention allocation (acre-feet)', '6.4 acre-feet', '6.4 acre-feet required; 6.401475 acre-feet provided at 2,857.91 ft (C-9 table reports 6.40 acre-feet).', 'MDS Table 4-1; FCD Letter; C-9 Storage Summary Table.'),
        ('100-year water surface (ft NAVD 88)', '2,857.91 ft', '2,857.91 ft', 'MDS Appendix D-2; C-9; HGL Workbook.'),
        ('Emergency spillway crest (ft NAVD 88)', '2,858.50 ft', '2,858.50 ft', 'MDS Appendix D-2; C-6; C-9.'),
        ('Top of berm (ft NAVD 88)', '2,859.20 ft', '2,859.20 ft', 'MDS Appendix D-2; C-6; C-9.'),
        ('Basin bottom (ft NAVD 88)', '2,851.00 ft', '2,851.00 ft', 'C-6; C-9.'),
        ('Basin location', 'Common-Area Parcel “E”', 'Common-Area Parcel “E”', 'C-6; Final Map FM-26-100290, Sheet 4.'),
        ('Shared outfall cap (cfs)', 'Q100 ≤ 78 cfs', 'Q100 ≤ 78 cfs; no phase-specific outfall discharge is computed.', 'MDS Section 5.2; FCD Letter; C-1 General Note 5.'),
        ('30-in RCP basin outlet', '30-in RCP to shared outfall stub', '30-in RCP, invert 2,851.00 ft at basin, 2,850.75 ft at stub, 0.25 percent slope', 'C-9 Section A-A′ and Outlet Control Structure detail.'),
        ('Emergency spillway weir length (ft)', 'Not tabulated in the MDS (detail parameter)', '20.0 ft as drawn; 60.0 ft adopted for the G-4 revision; above the 100-year water surface', 'C-6; C-9; this memorandum.'),
        ('Design overflow (cfs)', 'Not tabulated in the MDS as a spillway design flow', '88.4 cfs, the Phase 3 100-year 6-hour peak inflow', 'MDS Appendix C-2; Hydrology Worksheet.'),
    ]
    add_table(doc, ['Parameter', 'Accepted MDS / FCD basis', 'G-4 revision', 'Record'], rows, widths=[1.4, 1.55, 2.1, 1.45], font_size=7.5, caption='No-change reconciliation for the G-4 revision')

    add_heading(doc, '8.5 Determination', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**No amendment to the accepted Master Drainage Study is required for the G-4 spillway revisions specified in this memorandum.** The revisions keep the 100-year water surface at 2,857.91 ft, the Phase 3 allocation at 6.4 acre-feet, the 40.0-acre / 42 percent tributary basis, the basin location and top of berm, and the 78 cfs shared outfall cap. The only change is the emergency spillway weir length above the 100-year water surface (20.0 ft to 60.0 ft), which is a detail design parameter not tabulated in the accepted MDS. The resubmittal should include the no-change reconciliation in Table 9 and should obtain RFCD’s written confirmation of no change before the November 30, 2026 resubmittal target.', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

    add_heading(doc, '8.6 What would trigger an amendment', level=2)
    add_para(doc, 'An amendment would be required if the final design changed any accepted parameter, including:', size=10.0, keep_with_next=True)
    for b in [
        'lowering the spillway crest below 2,857.91 ft, or otherwise causing the emergency spillway to operate during the 100-year storm;',
        'changing the top of berm (2,859.20 ft), the basin contours, or the 100-year water surface (2,857.91 ft);',
        'changing the Phase 3 tributary area (40.0 acres) or impervious cover (42 percent);',
        'changing the detention allocation (6.4 acre-feet) or the shared outfall cap (78 cfs);',
        'changing the hydrologic methodology or the storage-indication input;',
        'moving the basin out of Parcel E or changing the phase boundary; or',
        'adopting the September 25, 2026 preliminary detention calculation (65 percent impervious, 2.42 in, 66.5-acre composite, 8.1 acre-feet, 6.0 cfs phase-specific release).',
    ]:
        add_bullet(doc, b)
    add_para(doc, 'None of those changes is proposed in this memorandum. The 60.0-ft weir fits within the 195-ft east berm shown on C-6, so no basin geometry change is needed. If the final design cannot fit the 60.0-ft weir within the east berm, or if it requires any of the changes above, the drainage lead must stop and return to the Engineer of Record and the District before proceeding, because an amendment would then be required.', size=10.0)

    add_heading(doc, '8.7 The September 25, 2026 preliminary detention calculation is not adopted', level=2)
    add_para(doc, 'The DSR_Ph3_Detention_Calc_prelim.xlsx workbook dated September 25, 2026 is marked “PRELIMINARY — internal working file.” It is not a submittal and it is not adopted. Table 10 records the differences from the accepted MDS and the reason each matters.', size=10.0, keep_with_next=True)
    rows = [
        ('Impervious cover', '42 percent', '65 percent', 'Changes the accepted impervious-cover assumption; amendment trigger.'),
        ('100-year 6-hour rainfall', '2.38 in', '2.42 in', 'Changes the hydrologic input; amendment trigger.'),
        ('Tributary area', '40.0 acres Phase 3 gross parcel', '66.5-acre composite (40.0 acres onsite + 26.5 acres offsite)', 'Changes the phase tributary area; amendment trigger. The MDS assigns the offsite tributary (approximately 38 acres) to Phase 1, not Phase 3 (MDS Section 2.3). The preliminary 26.5-acre offsite figure does not match the MDS 38-acre offsite figure either.'),
        ('Detention storage', '6.4 acre-feet', '8.1 acre-feet', 'Changes the storage-indication result and the allocation; amendment trigger.'),
        ('Release rate', 'Shared outfall cap Q100 ≤ 78 cfs for the full 140-acre site; no phase-specific discharge', '6.0 cfs phase-specific release (Phase 3 share of the composite downstream storm drain capacity)', 'Contrary to MDS Section 5.3 and the FCD Letter (“phase-level improvement plan sets shall not compute or reserve a phase-specific outfall discharge”). Amendment trigger.'),
        ('Basin geometry', '2,851.00 ft bottom to 2,859.20 ft top of berm; 6.401475 acre-feet at 2,857.91 ft', '2-acre footprint, 4.05 ft average depth to design water surface, 1 ft freeboard, 5.05 ft total depth, 8.1 acre-feet', 'Inconsistent with C-9 and the accepted MDS stage-storage table. Not adopted.'),
        ('Status', 'Accepted by CCRFCD 02/28/2022', '“PRELIMINARY — internal working file,” dated 09/25/2026', 'Not a design basis. Do not transmit to the County or CCRFCD as the G-4 basis.'),
    ]
    add_table(doc, ['Parameter', 'Accepted MDS basis', 'Preliminary detention calculation', 'Effect if adopted'], rows, widths=[1.15, 1.55, 1.75, 2.05], font_size=7.5, caption='Preliminary detention calculation versus the accepted MDS')
    add_para(doc, 'The preliminary calculation’s 32.1 cfs “peak inflow rate” is a 100-year 24-hour routed composite, not the 100-year 6-hour peak. It is not comparable to the 88.4 cfs 6-hour peak inflow used for the spillway design. That is another reason the preliminary workbook cannot be substituted for the accepted MDS in the G-4 response.', size=10)

    add_heading(doc, '8.8 The 42.05-acre storm drain sub-basin total', level=2)
    add_para(doc, 'The Phase 3 Hydrology Worksheet includes a note that resolves an apparent discrepancy a reviewer may see on C-4 through C-7: the SB-1 through SB-12 sub-basin areas sum to approximately 42.05 acres, while the Phase 3 gross parcel area is 40.0 acres. The worksheet states that the 2.05-acre difference is adjacent half-width right-of-way included in the tributary areas per CCRFCD methodology, and is not a boundary discrepancy. The accepted MDS Table 4-1 tributary area is 40.0 acres for Phase 3; the storm drain sub-basin total is 42.05 acres including that half-width right-of-way. The two values are consistent when the basis is stated. The revised C-9 and the G-4 response should include a one-line reconciliation so the 42.05-acre figure is not mistaken for a change to the accepted 40.0-acre allocation. No amendment is required for this reconciliation.', size=10.0)

    add_heading(doc, '8.9 Answer to Question 3', level=2)
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.25)
    add_runs(p, '**No. The G-4 revisions specified in this memorandum do not trigger an amendment to the accepted Master Drainage Study.** They keep the accepted 100-year water surface (2,857.91 ft), the Phase 3 allocation (6.4 acre-feet), the 40.0-acre / 42 percent tributary basis, the basin location and top of berm, and the 78 cfs shared outfall cap. The only change is the emergency spillway weir length above the 100-year water surface, a detail parameter not tabulated in the accepted MDS. The September 25, 2026 preliminary detention calculation is not adopted; if it were adopted, it would change the impervious cover, rainfall, tributary area, storage and release rate, and would trigger an amendment under the FCD Letter and MDS Sections 4.4 and 7.3.', size=10.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
