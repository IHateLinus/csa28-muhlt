import os, sys, numpy as np, pandas as pd, uproot, awkward as ak
D='/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v1/tables-v1'
F=['/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root',
   '/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root']
tr=pd.read_csv(D+'/emtf_tracks.csv'); hits=pd.read_csv(D+'/emtf_hits.csv')
st=pd.read_csv(D+'/gmt_stubs.csv'); sa=pd.read_csv(D+'/sa_muons.csv')
key=lambda df:list(zip(df.run,df.lumi,df.evt))
def dphi(a,b):
    d=np.asarray(a)-np.asarray(b); return (d+np.pi)%(2*np.pi)-np.pi
def dr(e1,p1,e2,p2): return np.hypot(np.asarray(e1)-np.asarray(e2),dphi(p1,p2))
# truth
rows=[]; evkeys=set()
for f in F:
    t=uproot.open(f)['probe/t']
    br=['run','lumi','evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy']+[f'tp_{s}_{v}' for s in ['dt1','dt2','csc1','csc2'] for v in ['eta','phi']]
    a=t.arrays(br,library='ak')
    for i in range(len(a)):
        k=(int(a.run[i]),int(a.lumi[i]),int(a.evt[i])); evkeys.add(k)
        for j in range(len(a.tp_pt[i])):
            r=dict(run=k[0],lumi=k[1],evt=k[2],j=j,file=os.path.basename(f))
            for b in br[3:]: r[b]=float(a[b][i][j])
            rows.append(r)
tp=pd.DataFrame(rows)
print('truth events',len(evkeys),'tp entries',len(tp))
tabkeys={n:set(key(df)) for n,df in [('emtf_tracks',tr),('emtf_hits',hits),('gmt_stubs',st),('sa_muons',sa)]}
for n,s in tabkeys.items(): print(f'table {n}: events {len(s)}, in truth {len(s&evkeys)}, truth not in table {len(evkeys-s)}')
print('duplicate truth event keys?', len(evkeys)!=500)
tp['lxy']=np.hypot(tp.tp_vx,tp.tp_vy); tp['aeta']=tp.tp_eta.abs()
sel=tp[(tp.lxy<1)&(tp.tp_pt>2)].copy()
print('prompt pt>2 truth muons all eta:',len(sel))
sel['region']=np.where((sel.aeta>=1.24)&(sel.aeta<2.4),'endcap',np.where((sel.aeta>=0.83)&(sel.aeta<1.24),'overlap','other'))
def ref(r):
    for s in ['csc2','csc1','dt2','dt1']:
        if r[f'tp_{s}_eta']>-998: return pd.Series(dict(reta=r[f'tp_{s}_eta'],rphi=r[f'tp_{s}_phi'],rsrc=s))
    return pd.Series(dict(reta=np.nan,rphi=np.nan,rsrc='none'))
sel=pd.concat([sel,sel.apply(ref,axis=1)],axis=1)
sel=sel[sel.region!='other'].copy()
print(pd.crosstab(sel.region,sel.rsrc))
sag={k:g for k,g in sa.groupby(['run','lumi','evt'])}
def nearest(r,coll,df_by_ev,extra=None):
    g=df_by_ev.get((r.run,r.lumi,r.evt))
    if g is None: return np.inf,None
    g=g if coll is None else g[g.coll==coll]
    if extra is not None: g=g[extra(g)]
    if len(g)==0 or np.isnan(r.reta): return np.inf,None
    d=dr(g.eta,g.phi,r.reta,r.rphi); i=np.argmin(d); return d[i], g.iloc[i]
for c in ['sa_hlt','sa_rerun']:
    sel['dr_'+c]=[nearest(r,c,sag)[0] for r in sel.itertuples()]
sel['found']=sel.dr_sa_hlt<0.1
sel['found_rerun']=sel.dr_sa_rerun<0.1
print('\n== Q1 (found = stored sa_hlt within dR<0.1 of reference)')
for reg in ['endcap','overlap']:
    s=sel[sel.region==reg]; print(reg,'truth',len(s),'found',int(s.found.sum()),'lost',int((~s.found).sum()), '| with sa_rerun found',int(s.found_rerun.sum()))
lost=sel[~sel.found]
le=lost[lost.region=='endcap']; lo=lost[lost.region=='overlap']
print('endcap lost by |eta|:')
for lo_,hi_ in [(1.24,1.4),(1.4,1.6),(1.6,1.8),(1.8,2.0),(2.0,2.2),(2.2,2.4)]:
    s=sel[(sel.region=='endcap')&(sel.aeta>=lo_)&(sel.aeta<hi_)]
    print(f'  {lo_}-{hi_}: lost {int((~s.found).sum())} of {len(s)}')
for lo_,hi_ in [(0.83,1.0),(1.0,1.24)]:
    s=sel[(sel.region=='overlap')&(sel.aeta>=lo_)&(sel.aeta<hi_)]
    print(f'  overlap {lo_}-{hi_}: lost {int((~s.found).sum())} of {len(s)}')
print('lost without any reference position:',int(lost.reta.isna().sum()))
# Q2
print('\n== Q2 EMTF tracks for lost endcap muons')
print('emtf eta sign check: endcap vs sign(eta):'); print(pd.crosstab(tr.endcap,np.sign(tr.eta)))
print('quality vs modelQual sample crosstab head:'); print(pd.crosstab(tr.quality,tr.modelQual).iloc[:6,:6])
trg={k:g for k,g in tr.groupby(['run','lumi','evt'])}
good=lambda g:(g.valid==1)&(g.bx==0)&(g.unconstrained==0)
res=[]
for r in le.itertuples():
    d,t=nearest(r,None,trg,good)
    res.append(dict(run=r.run,lumi=r.lumi,evt=r.evt,eta=r.tp_eta,pt=r.tp_pt,reta=r.reta,rphi=r.rphi,dr=d,
      rels=None if t is None else int(t.rels),quality=None if t is None else int(t.quality),tpt=None if t is None else t.pt))
res=pd.DataFrame(res)
print('lost endcap',len(res),' valid bx0 prompt(unconstrained==0) track dR<0.1:',int((res.dr<0.1).sum()),' dR<0.3:',int((res.dr<0.3).sum()))
for cut in [0.1,0.3]:
    m=res[res.dr<cut]
    rb=pd.cut(m.rels,[-1,97,119,125,126,127],labels=['<98','98-119','120-125','126','127']).value_counts().sort_index()
    print(f' dR<{cut}: rels bins'); print(rb.to_string())
    print(f' dR<{cut}: quality distribution'); print(m.quality.value_counts().sort_index().to_string())
    print(f' dR<{cut}: would pass translator (q>3 & rels==127):',int(((m.quality>3)&(m.rels==127)).sum()),
          ' fail only rels:',int(((m.quality>3)&(m.rels!=127)).sum()),' fail only quality:',int(((m.quality<=3)&(m.rels==127)).sum()),' fail both:',int(((m.quality<=3)&(m.rels!=127)).sum()))
# any track incl unconstrained / any bx
anyt=[nearest(r,None,trg)[0] for r in le.itertuples()]
print(' any EMTF track (no cuts) dR<0.1:',int((np.array(anyt)<0.1).sum()),' dR<0.3:',int((np.array(anyt)<0.3).sum()))
# found endcap: rels/quality of their nearest track (sanity)
fe=sel[(sel.region=='endcap')&sel.found]
ft=[nearest(r,None,trg,good) for r in fe.itertuples()]
fr=pd.DataFrame([dict(dr=d,rels=t.rels,q=t.quality) for d,t in ft if t is not None])
print(' found endcap: nearest good track dR<0.1:',int((fr.dr<0.1).sum()),'of',len(fe),'; rels==127 among them',int(((fr.dr<0.1)&(fr.rels==127)).sum()),'; q>3',int(((fr.dr<0.1)&(fr.q>3)).sum()))
res.to_csv('/tmp/claude-31008/s/599367624097/scratchpad/check-saloss/lost_endcap_tracks.csv',index=False)
# Q3
print('\n== Q3 lost overlap muons')
stg={k:g for k,g in st.groupby(['run','lumi','evt'])}
out=[]
for r in lo.itertuples():
    ev=(r.run,r.lumi,r.evt); g=sag.get(ev)
    rec=dict(run=r.run,lumi=r.lumi,evt=r.evt,tp_eta=r.tp_eta,tp_phi=r.tp_phi,reta=r.reta,rsrc=r.rsrc)
    for c in ['omtf','fwd','kmtf','sa_hlt']:
        if g is None: rec['dr_'+c]=np.inf; continue
        h=g[g.coll==c]
        if c=='fwd': h=h[h.tf.isin([1,2])]
        if len(h)==0: rec['dr_'+c]=np.inf; continue
        d=dr(h.eta,h.phi,r.reta,r.rphi); i=np.argmin(d); rec['dr_'+c]=d[i]
        rec[c+'_nstub']=int(h.iloc[i].nstub); rec[c+'_layers']=h.iloc[i].stub_layers; rec[c+'_eta']=h.iloc[i].eta; rec[c+'_phi']=h.iloc[i].phi; rec[c+'_tf']=int(h.iloc[i].tf)
    # stubs replay
    s=stg.get(ev); s=s[s.bx==0] if s is not None else None
    if s is not None and 'fwd_eta' in rec and rec['dr_fwd']<0.3:
        me,mp=rec['fwd_eta'],rec['fwd_phi']
        ph=np.where(s.quality%2==1,s.phi1,s.phi2); et=np.where((s.etaQuality==0)|(s.etaQuality%2==1),s.eta1,s.eta2)
        dp=np.abs(dphi(ph,mp)); de=np.abs(et-me)
        ok=(dp<0.3)&(de<0.3)
        rec['n_dt_dphi03']=int(((s.type==1)&(dp<0.3)).sum()); rec['n_dt_pass']=int(((s.type==1)&ok).sum())
        rec['n_csc_dphi03']=int(((s.type==0)&(dp<0.3)).sum()); rec['n_csc_pass']=int(((s.type==0)&ok).sum())
        # layers that would get a stub (best per layer)
        rec['replay_layers']=''.join(sorted(set(str(x) for x in s.tfLayer[ok])))
        rec['n_dt_dphi03_eta_vs_truth']=int(((s.type==1)&(dp<0.3)&(np.abs(et-r.tp_eta)<0.3)).sum())
    out.append(rec)
o=pd.DataFrame(out); pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(o.to_string())
o.to_csv('/tmp/claude-31008/s/599367624097/scratchpad/check-saloss/lost_overlap.csv',index=False)
print('lost overlap',len(o),'; OMTF (omtf coll) dR<0.1:',int((o.dr_omtf<0.1).sum()),' dR<0.3:',int((o.dr_omtf<0.3).sum()),'; fwd-tf1/2 dR<0.3:',int((o.dr_fwd<0.3).sum()))
if 'fwd_nstub' in o: print('fwd OMTF nstub distribution (dR<0.3):'); print(o[o.dr_fwd<0.3].fwd_nstub.value_counts().sort_index().to_string())
print('omtf coll nstub (dR<0.3):'); print(o[o.dr_omtf<0.3].omtf_nstub.value_counts().sort_index().to_string())
# DT stub eta field
dt=st[st.type==1]; cs=st[st.type==0]
print('\nDT stubs (type 1): n',len(dt),' etaQuality counts',dt.etaQuality.value_counts().to_dict())
print(' eta1 range',dt.eta1.min(),dt.eta1.max(),' |eta1| quantiles',dt.eta1.abs().quantile([0,.05,.5,.95,1]).round(2).to_dict())
print(' eta2 range',dt.eta2.min(),dt.eta2.max())
print(' fraction DT with |eta1|<1.5:',round((dt.eta1.abs()<1.5).mean(),4),' count',int((dt.eta1.abs()<1.5).sum()))
print('CSC/RPC endcap stubs (type 0): eta1 range',cs.eta1.min(),cs.eta1.max())
# Q4
print('\n== Q4 sa_hlt vs sa_rerun')
a=sa[sa.coll=='sa_hlt'].reset_index(drop=True); b=sa[sa.coll=='sa_rerun'].reset_index(drop=True)
cols=['run','lumi','evt','pt','eta','phi','tf','q','hwQual','nstub','stub_layers']
print('rows',len(a),len(b),' identical row-by-row:',a[cols].equals(b[cols]))
ma=a[cols].astype(str).agg('|'.join,axis=1); mb=b[cols].astype(str).agg('|'.join,axis=1)
print(' multiset equal:',sorted(ma)==sorted(mb),' rows only in hlt',len(set(ma)-set(mb)),' only in rerun',len(set(mb)-set(ma)))
print(' events with sa rows:',len(set(key(a))),len(set(key(b))))
