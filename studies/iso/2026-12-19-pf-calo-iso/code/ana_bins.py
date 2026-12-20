"""PF neutral isolation against the release calorimeter isolation in bins of muon pT, at equal W/Z efficiency in each bin. NOT CHECKED.
His choice 20 Dec 2026 ~09:20 PT, "B. compare where we can" (B = in pT bins over the full range, equal W/Z efficiency in each bin).
Input: ../out/pfiso_cands_{0,1}.csv from build.py (even 0, odd 1). Classes and combined isolation exactly as ana.py.
Only muons with a release L3 muon within dR 0.1 (the release decision needs one), for every column.
Release = our track iso < 0.25 and release calo, ecal/pT <= 0.41, hcal/pT <= 0.40, hgcal/pT <= 4.70 (release pT; <= as HLTGenericFilter).
pT bins (our muon track pT): edges 0, 5, 10, 24, 40, 200, inf. 10 and 200 are his pT regions (14 Dec), 24 the IsoMu24 threshold, 40 his W/Z range.
  Above 200 GeV the design has no isolation (17 Dec); the bin is shown for completeness.
In each bin, the target is the count of even matched W/Z sample muons that the release keeps. Each of our cuts (value <= cut) is set on the same even
muons of that bin to keep the count closest to it (exact unless values tie), then applied to odd muons. A bin with fewer than NMIN even matched W/Z muons gets no equal-efficiency
cut (my threshold, his to change): it shows the release and our inclusive cut of ana.py instead, marked.
Errors: 68% Clopper-Pearson interval on each share.
usage: ana_bins.py > ../out/ana_bins.log   (writes ../out/bins_odd.csv)"""
import os,numpy as np,pandas as pd
from scipy.stats import beta
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/'
TRKCUT=0.25; EDGES=[0,5,10,24,40,200,np.inf]; NMIN=20
VARS=[('track only',None,None,None),('ours (2 GeV, rho)',2.0,0.0,'rho'),('ours (3 GeV, rho)',3.0,0.0,'rho'),('ours (3 GeV, none)',3.0,0.0,'none')]
def relabel(d):   # as ana.py
    d=d.copy(); d['class0']=d['class']; m=d.tp_motherId.abs()
    nosig=d['class'].isin(['pileup','fake'])
    d.loc[nosig,'class']=np.where(d.trk_any_pdg[nosig].abs()==13,'pileup','fake')
    onium=(d['class']=='c')&(m<1000000)&(((m%1000)//10)==44); d.loc[onium,'class']='ccbar_out'; return d
e=relabel(pd.read_csv(O+'pfiso_cands_0.csv')); o=relabel(pd.read_csv(O+'pfiso_cands_1.csv'))
def rows(d): return [('W/Z sample muons',d['sample'].isin(['WToMuNu','ZMM'])&(d['class']=='prompt')),
      ('ttbar W muons',(d['sample']=='TTbar')&(d['class']=='W')),('ttbar b to mu X',(d['sample']=='TTbar')&(d['class']=='b')),
      ('ttbar c to mu X',(d['sample']=='TTbar')&(d['class']=='c')),
      ('fakes, ttbar and MinBias',d['sample'].isin(['TTbar','MinBias'])&(d['class']=='fake')),
      ('pileup muons, ttbar and MinBias',d['sample'].isin(['TTbar','MinBias'])&(d['class']=='pileup')),
      ('BsToMuMu b decay',(d['sample']=='BsToMuMu')&(d['class']=='bdecay'))]
def relpass(d): return (d.rel_dr>=0)&(d.reliso_dz005<TRKCUT)&(d.rel_ecal/d.rel_pt<=0.41)&(d.rel_hcal/d.rel_pt<=0.40)&(d.rel_hgcal/d.rel_pt<=4.70)
ew_all=e['sample'].isin(['WToMuNu','ZMM'])&(e['class']=='prompt')
EA={}
for _,thr,veto,pu in VARS[1:]:
    k=f'n_{thr}_{veto}'; EA[(thr,veto,pu)]=e[k][ew_all].mean()/e.rho[ew_all].mean() if pu=='rho' else 0.
def val(d,v):
    _,thr,veto,pu=v
    if thr is None: return d.reliso_dz005
    return (d.reliso_dz005*d.pt+np.maximum(0,d[f'n_{thr}_{veto}']-EA[(thr,veto,pu)]*d.rho))/d.pt
# inclusive cuts of ana.py (equal inclusive W/Z count with the release), for bins without enough W/Z muons
em_all=ew_all&(e.rel_dr>=0); kk_all=int(relpass(e)[em_all].sum())
def cutkeep(x,kk):
    # cut c, used as value <= c, whose count of even W/Z muons is closest to kk (ties in the values, e.g. track iso 0, can make kk unreachable)
    s=np.sort(np.asarray(x)); u=np.unique(s); cnt=np.searchsorted(s,u,side='right')
    cand=[(abs(0-kk),0,float(s[0]-1e-6))]+[(abs(int(c)-kk),int(c),float(v)) for c,v in zip(cnt,u)]
    return min(cand)[2]
INCL={v[0]:cutkeep(val(e[em_all],v),kk_all) for v in VARS}
def ci(k,n):
    if n==0: return (np.nan,np.nan)
    lo=beta.ppf(0.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(0.84,k+1,n-k) if k<n else 1.; return lo,hi
def pc(k,n):
    if n==0: return '      -      '
    lo,hi=ci(k,n); return f'{100*k/n:5.1f} ({100*lo:4.1f}-{100*hi:5.1f})'
o['rel_pass']=relpass(o); e['rel_pass']=relpass(e); res=[]
print(f'Odd events, matched muons. Cells: kept / N, then % with 68% Clopper-Pearson interval. Bins of our muon pT in GeV.')
print(f'Inclusive cuts (bins with fewer than {NMIN} even W/Z muons): '+', '.join(f'{k} {c:.4f}' for k,c in INCL.items()))
for lo,hi in zip(EDGES[:-1],EDGES[1:]):
    be=(e.pt>=lo)&(e.pt<hi); bo=(o.pt>=lo)&(o.pt<hi)
    em=ew_all&(e.rel_dr>=0)&be; ne=int(em.sum()); kk=int(e.rel_pass[em].sum())
    eq=ne>=NMIN
    cuts={v[0]:(cutkeep(val(e[em],v),kk) if eq else INCL[v[0]]) for v in VARS}
    kept={v[0]:int((val(e[em],v)<=cuts[v[0]]).sum()) for v in VARS}
    hdr=f'\npT {lo:g}-{hi:g}: even W/Z {ne}, release keeps {kk}'
    hdr+=(f' = {100*kk/ne:.1f}%. Our cuts keep the same count of them: ' if eq else f'. TOO FEW for equal efficiency, inclusive cuts used: ')
    print(hdr+', '.join(f'{k} {c:.4f} (keeps {kept[k]})' for k,c in cuts.items()))
    if lo>=200: print('  (above 200 GeV the design has no isolation)')
    print(f'  {"":32s} {"N":>5s}  {"release":>20s}'+''.join(f'  {v[0]:>20s}' for v in VARS))
    for name,h in rows(o):
        m=h&bo&(o.rel_dr>=0); n=int(m.sum()); kr=int(o.rel_pass[m].sum()); line=f'  {name:32s} {n:5d}  {kr:4d} {pc(kr,n)}'
        r=dict(pt_lo=lo,pt_hi=hi,equal_eff=eq,even_wz=ne,even_wz_release=kk,cls=name,N=n,release=kr)
        for v in VARS:
            k=int((val(o[m],v)<=cuts[v[0]]).sum()); line+=f'  {k:4d} {pc(k,n)}'; r[v[0]]=k; r['cut '+v[0]]=round(cuts[v[0]],5)
        print(line); res.append(r)
pd.DataFrame(res).to_csv(O+'bins_odd.csv',index=False)
