"""PF neutral isolation added to the track isolation, odd events, against track isolation < 0.25 and the release calorimeter isolation. NOT CHECKED.
Input: ../out/pfiso_cands_{0,1}.csv from build.py (even 0, odd 1). Classes relabelled exactly as studies/iso/2026-12-19-iso-cut-0.25/code/recount.py
(one pileup rule, |trk_any_pdg| 13; charmonium out of c).
Combined isolation = (track iso sum + max(0, neutral sum - EA * rho)) / muon track pT. Track iso sum = reliso_dz005 * pt.
neutral sum = PF photons and neutral hadrons, pT > thr, veto <= dR < 0.3. rho = stored release hltFixedGridRhoFastjetAll.
EA (effective area) = mean neutral sum / mean rho over even W/Z sample muons (zero intercept). EA = 0 means no pileup correction.
Two cuts: (a) 0.25 as decided for track isolation, (b) the cut that keeps the same share of even W/Z muons as track < 0.25 does (900/909).
Release: release L3 muon within dR 0.1 of ours, passing ecal/pT < 0.41, hcal/pT < 0.40, hgcal/pT < 4.70 (release pT, no rho correction).
Release comparison only on muons with a release match, for all columns (the release misses most barrel muons, barrel L1 bug).
usage: ana.py > ../out/ana.log"""
import os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../out/'
THR=[0.5,1.0,2.0,3.0]; VETO=[0.0,0.02,0.05,0.1]; TRKCUT=0.25
def relabel(d):   # copied from studies/iso/2026-12-19-iso-cut-0.25/code/recount.py
    d=d.copy(); d['class0']=d['class']; m=d.tp_motherId.abs()
    nosig=d['class'].isin(['pileup','fake'])
    d.loc[nosig,'class']=np.where(d.trk_any_pdg[nosig].abs()==13,'pileup','fake')
    onium=(d['class']=='c')&(m<1000000)&(((m%1000)//10)==44); d.loc[onium,'class']='ccbar_out'; return d
e=relabel(pd.read_csv(O+'pfiso_cands_0.csv')); o=relabel(pd.read_csv(O+'pfiso_cands_1.csv'))
def rows(d): return [('W/Z sample muons',d['sample'].isin(['WToMuNu','ZMM'])&(d['class']=='prompt')),
      ('ttbar W muons',(d['sample']=='TTbar')&(d['class']=='W')),('ttbar b to mu X',(d['sample']=='TTbar')&(d['class']=='b')),
      ('ttbar c to mu X',(d['sample']=='TTbar')&(d['class']=='c')),('ttbar fakes',(d['sample']=='TTbar')&(d['class']=='fake')),
      ('MinBias fakes',(d['sample']=='MinBias')&(d['class']=='fake')),('ttbar pileup muons',(d['sample']=='TTbar')&(d['class']=='pileup')),
      ('MinBias pileup muons',(d['sample']=='MinBias')&(d['class']=='pileup')),('BsToMuMu b decay (check)',(d['sample']=='BsToMuMu')&(d['class']=='bdecay'))]
ew=e['sample'].isin(['WToMuNu','ZMM'])&(e['class']=='prompt'); trk_e=e.reliso_dz005[ew]; target=np.mean(trk_e<TRKCUT)
print(f'even W/Z muons {ew.sum()}, track iso < {TRKCUT} keeps {(trk_e<TRKCUT).sum()} = {100*target:.2f}%  (the share every combined cut (b) keeps)')
def comb(d,thr,veto,ea): n=d[f'n_{thr}_{veto}']; return (d.reliso_dz005*d.pt+np.maximum(0,n-ea*d.rho))/d.pt
res=[]; cfg=[]
for thr in THR:
    for veto in VETO:
        k=f'n_{thr}_{veto}'; EA=e[k][ew].mean()/e.rho[ew].mean()
        for ea,lab in ((0.,'none'),(EA,'rho')):
            ce=comb(e[ew],thr,veto,ea)
            # cut between the kk-th and kk+1-th even W/Z values, so it keeps the same count as track < 0.25
            s=np.sort(ce.values); kk=int((trk_e<TRKCUT).sum()); cb=float((s[kk-1]+s[kk])/2) if kk<len(s) else float(s[-1]+1e-6)
            co=comb(o,thr,veto,ea); cfg.append((thr,veto,lab,EA if lab=='rho' else 0.,cb))
            for name,h in rows(o):
                n=int(h.sum()); res.append(dict(thr=thr,veto=veto,pu=lab,EA=round(EA if lab=='rho' else 0.,4),cut_b=round(cb,4),cls=name,N=n,
                    pass_trk=int((o.reliso_dz005[h]<TRKCUT).sum()),pass_a=int((co[h]<TRKCUT).sum()),pass_b=int((co[h]<cb).sum())))
R=pd.DataFrame(res); R.to_csv(O+'scan_odd.csv',index=False)
def pc(k,n): return f'{100*k/n:5.1f}' if n else '   - '
print('\nScan, odd events. % passing. trk = track iso < 0.25 alone. (a) combined < 0.25. (b) combined < cut keeping the even W/Z share of trk.')
for (thr,veto,pu),g in R.groupby(['thr','veto','pu'],sort=False):
    g=g.set_index('cls'); print(f'\nthr {thr} GeV, veto {veto}, pileup correction {pu}, EA {g.EA.iloc[0]}, cut (b) {g.cut_b.iloc[0]}')
    for c,r in g.iterrows(): print(f'  {c:26s} N {r.N:5d}  trk {pc(r.pass_trk,r.N)}  (a) {pc(r.pass_a,r.N)}  (b) {pc(r.pass_b,r.N)}')
# release, on muons with a release match, all columns on the same muons
print('\nRelease comparison, odd events, only muons with a release L3 muon within dR 0.1. % passing.')
o['rel_pass']=(o.rel_dr>=0)&(o.rel_ecal/o.rel_pt<0.41)&(o.rel_hcal/o.rel_pt<0.40)&(o.rel_hgcal/o.rel_pt<4.70)
best=[(2.0,0.0,'rho'),(3.0,0.0,'rho'),(3.0,0.0,'none')]
for name,h in rows(o):
    m=h&(o.rel_dr>=0); n=int(m.sum()); line=f'  {name:26s} N matched {n:5d} of {int(h.sum()):5d}  trk {pc((o.reliso_dz005[m]<TRKCUT).sum(),n)}  release calo {pc(o.rel_pass[m].sum(),n)}  trk and release calo {pc(((o.reliso_dz005<TRKCUT)&o.rel_pass)[m].sum(),n)}'
    for thr,veto,pu in best:
        c=[x for x in cfg if x[:3]==(thr,veto,pu)][0]; line+=f'  ours({thr},{pu}) (b) {pc((comb(o,thr,veto,c[3])[m]<c[4]).sum(),n)}'
    print(line)
# Equal W/Z efficiency with the release. Target = share of even matched W/Z muons passing track < 0.25 and the release calo cuts.
# Track-only and combined cuts are set on the same even matched W/Z muons to keep that share, then applied to odd matched muons.
e['rel_pass']=(e.rel_dr>=0)&(e.rel_ecal/e.rel_pt<0.41)&(e.rel_hcal/e.rel_pt<0.40)&(e.rel_hgcal/e.rel_pt<4.70)
em=ew&(e.rel_dr>=0); kk=int(((e.reliso_dz005<TRKCUT)&e.rel_pass)[em].sum()); ne=int(em.sum())
def cutkeep(v,kk): s=np.sort(np.asarray(v)); return float((s[kk-1]+s[kk])/2)
print(f'\nEqual W/Z efficiency with the release. Even matched W/Z muons {ne}, track < 0.25 and release calo keep {kk} = {100*kk/ne:.1f}%. Every cut below keeps the same count of them.')
ct=cutkeep(e.reliso_dz005[em],kk); print(f'  track-only cut {ct:.4f}')
cc={}
for thr,veto,pu in best:
    c=[x for x in cfg if x[:3]==(thr,veto,pu)][0]; cc[(thr,veto,pu)]=(c[3],cutkeep(comb(e[em],thr,veto,c[3]),kk)); print(f'  combined ({thr} GeV, {pu}) cut {cc[(thr,veto,pu)][1]:.4f}')
for name,h in rows(o):
    m=h&(o.rel_dr>=0); n=int(m.sum()); line=f'  {name:26s} N matched {n:5d}  trk and release calo {pc(((o.reliso_dz005<TRKCUT)&o.rel_pass)[m].sum(),n)}  track only {pc((o.reliso_dz005[m]<ct).sum(),n)}'
    for k,(ea,cut) in cc.items(): line+=f'  ours({k[0]},{k[2]}) {pc((comb(o,k[0],k[1],ea)[m]<cut).sum(),n)}'
    print(line)
