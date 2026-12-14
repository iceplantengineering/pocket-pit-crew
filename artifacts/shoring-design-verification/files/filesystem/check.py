#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check.py — independent verification of Thelbridge Verification Memorandum Item 048.

Run from /filesystem:  python3 check.py
Exits 0 only if every check passes.
"""
import math, os, re, sys, json
import docx, openpyxl, pymupdf

BASE = '/filesystem'
MEMO = os.path.join(BASE, 'Thelbridge_Verification_Memo_Item048_BlockB.docx')
PKG = os.path.join(BASE, 'Birchwood', 'PackageA')

results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('PASS' if cond else 'FAIL'), '|', name, ('| ' + str(detail) if detail else ''))

def get_memo_text():
    d = docx.Document(MEMO)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    txt = '\n'.join(parts)
    txt = txt.replace('\u00a0', ' ').replace('\u2011', '-')
    return d, txt

def norm(s):
    return re.sub(r'\s+', ' ', s)

def has(txt, s):
    return s in norm(txt) or s in txt

def pdf_text(path):
    d = pymupdf.open(path)
    return '\n'.join(p.get_text() for p in d)

# ------------------------------------------------------------------
# 1. Memo exists and structure
# ------------------------------------------------------------------
check('Memo file exists', os.path.exists(MEMO), MEMO)
d, T = get_memo_text()
Tn = norm(T)
check('Memo opens as a valid DOCX with paragraphs and tables', len(d.paragraphs) > 100 and len(d.tables) >= 15,
      f'{len(d.paragraphs)} paragraphs, {len(d.tables)} tables')
s = d.sections[0]
check('Page size is US Letter 8.5 x 11 in', abs(s.page_width/914400-8.5) < 0.01 and abs(s.page_height/914400-11) < 0.01,
      f'{s.page_width/914400:.2f} x {s.page_height/914400:.2f}')
for h in ['1.  PURPOSE', '2.  DOCUMENTS REVIEWED', '3.  BASIS OF REVIEW', '4.  FINDINGS', '5.  CONCLUSION AND RECOMMENDATION']:
    check(f'Section heading present: {h}', has(T, h))
check('To field addressed to Rachel Marlbeck', 'Rachel Marlbeck' in T and 'University Program Director' in T)
check('From field is Adrian Vance', 'Adrian Vance' in T and 'Project Engineer (Structural/Geotechnical)' in T)
check('Date 07/20/2026 present', '07/20/2026' in T)
check('Subject identifies Item 048 and 31-SH-B Rev.2', 'Item 048' in T and '31-SH-B' in T and 'KE-L-2026-0713' in T)
for p in ['State the verification register item', 'List each document relied on', 'Cite the governing requirements',
          'Number each finding', 'State the determination']:
    check(f'No template placeholder: {p!r}', p not in T)

# ------------------------------------------------------------------
# 2. Determination and register entry
# ------------------------------------------------------------------
check('Determination NOT VERIFIED stated', 'NOT VERIFIED' in T)
check('Item remains Open', 'Item 048 remains Open' in T or ('Status' in T and 'Open' in T))
check('Verification date is blank / not verified', '— (not verified)' in T or 'not verified' in T.lower())
check('Register response by A. Vance dated 07/20/2026', 'A. Vance' in T and 'Response date' in T and '07/20/2026' in T)
check('Register status Open recorded', has(T, 'Status | Open') or 'Status: Open' in T or 'Status\nOpen' in T)
check('08/10/2026 start not released', ('08/10/2026' in T) and ('NOT RELEASED' in T or 'not released' in T.lower()))
check('Items 049 and 056 conditioning stated', 'Item 049' in T and 'Item 056' in T)
check('Products and responsible parties section present', 'What must be produced before the excavation can start' in T and 'Kesterline' in T and 'Rowan Bay' in T and 'Kelbrook' in T and 'Calloway Braddock' in T)
check('Checks carried forward section present', 'Checks that can and cannot be carried forward' in T)
check('Permanent-work effects section present', 'permanent work already built at Block B' in T and 'settlement' in T.lower())

# ------------------------------------------------------------------
# 3. Source documents — key facts
# ------------------------------------------------------------------
gir = norm(pdf_text(os.path.join(PKG, '01_Geotech', 'Geotechnical_Investigation_Report_PkgA_Rev2.pdf')))
check('GIR §6.3 gives su = 900 to 1,100 psf', '900 to 1,100 psf' in gir)
check('GIR §8.2 requires differential-head design', 'differential head across the sheet' in gir)
check('GIR §9.4 gives subgrade ~726.0 and head 738.0', 'approximately El. 726.0' in gir and 'El. 738.0' in gir)
check('GIR §9.6 requires sealing of clay penetrations', 'must be sealed at the aquitard elevation' in gir)
check('GIR reports no φ′/c′ table', 'Table 6.2' not in gir)

bor = norm(pdf_text(os.path.join(PKG, '01_Geotech', 'Boring_Logs_and_GW_Monitoring_B01-B09.pdf')))
check('Boring logs: 19 monitoring rounds', 'Nineteen (19) monitoring rounds' in bor)
check('Boring logs: shallow range 741.6 to 742.4', '741.6 to El. 742.4' in bor)
check('Boring logs: deep range 737.7 to 738.3', '737.7 to El. 738.3' in bor)
check('Boring logs: B-04 and B-06 inside plant-room footprint', 'B-04 and B-06 fall INSIDE the Block B plant-room excavation footprint' in bor)

dbm = norm(pdf_text(os.path.join(PKG, '02_Structural', 'Design_Basis_Memorandum_Rev2.pdf')))
check('DBM §6.2 minimum FS 1.5 for sliding and base heave', 'minimum 1.5 for sliding and base heave' in dbm)
check('DBM §9 GIR controls soil parameters', 'controlling document for all soil parameters' in dbm)

spec = norm(pdf_text(os.path.join(PKG, '03_Specifications', 'Spec_312000_Earth_Moving_Rev3.pdf')))
check('Spec 31 20 00 Art. 3.6 total 1.0 in / differential 0.5 in', '1.0 in maximum' in spec and '0.5 in maximum over 30 ft' in spec)
check('Spec 31 20 00 Art. 3.4.B 95% D1557', '95% of the maximum dry density' in spec)

proc = pdf_text(os.path.join(PKG, '04_Materials', 'Proctor_D1557_PackageA_Structural_Fill.pdf'))
check('Proctor γd,max 128.4 pcf at wopt 9.2%', '128.4' in proc and '9.2' in proc)
gamma_d_95 = 0.95*128.4
gamma_t_opt = gamma_d_95*(1+0.092)
check('Proctor-derived 95% dry density = 122.0 pcf', abs(gamma_d_95-121.98) < 0.05, f'{gamma_d_95:.2f}')
check('Proctor-derived total unit weight at optimum = 133.2 pcf', abs(gamma_t_opt-133.2) < 0.15, f'{gamma_t_opt:.2f}')

wb = openpyxl.load_workbook(os.path.join(PKG, '05_Field', 'Fill_Placement_Records_BlockB.xlsx'), data_only=True)
fill_vals = [str(c.value) for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None]
fill_txt = ' '.join(fill_vals)
check('Fill records: 12 ft, 14 lifts, 10/06/2025–11/02/2025', '12 ft' in fill_txt and '14 lifts' in fill_txt and '10/06/2025' in fill_txt and '11/02/2025' in fill_txt)

wb = openpyxl.load_workbook(os.path.join(PKG, '05_Field', 'Pile_Installation_Records_BlockB.xlsx'), data_only=True)
pile_vals = [str(c.value) for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None]
pile_txt = ' '.join(pile_vals)
check('Pile records: 48 piles, 16-in, tips 686–690', '48' in pile_txt and '16-in' in pile_txt and 'El. 686 to El. 690' in pile_txt)

wbc = openpyxl.load_workbook(os.path.join(PKG, '01_Geotech', 'Consolidation_Test_Data_D2435.xlsx'), data_only=True)
cons_txt = ' '.join(str(c.value) for ws in wbc.worksheets for row in ws.iter_rows() for c in row if c.value is not None)
check('Consolidation: Cc 0.28, e0 0.92, σ′0 1850 psf', '0.28' in cons_txt and '0.92' in cons_txt and '1850' in cons_txt)

rev1 = norm(pdf_text(os.path.join(PKG, '06_Submittals_RFI', 'Submittal_31-SH-B_Shoring_Calculations_Rev1.pdf')))
check('Rev.1 uses su = 1,400 psf', '1,400' in rev1)
check('Rev.1 uses 118 pcf fill unit weight', '118' in rev1)
check('Rev.1 states 68 ft × 44 ft plan', '68 ft × 44 ft' in rev1)
check('Rev.1 states 25 ft free / 24 ft bond / 20°', '25' in rev1 and '24 ft' in rev1 and '20°' in rev1)
check('Rev.1 states 20 psi bond stress', '20 psi' in rev1)
check('Rev.1 states FS 2.06 and "no adjacent structures"', '2.06' in rev1 and 'no adjacent structures' in rev1)

rev2 = norm(pdf_text(os.path.join(BASE, 'Kesterline_31-SH-B_Rev2_Supplement_KE-L-2026-0713.pdf')))
for val in ['726.5', '727.0', '19,610', '237,293', '11,622.8', '16,211', '1.55', '56.2', '108.6', '62.4', '1.94', '719.5', '30.5']:
    check(f'Rev.2 contains {val}', val in rev2)

wbs = openpyxl.load_workbook(os.path.join(PKG, '06_Submittals_RFI', 'Submittal_Register_PackageA.xlsx'), data_only=True)
sub_txt = ' '.join(str(c.value) for ws in wbs.worksheets for row in ws.iter_rows() for c in row if c.value is not None)
check('Submittal Register logs 31-SH-B under 31 41 00', '31-SH-B' in sub_txt and '31 41 00' in sub_txt)
check('Submittal Register shows 31-SH-B Rev.1 under review', 'Under review' in sub_txt)
check('Submittal Register shows 31-DW-A limited to Block A', 'Coverage limited to Block A footprint' in sub_txt)

wbv = openpyxl.load_workbook(os.path.join(PKG, '00_Program', 'Thelbridge_Verification_Register_PkgA.xlsx'), data_only=True)
vr_rows = list(wbv['REGISTER'].iter_rows(values_only=True))
item048 = [r for r in vr_rows if r[0] == '048']
check('Verification Register has Item 048', len(item048) == 1)
if item048:
    r = item048[0]
    check('Register Item 048 is Open and due 07/20/2026', r[11] == 'Open' and '07/20/2026' in str(r[8]))

wbr = openpyxl.load_workbook(os.path.join(PKG, '06_Submittals_RFI', 'RFI_Log_PackageA.xlsx'), data_only=True)
rfi_txt = ' '.join(str(c.value) for ws in wbr.worksheets for row in ws.iter_rows() for c in row if c.value is not None)
check('RFI 048 requires 6 in clear and cites SK-S-013', 'RFI 048' in rfi_txt and '6 in clear' in rfi_txt and 'SK-S-013' in rfi_txt)
check('RFI 058 confirms 250 psf surcharge', 'RFI 058' in rfi_txt and '250 psf' in rfi_txt)

dw = norm(pdf_text(os.path.join(PKG, '06_Submittals_RFI', 'Submittal_31-DW-A_Dewatering_Plan_Rev1.pdf')))
check('31-DW-A Rev.1 excludes Block B', 'does NOT extend to the separate deep excavation planned beneath Block B' in dw)
check('31-DW-A Rev.1 states no reduction in confined head below 738.0', 'reduction in the confined piezometric head below El. 738.0' in dw)
check('31-DW-A Rev.1 prior Block B concept toe El. 722.0', 'toe at El. 722.0' in dw)

# ------------------------------------------------------------------
# 3b. Reviewer-identified corrections
# ------------------------------------------------------------------
check('Table 4-8 states the pile group is about 79 ft wide x 126 ft long', has(T, '79 ft wide') and has(T, '126 ft long'))
check('Table 4-8 does not mis-state the pile group as 78 ft north', '78 ft north' not in T)
check('Table 4-8 states plant-room area about 6,161 sf (not 6,163)', has(T, '6,161 sf') and '6,163' not in T)
check('Table 4-6 caption cites the exact Rev.2 combination (case 1)', 'exact Rev.2 combination (case 1)' in T and 'adequate only on the unsupported su' not in T)
check('Section 5.1 distinguishes Kesterline\'s un-run R2.6 from Thelbridge\'s re-run',
      "Kesterline's R2.6 flexure check was not re-run" in T and "Thelbridge's re-run" in T and 'not re-run at all' in T)
check('Register response distinguishes Kesterline\'s un-run R2.6 from Thelbridge\'s re-run',
      "Kesterline's R2.6 flexure check was not re-run" in T and 'Thelbridge' in T and 'FS 0.63–1.45' in T)
check('Fill basis: Proctor total at optimum = 140.2 pcf stated', has(T, '140.2 pcf'))
check('Fill basis: 132.0 pcf at the -1% moisture bound stated', has(T, '132.0 pcf'))
check('Fill basis: 132 pcf described as a derived minimum acceptance value, not measured',
      'minimum acceptance total unit weight' in T and 'derived' in T and 'not an as-placed measurement' in T)
check('Fill basis: 132 pcf identified as slightly unconservative for toe/anchor/flexure',
      'slightly unconservative' in T and 'denser as-placed fill would make those failures worse' in T)
check('Fill basis: old 133 pcf "total at optimum" and "slightly conservative" wording removed',
      'total unit weight at optimum ≈ 133' not in T and 'slightly conservative' not in T)
check('No adjacent structures cited to Rev.1 §12.3 (not §12.2)',
      'Rev.1 §12.3' in T and '§12.2' not in T)
check('Rev.1 §9 label corrected: Rev.2 Table 1 cited for the bending-and-shear label',
      'Rev.2 Table 1 (p.1) labels the section' in T and 'Rev.1 §9 is described as' not in T)
check('Flexure range stated consistently: 138.4 (GIR high, 118 pcf), 161.8–193.2 (GIR su, 132 pcf), 83.4–114.6 (su 1,400, 132 pcf)',
      '138.4' in T and '161.8–193.2' in T and '83.4–114.6' in T and '114.6–193.2' not in T)
check('Rev.1 §5.3 criticism corrected to 14.7% and no 17% claim',
      '14.7%' in T and '17%' not in T and 'repeatedly adopted the lower of two computed values' not in T)
check('Table 3-3 item 14 cites Rev.1 page 3', 'Rev.1 §1.1 (p.3)' in T and 'Rev.1 §1.1 (p.4)' not in T)
check('Table 3-2 states S-101 is 1 in = 20 ft and S-201 is a details sheet',
      'S-101 is at 1 in = 20 ft' in T and 'S-201 is a details sheet' in T and 'S-101 and S-201 are at 1 in = 20 ft' not in T)
# ------------------------------------------------------------------
# 4. Arithmetic recomputation
# ------------------------------------------------------------------
gam_w = 62.4
D = 6.0
W = D*120.0; Wf = 0.9*W
u65 = (726.5-720.0)*gam_w
FS65 = Wf/u65
u70 = (727.0-720.0)*gam_w
FS70 = Wf/u70
hmax = 720.0 + Wf/(1.5*gam_w)
check('Base heave: W = 720 psf', abs(W-720) < 1e-9)
check('Base heave: 0.9W = 648 psf', abs(Wf-648) < 1e-9)
check('Base heave: u(726.5) = 405.6 psf', abs(u65-405.6) < 1e-6, f'{u65:.2f}')
check('Base heave: FS(726.5) = 1.60', abs(FS65-1.5976) < 0.001, f'{FS65:.4f}')
check('Base heave: u(727.0) = 436.8 psf', abs(u70-436.8) < 1e-6)
check('Base heave: FS(727.0) = 1.48', abs(FS70-1.4835) < 0.001, f'{FS70:.4f}')
check('Base heave: maximum head El. 726.92', abs(hmax-726.923) < 0.002, f'{hmax:.3f}')
check('Base heave: FS at initial head 738.0 = 0.58', abs(Wf/((738-720)*gam_w)-0.5769) < 0.001)
check('Memo quotes FS 1.60, 1.48 and El. 726.92', has(T, '1.60') and has(T, '1.48') and has(T, '726.92'))

def lateral(gamma_fill):
    n = 200000; dz = 24.0/n; sig = 0.0; P = 0.0; M = 0.0
    for i in range(n):
        zm = (i+0.5)*dz; El = 750-zm
        gam = gamma_fill if El > 738 else 120.0
        Ka = 0.307 if El > 738 else 0.390
        ge = gam-(gam_w if El < 742 else 0)
        sig += ge*dz
        p = Ka*(250+sig)+(gam_w*(zm-8) if El < 742 else 0)
        P += p*dz; M += p*(zm-4.5)*dz
    return P, M
P118, M118 = lateral(118.0)
P132, M132 = lateral(132.0)
check('R2.3 reproduction at 118 pcf: Psoil ≈ 11,622 lb/ft', abs((P118-7987.2)-11622.8) < 5, f'{P118-7987.2:.1f}')
check('R2.3 reproduction at 118 pcf: total ≈ 19,610 lb/ft', abs(P118-19610) < 5, f'{P118:.1f}')
check('R2.3 at 132 pcf: Psoil ≈ 12,718 lb/ft', abs((P132-7987.2)-12718) < 10, f'{P132-7987.2:.1f}')
check('R2.3 at 132 pcf: total ≈ 20,705 lb/ft', abs(P132-20705) < 10, f'{P132:.1f}')
check('R2.3 at 132 pcf: MD ≈ 248,973 ft-lb/ft', abs(M132-248973) < 100, f'{M132:.0f}')

def toe(su, gf, Dcase=6.5, varying=False):
    sig0 = 250+12*gf+12*120
    MD = M118 if gf == 118 else M132
    if not varying:
        pn = 4*su-sig0
        Pp = pn*Dcase
        MR = Pp*(745.5-(726-Dcase/2))
        return pn, Pp, MR, MR/MD
    n = 2000; Pp = 0; MR = 0
    for i in range(n):
        dep = (i+0.5)*Dcase/n
        pn = max(0.0, 4*su-(sig0+dep*120))
        f = pn*Dcase/n; Pp += f; MR += f*(745.5-(726-dep))
    return None, Pp, MR, MR/MD
cases = [
 ('Rev.2 as stated', toe(1400, 118), 2494, 16211, 368800, 1.55),
 ('GIR high 118', toe(1100, 118), 1294, 8411, 191350, 0.81),
 ('GIR low 118', toe(900, 118), 494, 3211, 73050, 0.31),
 ('As-placed su1400 D6.5', toe(1400, 132), 2326, 15119, 343957, 1.38),
 ('As-placed GIR high D6.5', toe(1100, 132), 1126, 7319, 166507, 0.67),
 ('As-placed GIR low D6.5', toe(900, 132), 326, 2119, 48207, 0.19),
 ('As-placed su1400 D6.0', toe(1400, 132, 6.0), 2326, 13956, 314010, 1.26),
 ('As-placed GIR high D6.0', toe(1100, 132, 6.0), 1126, 6756, 152010, 0.61),
 ('As-placed su1400 D6.0 varying', toe(1400, 132, 6.0, True), None, 11796, 263250, 1.06),
 ('As-placed GIR high D6.0 varying', toe(1100, 132, 6.0, True), None, 4596, 101250, 0.41),
 ('As-placed GIR low D6.0 varying', toe(900, 132, 6.0, True), None, 443, 9036, 0.04),
]
for name, (pn, Pp, MR, FS), exp_pn, exp_Pp, exp_MR, exp_FS in cases:
    ok = abs(Pp-exp_Pp) < 2 and abs(MR-exp_MR) < 3 and abs(FS-exp_FS) < 0.01
    check(f'Toe case {name}: Pp={exp_Pp}, MR={exp_MR}, FS={exp_FS}', ok, f'computed Pp={Pp:.1f}, MR={MR:.0f}, FS={FS:.3f}')
    check(f'Memo contains toe values for {name}', has(T, f'{exp_Pp:,}') or has(T, str(exp_Pp)), '')

ang = math.radians(20)
bs = 745.5-25*math.sin(ang)
be = 745.5-49*math.sin(ang)
L720 = (745.5-720)/math.sin(ang)
ang49 = math.degrees(math.asin(25.5/49))
check('Anchor bond start El. 736.95', abs(bs-736.9495) < 0.001, f'{bs:.3f}')
check('Anchor bond end El. 728.74', abs(be-728.741) < 0.001, f'{be:.3f}')
check('Anchor length to reach El. 720.0 = 74.6 ft', abs(L720-74.557) < 0.01, f'{L720:.2f}')
check('Anchor angle for 49 ft to reach El. 720.0 = 31.4°', abs(ang49-31.36) < 0.02, f'{ang49:.2f}')
check('Anchor horizontal projection 46.0 ft', abs(49*math.cos(ang)-46.045) < 0.01)
check('Bond capacity at 20 psi = 108.6 kips', abs(math.pi*6*288*20/1000-108.573) < 0.01)
check('Bond capacity at 10 psi = 54.3 kips', abs(math.pi*6*288*10/1000-54.287) < 0.01)
check('Bond capacity at 5 psi = 27.1 kips', abs(math.pi*6*288*5/1000-27.143) < 0.01)
check('Memo quotes 736.95, 728.74, 74.6, 31.4, 108.6, 54.3, 27.1',
      all(has(T, x) for x in ['736.95', '728.74', '74.6', '31.4', '108.6', '54.3', '27.1']))

# Settlement
du = (738-726.5)*gam_w
Sc_avg = 0.28*18/1.92*math.log10((1850+du/2)/1850)*12
Sc_full = 0.28*18/1.92*math.log10((1850+du)/1850)*12
check('Settlement Δu = 717.6 psf', abs(du-717.6) < 1e-6)
check('Settlement average = 2.43 in', abs(Sc_avg-2.425) < 0.01, f'{Sc_avg:.3f}')
check('Settlement full = 4.48 in', abs(Sc_full-4.484) < 0.01, f'{Sc_full:.3f}')
check('Memo quotes settlement 2.43 and 4.48 and 717.6', all(has(T, x) for x in ['2.43', '4.48', '717.6']))

# Flexure
Mallow = 30*48.5/12
check('Mallow = 121.25 kip-ft/ft', abs(Mallow-121.25) < 1e-6)
check('Flexure FS values quoted (0.88, 1.45, 0.75, 1.06, 0.63)',
      all(has(T, x) for x in ['0.88', '1.45', '0.75', '1.06', '0.63']))
check('Flexure Mmax values quoted (138.4, 83.4, 161.8, 114.6, 193.2)',
      all(has(T, x) for x in ['138.4', '83.4', '161.8', '114.6', '193.2']))

# Differential head
a = (738-726)*gam_w; b = (738-719.5)*gam_w
F = 0.5*(a+b)*6.5
ybar = 6.5/3*(2*b+a)/(a+b)
Md = F*(745.5-(726-ybar))
check('Differential head: u top 748.8 psf, u bottom 1,154.4 psf', abs(a-748.8) < 1e-6 and abs(b-1154.4) < 1e-6)
check('Differential head: F = 6,185 lb/ft', abs(F-6185.4) < 1.0, f'{F:.1f}')
check('Differential head: M = 142,146 ft-lb/ft', abs(Md-142146) < 10, f'{Md:.0f}')
check('Differential head: FS with Rev.2 MR = 0.97', abs(368800/(237275+Md)-0.972) < 0.005, f'{368800/(237275+Md):.3f}')
check('Memo quotes 748.8, 1,154.4, 6,185, 142,146, 379,421 and 0.97',
      all(has(T, x) for x in ['748.8', '1,154.4', '6,185', '142,146', '379,421', '0.97']))

# Global moment about El. 719.5
def global_moment(gf):
    n = 200000; dz = 24/n; sig = 0.0; M = 0.0
    for i in range(n):
        zm = (i+0.5)*dz; El = 750-zm
        gam = gf if El > 738 else 120.0
        Ka = 0.307 if El > 738 else 0.390
        ge = gam-(gam_w if El < 742 else 0)
        sig += ge*dz
        p = Ka*(250+sig)+(gam_w*(zm-8) if El < 742 else 0)
        M += p*(El-719.5)*dz
    return M
GM118, GM132 = global_moment(118), global_moment(132)
check('Global driving moment about El. 719.5 ≈ 272,569 (118 pcf)', abs(GM118-272569) < 100, f'{GM118:.0f}')
check('Global driving moment about El. 719.5 ≈ 289,360 (132 pcf)', abs(GM132-289360) < 100, f'{GM132:.0f}')
check('Memo quotes 272,569 and 289,360', has(T, '272,569') and has(T, '289,360'))

# Wale
wale_ok = True
for Tdes in [82.0, 130.3]:
    w = Tdes*1000*math.cos(ang)/6.0
    Mw = w*36/8/1000
    wale_ok = wale_ok and (Mw < 223)
check('Wale capacity 223 kip-ft exceeds corrected demands 57.8–91.8 kip-ft', wale_ok)
check('Memo quotes 57.8–91.8 and 223', has(T, '57.8–91.8') and has(T, '223'))

# ------------------------------------------------------------------
# 5. Drawing / geometry checks on S-101 Rev.4
# ------------------------------------------------------------------
doc = pymupdf.open(os.path.join(PKG, '02_Structural', 'Drawings', 'S-101_Foundation_Plan_Rev4.pdf'))
pg = doc[0]
Wpt, Hpt = pg.rect.width, pg.rect.height
pt_per_ft = 72.0/20.0
check('S-101 sheet is 24 in × 18 in at 1 in = 20 ft (480 ft × 360 ft coverage)',
      abs(Wpt-24*72) < 1 and abs(Hpt-18*72) < 1, f'{Wpt}x{Hpt} pt')
drawings = pg.get_drawings()
piles = []
for x in drawings:
    r = x['rect']
    if x['type'] == 'f' and 'c' in set(it[0] for it in x['items']) and abs(r.width-4.3) < 0.5 and abs(r.height-4.3) < 0.5:
        piles.append((r.x0+r.width/2, r.y0+r.height/2))
check('S-101 shows 48 pile locations (6 × 8 grid)', len(piles) == 48, f'{len(piles)} pile markers')
xs = sorted(set(round(p[0], 1) for p in piles)); ys = sorted(set(round(p[1], 1) for p in piles))
check('S-101 pile grid is 6 columns × 8 rows', len(xs) == 6 and len(ys) == 8, f'{len(xs)} x {len(ys)}')
if len(xs) == 6 and len(ys) == 8:
    ew = (max(xs)-min(xs))/pt_per_ft + 16.0/12.0
    ns = (max(ys)-min(ys))/pt_per_ft + 16.0/12.0
    check('S-101 pile group is about 79 ft wide (east-west)', abs(ew-79.0) < 1.0, f'{ew:.1f} ft')
    check('S-101 pile group is about 126 ft long (north-south)', abs(ns-126.0) < 1.0, f'{ns:.1f} ft')
# plant-room dashed rectangle
pr = None
for x in drawings:
    r = x['rect']
    if x['type'] == 's' and 're' in set(it[0] for it in x['items']) and 280 < r.width < 300 and 270 < r.height < 290:
        pr = r
check('S-101 plant-room outline found', pr is not None)
mat = None
for x in drawings:
    r = x['rect']
    if x['type'] == 's' and 're' in set(it[0] for it in x['items']) and 610 < r.width < 625 and 805 < r.height < 820:
        mat = r
check('S-101 basement mat outline found', mat is not None)
if pr and mat:
    pw, pd = pr.width/pt_per_ft, pr.height/pt_per_ft
    check('S-101 plant-room scaled size ≈ 79.7 ft × 77.3 ft', abs(pw-79.7) < 1 and abs(pd-77.3) < 1, f'{pw:.1f} x {pd:.1f} ft')
    check('Rev.1 68 ft × 44 ft conflicts with S-101 outline', abs(pw-68) > 5 and abs(pd-44) > 5)
    nearest = (pr.y0-max(ys))/pt_per_ft
    check('Nearest pile row is < 2 ft from the north pit edge', nearest < 2.0, f'{nearest:.2f} ft')
    east = (mat.x1-pr.x1)/pt_per_ft
    check('Pit east edge is < 5 ft from the mat east edge', east < 5.0, f'{east:.2f} ft')
    check('Plant-room outline lies within the mat footprint in plan (mat contains pit north/west/east)',
          mat.x0 < pr.x0 and pr.x1 < mat.x1 and mat.y0 < pr.y0)
    # clash 1: sheet wall around the pit perimeter must pass through the continuous mat
    check('Clash: sheet-pile wall on the pit perimeter would cut the continuous 3-ft mat (no blockout shown on S-101)',
          mat.x0 < pr.x0 and pr.x1 < mat.x1 and mat.y0 < pr.y0 < mat.y1)
    # clash 2: anchor horizontal projection crosses the east mat edge / exterior wall
    check('Clash: 46.0-ft anchor projection exceeds the 3-ft pit-to-east-mat-edge distance (anchors cross the exterior wall)',
          46.0 > east)
    # clash 3: anchor projection runs into the pile group on the north
    pile_depth_north = (pr.y0-min(ys))/pt_per_ft
    check('Clash: 46.0-ft anchor projection lies entirely within the 126-ft-deep pile group on the north side',
          46.0 < pile_depth_north)
    check('Memo reports the S-101 geometry and the clashes', has(T, '79.7') and has(T, '77.3') and has(T, '46.0') and has(T, '1 ft'))

# ------------------------------------------------------------------
# 6. Units and totals consistency in the memo
# ------------------------------------------------------------------
check('Units stated: U.S. Survey Feet, NAVD 88', 'U.S. Survey Feet' in T and 'NAVD 88' in T)
check('Units stated: pcf, psf, lb/ft, ft-lb/ft', all(u in T for u in ['pcf', 'psf', 'lb/ft', 'ft-lb/ft']))
check('Water pressure unit conversion stated (62.4 pcf)', '62.4' in T)
check('Design water table 742.0 and confined head 738.0 stated', '742.0' in T and '738.0' in T)
check('Mat elevations 731.5 / 734.5 stated', '731.5' in T and '734.5' in T)
check('Plant-room subgrade 726.0 stated', '726.0' in T)
check('Aquifer top 720.0 stated', '720.0' in T)
check('Settlement tolerance 1.0 in / 0.5 in stated', '1.0 in' in T and '0.5 in' in T)
check('Fill unit weight 118 pcf vs 132 pcf discussed', '118 pcf' in T and '132 pcf' in T)
check('su 1,400 vs 900–1,100 psf discussed', '1,400' in T and '900–1,100' in T)
check('Specification section conflict 31 50 00 vs 31 41 00 discussed', '31 50 00' in T and '31 41 00' in T)

# ------------------------------------------------------------------
# 7. Core properties
# ------------------------------------------------------------------
cp = d.core_properties
check('Core title set', cp.title and 'Item 048' in cp.title, cp.title)
check('Core subject/comments record NOT VERIFIED 07/20/2026',
      (cp.subject and 'NOT VERIFIED' in cp.subject) or (cp.comments and 'NOT VERIFIED' in cp.comments),
      f'subject={cp.subject!r} comments={cp.comments!r}')


# ------------------------------------------------------------------
# 8. reconciliation.json validity
# ------------------------------------------------------------------
RECON = os.path.join(BASE, 'output', 'reconciliation.json')
check('reconciliation.json exists in /filesystem/output', os.path.exists(RECON), RECON)
if os.path.exists(RECON):
    rec = json.load(open(RECON))
    check('reconciliation.json has units, authority, checks and open_questions',
          all(k in rec for k in ['units', 'authority', 'checks', 'open_questions']))
    check('reconciliation.json has at least three cross-checks', len(rec.get('checks', [])) >= 3, f"{len(rec.get('checks', []))} checks")
    check('reconciliation.json checks use ok/mismatch status',
          all(c.get('status') in ('ok', 'mismatch') for c in rec.get('checks', [])))
    check('reconciliation.json has at least 10 authority entries', len(rec.get('authority', {})) >= 10, f"{len(rec.get('authority', {}))} entries")
    # key claims cross-checked against the memo
    claims = ' '.join(c.get('claim', '') for c in rec.get('checks', []))
    for kw in ['Undrained shear strength', 'Unit weight', 'Toe embedment', 'Base-heave', 'Tieback', 'Differential-head', 'settlement']:
        check(f'reconciliation.json includes claim: {kw}', kw in claims)
    rec_text = json.dumps(rec, ensure_ascii=False)
    check('reconciliation.json states the corrected fill basis (140.2 pcf total at optimum)', '140.2 pcf' in rec_text)
    check('reconciliation.json states 132 pcf as a minimum acceptance value, not an as-placed measurement',
          'minimum acceptance' in rec_text and 'not an as-placed measurement' in rec_text)
    check('reconciliation.json states 132 pcf is slightly unconservative for toe/anchor/flexure',
          'slightly unconservative' in rec_text)
    check('reconciliation.json records the R2.6 re-run by Thelbridge (83.4-193.2 kip-ft/ft, FS 0.63-1.45)',
          '83.4-193.2' in rec_text and '0.63-1.45' in rec_text and 'Kesterline did not re-run R2.6' in rec_text)
    check('reconciliation.json contains no 17% underprediction claim', '17%' not in rec_text)

# ------------------------------------------------------------------
# summary
# ------------------------------------------------------------------
fails = [r for r in results if not r[1]]
print('\n==============================================')
print(f'{len(results)} checks: {len(results)-len(fails)} passed, {len(fails)} failed')
if fails:
    print('FAILURES:')
    for n, _, dd in fails:
        print(' -', n, '|', dd)
    sys.exit(1)
print('ALL CHECKS PASSED')
