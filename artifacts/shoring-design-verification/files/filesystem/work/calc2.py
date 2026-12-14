import math, json
gam_w=62.4
R=json.load(open('calc_results.json'))

def lateral_P(gamma_fill):
    n=400000; dz=24.0/n; sig=0.0; P=0.0; M=0.0
    for i in range(n):
        zm=(i+0.5)*dz; El=750-zm
        gam=gamma_fill if El>738 else 120.0
        Ka=0.307 if El>738 else 0.390
        ge=gam-(gam_w if El<742 else 0)
        sig+=ge*dz
        p=Ka*(250+sig)+(gam_w*(zm-8) if El<742 else 0)
        P+=p*dz; M+=p*(zm-4.5)*dz
    return P,M,250+12*gamma_fill+12*120

def wall_moment(gamma_fill, Th, pn_func, D, n=400000):
    # x from anchor (z=4.5) to toe
    x0=0.0; x_toe=(24-4.5)+D
    dx=x_toe/n
    # active load above the anchor (z=0 to 4.5)
    n0=20000; dz0=4.5/n0; F_above=0.0
    for i in range(n0):
        z=(i+0.5)*dz0
        sig=min(z,8.0)*gamma_fill + max(0.0,min(z,12.0)-8.0)*(gamma_fill-gam_w)
        F_above += 0.307*(250+sig)*dz0
    V=-(Th-F_above); M=0.0
    Mmax=0.0; x_at=None
    for i in range(n):
        x=(i+0.5)*dx
        z=4.5+x
        El=750-z
        if El>726.0:
            gam=gamma_fill if El>738 else 120.0
            Ka=0.307 if El>738 else 0.390
            # effective stress
            sig=0.0
            if z>0:
                dry=min(z,8.0); sat=max(0.0,min(z,12.0)-8.0); clay=max(0.0,min(z,24.0)-12.0)
                sig=dry*gamma_fill+sat*(gamma_fill-gam_w)+clay*(120-gam_w)
            p=Ka*(250+sig)+(gam_w*(z-8) if El<742 else 0)
        else:
            dep=z-24.0
            sig=8*gamma_fill+4*(gamma_fill-gam_w)+12*(120-gam_w)
            p=-pn_func(dep)/1.5
        V+=p*dx
        M+=V*dx
        if abs(M)>abs(Mmax):
            Mmax=M; x_at=x
    return dict(Mmax=Mmax/1000.0, El=750-(4.5+x_at), V_toe=V)

# validate R2: gamma 118, Th=8803, pn const 2494, D=6.5
v=wall_moment(118.0, 8803.0, lambda d: 2494.0, 6.5)
R['wall_moment_validation_fixed']=v
print("R2 validation:", v)

cases=[]
for label,su,gf,D,varies in [
    ('Rev.2 as stated: su 1,400 psf, 118 pcf, D 6.5, uniform',1400,118,6.5,False),
    ('GIR high: su 1,100 psf, 118 pcf, D 6.5, uniform',1100,118,6.5,False),
    ('GIR low: su 900 psf, 118 pcf, D 6.5, uniform',900,118,6.5,False),
    ('As-placed fill: su 1,400 psf, 132 pcf, D 6.5, uniform',1400,132,6.5,False),
    ('As-placed fill: GIR high su 1,100 psf, 132 pcf, D 6.5, uniform',1100,132,6.5,False),
    ('As-placed fill: GIR low su 900 psf, 132 pcf, D 6.5, uniform',900,132,6.5,False),
    ('As-placed fill: su 1,400 psf, 132 pcf, D 6.0 clay only, uniform',1400,132,6.0,False),
    ('As-placed fill: GIR high su 1,100 psf, 132 pcf, D 6.0 clay only, uniform',1100,132,6.0,False),
    ('As-placed fill: su 1,400 psf, 132 pcf, D 6.0, stress varying with depth',1400,132,6.0,True),
    ('As-placed fill: GIR high su 1,100 psf, 132 pcf, D 6.0, stress varying with depth',1100,132,6.0,True),
    ('As-placed fill: GIR low su 900 psf, 132 pcf, D 6.0, stress varying with depth',900,132,6.0,True),
]:
    P,_,sig0=lateral_P(gf)
    if varies:
        def pf(dep,su=su,sig0=sig0): return max(0.0,4*su-(sig0+dep*120))
        n=4000; Pp=sum(pf((i+0.5)*D/n)*D/n for i in range(n))
    else:
        pn=4*su-sig0
        def pf(dep,pn=pn): return pn
        Pp=pn*D
    MD=_
    Th=P-Pp/1.5
    Tdes=Th*6/math.cos(math.radians(20))/1000
    b=wall_moment(gf,Th,pf,D)
    cases.append(dict(label=label,su=su,gamma=gf,D=D,varying=varies,sig0=sig0,
                      Ptotal=P,MD=MD,Pp=Pp,Pp_allow=Pp/1.5,Th=Th,Tdesign=Tdes,
                      FStoe=(Pp*(745.5-(726-D/2)) if not varies else 0)/MD,
                      MR=(Pp*(745.5-(726-D/2)) if not varies else None),
                      FS_bond20=108.57344210806325/Tdes, FS_bond10=54.286721054031624/Tdes, FS_bond5=27.143360527015812/Tdes,
                      Mmax=b['Mmax'], El_Mmax=b['El'], FSflex=121.25/abs(b['Mmax']), proof=1.33*Tdes))
# for varying, compute MR and FS properly
for c in cases:
    if c['varying']:
        # recompute Pp & MR
        su=c['su']; sig0=c['sig0']; D=c['D']; n=4000
        Pp=0; MR=0
        for i in range(n):
            dep=(i+0.5)*D/n
            pn=max(0.0,4*su-(sig0+dep*120))
            f=pn*D/n; Pp+=f; MR+=f*(745.5-(726-dep))
        c['Pp']=Pp; c['Pp_allow']=Pp/1.5; c['MR']=MR
        c['Th']=c['Ptotal']-Pp/1.5
        c['Tdesign']=c['Th']*6/math.cos(math.radians(20))/1000
        # redo bending with correct Th
        su_=su; sig0_=sig0
        def pf(dep,su=su_,sig0=sig0_): return max(0.0,4*su-(sig0+dep*120))
        b=wall_moment(c['gamma'],c['Th'],pf,D)
        c['Mmax']=b['Mmax']; c['El_Mmax']=b['El']; c['FSflex']=121.25/abs(b['Mmax'])
        c['FS_bond20']=108.57344210806325/c['Tdesign']; c['FS_bond10']=54.286721054031624/c['Tdesign']; c['FS_bond5']=27.143360527015812/c['Tdesign']
        c['proof']=1.33*c['Tdesign']
    c['FStoe']=c['MR']/c['MD'] if c.get('MR') else c['Pp']*(745.5-(726-c['D']/2))/c['MD']
for c in cases:
    print({k:(round(v,3) if isinstance(v,float) else v) for k,v in c.items()})
R['toe_anchor_bending_cases']=cases
json.dump(R,open('calc_results.json','w'),indent=1,default=float)
