import pandas as pd, numpy as np, ast
from scipy.stats import beta
T='/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v2-bypass/tables/'
V=['hlt','saloss','rel','r0','r120','bz','om0','r120bz','r0bz']
def cp(k,n,a=0.3173):
    lo=0 if k==0 else beta.ppf(a/2,k,n-k+1); hi=1 if k==n else beta.ppf(1-a/2,k+1,n-k); return lo,hi
def fmt(k,n):
    if n==0: return '0/0'
    lo,hi=cp(k,n); return f'{k}/{n}={k/n:.3f}[{lo:.3f},{hi:.3f}]'
bins=[('barrel',0,0.83),('overlap',0.83,1.24),('endcap',1.24,2.4),
      ('ov.83-.9',0.83,0.9),('ov.9-1.0',0.9,1.0),('ov1.0-1.1',1.0,1.1),('ov1.1-1.24',1.1,1.24),
      ('ec1.24-1.6',1.24,1.6),('ec1.6-2.0',1.6,2.0),('ec2.0-2.2',2.0,2.2),('ec2.2-2.4',2.2,2.4)]
for s in ['singlemu-500','zmm-300','ttbar-200']:
    d=pd.read_csv(T+s+'-v2.csv'); t=pd.read_csv(T+s+'-v2_truth.csv'); u=pd.read_csv(T+s+'-v2_unmatched.csv')
    print('\n'+'='*30,s)
    t['ae']=t.eta.abs()
    # region label check
    lab=np.select([t.ae<0.83,t.ae<1.24,t.ae<2.4],['barrel','overlap','endcap'],'out')
    print('truth reg label mismatches vs |eta|:',(lab!=t.reg).sum(),' pt<=2:',(t.pt<=2).sum(),' hasref False:',(~t.hasref).sum())
    t['key']=t.key.apply(ast.literal_eval)
    ev=set(map(tuple,d[d.coll=='_event_'][['run','lumi','evt']].values))
    print('truth events not in dump:',sum(k not in ev for k in t.key),' events with truth:',t.key.nunique(),'of',len(ev))
    tr=t[t.hasref]
    print('FOUND (n_v>=1) / N with hasref, 68% CP interval')
    for v in V:
        print(f' {v:7s}',' | '.join(f'{b}:{fmt((tr[(tr.ae>=lo)&(tr.ae<hi)]["n_"+v]>=1).sum(),((tr.ae>=lo)&(tr.ae<hi)).sum())}' for b,lo,hi in bins))
    print('DUPLICATES (n_v>=2) / found')
    for v in V:
        print(f' {v:7s}',' | '.join(f'{b}:{(tr[(tr.ae>=lo)&(tr.ae<hi)]["n_"+v]>=2).sum()}/{(tr[(tr.ae>=lo)&(tr.ae<hi)]["n_"+v]>=1).sum()}' for b,lo,hi in bins[:3]))
    nev=len(ev)
    print(f'UNMATCHED SA (stored list), Nev={nev}')
    for v in V:
        x=u[u.coll==v]; tf=x.tf
        print(f' {v:7s} total {len(x)} ({len(x)/nev:.3f}/ev)  BMTF {(tf==0).sum()}  OMTF {tf.isin([1,2]).sum()}  EMTF {tf.isin([3,4]).sum()}  EMTF pt>20 {(tf.isin([3,4])&(x.pt>20)).sum()}')
    # unmatched entries exist in SA dump
    d2=d.copy(); d2['key']=list(zip(d2.run,d2.lumi,d2.evt))
    u2=u.copy(); u2['key']=u2.key.apply(ast.literal_eval)
    m=u2.merge(d2[['key','coll','tf','pt','eta']].assign(ok=1),on=['key','coll','tf'],how='left',suffixes=('','_d'))
    m['hit']=(abs(m.pt-m.pt_d)<1e-3)&(abs(m.eta-m.eta_d)<1e-3)
    g=m.groupby(list(u2.columns.drop('sample'))+[],dropna=False).hit.any() if False else None
    m['rid']=m.index
    u2['rid']=range(len(u2))
    mm=u2.merge(d2[['key','coll','tf','pt','eta']],on=['key','coll','tf'],how='left',suffixes=('','_d'))
    mm['hit']=(abs(mm.pt-mm.pt_d)<1e-3)&(abs(mm.eta-mm.eta_d)<1e-3)
    print(' unmatched rows not found in SA dump:',(~mm.groupby('rid').hit.any()).sum(),'of',len(u2))
    # SA counts per coll vs unmatched fraction
    for v in V: pass
    # rel vs hlt (and saloss) event by event
    cols=['pt','eta','phi','tf','q','hwQual','nstub','stub_layers','nbarrelstub']
    def evlist(c):
        x=d[d.coll==c].copy(); x['stub_layers']=x.stub_layers.astype(str)
        return {k:sorted(map(tuple,g[cols].values.tolist())) for k,g in x.groupby(['run','lumi','evt'])}
    H=evlist('hlt')
    for c in ['rel','saloss']:
        R=evlist(c); keys=set(H)|set(R)
        diff=[k for k in keys if H.get(k,[])!=R.get(k,[])]
        print(f' {c} vs hlt: events differing {len(diff)} of {len(ev)} (events with any muon: hlt {len(H)}, {c} {len(R)})')
    # stored truth counts: hlt vs rel
    print(' truth n_hlt!=n_rel:',(t.n_hlt!=t.n_rel).sum(),' n_saloss!=n_hlt:',(t.n_saloss!=t.n_hlt).sum())
    # muons lost vs gained relative to rel
    for v in V[3:]:
        print(f'  {v:7s} vs rel: found->lost {((tr.n_rel>=1)&(tr["n_"+v]==0)).sum()}, lost->found {((tr.n_rel==0)&(tr["n_"+v]>=1)).sum()}')
