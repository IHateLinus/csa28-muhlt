"""Direction cut on top of the pull cut, probe v14 (15 Dec 2026). NOT CHECKED.
Question: how many of the MinBias objects left by the pull cut (f = 0.99) does a cut on the segment direction remove, at what cost in
BsToMuMu muons, and what are the remaining ones.
Base: |pull x| < Cs, |pull y| < Ct (y-measuring segments) per track pT bin x region x station, cuts file of the blind recompute (checked).
Added: |dir x| = |d(dx/dz)| / hypot(segment err, propagated track err) < Dx(q), same segment. 'xy' adds the same in y for segments measuring y.
D(q) = q quantile of the best own segment (smallest |pull x|, base cuts passed) of prompt signal muon tracks, EVEN events of all signal
samples, per cell and station; below 200 entries: all regions of the pT bin, then all bins (FIXME coarse fallback, count printed).
Found = >= 2 of 8 DT/CSC stations, track pT > 3. Counted on ODD events. Muons: tp_pt > 3, |eta| < 2.4, r < 1 cm.
Segments with no phi view (no dx/dz) are not cut on x direction (FIXME, count printed).
usage: dir_scan.py <outdir> <file list: label path per line>"""
import sys, os, csv, uproot, numpy as np, awkward as ak
from collections import Counter
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
B=['3-4','4-5','5-10','10-200']; R=['barrel','overlap','endcap']; NMIN=200; QS=[.95,.98,.99,.995,.999]
BR='evt trk_pt trk_eta trk_tp tp_pt tp_eta tp_vx tp_vy tp_trk io_ch_trk io_ch_det io_ch_st io_ch_dxdz io_ch_dydz io_ch_dxdzerr io_ch_dydzerr io_seg_ch io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed io_seg_hasphi io_seg_tp io_seg_dxdz io_seg_dydz io_seg_dxdzerr io_seg_dydzerr trk_any_pdg trk_any_r trk_any_mudec_r'.split()
C=np.full((5,3,8,2),np.nan)
for r in csv.DictReader(open('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv')):
    b=B.index(r['ptbin']) if r['ptbin'] in B else 4
    C[b,R.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1]=[float(r['Cs'] or 'nan'),float(r['Ct'] or 'nan')]
print('cells without x cut',int(np.isnan(C[...,0]).sum()),'without y cut',int(np.isnan(C[...,1]).sum()))
f=lambda x,t=float:ak.to_numpy(ak.flatten(x)).astype(t)
def load(lab,p):
    a=uproot.open(p)['probe/t'].arrays(BR); n=len(a)
    off=lambda x:np.concatenate([[0],np.cumsum(ak.to_numpy(ak.num(x)))[:-1]])
    ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.io_seg_dx))); g=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); to=off(a.trk_pt); t=to[ev]+f(a.io_ch_trk,int)[g]
    pt=f(a.trk_pt); eta=np.abs(f(a.trk_eta)); det=f(a.io_ch_det,int)[g]; st=f(a.io_ch_st,int)[g]
    tpt=f(a.tp_pt); sel=(tpt>3)&(np.abs(f(a.tp_eta))<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); pev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.tp_pt)))
    tt=f(a.tp_trk,int); ttp=f(a.trk_tp,int); prompt=np.zeros(len(pt),bool); k=ttp>=0; tev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.trk_pt))); prompt[k]=sel[off(a.tp_pt)[tev[k]]+ttp[k]]
    evt=ak.to_numpy(a.evt).astype(np.int64); px=np.abs(f(a.io_seg_pullx)); py=np.abs(f(a.io_seg_pully)); hz=f(a.io_seg_haszed,int)==1; hp=f(a.io_seg_hasphi,int)==1
    cb=np.select([pt<4,pt<5,pt<10,pt<200],[0,1,2,3],4); cr=np.select([eta<.83,eta<1.24],[0,1],2)
    dr=lambda v:np.abs(f(a['io_seg_'+v])-f(a['io_ch_'+v])[g])/np.hypot(f(a[f'io_seg_{v}err']),f(a[f'io_ch_{v}err'])[g])
    with np.errstate(all='ignore'): ax,ay=dr('dxdz'),dr('dydz')
    si=(det-1)*4+st-1; m=(det<3)&(pt[t]>3)&(np.abs(f(a.io_seg_dx))<50)&(px<998); my=(det==2)|hz
    c=np.full((len(t),2),np.nan); c[m]=C[cb[t[m]],cr[t[m]],si[m]]
    ok=m&(px<c[:,0])&(~my|np.isnan(c[:,1])|((py<998)&(py<c[:,1])))
    xd=(det==2)|hp
    S=dict(t=t[ok],si=si[ok],b=cb[t[ok]],r=cr[t[ok]],px=px[ok],ax=np.where(xd,ax,0)[ok],ay=np.where(my,ay,0)[ok],own=((f(a.io_seg_tp,int)==ttp[t])&(ttp[t]>=0))[ok],ev=evt[ev[ok]],nox=int((~xd[ok]).sum()),my=my[ok])
    return dict(lab=lab,n=n,nodd=int((evt%2==1).sum()),S=S,nt=len(pt),tb=cb,tr=cr,todd=evt[tev]%2==1,prompt=prompt,pdg=np.abs(f(a.trk_any_pdg,int)),rr=f(a.trk_any_r),md=f(a.trk_any_mudec_r),mt=np.where(tt>=0,to[pev]+tt,-1)[sel],modd=(evt[pev]%2==1)[sel])
D=[load(*l.split()[:2]) for l in open(sys.argv[2]) if l.strip()]
print('files',len(D),'segments passing base without phi view',sum(d['S']['nox'] for d in D))
# derive
E=[]
for d in D:
    if d['lab']=='MinBias': continue
    s=d['S']; k=s['own']&d['prompt'][s['t']]&(s['ev']%2==0); ix=np.where(k)[0]; ix=ix[np.lexsort((s['px'][ix],s['si'][ix],s['t'][ix]))]
    _,u=np.unique(s['t'][ix]*8+s['si'][ix],return_index=True); ix=ix[u]; E.append(np.c_[s['b'][ix],s['r'][ix],s['si'][ix],s['ax'][ix],s['ay'][ix],s['my'][ix]])
E=np.concatenate(E); W={q:np.full((5,3,8,2),np.inf) for q in QS}; fb=Counter()
for b in range(5):
    for r in range(3):
        for s in range(8):
            for v in (0,1):
                z=E[(E[:,2]==s)&np.isfinite(E[:,3+v])&((v==0)|(E[:,5]==1))]
                for lev,h in enumerate([z[(z[:,0]==b)&(z[:,1]==r)],z[z[:,0]==b],z]):
                    if len(h)>=NMIN: break
                fb[lev if len(h)>=NMIN else 'few']+=1
                for q in QS:
                    if len(h): W[q][b,r,s,v]=np.quantile(h[:,3+v],q)
print('threshold source (0 own cell, 1 pT bin, 2 all)',dict(fb))
def found(d,q,xy):
    s=d['S']; ok=np.ones(len(s['t']),bool)
    if q:
        w=W[q][s['b'],s['r'],s['si']]; ok=s['ax']<=w[:,0]
        if xy: ok&=s['ay']<=w[:,1]
    return np.bincount(np.unique(s['t'][ok]*8+s['si'][ok])//8,minlength=d['nt'])>=2
rows=[]; cells=[]; truth=[]
for q,xy in [(0,0)]+[(q,xy) for xy in (0,1) for q in QS]:
    nm='pull only' if not q else f"dir {'x and y' if xy else 'x'} q={q}"; k=n=o=ne=0; T=Counter(); ce=Counter()
    for d in D:
        F=found(d,q,xy)
        if d['lab']=='BsToMuMu':
            m=d['mt'][d['modd']]; n+=len(m); k+=int(F[m[m>=0]].sum())
        if d['lab']=='MinBias':
            z=np.where(F&d['todd'])[0]; o+=len(z); ne+=d['nodd']
            for i in z:
                T['real muon, r<1 cm' if d['pdg'][i]==13 and d['rr'][i]<1 else 'real muon, r>1 cm' if d['pdg'][i]==13 else 'decay to muon' if d['md'][i]>=0 else 'no particle' if d['pdg'][i]==0 else 'hadron or other']+=1; ce[(int(d['tb'][i]),int(d['tr'][i]))]+=1
    rows.append([nm,k,n,f'{k/max(n,1):.4f}',o,ne,f'{o/max(ne,1):.4f}']); print(rows[-1],dict(T))
    truth+=[[nm,a,c] for a,c in sorted(T.items())]; cells+=[[nm,(B+['>200'])[a],R[b],c] for (a,b),c in sorted(ce.items())]
for fn,h,x in (('totals.csv','cut,muons_found,muons,eff,objects,minbias_events,per_event',rows),('truth.csv','cut,kind,objects',truth),('cells.csv','cut,ptbin,region,objects',cells)):
    w=csv.writer(open(f'{out}/{fn}','w')); w.writerow(h.split(',')); w.writerows(x)
print('END ok')
