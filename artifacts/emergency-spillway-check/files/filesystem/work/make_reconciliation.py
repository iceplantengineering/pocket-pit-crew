# -*- coding: utf-8 -*-
import json
from decimal import Decimal, getcontext
getcontext().prec = 50

H = Decimal('0.70')
H32 = H ** Decimal('1.5')
def qw(Cb, L):
    return Decimal(str(Cb)) * Decimal(str(L)) * H32
def hfor(Cb, L, Q=Decimal('88.4')):
    return (Q / (Decimal(str(Cb)) * Decimal(str(L)))) ** (Decimal(2) / Decimal(3))

Q20_26 = qw('2.6', '20')
Q20_30 = qw('3.0', '20')
Q60_26 = qw('2.6', '60')
Q60_25 = qw('2.5', '60')
Q80_26 = qw('2.6', '80')
Q80_25 = qw('2.5', '80')
Q80_30 = qw('3.0', '80')
Q80_333 = qw('3.33', '80')
Lreq_26 = Decimal('88.4') / (Decimal('2.6') * H32)
Lreq_25 = Decimal('88.4') / (Decimal('2.5') * H32)
Lreq_30 = Decimal('88.4') / (Decimal('3.0') * H32)
H80 = hfor('2.6', '80')
WS80 = Decimal('2858.50') + H80
RES80 = Decimal('2859.20') - WS80
RES80in = RES80 * Decimal('12')
H80_25 = hfor('2.5', '80')
RES80_25 = (Decimal('2859.20') - (Decimal('2858.50') + H80_25)) * Decimal('12')
H80_30 = hfor('3.0', '80')
RES80_30 = (Decimal('2859.20') - (Decimal('2858.50') + H80_30)) * Decimal('12')
H60_26 = hfor('2.6', '60')
RES60_26 = (Decimal('2859.20') - (Decimal('2858.50') + H60_26)) * Decimal('12')

# storage
elev = [Decimal('2851.00'), Decimal('2852.00'), Decimal('2853.00'), Decimal('2854.00'),
        Decimal('2855.00'), Decimal('2856.00'), Decimal('2857.00'), Decimal('2857.91'),
        Decimal('2858.50'), Decimal('2859.20')]
area = [Decimal('29450'), Decimal('32380'), Decimal('35420'), Decimal('38600'), Decimal('41910'),
        Decimal('45340'), Decimal('48900'), Decimal('52250'), Decimal('54480'), Decimal('57180')]
cum = [Decimal('0')]
for i in range(1, len(elev)):
    inc = (area[i-1] + area[i]) / Decimal('2') * (elev[i] - elev[i-1]) / Decimal('43560')
    cum.append(cum[-1] + inc)
storage_100 = cum[7]
storage_crest = cum[8]
storage_top = cum[9]

# riprap
V = Decimal('19.98199189270179')
g = Decimal('32.2')
S = Decimal('2.65')
Cs = Decimal('0.5')
D50_req = Cs * V * V / (Decimal('2') * g * (S - Decimal('1')))
D50_req_in = D50_req * Decimal('12')

# apron
q = Q80_26 / Decimal('80')
V_ap = (Decimal('2') * g * Decimal('6.20')).sqrt()
y1 = q / V_ap
Fr = V_ap / (g * y1).sqrt()
y2 = Decimal('0.5') * y1 * ((Decimal('1') + Decimal('8') * Fr * Fr).sqrt() - Decimal('1'))
jump = Decimal('6.9') * y2

# swale
b = Decimal('12'); z = Decimal('3'); y = Decimal('2'); n = Decimal('0.035'); Ssw = Decimal('0.005')
A = b*y + z*y*y
P = b + Decimal('2')*y*(Decimal('1')+z*z).sqrt()
R = A/P
Qsw = (Decimal('1.486')/n)*A*(R**(Decimal('2')/Decimal('3')))*(Ssw.sqrt())
Csw = (Decimal('1.486')/n)*A*(R**(Decimal('2')/Decimal('3')))
Smin = (Decimal('88.4')/Csw)**2

# outlet works
A_or = Decimal('1.5'); Cd = Decimal('0.6'); center = Decimal('2851.50')
def orifice(ws):
    return Cd * A_or * (Decimal('2') * g * (Decimal(str(ws)) - center)).sqrt()
Qo_2855 = orifice('2855.00'); Qo_2857 = orifice('2857.00')
Qo_285791 = orifice('2857.91'); Qo_285850 = orifice('2858.50'); Qo_285920 = orifice('2859.20')
Qw1 = Decimal('27.9') - Qo_285791
Qw2 = Decimal('41.5') - Qo_285850
Rr = Qw2 / Qw1
dd = Decimal('0.59') / ((Rr ** (Decimal(2)/Decimal(3))) - Decimal('1'))
z_weir = Decimal('2857.91') - dd
Lw = Qw1 / (Decimal('3.0') * dd ** Decimal('1.5'))
Qw_top = Decimal('3.0') * Lw * (Decimal('2859.20') - z_weir) ** Decimal('1.5')
Qout_top = Qo_285920 + Qw_top
Q20_30 = qw('3.0', '20')
combined_top = Q20_30 + Qout_top

def s(x, nd=15):
    # readable decimal string
    t = format(x, 'f')
    if '.' in t:
        t = t.rstrip('0').rstrip('.')
    return t

recon = {
  "units": "U.S. Survey Feet and decimal parts (ft); elevations NAVD 88; flows cubic feet per second (cfs); storage acre-feet (ac-ft); rainfall inches (in); pipe and orifice dimensions inches (in); slopes percent (%); velocities feet per second (fps); unit discharge cfs/ft; dimensionless coefficients identified as such.",
  "authority": {
    "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf": "Governing for the design as drawn (Issued for First Submittal 08/21/2026; Revision triangle blank). Sheet C-9 is the sheet under review; C-6 contains the basin plan, exterior berm slopes (3H:1V) and spillway callout; C-1 contains the general notes, units and datum.",
    "Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf": "Governing current plan-check requirement. General Comment G-4 dated 10/09/2026 is the comment this memorandum answers.",
    "Reports-Studies/DSR_Master_Drainage_Study.pdf": "Governing accepted drainage basis. Revision 1 dated February 2022, accepted by CCRFCD 02/28/2022. Supplies the 88.4 cfs Phase 3 peak inflow (Appendix C-2), the 2,857.91 ft 100-year WSEL and the outlet rating 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft (Appendix D-2), and the Table 4-1 allocations.",
    "Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf": "Governing acceptance and amendment terms dated 02/28/2022. Confirms the 6.4 acre-foot Phase 3 allocation and the 78 cfs shared outfall cap, and lists the changes that require a formal amendment.",
    "Correspondence/Agency/TM-22-500041_Conditions_of_Approval_03142022.pdf": "Governing entitlement conditions dated 03/14/2022. Conditions 2 (drainage conformance / district re-review) and 3 (drainage easements on the final map) apply.",
    "Design-Drafting/Phase 3/DSR_Ph3_QAQC_Checklist.xlsx": "Internal pre-submittal checklist dated 08/18/2026 under QC-05 Rev. 4. Ignored as approval authority: it is a presence check only, does not check freeboard dimensioning/sizing/apron adequacy/riprap stability/outlet works, and item 29 mislabels C-9 Section B-B as an outlet swale section.",
    "Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx": "Supporting hydraulic calculation dated 07/2026; not an approved record. Used for the 2,857.91 ft tailwater/freeboard check and to identify the sensitivity-note error that calls the 2,858.50 ft spillway crest the highest physical water surface (the top of berm 2,859.20 ft is the physical limit).",
    "Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx": "Supporting hydrology dated 07/2026; source of the 88.4 cfs combined Phase 3 peak inflow. Its note explains that the SB-1 through SB-12 plan areas total 42.05 acres including 2.05 acres of adjacent half-width right-of-way.",
    "Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx": "Ignored. Marked 'PRELIMINARY - internal working file' dated 09/25/2026. Uses 65 percent impervious, 2.42 in 100-year 6-hour rainfall, 66.5-acre composite tributary, 8.1 acre-feet storage and a 6.0 cfs phase-specific release; inconsistent with the accepted MDS. If adopted, it would trigger an amendment.",
    "Correspondence/Agency/CC-PW_Ph2_Comments_1st_2nd.pdf": "Precedent only. The Phase 2 G-4 is a cross-lot drainage comment on Sheet C-3, not the spillway comment. Phase 2 G-2 (outlet detail reconciled to the drainage study) and G-3 (1.0-ft freeboard above the design HGL, dimensioned) inform the County's expectations.",
    "Correspondence/Agency/DSR_Ph3_Transmittal_Clearance_Log.xlsx": "Internal transmittal log opened 08/21/2026. 'CLEARED' means the package was assembled, internally QC-checked and released to the agency of record (log legend), not that the agency approved it.",
    "Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx": "Internal schedule dated 10/31/2026. Lists G-4 as 'In progress' and Outstanding Item 8 as 'RFCD confirmation of no changes to accepted Phase 3 detention allocation'.",
    "Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf": "Final map plan-check checkprint dated 08/21/2026, not recorded. Shows Parcel E at 2.04 acres and a 15-ft drainage easement only on the west line of Parcel D; no overflow swale or drainage easement from Parcel E to Windmill Lane.",
    "Tenders-Contracts/DSR_CCRs_CommonArea_Exhibit.pdf": "Recorded CC&Rs dated 12/23/2024 (Instrument No. 20241223-0004422, Book 175, Page 61). Article V / Section 5.1(e) impose HOA maintenance on all Common Area Improvements; Exhibit B currently lists Parcel B (the Phase 1/2 detention facility), not Parcel E.",
    "Reports-Studies/DSR_Geotechnical_Report.pdf": "Reference only. Bighorn Geosciences Report BGI-2021-1147 dated 10/22/2021; not a design of the east berm, weir foundation, apron or riprap.",
    "Correspondence/Agency/TM-22-500041_DetailedTeamReview_draft_conditions.pdf": "Ignored. Marked 'DRAFT - NOT FINAL - DO NOT CITE' dated 02/17/2022; superseded by the final Conditions of Approval dated 03/14/2022.",
    "Meeting Notes/DSR_Ph3_PreApp_Meeting_Notes.docx": "Context only. The 06/22/2026 Pre-Application notes record the District's statement that no fresh hydrology submittal is required if the Phase 3 plans match the volumes and outfall configuration in the district-approved MDS; that does not substitute for the FCD Letter or a written RFCD no-change confirmation."
  },
  "checks": [
    {
      "claim": "Freeboard between the 100-year water surface and the top of berm",
      "value": "1.29 ft",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Basin Notes: 2,859.20 ft - 2,857.91 ft)", "Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx (tailwater 2,857.91 ft; S-15 freeboard 1.29 ft)"],
      "status": "ok",
      "note": "2,859.20 ft - 2,857.91 ft = 1.29 ft exactly. The record criterion is 1.0 ft above the 100-year design HGL/WSEL (C-9 Basin Notes; Phase 2 Comment G-3). 1.29 ft exceeds 1.0 ft. The value is stated but not dimensioned on the current C-9; the revised C-9 must dimension it."
    },
    {
      "claim": "Emergency spillway crest offset above the 100-year water surface",
      "value": "0.59 ft",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Detail: 0.71 ft; C-9 Basin Notes: 0.60 ft)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (100-year WSEL 2,857.91 ft; crest 2,858.50 ft)"],
      "status": "mismatch",
      "note": "C-9 Detail states 0.71 ft; C-9 Basin Notes state 0.60 ft; exact arithmetic is 2,858.50 - 2,857.91 = 0.59 ft. Resolved to 0.59 ft; 0.71 ft is wrong and 0.60 ft is a rounded presentation. The revised C-9 must use 0.59 ft."
    },
    {
      "claim": "20.0-ft broad-crested weir capacity at the maximum head of 0.70 ft, Cb = 2.6",
      "value": "30.45442496584035 cfs (34.45070697493252 percent of 88.4 cfs)",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6 and C-9: weir length 20.0 ft; crest 2,858.50 ft; top of berm 2,859.20 ft)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (design overflow 88.4 cfs, Appendix C-2)"],
      "status": "ok",
      "note": "Computed Q = 2.6 x 20.0 ft x (0.70 ft)^1.5 = 30.45442496584035 cfs. At the upper-bound Cb = 3.0, Q = 35.139721114431173 cfs (39.750815740306756 percent). The 20.0-ft weir is undersized at both coefficients."
    },
    {
      "claim": "Minimum broad-crested weir length to pass 88.4 cfs at 0.70 ft head",
      "value": "58.0539610248134 ft at Cb = 2.6; 50.31343288817162 ft at Cb = 3.0; 60.37611946580594 ft at Cb = 2.5",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (88.4 cfs)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (0.70 ft head)"],
      "status": "ok",
      "note": "Computed L_req = 88.4 cfs / (Cb x 0.5856620185738529). The governing value at Cb = 2.6 is 58.0539610248134 ft; the upper-bound value at Cb = 3.0 is 50.31343288817162 ft; the lower-bound value at Cb = 2.5 is 60.37611946580594 ft. An 80.0-ft weir is adopted."
    },
    {
      "claim": "60.0-ft weir robustness at the maximum head of 0.70 ft",
      "value": "91.36327489752105 cfs at Cb = 2.6 (residual 0.1826265636362004 in); 87.84930278607793 cfs at Cb = 2.5 (fails)",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (0.70 ft head; 195-ft east berm)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (88.4 cfs design overflow)"],
      "status": "mismatch",
      "note": "The 60.0-ft weir is not robust across the normal broad-crested range: it fails at Cb = 2.5 and has only 0.1826265636362004 in of residual at Cb = 2.6. It is not adopted. The 80.0-ft weir is adopted."
    },
    {
      "claim": "80.0-ft broad-crested weir capacity at 0.70 ft head and water surface at 88.4 cfs, Cb = 2.6",
      "value": "121.8176998633614 cfs; H = 0.5652743596640105 ft; WSEL = 2,859.065274359664 ft; residual = 0.1347256403359895 ft = 1.616707684031874 in",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (crest 2,858.50 ft; top of berm 2,859.20 ft; 195-ft east berm)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (88.4 cfs design overflow)"],
      "status": "ok",
      "note": "Computed Q = 2.6 x 80.0 ft x (0.70 ft)^1.5 = 121.8176998633614 cfs, 37.80282789973009 percent above 88.4 cfs. At Q = 88.4 cfs, H = (88.4 / (2.6 x 80.0))^(2/3) = 0.5652743596640105 ft; WSEL = 2,859.065274359664 ft; residual = 0.1347256403359895 ft = 1.616707684031874 in. At Cb = 2.5 the residual is 1.437004856287198 in; at Cb = 3.0 it is 2.233927952797237 in; at Cb = 3.33 it is 2.648339070285991 in. All pass."
    },
    {
      "claim": "24-hour peak inflow basis",
      "value": "Not tabulated in the MDS; the 6-hour Phase 3 peak inflow is 88.4 cfs",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix C-2 and D-1)", "Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx (32.1 cfs 24-hour routed composite)"],
      "status": "ok",
      "note": "The MDS does not tabulate a 100-year 24-hour peak inflow. It tabulates the 24-hour peak outflow (27.9 cfs, Appendix D-1) and the 6-hour peak inflow (88.4 cfs, Appendix C-2). The preliminary calculation's 32.1 cfs is a 24-hour routed composite, not a direct inflow, and is below 88.4 cfs. The 88.4 cfs 6-hour peak is the governing spillway design flow on the record; any 24-hour inflow calculated by the drainage lead must be checked against it. The memo no longer compares 27.9 cfs outflow to 88.4 cfs inflow as a conservatism claim."
    },
    {
      "claim": "Phase 3 peak inflow is not the highest peak on the record",
      "value": "88.4 cfs Phase 3; 106.4 cfs Phase 2; 280.9 cfs site total",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix C-2)", "Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx"],
      "status": "ok",
      "note": "The 88.4 cfs is the Phase 3 routed peak inflow. The MDS also reports 106.4 cfs for Phase 2 and 280.9 cfs site-wide; those values are for other tributary areas and do not size the Phase 3 emergency spillway. The memo limits the statement to the Phase 3 peak inflow."
    },
    {
      "claim": "C-9 average-end-area storage at the 100-year water surface 2,857.91 ft",
      "value": "6.401475 acre-feet (C-9 table reports 6.40 acre-feet)",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Storage Summary Table contour areas)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (Table 4-1 allocation 6.4 acre-feet; Appendix D-2 6.40 acre-feet)"],
      "status": "ok",
      "note": "Average-end-area recomputation gives 6.401474977042991 acre-feet, 0.001474977 acre-feet (64.2 cf) above the 6.4 acre-foot allocation (0.023 percent). The table's 6.40 is a 0.01 acre-foot rounding. The provided storage meets the allocation."
    },
    {
      "claim": "C-9 average-end-area storage at the spillway crest 2,858.50 ft and top of berm 2,859.20 ft",
      "value": "7.124279 acre-feet at 2,858.50 ft; 8.021455 acre-feet at 2,859.20 ft",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Storage Summary Table)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2 7.12 and 8.02 acre-feet)"],
      "status": "ok",
      "note": "The exact values are 7.1242791551882565 and 8.021455463727968 acre-feet; the C-9 table rounds to 7.12 and 8.02. The 7.12 label '(freeboard reserve)' is technically wrong: 7.12 acre-feet is the emergency storage to the spillway crest. The emergency storage is 7.124279 - 6.401475 = 0.722804 acre-feet. Freeboard storage from 2,857.91 to 2,859.20 ft is 8.021455 - 6.401475 = 1.619980 acre-feet."
    },
    {
      "claim": "Table A-4 C-9 table cumulative column",
      "value": "0.00, 0.71, 1.49, 2.34, 3.26, 4.26, 5.34, 6.40, 7.12, 8.02 acre-feet",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Storage Summary Table)"],
      "status": "ok",
      "note": "Table A-4 now reproduces the C-9 rounded cumulative values in the C-9 column and the exact average-end-area values in the exact column. The previous version incorrectly placed the exact values in the C-9 column."
    },
    {
      "claim": "Phase 3 detention allocation",
      "value": "6.4 acre-feet",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Table 4-1)", "Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9)"],
      "status": "ok",
      "note": "All three records agree: 6.4 acre-feet for Phase 3 (40.0 acres, 42 percent impervious). The C-9 table reports 6.40 acre-feet at 2,857.91 ft; the exact average-end-area value is 6.401475 acre-feet."
    },
    {
      "claim": "100-year water surface at the Phase 3 basin",
      "value": "2,857.91 ft NAVD 88",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Section A-A' and Basin Notes)", "Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx (tailwater and S-15 freeboard)"],
      "status": "ok",
      "note": "All records agree on 2,857.91 ft. It is 1.29 ft below the top of berm 2,859.20 ft and 0.59 ft below the spillway crest 2,858.50 ft."
    },
    {
      "claim": "Shared outfall 100-year discharge cap",
      "value": "Q100 <= 78 cfs",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Section 5.2)", "Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-1 General Note 5)"],
      "status": "ok",
      "note": "All three records agree on the 78 cfs cap for the full 140-acre site. The memo does not compute a phase-specific outfall discharge; the preliminary detention calculation's 6.0 cfs phase-specific release is contrary to MDS Section 5.3 and the FCD Letter."
    },
    {
      "claim": "Phase 3 tributary area",
      "value": "40.0 acres gross parcel (42.05 acres storm drain sub-basin total)",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Table 4-1 and Appendix B)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-1 General Note 4 and C-4 through C-7 sub-basin tables)", "Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx"],
      "status": "ok",
      "note": "The accepted MDS Table 4-1 Phase 3 tributary area is 40.0 acres. The C-4 through C-7 SB-1 through SB-12 sub-basin areas sum to 42.05 acres because they include 2.05 acres of adjacent half-width right-of-way per CCRFCD methodology; the Hydrology Worksheet states this is not a boundary discrepancy. The 40.0-acre gross parcel basis is unchanged."
    },
    {
      "claim": "Phase 3 impervious cover",
      "value": "42 percent",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Table 4-1 and Appendix B)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-1 General Note 4)", "Reports-Studies/DSR_Ph3_Hydrology_Worksheet.xlsx"],
      "status": "ok",
      "note": "All three records agree on 42 percent area-weighted impervious cover. The preliminary detention calculation's 65 percent is not adopted."
    },
    {
      "claim": "Preliminary detention calculation storage and hydrologic basis",
      "value": "8.1 acre-feet vs accepted 6.4 acre-feet; 65 percent vs 42 percent; 2.42 in vs 2.38 in; 66.5-acre composite vs 40.0-acre Phase 3; 6.0 cfs phase-specific release",
      "sources": ["Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx", "Reports-Studies/DSR_Master_Drainage_Study.pdf"],
      "status": "mismatch",
      "note": "The preliminary workbook is marked 'PRELIMINARY - internal working file' and is not adopted. It changes the impervious cover, rainfall depth, tributary area, storage and release rate. If adopted, it would require a formal Master Drainage Study amendment under the FCD Letter and MDS Sections 4.4 and 7.3. It must not be transmitted as the G-4 basis."
    },
    {
      "claim": "Riprap stability for the 19.98199189270179 fps toe velocity",
      "value": "D50_req = 1.878787878787879 ft = 22.54545454545455 in; specified 24-in D50, 36-in blanket",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (apron toe 2,853.00 ft; C-6 SD-402)", "USACE EM 1110-2-1601; computed"],
      "status": "ok",
      "note": "USACE EM 1110-2-1601: D50 = Cs x V^2 / [2g(S-1)] with Cs = 0.5 (dimensionless, includes a safety factor of 2), S = 2.65 (dimensionless), g = 32.2 ft/s^2, and V = 19.98199189270179 fps. D50_req = 0.5 x 399.2800000000001 / 106.26 = 1.878787878787879 ft = 22.54545454545455 in. The specified 24-in D50 provides a 1.064516129 (6.45 percent) margin; the 36-in blanket is 1.5 x D50. The memo deletes the 'or provide the increased size/thickness' option and commits to the 24-in D50, 36-in blanket."
    },
    {
      "claim": "Apron length versus 3H:1V exterior berm slope",
      "value": "16.5 ft required; 20.0 ft provided",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6: exterior berm slopes 3H:1V; crest 2,858.50 ft; apron toe 2,853.00 ft)"],
      "status": "ok",
      "note": "5.50-ft drop x 3H:1V = 16.5 ft horizontal. A 15-ft apron would end at 2,853.50 ft, not 2,853.00 ft. The revised apron is 80 ft wide x 20 ft long; the first 16.5 ft is on the 3H:1V exterior berm and the remaining 3.5 ft is at the toe. The 20-ft length retains the current 20-ft flow-direction dimension and is not a reduction."
    },
    {
      "claim": "Apron hydraulic jump containment",
      "value": "Estimated jump length 9.226357064218682 ft < 20.0 ft apron",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (apron toe 2,853.00 ft)", "Computed"],
      "status": "ok",
      "note": "Q80 at Cb = 2.6 = 121.8176998633614 cfs; q = 1.5227212482920175 cfs/ft; V = 19.98199189270179 fps; y1 = 0.07620467751506672 ft; Fr = 12.756162051829185; y2 = 1.3371531977128524 ft; jump = 6.9 x y2 = 9.226357064218682 ft. The 20-ft apron contains the jump."
    },
    {
      "claim": "Overflow swale capacity",
      "value": "212.7706342443014 cfs at 0.5 percent slope (12-ft bottom, 3H:1V, 2.5-ft depth, n = 0.035); normal depth 1.863056881976393 ft; freeboard 0.6369431180236071 ft (7.643317416283285 in) at 121.8176998633614 cfs",
      "sources": ["Computed from the recommended swale geometry", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (design overflow 88.4 cfs; 80-ft weir maximum 121.8176998633614 cfs)"],
      "status": "ok",
      "note": "Manning capacity 212.7706342443014 cfs > 121.8176998633614 cfs. At Q = 121.8176998633614 cfs the normal depth is 1.863056881976393 ft, velocity 3.717396775259914 fps, freeboard 0.6369431180236071 ft (7.643317416283285 in), which meets a 0.5-ft minimum. Minimum slope for 121.8176998633614 cfs at 2.5-ft depth is 0.1638956465973703 percent; the revised C-9 must show the actual profile and verify the slope. A 40-ft riprap-lined apron-to-swale transition is specified."
    },
    {
      "claim": "Outlet works as drawn: orifice-only capacity at 2,857.91 ft",
      "value": "18.28582073629729 cfs (orifice) vs 27.9 cfs required by MDS D-2",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (12-in x 18-in orifice plate, center 2,851.50 ft)", "Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2 27.9 cfs at 2,857.91 ft)"],
      "status": "mismatch",
      "note": "The C-9 outlet detail shows only the 12-in x 18-in orifice plate; it does not show the second-stage weir required by MDS D-2. With Cd = 0.6 (dimensionless), the orifice passes 18.28582073629729 cfs at 2,857.91 ft, not 27.9 cfs. The missing second-stage weir must be added to the C-9."
    },
    {
      "claim": "Second-stage weir geometry to match MDS D-2 at 2,857.91 and 2,858.50 ft",
      "value": "Crest 2,857.13062603536 ft; length 4.657706516946905 ft; Cw = 3.0 (dimensionless); total 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (orifice geometry)"],
      "status": "ok",
      "note": "Required weir flows: 27.9 - 18.28582073629729 = 9.614179263702709 cfs at 2,857.91 ft; 41.5 - 19.108846119009907 = 22.391153880990093 cfs at 2,858.50 ft. Solving the two-point weir equation gives crest 2,857.13062603536 ft and length 4.657706516946905 ft with Cw = 3.0. The combined outlet passes 27.9 cfs at 2,857.91 ft and 41.5 cfs at 2,858.50 ft, matching MDS D-2."
    },
    {
      "claim": "MDS D-2 intermediate stages",
      "value": "At 2,855.00 ft: MDS 12.6 cfs vs computed orifice 13.511994671402146 cfs. At 2,857.00 ft: MDS 23.1 cfs vs computed orifice 16.938181720597993 cfs (second-stage weir not active).",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (orifice geometry)"],
      "status": "mismatch",
      "note": "The single second-stage weir that matches the two governing MDS D-2 points does not reproduce the intermediate MDS D-2 stages at 2,855.00 and 2,857.00 ft. The revised C-9 must either add a lower-stage weir or revise MDS D-2. A revised MDS D-2 table is a storage-indication input change and requires an amendment."
    },
    {
      "claim": "Outlet discharge at the top of berm 2,859.20 ft and 20-ft weir outlet-credit check",
      "value": "As-drawn combined 50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs; completed-outlet combined 92.09197833381091 cfs = 104.1764460789716 percent of 88.4 cfs (both at Cb = 2.6)",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2)", "Section 9.4 outlet works; computed"],
      "status": "ok",
      "note": "The MDS D-2 has no outlet value at 2,859.20 ft ('-'). As-drawn at the top of berm: 20.0-ft weir at Cb = 2.6 (30.45442496584035 cfs) + existing 12-in x 18-in orifice at 20.04152688793945 cfs = 50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs. Completed outlet at the top of berm: 61.63755336797056 cfs + 20.0-ft weir at Cb = 2.6 = 92.09197833381091 cfs = 104.1764460789716 percent of 88.4 cfs. The 20-ft weir passes only with outlet credit at the top of berm; it fails the governing blocked-outlet check (30.45442496584035 cfs at Cb = 2.6). The memo no longer claims the 20-ft weir fails under both flow bases."
    },
    {
      "claim": "Master Drainage Study amendment determination",
      "value": "An amendment is required",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-2)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (Outlet Control Structure detail)", "Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf"],
      "status": "mismatch",
      "note": "The G-4 spillway detail changes alone are detail-level, but the C-9 outlet works cannot reproduce the MDS D-2 stage-discharge. The existing 12-in x 18-in orifice passes 13.511994671402146 cfs at 2,855.00 ft (MDS 12.6 cfs) and 16.938181720597993 cfs at 2,857.00 ft (MDS 23.1 cfs). A complete multi-stage outlet requires a resized low-flow orifice and additional weir stage(s), changing the storage-indication input, which the FCD Letter lists as an amendment trigger. The amendment must include the complete outlet rating and a rerun of the 100-year 24-hour routing to confirm 2,857.91 ft."
    },
    {
      "claim": "As-drawn combined capacity at the top of berm",
      "value": "50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (20.0-ft weir; 12-in x 18-in orifice)", "Computed"],
      "status": "ok",
      "note": "20.0-ft weir at Cb = 2.6 passes 30.45442496584035 cfs; the existing orifice at 2,859.20 ft passes 20.04152688793945 cfs; combined 50.4959518537798 cfs = 57.12211748165136 percent of 88.4 cfs. This is the as-drawn/completed-outlet basis, not the governing blocked-outlet check."
    },
    {
      "claim": "Apron geometry and hydraulic jump containment",
      "value": "26.0-ft apron = 16.5 ft on the 3H:1V slope + 9.5 ft flat; jump 9.226357064218682 ft < 9.5 ft flat",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6 exterior berm 3H:1V; crest 2,858.50 ft; apron toe 2,853.00 ft)", "Computed"],
      "status": "ok",
      "note": "The 5.50-ft drop requires 16.5 ft horizontally at 3H:1V; a 15-ft apron would end at 2,853.50 ft. The 26-ft apron provides 9.5 ft flat at the toe, which exceeds the 9.226357064218682-ft estimated jump. The previous 20-ft total comparison was invalid because only 3.5 ft was flat."
    },
    {
      "claim": "Conditions of Approval Condition 20 - CC&Rs and common-area maintenance exhibit",
      "value": "Phase 3 Supplemental Declaration under CC&R Section 3.3 and updated Exhibit B (Parcel E) recorded with FM-26-100290",
      "sources": ["Correspondence/Agency/TM-22-500041_Conditions_of_Approval_03142022.pdf (Condition 20)", "Tenders-Contracts/DSR_CCRs_CommonArea_Exhibit.pdf (Section 3.3, Exhibit B)"],
      "status": "mismatch",
      "note": "Condition 20 requires the CC&Rs and a common-area maintenance exhibit to be recorded concurrently with the Final Map for the applicable phase. The 2024 CC&Rs apply automatically under Section 3.2(c), but a Phase 3 Supplemental Declaration under Section 3.3 and an updated Exhibit B listing Parcel E are required. The memo commits to recording them with FM-26-100290."
    },
    {
      "claim": "Physical fit and clearances",
      "value": "80.0-ft weir + 15-ft ramp + 12-ft gate within 195-ft east berm; 44 ft clear each side; 10 ft minimum from ramp/gate; 5 ft from Parcel E boundary; 5 ft horizontal / 2 ft vertical at Line B/30-in RCP",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6 east berm 195 ft; 15-ft access ramp; 12-ft gate; Parcel E 2.04 acres; Line B corridor)", "Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf"],
      "status": "mismatch",
      "note": "The current C-6/C-9 do not dimension the ramp, gate, Parcel E boundary or Line B/30-in RCP, so the fit is not demonstrated. The revised C-6/C-9 must show a dimensioned plan and section with the required clearances. The 80-ft weir fits the 195-ft berm with 44 ft clear each side after the 27-ft ramp/gate width."
    },
    {
      "claim": "Minor corrections",
      "value": "0.000020 acre-feet = 0.8712 cf; 0.60 ft = 0.01-ft error; 8.02 acre-feet = total storage to top of berm with 1.619980 acre-feet freeboard storage; 2,850.75-ft stub unconfirmed",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Basin Notes and Storage Summary Table)", "Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf", "Phase 2 as-builts (SD-12 invert out 2,843.77 ft; SD-1 outfall invert 2,830.67 ft)"],
      "status": "mismatch",
      "note": "The memo corrects the 0.000020 acre-feet conversion to 0.8712 cf; treats 0.60 ft as a 0.01-ft error rather than rounding; relabels 8.02 acre-feet as total storage to top of berm with 1.619980 acre-feet freeboard storage; and flags the 2,850.75-ft stub invert as unconfirmed by the Phase 2 as-builts (SD-12 invert out 2,843.77 ft; SD-1 outfall invert 2,830.67 ft)."
    },
    {
      "claim": "MDS phase flow balance",
      "value": "92.7 + 114.3 + 96.8 = 303.8 cfs (arithmetic); 86.1 + 106.4 + 88.4 = 280.9 cfs (routed); 21.4 + 28.7 + 27.9 = 78.0 cfs (peak outflow)",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix C-2 and Appendix D-1)"],
      "status": "ok",
      "note": "The phase flow totals close: the arithmetic sum of the Phase 1/2/3 sub-basin peaks is 303.8 cfs; the routed peaks sum to 280.9 cfs; the phase peak outflows sum to 78.0 cfs, matching the 78 cfs shared outfall cap. The Phase 3 routed peak is 88.4 cfs."
    },
    {
      "claim": "MDS Table 4-1 phase allocation totals",
      "value": "4.2 + 5.8 + 6.4 = 16.4 acre-feet",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Table 4-1)", "Correspondence/Agency/FCD_MDS_Acceptance_Letter.pdf"],
      "status": "ok",
      "note": "Phase allocations 4.2 (Phase 1) + 5.8 (Phase 2) + 6.4 (Phase 3) = 16.4 acre-feet total, matching the MDS and the FCD Letter."
    },
    {
      "claim": "MDS Appendix D-1 peak outflow totals",
      "value": "21.4 + 28.7 + 27.9 = 78.0 cfs",
      "sources": ["Reports-Studies/DSR_Master_Drainage_Study.pdf (Appendix D-1)"],
      "status": "ok",
      "note": "The sum of the phase peak outflows equals 78.0 cfs, matching the sharing of the 78 cfs outfall cap at build-out."
    },
    {
      "claim": "QA/QC Checklist item 29 - C-9 Section B-B described as an outlet swale section",
      "value": "C-9 Section B-B is the transverse basin section; no outlet swale section exists on C-9",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_QAQC_Checklist.xlsx (item 29)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 Section B-B)"],
      "status": "mismatch",
      "note": "Resolved to C-9. Section B-B is titled 'Transverse (North-South), Through Basin Midpoint.' The QA/QC item is a false positive and does not close the G-4 requirement for an overflow swale section."
    },
    {
      "claim": "Transmittal Clearance Log status for the storm sewer / C-9 package",
      "value": "CLEARED",
      "sources": ["Correspondence/Agency/DSR_Ph3_Transmittal_Clearance_Log.xlsx", "Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf (G-4)"],
      "status": "mismatch",
      "note": "The log legend defines CLEARED as package assembly, internal QC and release to the agency of record, not agency approval. The County's 10/09/2026 letter keeps G-4 open. Resolved to the G-4 Letter; CLEARED cannot be cited as approval."
    },
    {
      "claim": "Storm Drain HGL Workbook sensitivity note - highest physical water surface in the basin",
      "value": "2,859.20 ft top of berm (not 2,858.50 ft spillway crest)",
      "sources": ["Reports-Studies/DSR_Ph3_StormDrain_HGL.xlsx (Inputs tab, sensitivity note)", "Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 top of berm 2,859.20 ft; crest 2,858.50 ft)"],
      "status": "mismatch",
      "note": "The HGL note calls 2,858.50 ft 'the highest water surface the basin can physically hold.' The top of berm 2,859.20 ft is the physical limit; the crest only controls if the spillway has adequate capacity, which the 20.0-ft weir does not. Resolved to C-9; the HGL sensitivity should be rerun at 2,859.20 ft if relied on."
    },
    {
      "claim": "Detention parcel designation",
      "value": "Parcel E on the Phase 3 civil sheets and Final Map; Parcel B in the recorded CC&R Exhibit B",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6 and C-9)", "Design-Drafting/Survey/DSR_Ph3_FinalMap_FM-26-100290_checkprint.pdf", "Tenders-Contracts/DSR_CCRs_CommonArea_Exhibit.pdf"],
      "status": "mismatch",
      "note": "Parcel E is the Phase 3 detention facility. The recorded CC&R Exhibit B lists Parcel B (the Phase 1/2 shared detention facility). The CC&Rs apply automatically to the Phase 3 final map parcels under Section 3.2(c); Exhibit B should be updated to add Parcel E so the maintenance obligation is unambiguous."
    },
    {
      "claim": "Phase 2 G-4 versus Phase 3 G-4",
      "value": "Different comments",
      "sources": ["Correspondence/Agency/CC-PW_Ph2_Comments_1st_2nd.pdf (Phase 2 G-4: cross-lot drainage arrows)", "Correspondence/Agency/CC-PW_1stReview_Comments_10092026.pdf (Phase 3 G-4: emergency spillway)"],
      "status": "ok",
      "note": "The Phase 2 G-4 was a cross-lot drainage comment on Sheet C-3, resolved 11/07/2022. The governing spillway comment is the Phase 3 G-4 dated 10/09/2026. The memo distinguishes them."
    },
    {
      "claim": "80.0-ft weir fits within the east berm",
      "value": "80.0 ft <= 195.0 ft",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-6: basin width at top of berm 195 ft; emergency spillway on east berm)", "Computed"],
      "status": "ok",
      "note": "The east berm is 195 ft long (C-6 Section B-B transverse width). The 80.0-ft weir fits with 115 ft of berm remaining. No basin geometry change is needed."
    },
    {
      "claim": "Apron width versus weir length",
      "value": "80 ft wide apron = 80.0 ft weir length; 20 ft long >= 16.5 ft 3H:1V slope distance",
      "sources": ["Design-Drafting/Phase 3/DSR_Ph3_Improvement_Plans_C1-C9.pdf (C-9 current apron callout 15 ft x 20 ft; C-6 3H:1V exterior berm)", "Computed design"],
      "status": "ok",
      "note": "The current 15 ft x 20 ft callout is ambiguous and, at 20 ft maximum, cannot match the 80.0-ft weir. The revised apron is 80 ft wide x 20 ft long; the 20-ft flow-direction dimension retains the current 20-ft dimension and covers the 16.5-ft 3H:1V slope distance."
    }
  ],
  "open_questions": [
    "The applicable edition of the CCRFCD Hydrologic Criteria and Drainage Design Manual was not in the record set. The freeboard criterion applied is the record criterion (1.0 ft above the 100-year design HGL/WSEL, per C-9 Basin Notes and Phase 2 Comment G-3). If the RFCD manual edition contains a different freeboard criterion, the drainage lead must verify compliance before resubmittal.",
    "The Windmill Lane gutter elevation, the receiving storm drain inlet capacity, and the available right-of-way or easement width for the overflow swale are not in the record. The revised C-9 must show the actual profile and demonstrate that the 12-ft x 2.5-ft swale has at least 0.1638956465973703 percent slope, or widen/deepen it.",
    "RFCD's re-acceptance of the required amendment is not yet in hand. The amendment-required disposition in this memorandum is based on the record and on the required complete multi-stage outlet/100-year reroute; the amendment must be submitted to RFCD before the 11/30/2026 resubmittal.",
    "The Final Map and the CC&R Exhibit B use different parcel designations for the detention facility (Parcel E on the Final Map; Parcel B in the recorded CC&R exhibit). Conditions of Approval Condition 20 requires the CC&Rs and a common-area maintenance exhibit to be recorded with the Final Map; a Phase 3 Supplemental Declaration under CC&R Section 3.3 and an updated Exhibit B listing Parcel E are required.",
    "The C-9 outlet works as drawn does not reproduce all MDS D-2 stages (12.6 cfs at 2,855.00 ft vs 13.511994671402146 cfs; 23.1 cfs at 2,857.00 ft vs 16.938181720597993 cfs). An MDS amendment is required to design the complete multi-stage outlet (resized low-flow orifice and additional weir stage(s)) and rerun the 100-year 24-hour storage-indication routing to confirm 2,857.91 ft."
  ]
}
with open('/filesystem/output/reconciliation.json','w') as f:
    json.dump(recon, f, indent=2, ensure_ascii=False)
print('wrote /filesystem/output/reconciliation.json')
print('checks:', len(recon['checks']), 'open_questions:', len(recon['open_questions']))
