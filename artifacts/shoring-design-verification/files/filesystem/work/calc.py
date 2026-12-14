import math, json

R = {}

# ---------- Basic constants ----------
gam_w = 62.4
El_grade = 750.0
El_sub = 726.0
El_aq_top = 720.0
El_clay_top = 738.0
H = El_grade - El_sub
D_plug = El_sub - El_aq_top
El_anchor = 745.5

# ---------- 1. Base heave (R2.2) ----------
def base_heave(gamma_clay=120.0, head=726.5, FS_req=1.5):
    W = D_plug*gamma_clay
    Wf = 0.9*W
    u = (head-El_aq_top)*gam_w
    return dict(gamma_clay=gamma_clay, W=W, Wf=Wf, u=u, FS=Wf/u, head=head)

R['base_heave'] = {
  'D_plug': D_plug,
  'at_7265': base_heave(120,726.5),
  'at_7270': base_heave(120,727.0),
  'at_7380': base_heave(120,738.0),
  'at_7383': base_heave(120,738.3),
  'measured_gamma_7265': base_heave(118.4,726.5),
  'measured_gamma_7270': base_heave(118.4,727.0),
  'h_max_FS15': El_aq_top + (0.9*D_plug*120.0)/(1.5*gam_w),
  'h_max_FS15_measured': El_aq_top + (0.9*D_plug*118.4)/(1.5*gam_w),
}

# ---------- 2. Layered lateral earth pressure (R2.3) ----------
def lateral(gamma_fill=118.0, Ka_fill=0.307, Ka_clay=0.390, q=250.0, n=200000):
    """Numerically integrate layered effective-stress active pressure, El 750->726."""
    z = 0.0
    dz = H/n
    sig_eff = 0.0
    Psoil = 0.0
    Msoil = 0.0
    Pw = 0.0
    Mw = 0.0
    for i in range(n):
        zmid = (i+0.5)*dz
        El = El_grade - zmid
        gam = gamma_fill if El > El_clay_top else 120.0
        Ka = Ka_fill if El > El_clay_top else Ka_clay
        # effective unit weight (below WT at 742)
        gam_eff = gam - (gam_w if El < 742.0 else 0.0)
        sig_eff += gam_eff*dz
        p_a = Ka*(q + sig_eff)
        Psoil += p_a*dz
        Msoil += p_a*(zmid-4.5)*dz   # moment about anchor El 745.5 (z=4.5)
        u = gam_w*(zmid-8.0) if El < 742.0 else 0.0
        if u>0:
            Pw += u*dz
            Mw += u*(zmid-4.5)*dz
    sig_v0 = q + 12.0*gamma_fill + 12.0*120.0
    return dict(gamma_fill=gamma_fill, Psoil=Psoil, Msoil=Msoil, Pw=Pw, Mw=Mw,
                Ptotal=Psoil+Pw, Mtotal=Msoil+Mw, sig_v0=sig_v0)

for gf in (118.0, 132.0, 131.0, 133.0):
    R[f'lateral_fill{gf}'] = lateral(gamma_fill=gf)

# exact water values
R['water'] = dict(Pw=0.5*gam_w*(16.0**2), arm=El_anchor-(El_sub+16.0/3.0))
R['water']['M'] = R['water']['Pw']*R['water']['arm']

# ---------- 3. Toe embedment (R2.4) ----------
MD = 237293.0
def toe_case(name, su, gamma_fill, D=6.5, depth_varying=False, credit_aquifer=True):
    sig0 = 250.0 + 12.0*gamma_fill + 12.0*120.0
    if not depth_varying:
        pn = 4*su - sig0
        Pp = pn*D
        zp = El_anchor - (El_sub - D/2.0)
        MR = Pp*zp
        return dict(name=name, su=su, gamma_fill=gamma_fill, D=D, sig0=sig0, pn=pn, Pp=Pp, zp=zp, MR=MR, FS=MR/MD, mode='uniform')
    else:
        d = 720.0 - 0  # dummy
        # integrate over clay embedment D (<=6)
        n=2000
        Pp=0.0; MR=0.0
        dz=D/n
        for i in range(n):
            dep=(i+0.5)*dz
            sig = sig0 + dep*120.0
            pn = max(0.0, 4*su - sig)
            force = pn*dz
            arm = El_anchor - (El_sub - dep)
            Pp += force; MR += force*arm
        return dict(name=name, su=su, gamma_fill=gamma_fill, D=D, sig0=sig0, pn=None, Pp=Pp, zp=None, MR=MR, FS=MR/MD, mode='varying')

toe_cases = [
  toe_case('Rev.2 as stated (su 1400, 118 pcf, D 6.5)',1400,118,6.5),
  toe_case('GIR high su 1100, 118 pcf, D 6.5',1100,118,6.5),
  toe_case('GIR low su 900, 118 pcf, D 6.5',900,118,6.5),
  toe_case('su 1400, as-placed 132 pcf, D 6.5',1400,132,6.5),
  toe_case('GIR high su 1100, as-placed 132 pcf, D 6.5',1100,132,6.5),
  toe_case('GIR low su 900, as-placed 132 pcf, D 6.5',900,132,6.5),
  toe_case('su 1400, as-placed 132 pcf, D 6.0 clay only, uniform',1400,132,6.0),
  toe_case('GIR high su 1100, as-placed 132 pcf, D 6.0 clay only, uniform',1100,132,6.0),
  toe_case('su 1400, as-placed 132 pcf, D 6.0, depth-varying',1400,132,6.0,depth_varying=True),
  toe_case('GIR high su 1100, as-placed 132 pcf, D 6.0, depth-varying',1100,132,6.0,depth_varying=True),
  toe_case('GIR low su 900, as-placed 132 pcf, D 6.0, depth-varying',900,132,6.0,depth_varying=True),
]
R['toe_cases']=toe_cases

# ---------- 4. Anchor geometry & capacity ----------
ang = math.radians(20)
free_len=25.0; bond_len=24.0; total=free_len+bond_len
R['anchor_geom'] = dict(
  angle_deg=20, free=free_len, bond=bond_len, total=total,
  bond_start_El=El_anchor-free_len*math.sin(ang),
  bond_end_El=El_anchor-total*math.sin(ang),
  horiz_proj_total=total*math.cos(ang),
  horiz_proj_free=free_len*math.cos(ang),
  length_to_reach_720=(El_anchor-El_aq_top)/math.sin(ang),
  angle_for_49ft=math.degrees(math.asin((El_anchor-El_aq_top)/total)),
)
def bond_cap(psi, dh=6.0, Lb=bond_len):
    return math.pi*dh*(Lb*12)*psi/1000.0
R['bond_caps']={str(p):bond_cap(p) for p in (20,10,5)}

# anchor design load for each toe case: Th = 19610 - Pp/1.5
Ptotal_R2 = R['lateral_fill132.0']['Ptotal']
R['Ptotal_fill132']=Ptotal_R2
anchors=[]
for c in toe_cases:
    Th = Ptotal_R2 - c['Pp']/1.5
    Tdes = Th*6.0/math.cos(ang)/1000.0
    row=dict(case=c['name'], Pp=c['Pp'], Pp_allow=c['Pp']/1.5, Th=Th, Tdesign=Tdes,
             FS_bond_20=bond_cap(20)/Tdes, FS_bond_10=bond_cap(10)/Tdes, FS_bond_5=bond_cap(5)/Tdes,
             proof_1_33=1.33*Tdes)
    anchors.append(row)
R['anchors']=anchors
# Rev.2 stated
Th_R2 = Ptotal_R2 - 16211/1.5
R['anchor_R2']=dict(Th=Th_R2, Tdesign=Th_R2*6/math.cos(ang)/1000.0)

# ---------- 5. Wall bending ----------
def wall_moment(gamma_fill, Ka_fill, Ka_clay, Th, pn_func, D, n=200000):
    """Compute shear and moment from anchor El 745.5 to toe El 726-D.
    Active soil+water pressure above subgrade; below subgrade active soil (no water? water kept at 726 drained)
    minus net passive pn."""
    z0=4.5; z_toe=24.0+D
    dz=(z_toe-z0)/n
    V=Th; M=0.0
    Mmax=0.0; z_Mmax=None
    for i in range(n):
        zmid=z0+(i+0.5)*dz
        El=El_grade-zmid
        if El>=El_sub:
            gam=gamma_fill if El>El_clay_top else 120.0
            Ka=Ka_fill if El>El_clay_top else Ka_clay
            # recompute effective stress at this depth directly
            sig=0.0
            # fill 750->738
            zt=min(zmid,12.0)
            # integrate simply
            # effective stress from layers
            sig=q=250.0
            # fill portion
            f_top=0.0; f_bot=min(zmid,12.0)
            if f_bot>0:
                # 8 ft dry, remaining saturated
                dry=max(0.0,min(f_bot,8.0)-f_top)
                sat=max(0.0,f_bot-max(8.0,f_top))
                sig += dry*gamma_fill + sat*(gamma_fill-gam_w)
            if zmid>12.0:
                c_bot=min(zmid,24.0)
                sig += (c_bot-12.0)*(120.0-gam_w)
            p=Ka*sig + (gam_w*(zmid-8.0) if El<742.0 else 0.0)
        else:
            dep=zmid-24.0
            # active soil at subgrade continues (Ka_clay*sig_eff_sub), negligible water
            sig_sub=250.0 + 8.0*gamma_fill + 4.0*(gamma_fill-gam_w) + 12.0*(120.0-gam_w)
            p=Ka_clay*sig_sub - pn_func(dep)
        dV=p*dz
        V += dV if El<El_sub else -dV   # above subgrade pressure pushes inward (+); below, net passive resists (-)
        # sign convention: define V = Th - integral(active) + integral(passive)
        M += V*dz
        if abs(M)>abs(Mmax):
            Mmax=M; z_Mmax=zmid
    return dict(Mmax=Mmax/1000.0, z_at=El_grade-z_Mmax, Mmax_raw=Mmax)

# validate with R2 spec
def pn_const(dep, pn=2494.0): return pn
val=wall_moment(132.0,0.307,0.390,8803.0,pn_const,6.5)
R['wall_moment_validation']=val

# corrected cases
cases_bend=[]
for label,su,gf,D in [('GIR high su 1100, 118 pcf, D 6.5',1100,118,6.5),
                       ('su 1400, as-placed 132 pcf, D 6.5',1400,132,6.5),
                       ('GIR high su 1100, as-placed 132 pcf, D 6.5',1100,132,6.5),
                       ('su 1400, as-placed 132 pcf, D 6.0 depth-varying',1400,132,6.0),
                       ('GIR high su 1100, as-placed 132 pcf, D 6.0 depth-varying',1100,132,6.0)]:
    sig0=250.0+12.0*gf+12.0*120.0
    if 'depth-varying' in label:
        def pf(dep, su=su, sig0=sig0): return max(0.0, 4*su-(sig0+dep*120.0))
        # recompute Pp with same function
        n=2000; Pp=0
        for i in range(n):
            dep=(i+0.5)*D/n; Pp+=pf(dep)*D/n
    else:
        pn=4*su-sig0
        def pf(dep, pn=pn): return pn
        Pp=pn*D
    Th=Ptotal_R2-Pp/1.5
    b=wall_moment(gf,0.307,0.390,Th,pf,D)
    cases_bend.append(dict(case=label,Pp=Pp,Th=Th,Mmax=b['Mmax'],z=b['z_at'],FSflex=121.0/abs(b['Mmax'])))
R['bending_cases']=cases_bend

# ---------- 6. Settlement from drawdown ----------
def settle(dsigma, sig0=1850.0, Cc=0.28, e0=0.92, Hclay=18.0):
    return Cc*Hclay/(1+e0)*math.log10((sig0+dsigma)/sig0)*12.0
du_full = (738.0-726.5)*gam_w
R['settlement']=dict(
  du_full=du_full, du_avg=du_full/2,
  Sc_avg=settle(du_full/2), Sc_full=settle(du_full),
  Sc_avg_fillloaded=settle(du_full/2, sig0=1850.0+1334.0),
  Sc_full_fillloaded=settle(du_full, sig0=1850.0+1334.0),
)
# fill effective stress at top of clay: 8 ft dry at 132 + 4 ft submerged
R['settlement']['fill_dsigma'] = 8*132.0 + 4*(132.0-62.4)

# ---------- 7. Geometry from S-101 drawing ----------
# grid lines
xs=[129.6,283.9,438.2,592.5,746.7,901.0,1055.3,1209.6]
ys=[162.0,252.4,342.8,433.2,523.6,614.0,704.4,794.8,885.2,975.6]
pt_per_ft=72.0/20.0
pile_x=[450.4+2.15,506.4+2.15,562.3+2.15,618.3+2.15,674.2+2.15,730.2+2.15]
pile_y=[246.2+2.15,310.4+2.15,374.5+2.15,438.6+2.15,502.7+2.15,566.8+2.15,630.9+2.15,695.0+2.15]
pr=dict(x0=449.0,y0=700.8,x1=735.9,y1=979.2)
mat=dict(x0=129.6,y0=162.0,x1=746.7,y1=975.6)
R['geom']=dict(
  pt_per_ft=pt_per_ft,
  plant_w_ft=(pr['x1']-pr['x0'])/pt_per_ft, plant_d_ft=(pr['y1']-pr['y0'])/pt_per_ft,
  plant_area_sf=(pr['x1']-pr['x0'])*(pr['y1']-pr['y0'])/pt_per_ft**2,
  grid3to5_ft=(xs[4]-xs[2])/pt_per_ft, gridHtoL_ft=(ys[9]-ys[6])/pt_per_ft,
  mat_w_ft=(mat['x1']-mat['x0'])/pt_per_ft, mat_d_ft=(mat['y1']-mat['y0'])/pt_per_ft,
  plant_east_to_mat_edge_ft=(mat['x1']-pr['x1'])/pt_per_ft,
  plant_south_to_mat_edge_ft=(pr['y1']-mat['y1'])/pt_per_ft,
  nearest_pile_to_pit_north_ft=(pr['y0']-max(pile_y))/pt_per_ft,
  pile_grid_x_spacing_ft=(pile_x[1]-pile_x[0])/pt_per_ft,
  pile_grid_y_spacing_ft=(pile_y[1]-pile_y[0])/pt_per_ft,
  n_piles=len(pile_x)*len(pile_y),
  rev1_plan_area_sf=68*44, rev1_perimeter_ft=2*(68+44),
  drawing_plan_area_sf=(pr['x1']-pr['x0'])*(pr['y1']-pr['y0'])/pt_per_ft**2,
  drawing_perimeter_ft=2*((pr['x1']-pr['x0'])+(pr['y1']-pr['y0']))/pt_per_ft,
  anchors_at_6ft_rev1=2*(68+44)/6,
  anchors_at_6ft_drawing=2*((pr['x1']-pr['x0'])+(pr['y1']-pr['y0']))/pt_per_ft/6,
)

# ---------- 8. Other checks ----------
R['misc']=dict(
  H=H, H_over_200=H*12/200.0,
  sheet_len_rev2=750.0-719.5, sheet_len_rev1=750.0-722.0,
  Mallow=30.0*48.5/12.0,
  Qbond20=bond_cap(20), Qbond10=bond_cap(10), Qbond5=bond_cap(5),
  tendon_guts=4*0.217*270.0, tendon_design=0.6*4*0.217*270.0,
  head_diff_clay=738.0-726.0,
  aq_penetration=720.0-719.5,
)
print(json.dumps(R, indent=1, default=float))
json.dump(R, open('calc_results.json','w'), indent=1, default=float)
