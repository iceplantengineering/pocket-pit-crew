# -*- coding: utf-8 -*-
from memo_lib import *

def section2(doc):
    add_heading(doc, '2. Authority: Governing Records, Revisions and Order of Precedence', level=1)
    add_heading(doc, '2.1 Governing records', level=2)
    add_para(doc, 'Table 2 identifies each record used in this memorandum, the revision and date that govern, and the use made of the record. The governing revision is the one stated inside the document, not a guess from the file name. Where a document contains more than one date (cover date, issue date, acceptance date), the date that fixes the technical content is identified.', size=10.0, keep_with_next=True)
    rows = [
        ('CC-PW First-Round Plan Check Comments (the “G-4 Letter”)',
         'Clark County Public Works, Development Review; letter dated October 9, 2026; IP-26-100288 / FM-26-100290; Dale Yeoman, PE, Civil Plans Examiner.',
         'Current binding review requirements. General Comment G-4 is the governing comment. G-3 (basin summary block) is addressed in the same revision cycle.'),
        ('Phase 3 Improvement Plans, Sheets C-1 through C-9 (the “C-1 through C-9” plans)',
         'Sundial Engineering & Survey, Job No. 2201-03; Issued for First Submittal August 21, 2026; Revision ▲ blank (no revisions issued); Application IP-26-100288; Drawn MRO / Checked JRK; seal block unsigned.',
         'The design as drawn. Sheet C-9 is the sheet under review; Sheet C-6 contains the basin plan and the spillway callout; Sheet C-1 contains the general notes that adopt the Master Drainage Study and the units/datum.'),
        ('Master Drainage Study — Desert Sage Ranch (140 acres) (the “MDS”)',
         'Sundial Engineering & Survey; Revision 1 dated February 2022 (original issue December 2021); sealed by Jonathan R. Kessler, PE (NV PE No. 14203); accepted by CCRFCD February 28, 2022.',
         'Governing accepted drainage basis: design storms, tributary breakdown, detention allocation by phase, shared outfall allowance, and amendment terms. Appendix C-2 supplies the 88.4 cfs Phase 3 peak inflow; Appendix D supplies the 2,857.91 ft 100-year water surface and the stage-discharge table.'),
        ('CCRFCD Master Drainage Study Acceptance Letter (the “FCD Letter”)',
         'Clark County Regional Flood Control District; letter dated February 28, 2022; Timothy L. Anders, PE, Senior Engineer, Development Review.',
         'Governing acceptance and amendment terms. Confirms the Phase 3 allocation of 6.4 acre-feet, the 78 cfs shared outfall cap, and the list of changes that require a formal amendment and district re-review.'),
        ('Tentative Map TM-22-500041 Conditions of Approval (the “Conditions”)',
         'Clark County Department of Comprehensive Planning; Notice of Approval dated March 14, 2022; 31 numbered conditions.',
         'Governing entitlement conditions. Condition 2 requires the drainage study to conform to all applicable accepted district studies and requires district re-review of any deviation. Condition 3 requires drainage easements shown on the tentative map to be granted by the recorded final map.'),
        ('Phase 3 Storm Drain HGL Workbook (“HGL Workbook”)',
         'Sundial Engineering & Survey; worksheet date 07/2026; issued in support of the 08/21/2026 first submittal; DSR_Ph3_StormDrain_HGL.xlsx.',
         'Supporting hydraulic calculation only; not an approved record. Supplies the tailwater basis at the basin (2,857.91 ft), the S-15 freeboard check (1.29 ft), and the sensitivity note that incorrectly calls 2,858.50 ft the highest water surface the basin can physically hold.'),
        ('Phase 3 Hydrology Worksheet',
         'Sundial Engineering & Survey; worksheet date 07/2026; issued in support of the 08/21/2026 first submittal; DSR_Ph3_Hydrology_Worksheet.xlsx.',
         'Supporting hydrology only; source of the Phase 3 sub-basin flows and the 88.4 cfs combined Phase 3 peak inflow at the shared basin. Its note explains that the SB-1 through SB-12 plan areas total 42.05 acres including 2.05 acres of adjacent half-width right-of-way.'),
        ('Phase 3 Plan Set QA/QC Checklist (“QA/QC Checklist”)',
         'Sundial Engineering & Survey; cover date 08/18/2026; Sundial QA/QC Procedure QC-05 Rev. 4; signed by Priya Sarwal (PS) and Max Braddock (MB).',
         'Internal pre-submittal check only; not an agency approval. Used to identify what the checklist did and did not check. Item 27 is a presence-only weir-crest check; item 29 incorrectly labels Section B-B as an “outlet swale section.”'),
        ('Final Map FM-26-100290 Plan-Check Checkprint (“Final Map”)',
         'Sundial Engineering & Survey; submitted August 21, 2026; plan-check submittal, not recorded; 4 sheets.',
         'Record of Parcel E area (2.04 acres), the 15-ft drainage easement on the west line of Parcel D, and the absence of any drainage easement or overflow swale from Parcel E to Windmill Lane.'),
        ('Declaration of Covenants, Conditions and Restrictions for Desert Sage Ranch, with Common Area Maintenance Exhibit (“CC&Rs”)',
         'Recorded December 23, 2024; Instrument No. 20241223-0004422; Book 175, Page 61, Official Records, Clark County, Nevada.',
         'HOA ownership and maintenance obligations. Article V and Section 5.1(e) cover all Common Area Improvements; Exhibit B currently lists Parcel B (the Phase 1/2 detention facility), not Parcel E (the Phase 3 detention facility). Conditions of Approval Condition 20 requires the CC&Rs and a common-area maintenance exhibit to be recorded with the Final Map for the applicable phase; a Phase 3 Supplemental Declaration under CC&R Section 3.3 and an updated Exhibit B are required.'),
        ('Phase 2 Plan Check Comments and Second-Round Dispositions (“Phase 2 Comments”)',
         'Clark County Public Works, Development Review; first round dated September 28, 2022; second-round dispositions dated December 14, 2022; Dale Yeoman, PE.',
         'Prior-phase precedent only. The Phase 2 G-4 is a cross-lot drainage comment on Sheet C-3, not the spillway comment. Phase 2 G-2 (outlet detail reconciled to the drainage study) and G-3 (1.0-ft freeboard above the design HGL, dimensioned) establish the County’s expectations that are applied here.'),
        ('Phase 3 Resubmittal Tracker and Transmittal Clearance Log',
         'Resubmittal Tracker working document dated 10/31/2026; Transmittal Clearance Log opened 08/21/2026; both internal Sundial records.',
         'Internal schedule and status records. The tracker lists G-4 as “In progress” (not closed) and Outstanding Item 8 as “RFCD confirmation of no changes to accepted Phase 3 detention allocation.” The clearance log’s “CLEARED” status means the package was released to the agency, not approved (log legend).'),
    ]
    add_table(doc, ['Record', 'Governing revision and date', 'Use in this memorandum'], rows, widths=[1.35, 2.1, 3.05], font_size=7.8, caption='Governing records and revisions')

    add_heading(doc, '2.2 Documents read but not followed', level=2)
    add_para(doc, 'Table 3 lists documents that were read for context but that are superseded, preliminary, internal, or from another phase. They do not govern the determinations in this memorandum. The reason is stated so that the record boundary is clear.', size=10.0, keep_with_next=True)
    rows = [
        ('TM-22-500041 Detailed Team Review draft conditions',
         'Clark County Comprehensive Planning; dated 02/17/2022; marked “DRAFT — NOT FINAL — DO NOT CITE.”',
         'Superseded by the final Conditions of Approval dated 03/14/2022. The draft numbering and draft conditions are not binding and must not be cited as the entitlement conditions.'),
        ('DSR_Ph3_Detention_Calc_prelim.xlsx (Preliminary Detention Calculation)',
         'Sundial Engineering & Survey; worksheet date 09/25/2026; marked “PRELIMINARY — internal working file.”',
         'Not a design basis. Uses 65 percent impervious cover, 2.42 in of 100-year 6-hour rainfall, a 66.5-acre composite tributary (40.0 acres onsite plus 26.5 acres offsite), 8.1 acre-feet of required storage, and a 6.0 cfs phase-specific release rate. All are inconsistent with the accepted MDS and the FCD Letter. If adopted, they would trigger an amendment. Do not use for G-4; do not transmit to the County or CCRFCD as a C-9 basis.'),
        ('DSR_Ph3_Transmittal_Clearance_Log.xlsx',
         'Opened 08/21/2026; internal Sundial log.',
         'Internal transmittal log. Its legend defines “CLEARED” as “Discipline package assembled, internally QC-checked, and released to the agency of record,” not as agency approval. It cannot close G-4.'),
        ('DSR_Ph3_Resubmittal_Tracker.xlsx',
         'Working document dated 10/31/2026; internal Sundial tracker.',
         'Internal schedule and status tracker. It is not a technical authority. Its G-4 row is “In progress”; its Outstanding Item 8 is a useful action item for RFCD confirmation of no change.'),
        ('DSR_Ph2_Comment_Response_Matrix.xlsx and Phase 2 acceptance/as-builts',
         'Phase 2 response matrix dated 11/07/2022; Phase 2 offsite acceptance dated 03/17/2025; as-builts cover date 02/2025.',
         'Phase 2 records from another phase. Use only as precedent for the County’s G-2/G-3 expectations and for the existing stub inverts. They are not a Phase 3 design basis and do not establish a receiver for the Phase 3 spillway overflow.'),
        ('Meeting notes: Phase 2 Precon (03/28/2023), Phase 3 Pre-App (06/22/2026), Phase 3 Weekly through 10/30/2026',
         'As dated; notes prepared by Max Braddock.',
         'Records of discussions and context only. The 06/22/2026 Pre-App note records Dale Yeoman’s statement that no fresh hydrology submittal to RFCD is required if the Phase 3 plans match the volumes and outfall configuration in the district-approved MDS. That is consistent with this memorandum but does not substitute for the FCD Letter or a written RFCD no-change confirmation.'),
        ('DSR_Geotechnical_Report.pdf',
         'Bighorn Geosciences Inc.; Report No. BGI-2021-1147; dated 10/22/2021.',
         'Reference only for subsurface and infiltration conditions. It is not a design of the east berm, the weir foundation, or the apron, and it does not provide a riprap stability analysis. The revised C-9 must not rely on it as a geotechnical design of the spillway.'),
    ]
    add_table(doc, ['Document', 'Revision and date', 'Why it is not governing'], rows, widths=[1.4, 1.8, 3.3], font_size=7.8, caption='Documents read but not followed')

    add_heading(doc, '2.3 Order of precedence', level=2)
    add_para(doc, 'Where the records differ, the following order of precedence applies:', size=10.0, keep_with_next=True)
    items = [
        '**First — the final Conditions of Approval for TM-22-500041 dated 03/14/2022.** They are the entitlement conditions and they bind every later phase submittal. Conditions 2 and 3 are directly applicable: the drainage design must conform to the accepted district study, and drainage easements must be granted by the final map.',
        '**Second — the FCD Letter dated 02/28/2022 and the accepted MDS Revision 1 dated February 2022.** They fix the drainage basis (design storms, tributary breakdown, 6.4 acre-foot Phase 3 allocation, 78 cfs shared outfall cap) and the amendment triggers.',
        '**Third — the G-4 Letter dated 10/09/2026.** It is the current binding plan-check requirement and it defines the minimum content of the G-4 response.',
        '**Fourth — the Phase 3 Improvement Plans C-1 through C-9 dated 08/21/2026.** They show the design as drawn. Where the sheet contradicts itself (for example, the 0.71-ft and 0.60-ft crest offsets), the stated elevations govern over the derived text.',
        '**Fifth — the Phase 3 supporting calculations (Hydrology Worksheet and HGL Workbook, both 07/2026).** They are supporting calculations, not approved records. Where they conflict with the accepted MDS or the C-9 geometry, the MDS and C-9 govern.',
        '**Sixth — internal process records (QA/QC Checklist, Resubmittal Tracker, Transmittal Clearance Log).** They record what Sundial did internally; they do not create agency approval and cannot override the G-4 Letter.',
        '**Seventh — the Phase 2 Comments and response matrix.** They are precedent only. They are persuasive on the County’s expectations (particularly G-2 and G-3), but they are not current requirements for Phase 3.',
    ]
    for it in items:
        add_number(doc, it)
    add_para(doc, 'The preliminary detention calculation dated 09/25/2026 is outside this order of precedence. It is an internal working file, not a submittal, and it is not adopted. The Detailed Team Review draft conditions dated 02/17/2022 are likewise outside the order; they were superseded by the final Conditions of Approval dated 03/14/2022.', size=10.0)


def section3(doc):
    add_heading(doc, '3. Units, Datum, Scales and Definitions', level=1)
    add_para(doc, 'Table 4 records the units, datum, coordinate system, scales, legends and definitions used in the record set and in this memorandum. Every dimensional value in this memorandum carries its unit. Dimensionless coefficients and ratios are identified as such.', size=10.0, keep_with_next=True)
    rows = [
        ('Horizontal and vertical units', 'U.S. Survey Feet and decimal parts (ft).', 'C-1 General Notes, final note: “All dimensions shown are in U.S. Survey Feet and decimal parts thereof.”'),
        ('Vertical datum', 'NAVD 88. Clark County vertical control station “SEC-27-1” at the South Quarter Corner of Section 27, elevation 2,852.14 ft.', 'C-1 General Notes, Datum paragraph.'),
        ('Horizontal coordinate system', 'Nevada State Plane, East Zone (NAD 83/94, HARN); ground-to-grid combined factor 1.00006428 (dimensionless).', 'C-1 General Notes, Basis of Bearings paragraph.'),
        ('Scales', 'C-2 and C-3: 1 in = 40 ft; C-6: 1 in = 40 ft; C-8: 1 in = 40 ft horizontal / 1 in = 4 ft vertical; C-9: as noted.', 'Sheet titles, C-2, C-3, C-6, C-8 and C-9.'),
        ('Flows', 'Cubic feet per second (cfs).', 'C-1; MDS; C-9; HGL Workbook.'),
        ('Storage', 'Acre-feet (ac-ft). 1 acre-foot = 43,560 cubic feet (cf).', 'C-9; MDS Table 4-1 and Appendix D.'),
        ('Rainfall', 'Inches (in).', 'C-1 General Note 3; MDS Section 3.1 and Appendix A.'),
        ('Pipe diameters and orifice dimensions', 'Inches (in).', 'C-8; C-9.'),
        ('Slopes', 'Percent (%). 1 percent = 1 ft vertical per 100 ft horizontal.', 'C-8; C-9.'),
        ('Velocities', 'Feet per second (fps).', 'HGL Workbook; this memorandum.'),
        ('Unit discharge', 'Cubic feet per second per foot of weir length (cfs/ft).', 'This memorandum (apron check).'),
        ('Freeboard', 'The vertical difference between the top of berm and the design water surface (ft). The design water surface for the 1.0-ft criterion is the 100-year water surface, 2,857.91 ft, per C-9 Basin Notes and Phase 2 Comment G-3 (“above the design HGL”).', 'C-9 Basin Notes; Phase 2 Comments dated 09/28/2022, G-3.'),
        ('Design HGL / 100-year water surface', '2,857.91 ft NAVD 88.', 'MDS Appendix D-2; C-9 Section A-A′ and Basin Notes; HGL Workbook, Inputs and HGL Summary.'),
        ('Design overflow', 'For this memorandum, the Phase 3 100-year 6-hour peak inflow at the shared basin, 88.4 cfs. The MDS also reports higher peak inflows for Phase 2 (106.4 cfs) and the site total (280.9 cfs); those values are for other tributary areas and do not size the Phase 3 emergency spillway. The C-9 note’s “storm exceeding 100-year, 24-hour input” gives no flow value and is not used for sizing.', 'MDS Appendix C-2; Hydrology Worksheet, Peak Flows tab.'),
        ('Weir length / weir width', 'Weir length is measured along the berm (ft); weir width is measured in the direction of flow (ft).', 'C-9 Detail — Emergency Spillway (Weir).'),
        ('Basin bottom / top of berm / spillway crest', '2,851.00 ft / 2,859.20 ft / 2,858.50 ft, all NAVD 88.', 'C-6; C-9 Section A-A′ and Basin Notes.'),
        ('Legend abbreviations', 'P.U.E. = Public Utility Easement; S.V.E. = Sight Visibility Easement; D.E. = Drainage Easement; SD = Storm Drain; SS = Sanitary Sewer; W = Water; TC = Top of Curb; FL = Flow Line; FG = Finish Grade; HP = High Point; LP = Low Point.', 'C-1 General Notes, legend.'),
        ('Sign convention', 'Elevations increase upward. Flow direction is from the basin to the downstream apron and overflow swale. Positive freeboard means the top of berm is above the water surface.', 'This memorandum.'),
    ]
    add_table(doc, ['Item', 'Value and unit', 'Source'], rows, widths=[1.35, 3.0, 2.15], font_size=7.8, caption='Units, datum, scales and definitions')
    add_para(doc, 'Values in this memorandum are reported with the precision needed for the engineering decision. Some summary statements round to four decimal places for readability; the unrounded values are used in all calculations and are reported in Sections 5 through 9 and in Attachment A. No intermediate value is rounded in the calculation chain.', size=10.0)
    add_para(doc, 'Abbreviations used in this memorandum: **CC-PW** = Clark County Public Works, Development Review Division; **CCRFCD** (also referred to as **RFCD** in the G-4 Letter) = Clark County Regional Flood Control District; **MDS** = Master Drainage Study — Desert Sage Ranch (140 acres), Revision 1 dated February 2022; **G-4 Letter** = CC-PW First-Round Plan Check Comments dated 10/09/2026; **HGL** = hydraulic grade line; **WSEL** = water surface elevation; **NAVD 88** = North American Vertical Datum of 1988; **SD-402** = Clark County Standard Drawing 402.', size=10.0)
    add_para(doc, 'Two definitions need emphasis because they are the source of most of the confusion in the current sheet:', size=10.0)
    add_bullet(doc, '**Freeboard is measured from the 100-year water surface, not from the spillway crest and not from the spillway design water surface.** The C-9 Basin Notes state 1.29 ft from 2,857.91 ft to 2,859.20 ft. That is the freeboard the County’s Phase 2 G-3 precedent requires to be at least 1.0 ft and to be dimensioned. The 0.70 ft from the crest to the top of berm is a different quantity: it is the maximum head available to drive flow over the emergency spillway. The 0.1347256403359895 ft (1.616707684031874 in) at the 80.0-ft spillway design flow is a third quantity: the residual depth below the top of berm during the spillway pass-check. The revised C-9 must label all three separately.')
    add_bullet(doc, '**The “design overflow discharge” is not stated on C-9.** The sheet has a heading “Design overflow discharge” followed by a routing-check narrative, but no numeric flow. The Phase 3 peak inflow on the record is 88.4 cfs from MDS Appendix C-2 and the Hydrology Worksheet. (The MDS also reports 106.4 cfs for Phase 2 and 280.9 cfs site-wide; those are not the Phase 3 spillway design flow.) This memorandum uses 88.4 cfs as the design overflow and states that basis on every calculation. The revised C-9 must state the design overflow and its source explicitly.')

def section4(doc):
    add_heading(doc, '4. Requirements That Govern the G-4 Response', level=1)
    add_para(doc, 'Table 5 lists the requirements that constrain the G-4 response, their source, and their application. G-4 is the governing comment; the other requirements either reinforce it or limit what the response may change without an amendment.', size=10.0, keep_with_next=True)
    rows = [
        ('G-4: “The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic Criteria and Drainage Design Manual.”',
         'G-4 Letter dated 10/09/2026, General Comment G-4.',
         'Governing comment. The revised C-9 must contain (i) freeboard dimensioning, (ii) a spillway sizing calculation, (iii) a spillway section, and (iv) downstream apron details and erosion protection consistent with the RFCD manual.'),
        ('G-3: “The basin summary block on Sheet C-9 shall state the required allocation, the volume provided, and reference the governing accepted district study by title and date.”',
         'G-4 Letter dated 10/09/2026, General Comment G-3.',
         'Same C-9 revision cycle. The current sheet has the data in the Storage Summary Table and Basin Notes, but no dedicated summary block. Add the block in the same revision.'),
        ('Condition 2: the drainage study shall conform to the RFCD Hydrologic Criteria and Drainage Design Manual and demonstrate conformance with all applicable accepted district studies; any proposed deviation from district-accepted parameters shall be resubmitted for district re-review prior to improvement plan approval.',
         'Conditions of Approval dated 03/14/2022, Condition 2.',
         'No deviation from the accepted MDS is permitted without district re-review. The G-4 spillway detail change alone is detail-level; the C-9 outlet works changes the storage-indication input and requires an amendment.'),
        ('Condition 3: right-of-way dedications and easements shown on the tentative map, including drainage easements, shall be granted by the recorded final map for the phase in which the affected area lies.',
         'Conditions of Approval dated 03/14/2022, Condition 3.',
         'The overflow path must lie within Parcel E or within a drainage easement shown on the final map. No such easement exists today for the overflow path.'),
        ('Amendment terms: changes to the accepted detention allocations, outfall allowance, or tributary area assumptions require a formal amendment and district re-review prior to construction plan approval. The list includes any revision of phase tributary area, impervious cover assumption, hydrologic methodology, storage-indication input, phase boundary, detention basin location, or shared outfall discharge cap.',
         'FCD Letter dated 02/28/2022, “Amendments” paragraph.',
         'Defines the amendment trigger. The G-4 revisions specified in this memorandum keep all of these parameters unchanged. The preliminary detention calculation would change several of them and would require an amendment.'),
        ('MDS Sections 4.4 and 7.3: the Table 4-1 allocations are fixed at acceptance and are not to be adjusted absent formal amendment; changes to the allocations, the Section 5 outfall allowance, or the Sections 3 and 6 tributary breakdown and phase boundaries require a formal amendment.',
         'MDS Revision 1 dated February 2022, Sections 4.4 and 7.3.',
         'Same as above. The 6.4 acre-foot allocation and the 78 cfs cap are not changed by the G-4 revisions.'),
        ('C-1 General Notes 2 and 3: all storm drainage design shall conform to the accepted MDS Revision 1 dated February 2022; storage-indication routing under the 100-year 24-hour storm governs detention volume; the 100-year 6-hour storm governs storm drain sizing; rainfall depths are 2.38 in (100-year, 6-hour) and 3.18 in (100-year, 24-hour).',
         'C-1 General Notes 2 and 3.',
         'Confirms the design storms and the accepted MDS basis. The G-4 spillway check uses the 100-year 6-hour peak inflow (88.4 cfs) because it is the peak-flow storm; the 24-hour storm governs volume, not peak.'),
        ('C-1 General Notes 4 and 5: Phase 3 gross parcel area 40.0 acres at approximately 42 percent impervious; Phase 3 detention allocation 6.4 acre-feet; shared outfall Q100 cap 78 cfs; Phase 3 does not compute a phase-specific outfall discharge.',
         'C-1 General Notes 4 and 5.',
         'Directly contradicts the preliminary detention calculation’s 65 percent impervious, 66.5-acre tributary and 6.0 cfs phase-specific release. The C-1 notes govern.'),
        ('C-6 note: “Rip-rap protection at outfall pipe invert and at emergency spillway discharge point per Clark County Standard Drawing SD-402.”',
         'C-6, Notes.',
         'The apron detail must reference and comply with SD-402. The current one-line callout does not.'),
        ('Phase 2 G-3: “Show the 100-year water surface elevation and freeboard at each detention basin on plan. Freeboard shall be a minimum of 1.0 ft above the design HGL and shall be dimensioned.” Phase 2 G-2 required the outlet detail to be reconciled to the drainage study.',
         'Phase 2 Comments dated 09/28/2022, G-2 and G-3; resolved in the second-round dispositions dated 12/14/2022.',
         'Precedent confirming that a freeboard note is not enough — the dimension must be shown — and that a basin outlet/weir detail must match the drainage study. The Phase 2 G-4 is a different comment and is not the spillway comment.'),
        ('CC&R Article V and Section 5.1(e), and Conditions of Approval Condition 20: the Association is responsible for the continuous maintenance, repair and replacement of the Common Area and all Improvements located thereon; the CC&Rs and a common-area maintenance exhibit shall be recorded concurrently with the Final Map for the applicable phase.',
         'CC&Rs recorded 12/23/2024, Article V, Section 3.3 and Section 5.1(e); Conditions of Approval dated 03/14/2022, Condition 20.',
         'Supports HOA ownership and maintenance of Parcel E and its spillway/appurtenances. A Phase 3 Supplemental Declaration and an updated Exhibit B listing Parcel E are required to satisfy Condition 20; commit to recording them with FM-26-100290.'),
        ('Sundial QA/QC Procedure QC-05 Rev. 4 — Plan Set Pre-Submittal Check.',
         'QA/QC Checklist cover dated 08/18/2026.',
         'Internal procedure. It does not substitute for the County’s review or create an agency approval. Its spillway items are presence-only checks, not adequacy checks.'),
    ]
    add_table(doc, ['Requirement', 'Source', 'Application to G-4'], rows, widths=[2.55, 1.55, 2.4], font_size=7.6, caption='Governing requirements and application to G-4')
    add_para(doc, 'Documents incorporated by reference: the CCRFCD Hydrologic Criteria and Drainage Design Manual (edition applicable at the time of MDS preparation); Clark County Uniform Standard Drawings, including SD-402; the Clark County Area Uniform Standard Specifications for Public Works Construction (Off-Site Improvements); Clark County Code Title 30; NRS 278.360 (presentation-deadline context only); and the recorded CC&Rs for Desert Sage Ranch (Instrument No. 20241223-0004422).', size=9.5)
    add_para(doc, 'Exclusions and limits: this memorandum addresses G-4 only, together with the directly related G-3 basin summary block and the C-6 spillway callout. It does not address G-1, G-2, G-5 through G-8, the landscape, fire access, utilities, or mapping comments except where they affect the spillway record. It is not a revised construction document, a hydraulic model certification, a geotechnical evaluation, or an agency approval. It does not authorize construction.', size=9.5)
