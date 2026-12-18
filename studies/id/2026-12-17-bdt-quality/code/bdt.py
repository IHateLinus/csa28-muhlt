"""Prompt-muon ID BDT from muon quality only. Train on even events, test on odd. usage: bdt.py [main|noups]
main  = prompt class W/Z + Upsilon in training. noups = prompt class W/Z only. Everything else the same.
Inputs: track fit quality and track to segment matching (definitions in build.py and README). No impact parameter, no isolation, nothing from other tracks, no pT, no |eta|.
|dxy|/error is not an input. It is reported separately (dxy.py).
Classes:
  prompt   = WToMuNu or ZMM candidate matched (trk_tp) to a muon with tp_motherId |id| 23, 24, or |id| 13 with production radius < 1 cm
  strict   = the subset with |id| 23, 24 (shown, thresholds also set on it)
  ups      = Upsilon1S candidate matched to a muon with tp_motherId |id| 553
  b        = BsToMuMu candidate matched to a muon with a b-hadron mother (|id| 5xx or 5xxx)
  fakepu   = MinBias candidate with no signal-event particle (trk_tp < 0). pileup muon = |trk_any_pdg| 13, fake = anything else
Weights in training: prompt class (prompt, plus ups in main) total 1/2, b total 1/4, fakepu total 1/4, equal per candidate inside a class.
Model: sklearn HistGradientBoostingClassifier, 100 trees, depth 3, learning rate 0.1, no early stopping. Missing values (NaN) go to the side the tree learns.
Selection: forward, on the odd half, metric = weighted AUC of the training classes. A variable is added if its AUC gain is above 2 sigma of a paired bootstrap (200 resamples).
Working points: thresholds set on the odd prompt (W/Z, broad) candidates, and also on the odd strict W/Z-mother set."""
import os,sys,json,numpy as np,pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HGB; from sklearn.metrics import roc_auc_score
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from lib import load,NAME,fmt,cnt,PT,RG,check_text,FS
O=os.path.abspath(H+'/../out'); VAR=sys.argv[1] if len(sys.argv)>1 else 'main'; X_='' if VAR=='main' else '_'+VAR
d=load()
CAND=['chi2ndof','fit_hits','pixel','strip','lost','stations','dt_st','csc_st','inner','match_chi2','max_pull','nseg_win','seg_hits','seg_time','pt_pull']
PCL=['prompt','ups'] if VAR=='main' else ['prompt']
U=d[d.cls!='']; tr=U[(U.parity==0)&U.cls.isin(PCL+['b','fakepu'])]; te=U[U.parity==1]; te4=te[te.cls.isin(PCL+['b','fakepu'])]
def wts(g):
    w=np.zeros(len(g)); m=g.cls.isin(PCL).values; w[m]=.5/max(m.sum(),1)
    for c in('b','fakepu'): m=(g.cls==c).values; w[m]=.25/max(m.sum(),1)
    return w
y_tr=tr.cls.isin(PCL).values.astype(int); w_tr=wts(tr); y_te=te4.cls.isin(PCL).values.astype(int); w_te=wts(te4)
print('training classes',PCL,'+ b, fakepu. even:',tr.cls.value_counts().to_dict(),' odd:',te4.cls.value_counts().to_dict())
def fit(V):
    m=HGB(max_iter=100,max_depth=3,learning_rate=.1,early_stopping=False,random_state=0); m.fit(tr[V].values,y_tr,sample_weight=w_tr); return m
def score(m,V,g): return m.decision_function(g[V].values)
rng=np.random.default_rng(1); BS=[rng.integers(0,len(te4),len(te4)) for _ in range(200)]
def auc(s,idx=None):
    if idx is None: return roc_auc_score(y_te,s,sample_weight=w_te)
    return roc_auc_score(y_te[idx],s[idx],sample_weight=w_te[idx])
def thr(s,g,target,ref='prompt'):   # threshold where the odd efficiency of the reference set reaches target
    sp=np.sort(s[(g.cls==ref).values if ref!='strict' else g.strict.values]); n=len(sp); k=int(np.ceil(target*n)); return sp[n-k]
# forward selection
log=[]; sel=[]; prev=None; rest=list(CAND)
while rest:
    R=[]
    for v in rest:
        s=score(fit(sel+[v]),sel+[v],te4); a=auc(s)
        da=np.array([auc(s,i) for i in BS]) if prev is None else np.array([auc(s,i)-auc(prev,i) for i in BS]); g=a if prev is None else a-auc(prev)
        R.append((v,a,g,np.std(da),s)); print(f'  try {sel+[v]}: AUC {a:.4f} gain {g:+.4f} +- {np.std(da):.4f}')
    v,a,g,sg,s=max(R,key=lambda r:r[1]); ok=prev is None or g>2*sg
    log.append(dict(step=len(sel)+1,added=v,auc=round(a,4),gain=round(g,4),sigma=round(sg,4),kept=bool(ok),tried={r[0]:round(r[1],4) for r in R}))
    print('step',len(sel)+1,'best',v,'AUC %.4f gain %+.4f +- %.4f'%(a,g,sg),'kept' if ok else 'not kept, stop')
    if not ok: break
    sel.append(v); rest.remove(v); prev=s
json.dump(dict(selected=sel,steps=log),open(O+'/selection'+X_+'.json','w'),indent=1); print('selected',sel)
models={'BDT selected':sel,'BDT all quality inputs':CAND}
S={k:score(fit(V),V,te) for k,V in models.items()}; S['chi2/ndof alone']=-te.chi2ndof.values
for k in models: print('AUC odd',k,round(auc(score(fit(models[k]),models[k],te4)),4))
mask={'prompt W/Z':te.cls=='prompt','strict W/Z mother':te.strict,'prompt Upsilon':te.cls=='ups','b decays':te.cls=='b','fakes and pileup':te.cls=='fakepu','pileup muons':te.pumu,'fakes':(te.cls=='fakepu')&~te.pumu}
mask={k:v.values for k,v in mask.items()}
rows=[]
for k,s in S.items():
    for ref in('prompt','strict'):
        for tg in(.95,.98,.99):
            t=thr(s,te,tg,ref); rows.append([k,('W/Z ' if ref=='prompt' else 'strict W/Z ')+f'{int(tg*100)}%']+[cnt(s>=t,mask[c]) for c in mask])
rows.append(['chi2/ndof < 2.04 cut','cut']+[cnt(te.chi2ndof.values<2.04,mask[c]) for c in mask])
W=pd.DataFrame([r[:2]+[fmt(*x) for x in r[2:]] for r in rows],columns=['method','threshold set at']+list(mask)); W.to_csv(O+'/working_points'+X_+'.csv',index=False)
print('\nWORKING POINTS (odd half), N passing / N, 68% Clopper-Pearson'); print(W.to_string(index=False))
# bins at the 98% W/Z point
B=[]
for k in S:
    t=thr(S[k],te,.98); p=S[k]>=t
    for var,bins in(('pt',PT),('aeta',RG)):
        for nm,lo,hi in bins:
            inb=((te[var]>=lo)&(te[var]<hi)).values; B.append([k,'pT (GeV)' if var=='pt' else '|eta| region',nm]+[fmt(*cnt(p,mask[c]&inb)) for c in mask])
BB=pd.DataFrame(B,columns=['method','variable','bin']+list(mask)); BB.to_csv(O+'/bins_98'+X_+'.csv',index=False); print('\nBINS at 98% prompt W/Z (odd)'); print(BB.to_string(index=False))
# chi2 cut in the same bins, reference
B2=[]
for var,bins in(('pt',PT),('aeta',RG)):
    for nm,lo,hi in bins:
        inb=((te[var]>=lo)&(te[var]<hi)).values; B2.append(['chi2/ndof < 2.04','pT (GeV)' if var=='pt' else '|eta| region',nm]+[fmt(*cnt(te.chi2ndof.values<2.04,mask[c]&inb)) for c in mask])
pd.DataFrame(B2,columns=['method','variable','bin']+list(mask)).to_csv(O+'/bins_chi2cut'+X_+'.csv',index=False)
# drop one
D1=[]
for nm_,base in(('selected',sel),('all',CAND)):
    sb=score(fit(base),base,te4); a0=auc(sb); tb=thr(sb,te4,.98)
    for v in base:
        V=[x for x in base if x!=v]
        if not V: continue
        s=score(fit(V),V,te4); da=np.array([auc(s,i)-auc(sb,i) for i in BS]); t=thr(s,te4,.98)
        D1.append([nm_,NAME[v],round(auc(s),4),round(auc(s)-a0,4),round(np.std(da),4)]+['%d/%d'%cnt(x>=y,(te4.cls==c).values) for c in('b','fakepu') for x,y in((s,t),(sb,tb))])
DD=pd.DataFrame(D1,columns=['input set','dropped','AUC without','AUC change','bootstrap sigma','b at 98% without','b at 98% with','fakes+pileup at 98% without','fakes+pileup at 98% with']); DD.to_csv(O+'/drop_one'+X_+'.csv',index=False); print('\nDROP ONE (odd, 98% of the odd prompt W/Z)'); print(DD.to_string(index=False))
te.assign(**{f'score {k}':S[k] for k in S}).to_csv(O+'/test_scores'+X_+'.csv',index=False)
# ROC
plt.rcParams.update({'font.size':FS,'axes.titlesize':FS,'axes.labelsize':FS,'xtick.labelsize':FS,'ytick.labelsize':FS,'legend.fontsize':FS-2})
def roc(s,ps,c):
    sp=s[ps]; sb=s[mask[c]]; ts=np.unique(sp)[::-1]; return np.array([(sp>=t).mean() for t in ts]),np.array([(sb>=t).mean() for t in ts])
for pnm,pk in(('W, Z','prompt W/Z'),('Upsilon','prompt Upsilon')):
    for c,cl in(('b decays','b decays (BsToMuMu)'),('fakes and pileup','fakes and pileup muons (MinBias)')):
        for zoom in(False,True):
            f,ax=plt.subplots(figsize=(10,7.5))
            for k,st in zip(S,['-','--',':']):
                ep,eb=roc(S[k],mask[pk],c); ax.step(ep,eb,st,lw=2.5,label=k,where='post')
            ax.plot(cnt(te.chi2ndof.values<2.04,mask[pk])[0]/mask[pk].sum(),cnt(te.chi2ndof.values<2.04,mask[c])[0]/mask[c].sum(),'k*',ms=18,label='chi2/ndof < 2.04')
            ax.set_xlabel(f'prompt efficiency ({pnm}), odd events'); ax.set_ylabel(f'efficiency, {c}'); ax.set_yscale('log'); ax.set_xlim((0.9,1.005) if zoom else (0,1.005)); ax.set_ylim(3e-3 if c=='b decays' else 1e-2,1.05); ax.grid(alpha=.3); ax.legend(loc='upper left' if not zoom else 'lower right')
            ax.set_title(f'{cl}, PU200, 20_1_0_pre5\npT>3, |eta|<2.4, odd, N prompt {mask[pk].sum()}, N {mask[c].sum()}'+(' (zoom)' if zoom else '')+f'\ntrained with {"+".join(PCL)}, {len(sel)} selected inputs',fontsize=FS-2)
            f.tight_layout(); check_text(f); fn=f'{O}/roc_{"wz" if pnm=="W, Z" else "ups"}_{"b" if c=="b decays" else "fakepu"}{"_zoom" if zoom else ""}{X_}.png'; f.savefig(fn,dpi=96); plt.close(f); print('wrote',fn)
print('END ok')
