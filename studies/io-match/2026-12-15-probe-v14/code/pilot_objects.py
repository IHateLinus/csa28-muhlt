"""Pull objects (f = 0.99 cuts of the checked recompute) on the v14 pilot files against v13, and their truth. All events (cuts from other files' even events mostly; small pilot). usage: pilot_objects.py <v14> <v13> <label>"""
import sys, uproot, numpy as np, pandas as pd
from collections import Counter
c=pd.read_csv('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv')
cut={(r.ptbin,r.region,r.det,r.st):(r.Cs,r.Ct) for r in c.itertuples()}; lab=sorted(set(c.ptbin))
hi=[x for x in lab if x not in('3-4','4-5','5-10','10-200')][0]
pb=lambda p:'3-4' if p<4 else '4-5' if p<5 else '5-10' if p<10 else '10-200' if p<200 else hi
rg=lambda e:'barrel' if e<.83 else 'overlap' if e<1.24 else 'endcap'
A=uproot.open(sys.argv[1])['probe/t'].arrays(); B=uproot.open(sys.argv[2])['probe/t'].arrays(); ib={int(e):i for i,e in enumerate(B.evt)}
def found(E,i):
    co=np.asarray(E.io_seg_ch[i]); t=np.asarray(E.io_ch_trk[i]); d=np.asarray(E.io_ch_det[i]); s=np.asarray(E.io_ch_st[i]); pt=np.asarray(E.trk_pt[i]); et=np.abs(np.asarray(E.trk_eta[i]))
    px=np.asarray(E.io_seg_pullx[i]); py=np.asarray(E.io_seg_pully[i]); hz=np.asarray(E.io_seg_haszed[i]); hp=np.asarray(E.io_seg_hasphi[i]); dx=np.asarray(E.io_seg_dx[i]); st={}
    for q in range(len(co)):
        k=co[q]; 
        if d[k]>2 or pt[t[k]]<=3 or abs(dx[q])>=50 or px[q]<=-998: continue
        a,b=cut[(pb(pt[t[k]]),rg(et[t[k]]),d[k],s[k])]
        my=hz[q]==1 and not (d[k]==1 and s[k]==4)
        if abs(px[q])<a and (not my or (py[q]>-998 and abs(py[q])<b)): st.setdefault(int(t[k]),set()).add((int(d[k]),int(s[k])))
    return {x for x,v in st.items() if len(v)>=2}
n4=n3=lost=0; cl=Counter(); share=0; den=k4=k3=0
puden=pufound=0
for i in range(len(A)):
    f4=found(A,i); j=ib[int(A.evt[i])]; f3=found(B,j); n4+=len(f4); n3+=len(f3); lost+=len(f3-f4)
    pdg=np.abs(np.asarray(A.trk_any_pdg[i])); ev=np.asarray(A.trk_any_evt[i]); r=np.asarray(A.trk_any_r[i]); md=np.asarray(A.trk_any_mudec_r[i])
    for x in f4:
        w='in both' if x in f3 else 'only v14'
        k=('real muon, r<1 cm' if r[x]<1 else 'real muon, r>1 cm') if pdg[x]==13 else 'pi or K with decay to muon' if md[x]>=0 else 'no particle' if pdg[x]==0 else 'hadron or other, no decay stored'
        cl[(w,k)]+=1
    tp=np.asarray(A.tp_trk[i]); tpt=np.asarray(A.tp_pt[i]); te=np.abs(np.asarray(A.tp_eta[i])); tr=np.hypot(np.asarray(A.tp_vx[i]),np.asarray(A.tp_vy[i]))
    for m in np.where((tpt>3)&(te<2.4)&(tr<1))[0]: den+=1; k4+=int(tp[m]) in f4; k3+=int(tp[m]) in f3
print(f'{sys.argv[3]}: {len(A)} events. objects pT>3 v14 {n4}, v13 {n3}, in v13 not v14 {lost}. signal muons found v14 {k4}, v13 {k3} of {den}')
for k,v in sorted(cl.items()): print('   ',k,v)
