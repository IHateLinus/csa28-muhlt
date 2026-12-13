import numpy as np, pandas as pd, uproot, awkward as ak
exec(open('/tmp/claude-31008/s/599367624097/scratchpad/check-saloss/recompute.py').read().split("print('\\n== Q1")[0].replace("print(","(lambda *a,**k:None)("))
sel['found']=sel.dr_sa_hlt<0.1
trg={k:g for k,g in tr.groupby(['run','lumi','evt'])}
fe=sel[(sel.region=='endcap')&sel.found]
n=0;m=0
for r in fe.itertuples():
    g=trg[(r.run,r.lumi,r.evt)]; g=g[(g.valid==1)&(g.bx==0)&(g.unconstrained==0)&(g.quality>3)&(g.rels==127)]
    d=dr(g.eta,g.phi,r.reta,r.rphi) if len(g) else np.array([np.inf])
    n+= d.min()<0.1; m+= d.min()<0.3
print('found endcap',len(fe),': with a translator-passing track (valid,bx0,constrained,q>3,rels127) dR<0.1:',n,' dR<0.3:',m)
# found endcap: which SA tf matched
sag={k:g for k,g in sa.groupby(['run','lumi','evt'])}
tfs=[]
for r in sel[sel.found].itertuples():
    g=sag[(r.run,r.lumi,r.evt)]; g=g[g.coll=='sa_hlt']; d=dr(g.eta,g.phi,r.reta,r.rphi); tfs.append((r.region,int(g.iloc[np.argmin(d)].tf)))
print('found: region x matched SA tf', pd.Series(tfs).value_counts().to_dict())
# overlap evt 1082 and no-ref muon
for ev in [(1,11,1082),(1,42,4134)]:
    r=sel[(sel.run==ev[0])&(sel.lumi==ev[1])&(sel.evt==ev[2])]
    print('event',ev); print(r[['tp_pt','tp_eta','tp_phi','reta','rphi','rsrc','region','dr_sa_hlt']].to_string())
    g=trg[ev]; print(g[['endcap','bx','valid','unconstrained','quality','rels','pt','eta','phi']].assign(d=lambda x: [min(dr(e,p,r.tp_eta.values,r.tp_phi.values)) for e,p in zip(x.eta,x.phi)]).query('d<0.5').to_string())
    print(sag.get(ev,pd.DataFrame())[['coll','pt','eta','phi','tf','nstub','stub_layers']].to_string() if ev in sag else 'no SA rows')
# DT stubs vs overlap truth muons, eta only (no phi), same event
stg={k:g for k,g in st.groupby(['run','lumi','evt'])}
lo=sel[(sel.region=='overlap')&~sel.found]; tot=0;pas=0;pas_tr=0
for r in lo.itertuples():
    s=stg.get((r.run,r.lumi,r.evt));
    if s is None: continue
    s=s[(s.type==1)&(s.bx==0)]; et=np.where((s.etaQuality==0)|(s.etaQuality%2==1),s.eta1,s.eta2)
    tot+=len(s); pas+=int((np.abs(et-r.tp_eta)<0.3).sum())
print('lost overlap muons: bx0 DT stubs in their events',tot,' passing |eta_field - tp_eta|<0.3 (no phi cut):',pas)
dt=st[(st.type==1)]
print('all DT stubs, eta field used by associateStubs: |field|<0.53 count',int((np.abs(np.where((dt.etaQuality==0)|(dt.etaQuality%2==1),dt.eta1,dt.eta2))<0.53).sum()),'; values in (-1.5,1.5):',sorted(set(np.round(dt.eta1[dt.eta1.abs()<1.5],4))))
print('DT etaQuality==0 eta1 values:',dt[dt.etaQuality==0].eta1.round(3).value_counts().to_dict())
# ntuple l1sa kind vs sa_hlt
rows=[]
for f in F:
    a=uproot.open(f)['probe/t'].arrays(['run','lumi','evt','l1sa_pt','l1sa_eta','l1sa_phi','l1sa_kind','l1sa_tf'])
    for i in range(len(a)):
        for j in range(len(a.l1sa_pt[i])): rows.append((int(a.run[i]),int(a.lumi[i]),int(a.evt[i]),float(a.l1sa_pt[i][j]),round(float(a.l1sa_eta[i][j]),3),int(a.l1sa_kind[i][j]),int(a.l1sa_tf[i][j])))
l=pd.DataFrame(rows,columns=['run','lumi','evt','pt','eta','kind','tf'])
print('ntuple l1sa by kind:',l.kind.value_counts().to_dict())
h=sa[sa.coll=='sa_hlt'].copy(); h['eta']=h.eta.round(3)
for k in sorted(l.kind.unique()):
    lk=l[l.kind==k]; mm=h.merge(lk,on=['run','lumi','evt','eta'],how='inner')
    print(f' kind {k}: n {len(lk)}, sa_hlt rows matched on (event,eta 3dp): {len(mm)}')
