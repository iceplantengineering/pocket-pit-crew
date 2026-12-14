import math, json

Cc=0.28; Cr=0.045; e0=0.92; H=18.0; sig0=1850.0; sigp=1900.0; dsig=900.0
def Sc(Cc_, H_, e0_, s0, ds):
    return Cc_*H_/(1+e0_)*math.log10((s0+ds)/s0)
def Sc_in(*a):
    return Sc(*a)*12.0

R={}
R['CcH_over_1e0_ft']=Cc*H/(1+e0)
R['stress_ratio']=(sig0+dsig)/sig0
R['log10_ratio']=math.log10(R['stress_ratio'])
R['Sc_ft']=Sc(Cc,H,e0,sig0,dsig)
R['Sc_in']=R['Sc_ft']*12
# two stage
d1=Cr*H/(1+e0)*math.log10(sigp/sig0)
d2=Cc*H/(1+e0)*math.log10((sig0+dsig)/sigp)
R['two_stage_stage1_in']=d1*12
R['two_stage_stage2_in']=d2*12
R['two_stage_total_in']=(d1+d2)*12
# immediate
R['imm_max_in']=0.90; R['imm_F_C7_in']=0.82
R['total_combined_in']=R['imm_max_in']+R['Sc_in']
R['util_consol']=R['Sc_in']/1.0
R['util_total']=R['total_combined_in']/1.0
# threshold dsigma for 1.0 in
target=1.0/12.0
R['threshold_dsig_psf']=sig0*(10**(target/(Cc*H/(1+e0)))-1)
# percentages
R['pct_061_of_1']=0.61/1.0*100
R['pct_061_of_090']=0.61/0.90*100
R['pct_061_of_082']=0.61/0.82*100
R['pct_061_of_Sc']=0.61/R['Sc_in']*100
# rate / projection
R['days_to_1in']=(1.0-0.61)/0.005
import datetime
R['proj_date']=(datetime.date(2026,6,26)+datetime.timedelta(days=R['days_to_1in'])).isoformat()
R['days_to_Sc']=(R['Sc_in']-0.61)/0.005
# cv and time rate
def cv_ft2day(c):
    return c*86400.0/(30.48**2)
R['cv_44_ft2day']=cv_ft2day(4.4e-4); R['cv_45_ft2day']=cv_ft2day(4.5e-4); R['cv_43_ft2day']=cv_ft2day(4.3e-4)
Hdr=9.0
for tag,cv in [('44',R['cv_44_ft2day']),('45',R['cv_45_ft2day'])]:
    R['t50_days_'+tag]=0.197*Hdr**2/cv
    R['t90_days_'+tag]=0.848*Hdr**2/cv
    R['t50_years_'+tag]=R['t50_days_'+tag]/365.25
    R['t90_years_'+tag]=R['t90_days_'+tag]/365.25
R['elapsed_days_baseline_to_0626']=(datetime.date(2026,6,26)-datetime.date(2025,12,12)).days
R['elapsed_months']=R['elapsed_days_baseline_to_0626']/30.4375
# sigma'0 independent check
g_sand=118.0; g_clay=120.0; gw=62.4
R['sigma_v_729']=8*118+4*118+9*120
R['u_hydrostatic_729']=13*62.4
R['sigma0_hydrostatic']=R['sigma_v_729']-R['u_hydrostatic_729']
# linear head interpolation between 742 at clay top and 738 at clay base
head_at_729=742.0-(742.0-738.0)*(738.0-729.0)/(738.0-720.0)
R['head_at_729']=head_at_729
R['u_interp_729']=(head_at_729-729.0)*62.4
R['sigma0_interp']=R['sigma_v_729']-R['u_interp_729']
# two-stage with 1685
s0b=R['sigma0_hydrostatic']
R['two_stage_1685_in']=(Cr*H/(1+e0)*math.log10(sigp/s0b)+Cc*H/(1+e0)*math.log10((s0b+dsig)/sigp))*12
R['Sc_1685_in']=Sc(Cc,H,e0,s0b,dsig)*12
# GIR Table 8-1 reproduction
tbl=[(100,0.7),(300,2.1),(600,3.8),(1000,5.9),(1200,6.8)]
R['gir_table_8_1']=[{'q':q,'gir':g,'calc':round(Sc_in(Cc,H,e0,sig0,q),3)} for q,g in tbl]
# 2:1 order of magnitude check, 7.5 ft square at El 746, mid-clay El 729
B=7.5; depth=746.0-729.0; P=432.0
R['two_to_one_B_at_depth']=B+depth
R['two_to_one_dsig_psf']=P/( (B+depth)**2 )*1000.0
R['two_to_one_Sc_in']=Sc_in(Cc,H,e0,sig0,R['two_to_one_dsig_psf'])
# C1 check: sigma'0 at El 740.5
R['sigma0_at_7405']=(750.0-740.5)*118-(742.0-740.5)*62.4
R['C1_7405']=1-0.5*R['sigma0_at_7405']/3730.0
R['sigma0_at_746']=(750.0-746.0)*118-(742.0-746.0)*-62.4 if False else (750.0-746.0)*118-4*62.4
R['C1_746']=1-0.5*R['sigma0_at_746']/3730.0
R['C1_ratio']=R['C1_746']/R['C1_7405']
R['imm_at_746_in']=0.9009*R['C1_ratio']
# differential
R['diff_MP6_MP7']=0.61-0.58
print(json.dumps(R,indent=1,default=str))
json.dump(R,open('/filesystem/work/calcs.json','w'),indent=1,default=str)
