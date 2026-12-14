# -*- coding: utf-8 -*-
"""Build CFDME-2025-041_resolution_note_revA.docx — 5-page body (10.5 pt) + appendices."""
import math
from docx.shared import Pt, Inches
from docx_helpers import Note, NAVY, BODY, ACCENT, GREY

OUT = '/filesystem/CFDME-2025-041_resolution_note_revA.docx'

# ------------------------------------------------------------------ calculations
Q_MW = 30.1
Q_W = Q_MW * 1e6
G = 9.81
RHO_STD = 1.204
CP = 1005.0
T_STD = 293.15
R_AIR = 287.05
P_SEA = 101325.0
P_750 = P_SEA * (1 - 2.25577e-5 * 750.0) ** 5.25588

def dstar(Q, rho, cp, T, g=G):
    return (Q / (rho * cp * T * math.sqrt(g))) ** (2.0 / 5.0)

DSTAR_CALC = dstar(Q_W, RHO_STD, CP, T_STD)
RHO35 = P_750 / (R_AIR * 308.15)
RHO42 = P_750 / (R_AIR * 315.15)
DSTAR_SITE = dstar(Q_W, RHO35, CP, 308.15)
DSTAR_DWA = dstar(Q_W, 0.4, CP, 223.0)
SITE_PCT = (DSTAR_SITE / DSTAR_CALC - 1.0) * 100.0

def r(D, dx):
    return D / dx

n = Note()
n.firm_line()
n.title('TECHNICAL NOTE — LES RESOLUTION BASIS', 'Peer-review checklist item 4 — Phase 1 report rev B')
n.status('Internal — peer-review record; not for client transmission; no PE stamp.   '
         'Revision A  |  10/09/2025')

n.table(['Field', 'Entry'], [
    ['To', 'Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798); project file CFDME-2025-041'],
    ['From', 'Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)'],
    ['Date', '10/09/2025'],
    ['Subject', 'Resolution basis for Phase 1 report rev B — D*/dx, representative cell size, Pope resolved-TKE, probe '
     'location, ambient basis, and closure of peer-review item 4'],
    ['Status', 'Internal — peer-review record; not for client transmission; no PE stamp'],
], widths=[0.95, 5.85], font_size=9.0, first_col_bold=True)

# ================================================================== 1
n.h1('1.  Bottom line')
n.p('The plume resolution index for the fine-grid result the report rests on is **D*/dx = 30.1, not 7.5**. The plume '
    'length scale is **D* = 3.76 m** (report value; 3.74 m recomputed from the stated standard-air properties) and the '
    'representative cell edge in the fine-grid fire-source refinement zone is **dx = 0.125 m**. Report §6.2 states that '
    'the fire-source refinement zone carries **two additional refinement levels above background**; with a 0.5 m '
    'background, 0.5 m / 4 = 0.125 m. The firm band **5–10 is not met**: 30.1 is above 10, which is **over-resolution '
    '(compute waste), not under-resolution**. The production plume box gives 15.0 at dx = 0.25 m, also outside the band. '
    'The 7.5 in the report, scoping memo and D04 is 3.76 m / 0.5 m — the background cell size, not the representative '
    'cell size in the buoyancy-dominated region.')
n.p('Resolution acceptance therefore has to rest on the **Pope resolved-TKE criterion** (84 % ≥ 80 %) — or on an '
    'explicit written deviation accepting the over-resolution — because the D*/dx criterion fails on the high side. QA '
    'Verification Standard rev 3 §5 permits either criterion alone, but both are preferred and are the default '
    'expectation for authorities-having-jurisdiction (AHJ) or life-safety end use. The five decisions for the Reviewing '
    'Engineer are set out in §6.')
n.p('The 84 % probe at 0.75D* = 2.82 m above the source top is inside the buoyancy-dominated near-field plume in '
    'principle. Report §5.3 and D04 state that the sample covers **20+ puffing cycles at t ≥ 8 s**, with a sample time of '
    't = 40.0 s; however, the **exact averaging window (start/end and number of cycles averaged) and the probe time '
    'series are not recorded**, so the figure remains untraceable. The ambient pair behind D* (1.204 kg/m³, 293.15 K) is '
    '**standard sea-level 20 °C air, not the site** (35–42 °C, ~750 m); a site-consistent recomputation gives '
    '**D* ≈ 3.88 m (+3.7 %)**, which leaves every conclusion unchanged.')
n.p('**Item 4 cannot close on the current record.** It can close without a new run only if the report is revised to '
    'rev C with a compliant Verification body, the **archived LES case setup/solver log and the SGS closure are '
    'recovered**, the D04 probe record and exact averaging window are produced, the scoping memo’s 7.5 is corrected, and '
    'the Reviewing Engineer accepts the over-resolution and Pope-alone basis in writing. If the LES record/SGS closure or '
    'the probe record cannot be recovered, or the basis is not accepted, a new compliant LES on a plume-region mesh of '
    'dx = 0.376–0.752 m (nominally 0.5 m) is required; no such run is being made for this note.')

# ================================================================== 2
n.h1('2.  Purpose and scope')
n.p('This note addresses **one** peer-review checklist item: item 4 — “Resolution basis: D*/dx and Pope resolved-TKE '
    'stated in Verification body (not appendix) per QA Verification Standard rev 3 §5–§6.”')
n.bullet('It does **not close or disposition** items 2, 3, 5, 6, 7, 9 or 10. Related findings are noted where they affect '
         'the resolution basis (for example, the absence of a compliant LES setup record, the D value of record, and the '
         '12.4 Pa vs 594 Pa wind-pressure discrepancy) but are **not closed here**.')
n.bullet('It is based only on files on the file server as of 10/09/2025. **No new simulation, mesh, probe extraction or '
         'post-processing has been run for this note.**')
n.bullet('It is **not a validation note**. The E119 validation rollup (item 6) and the SOW §3.2 structural wind-load '
         'case are not assessed here; records from them are noted only where they bear on the resolution basis.')
n.bullet('It does **not modify Phase 1 report rev B**. The resolution statement must be carried into a rev C Verification '
         'section; this note is the technical basis for that revision.')

# ================================================================== 3
n.h1('3.  Governing documents and record set')
n.p('The governing documents are the signed SOW (CFDME-2025-041-SOW-01, 10/08/2025), Modeling Standard rev 4 '
    '(effective 08/15/2025), QA Verification Standard rev 3 (effective 07/01/2025) and Units SOP rev 2 (effective '
    '04/01/2025); the Validation Procedure rev 2 (effective 05/01/2025) and Standards Digest rev 1 (effective '
    '09/01/2025) are adjacent/reference only. Their status and use are tabulated in **Appendix A.1**. The project record '
    'set is in **Appendix A.2**; files read but not followed as Ocotillo bases are in **Appendix A.3**. Two record facts '
    'govern this note: D04 is manifest status IN REVIEW and contains summary blocks only; the only solver log on file is '
    'a steady SIMPLE k-epsilon bring-up, not an LES.')

# ================================================================== 4
n.h1('4.  Conventions and definitions')
n.bullet('**Units.** SI internal per Units SOP rev 2 §1–§2; every numeric value carries its unit in the same cell or '
         'sentence. D*, dx and D*/dx in m, m and dimensionless; Q_dot in MW (W in the D* relation); absolute temperature '
         'in K where required; site ambient in °C.')
n.bullet('**Wind direction and reference height.** Degrees from north, clockwise; 240° and 270° per SOW §3.1. 20 ft = '
         '6.096 m (solver Zref = 6.1 m).')
n.bullet('**D* (QA VS rev 3 §2).** D* = (Q_dot / (ρ∞ · c_p · T∞ · √g))^(2/5), with Q_dot in W, ρ∞ in kg/m³, c_p in '
         'J/(kg·K), T∞ in K, g in m/s².')
n.bullet('**Plume resolution index and Pope.** D*/dx, with dx the **representative cell edge length across the '
         'buoyancy-dominated region**, not the background cell size (QA VS rev 3 §2 and §5.1). Pope resolved-TKE '
         'fraction k_res/(k_res + k_sgs) ≥ 80 %, time-averaged over a statistically converged window of ≥10 integral '
         'time scales or ≥10 puffing cycles, probes inside the buoyancy-dominated flow, not on the periphery (QA VS rev 3 '
         '§5.2).')
n.bullet('**Mesh levels, puffing and legend.** In the production snappy log, L0 = 4.0 m; each level halves: L3 = 0.5 m, '
         'L4 = 0.25 m, L5 = 0.125 m, L6 = 0.0625 m, L7 = 0.03125 m. f = 1.5·D^(−1/2) = 0.87 Hz at D = 3.0 m; period '
         '1.15 s; 20 cycles = 23.1 s. [X] = closed; [ ] = open; all open items must be closed before reviewer sign-off.')

# ================================================================== 5
n.h1('5.  Where the plume resolution index lands')
n.p('The result the report rests on is the fine-grid LES result reported in §5.4 (T_peak = 1461 K, U_z,peak = 12.4 m/s) '
    'with the report Appendix C Pope value of 84 %. Those are the D04 fluid-only fine-grid values; the six production cases have '
    'not been run (report Appendix B is empty; “scheduled Sprint 2”).')
n.table(['Quantity', 'Value', 'Unit', 'Source / derivation'], [
    ['Fire heat release rate, Q_dot', '30.1', 'MW', 'Report rev B §3.3 and Appendix C; scoping memo §5.1'],
    ['Standard-air properties: ρ∞; c_p; T∞; g', '1.204; 1005; 293.15; 9.81', 'kg/m³; J/(kg·K); K; m/s²',
     'Scoping memo §5.1; report Appendix C'],
    ['D* as reported', '3.76', 'm', 'Report Appendix C; scoping memo §5.1'],
    ['D* recomputed with the stated standard values', f'{DSTAR_CALC:.2f}', 'm', 'D* formula; reported value 0.5 % high; immaterial'],
    ['Fine-grid background cell size', '0.5', 'm', 'Report Table 4 and Appendix C — **background only**'],
    ['Fire-source refinement (two levels finer)', '**0.125**', 'm', 'Report §6.2; D04 header; checkMesh min volume '
     '0.001936 m³ → cube root 0.1246 m'],
    ['**D*/dx for the fine-grid result**', '**30.1**', 'dimensionless', '3.76 m / 0.125 m = 30.08'],
    ['Production plume box, L4', '0.25', 'm', 'Snappy log: refinementBox_plume level 4; L0 = 4.0 m'],
    ['D*/dx for the production plume box', '15.0', 'dimensionless', '3.76 m / 0.25 m = 15.04'],
    ['Report’s 0.5 m background basis', '7.5', 'dimensionless', 'Report Appendix C; **not representative of the plume region**'],
    ['Required band', '5–10', 'dimensionless', 'QA Verification Standard rev 3 §5.1'],
    ['**Band status**', '**Not met — high side**', '—', '30.1 > 10 (over-resolved)'],
], widths=[2.1, 0.85, 1.05, 2.8], font_size=8.5, align_center={1, 2})
n.p('**Evidence for 0.125 m.** Report §6.2: “The fire-source refinement zone carries two additional refinement levels '
    'above background on every grid; the ratio of refined-zone cell size to background cell size is preserved across the '
    'three cases.” The D04 fine checkMesh minimum volume is 0.001936 m³, whose cube root is 0.1246 m; the background is '
    '0.5 m, and 0.5 m / 4 = 0.125 m. The fireRefinementZone cell counts (156,800 / 458,080 / 1,256,640 cells at 0.25 / '
    '0.175 / 0.125 m) are **consistent with** a constant zone volume of 2,450 / 2,455 / 2,454 m³ and with the two-level '
    'grid-to-grid scaling; they do not by themselves establish the absolute cell size. The absolute support is the '
    'explicit two-level statement plus the checkMesh minimum volume.')
n.p('**Production mesh.** The snappy log assigns refinementBox_plume level 4 (0.25 m) and plumeSource level 5 within '
    '3.00 m (0.125 m). The final-distribution comment labels L3 (0.5 m) as the “plume core”; that conflicts with the '
    'explicit level-4 plume box and should be corrected. On the plume box D*/dx = 15.0; in the near-source shell 30.1 — '
    'either way the band is not met.')
n.p('**Why 7.5 is not the plume index.** The 7.5 in report Appendix C, scoping memo §5.1 and D04 is exactly 3.76 m / '
    '0.5 m. The 0.5 m is the D04 fine grid’s background cell size (and, in the production mesh, L3 above a 4.0 m base), '
    'not the representative cell edge in the buoyancy-dominated region. On the fire-zone dx the three grids give '
    'D*/dx = 15.0 / 21.5 / 30.1 — all above 10. The three-grid study never samples the 5–10 band.')

# ================================================================== 6
n.h1('6.  What resolution acceptance rests on — and decisions for Marguerite')
n.p('QA Verification Standard rev 3 §5 accepts **either** §5.1 (D*/dx in the band 5–10) or §5.2 (Pope ≥80 %) as '
    'sufficient evidence; both are preferred, either alone is acceptable, and both are the default expectation for AHJ '
    'or life-safety end use. Because D*/dx = 30.1 fails on the high side, acceptance can only rest on the Pope criterion '
    '(84 % ≥ 80 %) or on an explicit written deviation. The reported 84 % is numerically above the threshold, but its '
    'traceability is incomplete: the record states “20+ puffing cycles” and a sample time of t = 40.0 s, but the exact '
    'averaging window (start/end and number of cycles averaged), the probe time series, an LES solver log and the SGS '
    'closure are not on file. A proposed Verification-body statement for report rev C is in **Appendix D.1**.')
n.table(['#', 'Decision', 'Why it is needed', 'Recommended disposition'], [
    ['1', 'Accept D*/dx = 30.1 (study) / 15.0 (production plume box) as a documented over-resolution deviation from the '
          '5–10 band, or require a coarser plume mesh.',
     'QA VS rev 3 §5.1 says the index “shall fall in the band 5 to 10”; 30.1 and 15.0 do not. Over-resolution is compute '
     'waste, not a fidelity risk, but it is still a nonconformance.', 'Accept on the record if no new run is funded; state '
     'that the mesh is over-resolved, not under-resolved.'],
    ['2', 'Accept the Pope-alone basis (84 % ≥ 80 %) for this deliverable, or require both criteria.',
     'QA VS rev 3 §5 makes either criterion sufficient but both the default expectation for AHJ / life-safety end use. '
     'SOW §1 positions this work in support of a public fire-resistance marketing claim.', 'Accept only if the deliverable '
     'is a positioning/marketing analysis, not an AHJ submittal; otherwise require a new run or a written deviation.'],
    ['3', 'Concur that scoping memo §5.1 D*/dx = 7.5 is corrected to 30.1 (study) and 15.0 (production plume box), by erratum.',
     'The memo was reviewed and concurred by the Reviewing Engineer and is cited by the report as the source-term basis; '
     'leaving 7.5 in place perpetuates the error.', 'Issue an erratum to the scoping memo and cite it in report rev C.'],
    ['4', 'Decide whether the archived LES setup/solver log and the SGS closure can be recovered and whether the exact '
          'D04 averaging window and probe time series can be produced.',
     'Without an LES record, an SGS closure and a probe record, the 84 % is an assertion, not numerical evidence; QA VS '
     'rev 3 §5 says the criterion may not be evaded by engineering judgement.',
     'Require recovery of the LES setup/log, SGS closure, exact window and probe record before the Pope-alone basis is '
     'accepted; if they cannot be recovered, require Path B.'],
    ['5', 'Decide which dx represents the production plume — the 0.25 m plume box or the 0.125 m near-source shell — and '
          'whether the D04-to-production carry-over is acceptable.',
     'The D04 fire zone is 0.125 m; the production plume box is 0.25 m with a 0.125 m near-source shell. The report’s '
     '“same dx = 0.5 m background” statement does not establish the same representative dx.',
     'State both values; use 0.25 m as the conservative (lower) production index, 15.0, still outside the band.'],
], widths=[0.22, 2.0, 2.55, 2.0], font_size=8.3, align_center={0})

# ================================================================== 7
n.h1('7.  Probe location and ambient basis')
n.h2('7.1  Was the resolved-energy figure taken inside the region the index describes?')
n.p('The probe is on the plume axis at 0.75D* = 2.82 m above the source top (z = 0.10 m), i.e. z ≈ 2.92 m; the wall top '
    'is 3.048 m. Spatially it is inside the buoyancy-dominated near-field plume, not on the periphery. The record states '
    '20+ puffing cycles at t ≥ 8 s and a sample time of t = 40.0 s, but the exact start/end and number of cycles '
    'averaged are not recorded, no probe time series is on file, and D04 does not state which wind case was run. '
    '**Answer: spatially yes as reported; evidentially unverified.** The probe table is **Table B.1**.')
n.h2('7.2  Do the ambient values behind the plume length scale represent the site?')
n.p('**No.** The D* calculation uses standard sea-level 20 °C air (ρ∞ = 1.204 kg/m³, T∞ = 293.15 K), not the site '
    '(35–42 °C at ~750 m). At constant pressure ρ∞·T∞ is invariant, so the temperature correction alone leaves D* '
    'unchanged; elevation is the controlling correction. At ~750 m (P ≈ 92.6 kPa), D* rises by **3.7 %** to **3.88 m**. '
    'D*/dx becomes **31.0** at dx = 0.125 m, **15.5** at 0.25 m, and **7.8** at 0.5 m; the band conclusion is unchanged. '
    'The DWA archive values (0.4 kg/m³, 223 K) are invalid for the site: D* = 6.49 m, D*/dx = 51.9 at 0.125 m and 13.0 '
    'even at 0.5 m — all above 10, so they would falsely show the mesh as **over-resolved (further outside the band on the high '
    'side)**. Modeling Standard rev 4 §7 prohibits carrying that aerospace case into this ground-level fire simulation. '
    'The ambient table is **Table B.2**.')

# ================================================================== 8
n.h1('8.  Can item 4 close — and what would settle it?')
n.p('**Item 4 cannot close on the current record.** The reasons, in priority order, are:')
n.bullet('D*/dx = **30.1** on the D04 fine fire zone (15.0 on the production plume box), outside the 5–10 band on the '
         'high side. The report’s 7.5 uses the 0.5 m background, not the representative plume cell size.')
n.bullet('The report’s Verification body does not state D*, dx, D*/dx, Q_dot, the Pope value, the probe location or the '
         'averaging window. The values are appendix-only, which QA VS rev 3 §6 expressly rejects, and the three-grid '
         'table is presented as verification evidence, which QA VS rev 3 §4 and §6 prohibit for LES.')
n.bullet('The Verification section sits after Results, contrary to QA VS rev 3 §3. No LES solver log or SGS closure is on '
         'file, no probe time series or exact averaging window is recorded, and the production plume refinement (0.25 m '
         'plume box, 0.125 m near-source shell) differs from the D04 fire zone (0.125 m), so the study basis does not '
         'automatically carry over; the live controlDict does not meet Modeling Standard rev 4 §4.')
n.p('**What would settle it.** Path A is available without a new run only if the missing LES and probe records can be '
    'recovered; Path B requires a new run and is outside what is being done for this note.')
n.table(['Path', 'What it requires', 'New run?', 'Closes item 4?'], [
    ['**A. Paper-only settlement**', '(1) Report rev C with a compliant Verification section ahead of Results: turbulence '
     'treatment and SGS closure; representative dx and total cell count; Q_dot, D*, dx, D*/dx, Pope, probe location and '
     'exact averaging window; a single-sentence acceptance statement and margin; the three-grid table moved to an '
     'appendix labelled sensitivity study. (2) The archived LES case setup/solver log and the SGS closure recovered and '
     'stated; if they cannot be recovered, Path A is not available. (3) The D04 probe time series and exact averaging '
     'window (start/end and cycle count) produced and referenced. (4) Scoping memo §5.1 corrected from 7.5 to 30.1 '
     '(study) / 15.0 (production) by erratum, and D04’s “PASS on both criteria” corrected. (5) The Reviewing Engineer’s '
     'written acceptance of the over-resolution deviation and the Pope-alone basis.',
     'No', '**Yes, if all five steps are completed and accepted.**'],
    ['**B. Technical settlement**', 'Re-mesh the plume region with a representative cell size between D*/10 = 0.376 m and '
     'D*/5 = 0.752 m (nominally 0.5 m), keeping the local source, wall and tie refinement required for combustion and '
     'CHT. Run a compliant fireFoam LES with the Modeling Standard rev 4 §4 time-step controls and a probe time series '
     'over ≥20 puffing cycles. Recompute D*/dx and the time-averaged Pope fraction and state them in the Verification '
     'body.', 'Yes', '**Yes, unconditionally (subject to the new values).**'],
], widths=[1.15, 4.0, 0.65, 1.0], font_size=8.5, align_center={2})
n.p('**Path A is only paper-only if the archived LES case setup/log, the SGS closure and the D04 probe record all exist '
    'or can be recovered without a new solve.** D04 contains summary values only; no probe time series and no full LES '
    'log are on file. If any of these cannot be produced, Path A collapses into Path B, and a new LES is required before '
    'item 4 can close.')
n.p('**Recommended disposition.** Because nothing new is being run, adopt **Path A** if the deliverable is a '
    'positioning/marketing analysis and the Reviewing Engineer accepts the over-resolution and Pope-alone basis on a '
    'recovered LES record and D04 probe record. If the deliverable is intended to support an AHJ or life-safety claim, '
    'where both criteria are the default expectation, adopt **Path B** or obtain an explicit written deviation before '
    'rev C is issued.')

# ================================================================== 9
n.h1('9.  Decision and signature block for the Reviewing Engineer')
n.p('Marguerite — please mark one disposition and sign. The note records the technical basis; the decision on the '
    'acceptance basis is yours as Reviewing Engineer.')
n.p('☐  **Accept** the corrected over-resolution basis (30.1 study / 15.0 production plume box) and the **Pope-alone '
    'basis** (84 % ≥ 80 %); close item 4 against rev C once the Verification body, the recovered LES setup/log and SGS '
    'closure, and the D04 probe record and exact averaging window are in place.')
n.p('☐  **Require a new fine-grid mesh/run** with a plume-region dx between 0.376 m and 0.752 m (nominally 0.5 m).')
n.p('☐  **Require the archived LES setup/log, SGS closure and the D04 probe record/exact averaging window** before '
    'accepting the 84 % value.')
n.p('☐  **Other:** ________________________________________________')
n.p('Reviewer: M. Falk, PE (AZ PE #42798)   Signature: ________________   Date: ________', size=10.5)

# ================================================================== Appendix A
n.h1('Appendix A — Authority and record set')
n.h2('A.1  Governing documents')
n.table(['Document (file)', 'Revision / date', 'Status and use in this note'], [
    ['CFDME-2025-041_SOW_signed_20251008.pdf', 'SOW CFDME-2025-041-SOW-01, signed 10/08/2025',
     'Governing contract. §2 Assembly = OAS-WUI-01_revC; §3.1 six transient mixed-convection cases, each ≥20 puffing '
     'cycles; §4(2) LES setup memo with D*/dx and Pope, issued reviewed; §4(4) report Verification and Validation per '
     'internal QA; §8 change orders.'],
    ['CFDME_Modeling_Standards_Fire_rev4.pdf', 'Rev 4, effective 08/15/2025; supersedes rev 3',
     'Governing technical standard: §3 solver package; §4 time-step control; §5 LES SGS closure; §6 CHT; §7 cross-regime '
     'transfer; §8 verification and validation.'],
    ['CFDME_QA_Verification_Standard_rev3.pdf', 'Rev 3, effective 07/01/2025; supersedes rev 2',
     'Governing verification standard: §2 definitions (D*, D*/dx, Pope); §3 general requirements; §4 GCI and LES; §5 LES '
     'acceptance; §6 reporting; §7 roles.'],
    ['CFDME_Units_SOP_rev2.pdf', 'Rev 2, effective 04/01/2025; supersedes rev 1',
     'Governing units: §1–§2 SI internal, unit in the same cell or sentence; §5 cross-case separation.'],
    ['CFDME_Validation_Procedure_rev2.pdf', 'Rev 2, effective 05/01/2025; supersedes rev 1',
     'Adjacent: validation and item 6 only; not used for the resolution determination.'],
    ['CFDME_Standards_Digest_rev1.pdf', 'Rev 1, effective 09/01/2025',
     'Reference/paraphrase only; not a substitute for the source standards.'],
], widths=[1.75, 1.55, 3.5], font_size=8.5, first_col_bold=True)

n.h2('A.2  Project records')
n.table(['Document (file)', 'Revision / date', 'Status and use in this note'], [
    ['CFDME-2025-041_scoping_memo_20251008.docx', 'Rev A, 10/08/2025; reviewed/concurred by Marguerite Falk, PE',
     'Source-term basis: Q_dot = 30.1 MW, D* = 3.76 m. Its §5.1 D*/dx = 7.5 uses the 0.5 m background; correction or '
     'erratum required (§5 of the note).'],
    ['CFDME-2025-041_Phase1_report_revB.docx', 'Rev B, 10/09/2025; draft, unreviewed',
     'Under review. §5.3 sampling statement; §5.4 result; §6 Verification; Appendix C resolution values.'],
    ['Case/verification/three_grid_study_outputs.txt (D04)', '10/09/2025; R. Ellsworth; manifest IN REVIEW',
     'Three-grid study and LES resolution assessment. Evidence, not an approved record; its “PASS on both criteria” is '
     'superseded.'],
    ['Case/logs/log.snappyHexMesh_20251009.txt', '10/09/2025',
     'Production fine-mesh build record; 11,214,862 cells; refinement levels and final distribution.'],
    ['Case/logs/log.solve_20251009_attempt3.txt (D05)', '10/09/2025; manifest IN REVIEW',
     'Only solver log on file: steady SIMPLE k-epsilon bring-up (800 outer iterations), not an LES.'],
    ['Case/system/controlDict', 'Undated live case dictionary',
     'fireFoam label but non-compliant time-step settings; evidence only.'],
    ['Deliverable manifest; change order log', 'Both last updated 10/09/2025',
     'D04/D05 IN REVIEW; no Ocotillo LES setup memo listed. CO-002 mesh-refinement pass at 240°/8 m/s and 270°/8 m/s '
     'executed; no refined-mesh log or revised D*/dx on file.'],
    ['Geometry/OAS-WUI-01_revC.FCStd; Data/site_met_avra_valley_2015-2024.csv', 'Rev C, 10/08/2025; 240 hourly records, '
     '2015-06-22 to 2024-05-25', 'Geometry of record per SOW §2. Site check: T_max 41.8 °C, 75 h ≥35 °C, wind max '
     '11.7 m/s, RH min 10 %.'],
], widths=[1.75, 1.55, 3.5], font_size=8.5, first_col_bold=True)

n.h2('A.3  Files read but not followed as Ocotillo bases')
n.bullet('**OAS_case_setup_from_DWA.txt, the Dry Wash project and Copperline HVAC** — other projects and other regimes. '
         'The DWA archive is high-altitude, non-reacting aerospace (rhoSimpleFoam, kOmegaSST, no combustion, no radiation, '
         'T∞ = 223 K, ρ∞ = 0.4 kg/m³); Modeling Standard rev 4 §7 prohibits carrying it into a ground-level fire '
         'simulation. Copperline is steady HVAC; §3.6 forbids using it for fire work. Ignored as case bases.', size=10.0)
n.bullet('**OAS-WUI-01_revD.FCStd, the 10/09 Buckhalter revD email and OAS_wall_assembly_section.png** — revD is later '
         'geometry (610 mm parapet, 3355 mm total height); SOW §2 defines the Assembly as revC, and SOW §8 requires a '
         'change order for a revision superseding the record, which does not exist. The PNG is drawing Rev A '
         '(OAS-WA-305mm-DW), illustrative only. Read, not used.', size=10.0)
n.bullet('**burn_data_original_vs_revised.csv and the 10/09 Rennert email** — client-posted revision of D from 118 min to '
         '129 min. Validation Procedure rev 2 §6 makes client-amended D inadmissible absent a reissued laboratory report; '
         'certified Red Butte D = 118 min governs. Item 6 only; noted, not closed here.', size=10.0)
n.bullet('**Interim summary draft and wind-load basis memo** — SOW §3.2 structural wind-load case; separate load case per '
         'SOW §3.1/§3.2 and Units SOP rev 2 §5. Not used for resolution. The interim draft reports 12.4 Pa where the wind '
         'memo gives 12.4 psf = 594 Pa; item 9 only, noted, not closed here.', size=10.0)
n.bullet('**Firm HR, budget, staffing and HPC accounting** — not relevant to resolution.', size=10.0)

# ================================================================== Appendix B
n.h1('Appendix B — Probe and ambient evidence')
n.h2('B.1  Probe location and averaging record')
n.table(['Item', 'Value', 'Unit', 'Source / note'], [
    ['Probe location: plume axis (x, y), 0.75D* above source top (0.75 × 3.76 = 2.82 m)', '2.82', 'm', 'Report §5.4; D04 header'],
    ['Source top elevation 0.10 m; approximate probe elevation above grade', '2.92', 'm', 'Snappy log plumeSource bounding box; arithmetic'],
    ['Wall top elevation (outerLeaf eMesh bounding box z = 0–3.048 m)', '3.048', 'm', 'Snappy log'],
    ['Averaging window', '20+ cycles stated; exact start/end and count not recorded', '—', 'Report §5.3 (t ≥ 8 s); D04 (t = 40.0 s; “20+ puffing cycles sampled”)'],
    ['Probe coordinates / time series', 'not on file', '—', 'Only probe record on file is the steady k-epsilon set at z = 4, 8, 12 m (plus wall stand-off probes)'],
], widths=[2.7, 1.5, 0.4, 2.2], font_size=8.5, align_center={2})
n.h2('B.2  Ambient basis')
n.table(['Ambient basis', 'ρ∞ (kg/m³)', 'T∞ (K)', 'D* (m)', 'D*/dx at 0.125 m', 'at 0.25 m', 'at 0.5 m'], [
    ['Standard sea-level 20 °C (memo / Appendix C)', '1.204', '293.15', '3.76 (3.74 calc.)', '30.1', '15.0', '7.5'],
    ['Site 35–42 °C, sea level', '1.146–1.120', '308.15–315.15', '3.74', '29.9', '15.0', '7.5'],
    ['Site 35–42 °C, ~750 m', '1.047–1.024', '308.15–315.15', '**3.88**', '**31.0**', '**15.5**', '7.8'],
    ['DWA archive 223 K, 0.4 kg/m³ (invalid)', '0.4', '223', '6.49', '51.9', '26.0', '13.0'],
], widths=[2.0, 0.95, 0.9, 0.95, 0.75, 0.6, 0.55], font_size=8.5, align_center={1, 2, 3, 4, 5, 6})
n.p('Site-record check: the 240 hourly records in `site_met_avra_valley_2015-2024.csv` (2015-06-22 to 2024-05-25; '
    'representative days) give T_max = 41.8 °C, 75 hours ≥35 °C, wind max 11.7 m/s and RH min 10 %, consistent with the '
    'stated 35–42 °C / 10–25 % / 5–12 m/s envelope.', size=9.5)

# ================================================================== Appendix C
n.h1('Appendix C — Conflicts register')
n.table(['#', 'Issue', 'Source A', 'Source B', 'Governing value / disposition'], [
    ['1', 'D*/dx', '7.5 — report rev B Appendix C; scoping memo §5.1; D04 assessment',
     '30.1 (derived) — report §6.2 + Table 4 + D04 checkMesh min volume; 15.0 — production refinementBox_plume L4',
     'QA VS rev 3 §5.1 definition of dx governs: representative cell edge in the buoyancy-dominated region, not the '
     'background. Use 30.1 for the D04 fine grid; 15.0 for the production plume box.'],
    ['2', 'dx', '0.5 m “background” — report Table 4 / Appendix C; scoping memo §5.1',
     '0.125 m fire-source zone — report §6.2 / D04 checkMesh; 0.25 m production plume box — snappy log',
     'The actual refined plume cell size governs; 0.5 m is background only.'],
    ['3', 'Mesh-build comment and D04 assessment', 'L3 (dx = 0.5 m) labelled “fine grid target, plume core” — snappy '
     'final distribution; “PASS on both criteria” — D04 assessment',
     'refinementBox_plume L4 = 0.25 m and plumeSource L5 = 0.125 m — snappy log lines 56 and 93; D*/dx = 30.1 outside '
     '5–10 — QA VS rev 3 §5.1',
     'The explicit refinement assignments and checkMesh evidence govern; the final-distribution comment should be '
     'corrected and the D04 PASS statement is superseded by this note. Only the Pope criterion is met.'],
    ['4', 'Ambient basis', '1.204 kg/m³ / 293.15 K — memo §5.1 / Appendix C',
     '35–42 °C at ~750 m — SOW §3.1 / memo §2 / site CSV; 0.4 kg/m³ / 223 K — DWA archive',
     'Site conditions govern. The standard pair is benign (D* ≈ 3.74 m; site ≈ 3.88 m, **+3.7 %**); the DWA pair is '
     'invalid and from another project.'],
    ['5', 'Solver package', 'Report / D04: fireFoam LES, EDC, fvDOM',
     'Solve log: fireFoam steady SIMPLE with RAS kEpsilon; DWA archive: rhoSimpleFoam with kOmegaSST, no combustion, no radiation',
     'Modeling Standard rev 4 §§3, 5 and 7 govern. No compliant LES case setup, LES solver log or SGS closure is on file; '
     'the DWA archive must not be used.'],
    ['6', 'Verification evidence and placement', 'Report §6 body: three-grid table presented as the verification basis; '
     '§6 comes after §5 Results',
     'QA VS rev 3 §§3, 4 and 6: Verification ahead of Results; GCI not valid for LES; a three-grid table is not LES '
     'verification evidence',
     'QA VS rev 3 governs. The rev C Verification section must move ahead of Results; the three-grid table may appear '
     'only in an appendix labelled sensitivity study; D*/dx and Pope must be in the body.'],
    ['7', 'Pope evidence', '84 % — report Appendix C / D04 summary; report §5.3 and D04 state 20+ puffing cycles at '
     't ≥ 8 s and a sample time of t = 40.0 s',
     'Exact averaging window (start/end and cycle count), probe time series, LES solver log and SGS closure not on file',
     'The 84 % is numerically ≥80 % but not fully traceable; the exact window, probe record, LES log and SGS closure are '
     'required before the Pope-alone basis is accepted.'],
    ['8', 'Production vs study mesh; D* value', 'Report Appendix C: “same dx = 0.5 m background”; D* = 3.76 m',
     'D04 fine fire zone 0.125 m, production plume box 0.25 m with a 0.125 m near-source shell; D* = 3.74 m recomputed',
     'The representative dx is not the same; state both and use 15.0 (0.25 m) as the conservative production index. '
     '3.76 m remains the record D*; the 0.5 % difference is immaterial (3.74 / 0.125 = 29.9).'],
], widths=[0.22, 1.0, 1.65, 1.7, 2.2], font_size=8.2, align_center={0})

# ================================================================== Appendix D
n.h1('Appendix D — Proposed Verification statement and requirements checklist')
n.h2('D.1  Proposed Verification-body statement for report rev C')
n.p('“The turbulence treatment is LES with [SGS closure — not stated on the current record; to be stated, dynamic '
    'Smagorinsky or WALE]. The LES resolution basis for the reported fine-grid result is Q_dot = 30.1 MW, D* = 3.76 m '
    '(3.74 m recomputed from the stated standard-air properties), representative fire-source cell edge dx = 0.125 m, '
    'giving D*/dx = 30.1 (dimensionless). The D04 fine grid has 11,196,000 cells; the production mesh has 11,214,862 '
    'cells. This is outside the firm band 5–10 on the high side (over-resolved); the 5–10 band is not met. The production '
    'plume box is at dx = 0.25 m, giving D*/dx = 15.0 (dimensionless), also outside the band. The Pope resolved-TKE '
    'fraction is k_res/(k_res + k_sgs) = 84 % at the plume-axis probe 0.75D* = 2.82 m above the source top surface, '
    'averaged over 20+ puffing cycles (the record indicates t ≈ 8 s to t = 40.0 s, ≈27.7 cycles; exact start/end and '
    'cycle count to be stated). The Pope criterion is met (84 % ≥ 80 %), and acceptance rests on it. The three-grid table '
    'is retained in an appendix of the report as a sensitivity study only and is not verification evidence.”', size=9.5)
n.h2('D.2  Requirements and compliance checklist')
n.table(['Requirement', 'What it requires', 'Status in report rev B', 'Action to close'], [
    ['QA VS rev 3 §3, §7', 'Turbulence treatment and SGS closure; representative dx and total cell count; verification '
     'basis and numerical evidence; single-sentence acceptance criterion and margin; Verification ahead of Results; '
     'Reviewing Engineer confirmation of D*, dx, D*/dx and Pope in the body',
     '**Not met** — no SGS closure; only the 0.5 m background dx is stated; the three-grid table is not an LES '
     'verification basis; no acceptance sentence; §6 is after §5 Results; no Reviewing Engineer confirmation possible',
     'Rev C Verification body ahead of Results, with all §3(a)–(d) items and the SGS closure stated.'],
    ['QA VS rev 3 §5.1', 'D*/dx in the band 5–10, dx representative of the buoyancy-dominated region',
     '**Not met** — 30.1 (study) / 15.0 (production)', 'Document as over-resolution; Reviewing Engineer decision in §6.'],
    ['QA VS rev 3 §5.2, §6', 'Pope ≥80 %, time-averaged over ≥10 cycles, probe inside the buoyancy-dominated flow; '
     'Q_dot, D*, dx, D*/dx, Pope with probe location and averaging window in the body; no GCI in LES',
     '**Numerically 84 %, evidence not fully traceable**; Appendix C only; three-grid table in the §6 body',
     'Produce the exact averaging window and probe record; move all five values into the rev C body; move the three-grid '
     'table to an appendix labelled sensitivity study.'],
    ['Modeling Standard rev 4 §3, §4, §5, §7', 'fireFoam with EDC and fvDOM; atmBoundaryLayer inlet; LES SGS closure '
     'dynamic Smagorinsky or WALE (no k-epsilon LES); adjustTimeStep yes, maxCo 0.9, maxDeltaT at the case ceiling '
     '(typically 0.01 s), writeControl adjustableRunTime, ≥25 samples per puffing period, ≥20 puffing periods (~23.1 s); '
     'no DWA reuse',
     '**Not met** — no Ocotillo LES setup record, LES solver log or SGS closure; only solver log is RAS kEpsilon steady; '
     'controlDict is adjustTimeStep no, maxCo and maxDeltaT absent, writeControl timeStep, writeInterval 100 (= 1.0 s '
     'per write = 1.15 samples per 1.15 s puffing period, versus ≥25 required); DWA archive violates §7 if used',
     'Produce the LES setup record and a solver log; state the SGS closure; correct the controlDict; record the Ocotillo '
     'rebuild and keep the DWA archive out of the case.'],
    ['SOW §4(2), §4(4), §3.1', 'LES setup memo with solver stack, combustion, radiation, atmBoundaryLayer, D*, mesh study, '
     'D*/dx and Pope, issued reviewed; Phase 1 report with Verification and Validation per internal QA; six transient cases '
     'each ≥20 puffing cycles',
     'LES setup memo not on file; rev B Verification section not met; validation (item 6) outside this note; production '
     'cases not run — Appendix B empty',
     'Issue the LES setup memo (or its equivalent) and rev C with a compliant Verification section; production runs '
     'remain outstanding and outside this note.'],
    ['Units SOP rev 2 §2; checklist item 4', 'Unit adjacent to every numeric value; D*/dx and Pope in the Verification '
     'body per QA VS rev 3 §5–§6', 'Report mostly complies on units; item 4 **not met**',
     'Retain the unit-in-the-same-cell rule in rev C; close item 4 only after the rev C Verification body and the '
     'decisions in §6.'],
], widths=[1.1, 2.2, 2.1, 1.4], font_size=8.2, first_col_bold=True)

# ================================================================== Appendix E
n.h1('Appendix E — Calculation check')
n.code('D* = (30.1e6 W / (1.204 kg/m3 * 1005 J/(kg.K) * 293.15 K * sqrt(9.81 m/s2)))^(2/5)\n'
       f'   = (27.093)^(2/5) = {DSTAR_CALC:.3f} m   (report value 3.76 m; difference 0.5 %)\n'
       f'Site at ~750 m: p = {P_750:,.0f} Pa; rho(35 C) = {RHO35:.3f} kg/m3; D*(35 C) = {DSTAR_SITE:.3f} m '
       f'(+{SITE_PCT:.1f} % vs {DSTAR_CALC:.3f} m)\n'
       'checkMesh cube roots: 0.01541^(1/3) = 0.2489 m; 0.00528^(1/3) = 0.1741 m; 0.001936^(1/3) = 0.1246 m\n'
       '   background/4: 1.0/4 = 0.250 m; 0.7/4 = 0.175 m; 0.5/4 = 0.125 m\n'
       'D*/dx at 3.76 m: 0.125 m -> 30.08 -> 30.1; 0.250 m -> 15.04 -> 15.0; 0.500 m -> 7.52 -> 7.5\n'
       f'At site D* = {DSTAR_SITE:.2f} m: 0.125 m -> {r(DSTAR_SITE, 0.125):.2f}; 0.250 m -> {r(DSTAR_SITE, 0.25):.2f}; '
       f'0.500 m -> {r(DSTAR_SITE, 0.5):.2f}.  At DWA D* = {DSTAR_DWA:.2f} m: 0.125 m -> {r(DSTAR_DWA, 0.125):.2f}; '
       f'0.500 m -> {r(DSTAR_DWA, 0.5):.2f}\n'
       'Fire-zone volume: 156,800 * (0.250 m)^3 = 2,450 m3; 458,080 * (0.175 m)^3 = 2,455 m3; 1,256,640 * (0.125 m)^3 '
       '= 2,454 m3\n'
       'controlDict: endTime 2000 s (OpenFOAM time, not an iteration count); writeInterval 100 * deltaT 0.01 s = 1.0 s '
       'per write;\n'
       '   1.15 s period / 1.0 s = 1.15 samples per period (required >= 25); adjustTimeStep no; maxCo and maxDeltaT absent')

# ================================================================== Appendix F
n.h1('Appendix F — Source extracts')
n.p('**Report rev B.** §5.3: “centreline temperature and velocity monitors oscillate at that frequency about their mean '
    'values, sampled over no fewer than twenty puffing cycles at t ≥ 8 s.” §6.2: “The fire-source refinement zone '
    'carries two additional refinement levels above background on every grid; the ratio of refined-zone cell size to '
    'background cell size is preserved across the three cases.” Table 4 fine row: “Fine | 0.5 | 11,196,000 | 1461 | '
    '12.4 | 1.15”. Appendix C: “Fire-source total heat release rate | 30.1 MW”; “Plume characteristic diameter, D* | '
    '3.76 m”; “Fine-grid background cell size, dx | 0.5 m”; “Plume resolution index, D*/dx | 7.5”; “Pope resolved-TKE '
    'fraction on plume axis | 84 %”.', size=9.0)
n.p('**D04.** Header: “Grids: dx_bg = 1.0 m / 0.7 m / 0.5 m background cell size. Fire-source refinement zone (cylinder '
    'over the 3.0 m front segment, 30.1 MW) … carries two additional snappy refinement levels above background in every '
    'case. Solver samples taken at t = 40.0 s (well past initial transient); centreline probe located 0.75 D* above the '
    'source top surface.” Solver summary: “initial transient cleared by t ~ 8 s; 20+ puffing cycles sampled.” '
    'Assessment: “Fine grid cell size dx = 0.5 m. Plume resolution index D*/dx = 3.76 / 0.5 = 7.52 (reported as 7.5); '
    'WITHIN required band 5-10. Pope resolved-TKE fraction on fine grid: k_res/(k_res+k_sgs) = 0.84 (84%); ABOVE 80% '
    'minimum. LES resolution acceptance: PASS on both criteria.”', size=9.0)
n.p('**QA VS rev 3.** §5.1: “The plume resolution index D*/dx, computed with D* from the definition in Section 2 and dx '
    'taken as the representative cell edge length across the buoyancy-dominated region, shall fall in the band 5 to 10. '
    'Values below 5 are insufficient to carry the buoyancy-driven length scale; values above 10 are wasteful of compute '
    'without corresponding gain in fidelity for the classes of fires the firm simulates.” §5.2: “The ratio shall be '
    'computed on a time-average of a statistically converged solution window (typically ten or more integral time scales, '
    'or ten or more puffing cycles for a pool-fire-like plume). Point probes shall be located within the buoyancy-dominated '
    'flow, not on the periphery of the domain.” §6: “These values shall appear in the running text or in a table in the '
    'Verification section itself. Placement of any of these values in an appendix, with only a cross-reference in the '
    'Verification section, does not satisfy this standard.” … “GCI values shall not appear in LES deliverables. A '
    'three-grid table copied forward from a RANS template into an LES report, whether or not it is accompanied by a GCI '
    'band, is a non-compliant Verification section under this standard.”', size=9.0)
n.p('**Scoping memo §5.1:** “The fine-grid cell size specified for the LES mesh study is dx = 0.5 m (the finest of the '
    'three grids in the mesh study). This gives: D* / dx = 3.76 / 0.5 = 7.5 which confirms the plume is adequately '
    'resolved on the fine grid.” **DWA archive §3:** “Reference pressure p_inf = 26,500 Pa” … “Reference temperature '
    'T_inf = 223 K” … “Reference density rho_inf = 0.4 kg/m3”. **SnappyHexMesh log:** “Refinement level 4 for all cells '
    'inside refinementBox_plume”; “Refinement level 5 for all cells inside refinementBox_wallAssembly”; “Refinement level '
    '6 for all cells inside refinementBox_ties”; “OAS-WUI-01_revC_plumeSource.eMesh : level 5 within 3.00 m”; final '
    'distribution “L3 (dx = 0.5 m) : 128 872 cells (fine grid target, plume core)”; “L4 (dx = 0.25 m) : 1 316 784 cells '
    '(near-wall transition)”; “L5 (dx = 0.125 m): 2 001 117 cells (wall boundary layer + slab)”. **controlDict:** '
    '“endTime 2000” … “deltaT 0.01” … “adjustTimeStep no” … “writeControl timeStep” … “writeInterval 100”.', size=9.0)

# ================================================================== Appendix G
n.h1('Appendix G — Principal document paths and revisions')
n.table(['Ref.', 'Document', 'Revision / date', 'Full path'], [
    ['A1', 'Statement of Work', 'SOW-01, signed 10/08/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Contracts/CFDME-2025-041_SOW_signed_20251008.pdf'],
    ['A2', 'Modeling Standards — Fire & Buoyant Flows', 'Rev 4, 08/15/2025',
     '/filesystem/Firm/Standards/CFDME_Modeling_Standards_Fire_rev4.pdf'],
    ['A3', 'QA Verification Standard — Mesh & Resolution', 'Rev 3, 07/01/2025',
     '/filesystem/Firm/QA/CFDME_QA_Verification_Standard_rev3.pdf'],
    ['A4', 'Units and Conversions SOP', 'Rev 2, 04/01/2025',
     '/filesystem/Firm/Standards/CFDME_Units_SOP_rev2.pdf'],
    ['A5', 'Validation QA Procedure', 'Rev 2, 05/01/2025',
     '/filesystem/Firm/QA/CFDME_Validation_Procedure_rev2.pdf'],
    ['A6', 'External Standards Digest', 'Rev 1, 09/01/2025',
     '/filesystem/Firm/Standards/CFDME_Standards_Digest_rev1.pdf'],
    ['A7', 'Peer-review checklist', 'Opened 10/09/2025',
     '/filesystem/Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx'],
    ['A8', 'Phase 1 scoping memo', 'Rev A, 10/08/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_scoping_memo_20251008.docx'],
    ['A9', 'Phase 1 report rev B', 'Rev B, 10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx'],
    ['A10', 'Three-grid study (D04)', '10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Case/verification/three_grid_study_outputs.txt'],
    ['A11', 'SnappyHexMesh log', '10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Case/logs/log.snappyHexMesh_20251009.txt'],
    ['A12', 'Solver log (D05)', '10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Case/logs/log.solve_20251009_attempt3.txt'],
    ['A13', 'Live controlDict', 'Undated',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Case/system/controlDict'],
    ['A14', 'Deliverable manifest', 'Last touched 10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Deliverables/CFDME-2025-041_deliverable_manifest.xlsx'],
    ['A15', 'Change order log', 'Last updated 10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Contracts/CFDME-2025-041_change_order_log.xlsx'],
    ['A16', 'Site meteorology', 'Records 2015-06-22 to 2024-05-25',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Data/site_met_avra_valley_2015-2024.csv'],
    ['A17', 'Geometry of record rev C', 'Rev C, 10/08/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS-WUI-01_revC.FCStd'],
    ['A18', 'Wind-load basis memo', '10/09/2025',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_windload_basis_memo.pdf'],
    ['A19', 'DWA case archive (not used)', '10/09/2025 (other project basis)',
     '/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Case/system_archive/OAS_case_setup_from_DWA.txt'],
], widths=[0.4, 1.55, 1.15, 3.7], font_size=8.0, align_center={0})
n.p('**Other records cited in §3 and Appendix A.3** (supporting only; not principal resolution documents; all project-relative paths are under `/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/`): '
    '`Reports/CFDME-2025-041_interim_summary_draft.docx` (draft, 10/09/2025); `Geometry/OAS-WUI-01_revD.FCStd` (rev D, '
    '10/09/2025); `Correspondence/20251009_Buckhalter_geometry_revD.eml` (10/09/2025); '
    '`Geometry/OAS_wall_assembly_section.png` (drawing Rev A, OAS-WA-305mm-DW); '
    '`Validation/burn_data_original_vs_revised.csv` (10/09/2025); '
    '`Correspondence/20251009_Rennert_revised_burn_data.eml` (10/09/2025); '
    '`Validation/RedButte_E119_test_report_20250924.pdf` (09/24/2025). Other-project records (Dry Wash Aerospace, '
    'Copperline HVAC, Firm HR, budget, staffing and HPC accounting) lie outside the CFDME-2025-041 project folder and '
    'are identified in Appendix A.3.', size=8.5)

# document core properties
cp = n.doc.core_properties
cp.title = 'CFDME-2025-041 — LES Resolution Basis — Peer-Review Item 4 (rev A)'
cp.subject = ('Resolution basis for Phase 1 report rev B: D*/dx, cell size, Pope resolved-TKE, probe location, ambient '
              'basis, and closure of peer-review item 4')
cp.author = 'Gordon Selby, PE — The CFD ME'
cp.last_modified_by = 'Gordon Selby, PE — The CFD ME'
cp.category = 'Internal peer-review record'
cp.comments = 'Internal — peer-review record; not for client transmission; no PE stamp. Revision A, 10/09/2025.'
cp.revision = 1
n.save(OUT)
print('saved', OUT)
