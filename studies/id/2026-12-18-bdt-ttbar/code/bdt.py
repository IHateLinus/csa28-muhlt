"""Prompt-muon ID BDT from muon quality only, third pass (with TTbar). Train on even events, test on odd. usage: bdt.py
Adapted from 2026-12-17-bdt-quality/code/bdt.py (same inputs, model, forward rule, drop-one, working points). Changed: classes, weights, working points also on TTbar W,
ROC per non-prompt class, all candidates with scores written to out/cands.csv.
Inputs: track fit quality and track to segment matching (definitions in build.py and README). No impact parameter, no isolation, nothing from other tracks, no pT, no |eta|.
|dxy|/error is not an input. It is reported separately (dxy.py).
Classes: see lib.CLS_DOC.
Training classes: prompt = prompt (W/Z) + ups + ttW. non-prompt = ttb + ttc (heavy flavour), fakepu + ttfakepu (fakes and pileup). b (BsToMuMu) shown only.
Weights in training (and in the test AUC): prompt total 1/2, heavy flavour (ttb + ttc) total 1/4, fakes and pileup (MinBias + TTbar) total 1/4, equal per candidate inside each.
Model: sklearn HistGradientBoostingClassifier, 100 trees, depth 3, learning rate 0.1, no early stopping. Missing values (NaN) go to the side the tree learns.
Selection: forward, on the odd half, metric = weighted AUC of the training classes. A variable is added if its AUC gain is above 2 sigma of a paired bootstrap (200 resamples).
Working points: thresholds set on the odd prompt W/Z candidates (muon mothers included), and also on the odd TTbar W candidates."""
import os,sys,json,numpy as np,pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HGB; from sklearn.metrics import roc_auc_score
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from lib import load,NAME,fmt,cnt,PT,RG,check_text,FS
O=os.path.abspath(H+'/../out')
d=load()
CAND=['chi2ndof','fit_hits','pixel','strip','lost','stations','dt_st','csc_st','inner','match_chi2','max_pull','nseg_win','seg_hits','seg_time','pt_pull']
PCL=['prompt','ups','ttW']; HF=['ttb','ttc']; FP=['fakepu','ttfakepu']; TRC=PCL+HF+FP
tr=d[(d.parity==0)&d.cls.isin(TRC)]; te=d[d.parity==1]; te4=te[te.cls.isin(TRC)]
def wts(g):
    w=np.zeros(len(g))
    for grp,tot in((PCL,.5),(HF,.25),(FP,.25)): m=g.cls.isin(grp).values; w[m]=tot/max(m.sum(),1)
    return w
y_tr=tr.cls.isin(PCL).values.astype(int); w_tr=wts(tr); y_te=te4.cls.isin(PCL).values.astype(int); w_te=wts(te4)
print('training classes',TRC,' even:',tr.cls.value_counts().to_dict(),' odd:',te4.cls.value_counts().to_dict())
print('weight per candidate (even):',{c:float(w_tr[(tr.cls==c).values][0]) for c in TRC},' class totals:',{c:round(float(w_tr[(tr.cls==c).values].sum()),4) for c in TRC})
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
json.dump(dict(selected=sel,steps=log),open(O+'/selection.json','w'),indent=1); print('selected',sel)
models={'BDT selected':sel,'BDT all quality inputs':CAND}; FIT={k:fit(V) for k,V in models.items()}
S={k:score(FIT[k],V,te) for k,V in models.items()}; S['chi2/ndof alone']=-te.chi2ndof.values
for k in models: print('AUC odd',k,round(auc(score(FIT[k],models[k],te4)),4))
mask={'prompt W/Z':te.cls=='prompt','strict W/Z mother':te.strict,'prompt Upsilon':te.cls=='ups','TTbar W':te.cls=='ttW',
      'TTbar b to mu X':te.cls=='ttb','TTbar c to mu X':te.cls=='ttc','BsToMuMu b (not trained)':te.cls=='b',
      'MinBias pileup muons':(te.cls=='fakepu')&te.pumu,'MinBias fakes':(te.cls=='fakepu')&~te.pumu,'TTbar pileup muons':(te.cls=='ttfakepu')&te.pumu,'TTbar fakes':(te.cls=='ttfakepu')&~te.pumu}
mask={k:v.values for k,v in mask.items()}
REF={'prompt':'W/Z','ttW':'TTbar W'}
rows=[]
for k,s in S.items():
    for ref in REF:
        for tg in(.95,.98,.99):
            t=thr(s,te,tg,ref); rows.append([k,f'{REF[ref]} {int(tg*100)}%']+[cnt(s>=t,mask[c]) for c in mask])
rows.append(['chi2/ndof < 2.04 cut','cut']+[cnt(te.chi2ndof.values<2.04,mask[c]) for c in mask])
W=pd.DataFrame([r[:2]+[fmt(*x) for x in r[2:]] for r in rows],columns=['method','threshold set at']+list(mask)); W.to_csv(O+'/working_points.csv',index=False)
print('\nWORKING POINTS (odd half), N passing / N, 68% Clopper-Pearson'); print(W.T.to_string())
# bins at the 98% points, and the chi2 cut in the same bins
B=[]
for k in S:
    for ref in REF:
        t=thr(S[k],te,.98,ref); p=S[k]>=t
        for var,bins in(('pt',PT),('aeta',RG)):
            for nm,lo,hi in bins:
                inb=((te[var]>=lo)&(te[var]<hi)).values; B.append([k,f'{REF[ref]} 98%','pT (GeV)' if var=='pt' else '|eta| region',nm]+[fmt(*cnt(p,mask[c]&inb)) for c in mask])
for var,bins in(('pt',PT),('aeta',RG)):
    for nm,lo,hi in bins:
        inb=((te[var]>=lo)&(te[var]<hi)).values; B.append(['chi2/ndof < 2.04 cut','cut','pT (GeV)' if var=='pt' else '|eta| region',nm]+[fmt(*cnt(te.chi2ndof.values<2.04,mask[c]&inb)) for c in mask])
BB=pd.DataFrame(B,columns=['method','threshold set at','variable','bin']+list(mask)); BB.to_csv(O+'/bins_98.csv',index=False); print('\nBINS at 98% (odd)'); print(BB.to_string(index=False))
# drop one, at 98% of the odd prompt W/Z
DC={'TTbar b':(te4.cls=='ttb').values,'TTbar c':(te4.cls=='ttc').values,'pileup muons (MinBias+TTbar)':te4.pumu.values,'fakes (MinBias+TTbar)':(te4.cls.isin(FP)&~te4.pumu).values}
D1=[]
for nm_,base in(('selected',sel),('all',CAND)):
    sb=score(fit(base),base,te4); a0=auc(sb); tb=thr(sb,te4,.98)
    for v in base:
        V=[x for x in base if x!=v]
        if not V: continue
        s=score(fit(V),V,te4); da=np.array([auc(s,i)-auc(sb,i) for i in BS]); t=thr(s,te4,.98)
        D1.append([nm_,NAME[v],round(auc(s),4),round(auc(s)-a0,4),round(np.std(da),4)]+['%d/%d'%cnt(x>=y,m) for m in DC.values() for x,y in((s,t),(sb,tb))])
DD=pd.DataFrame(D1,columns=['input set','dropped','AUC without','AUC change','bootstrap sigma']+[f'{c} at 98% {w}' for c in DC for w in('without','with')]); DD.to_csv(O+'/drop_one.csv',index=False)
print('\nDROP ONE (odd, 98% of the odd prompt W/Z)'); print(DD.to_string(index=False))
# per-candidate table, all candidates, both halves (scores of even candidates are on the training half)
SA={'score_selected':score(FIT['BDT selected'],sel,d),'score_all':score(FIT['BDT all quality inputs'],CAND,d)}
d.assign(**SA).to_csv(O+'/cands.csv',index=False); print('wrote cands.csv',len(d))
# ROC
plt.rcParams.update({'font.size':FS,'axes.titlesize':FS,'axes.labelsize':FS,'xtick.labelsize':FS,'ytick.labelsize':FS,'legend.fontsize':FS-2})
def roc(s,ps,c):
    sp=s[ps]; sb=s[mask[c]]; ts=np.unique(sp)[::-1]; return np.array([(sp>=t).mean() for t in ts]),np.array([(sb>=t).mean() for t in ts])
NPC=[('TTbar b to mu X','ttb'),('TTbar c to mu X','ttc'),('BsToMuMu b (not trained)','bs'),('MinBias pileup muons','mbpu'),('TTbar pileup muons','ttpu'),('MinBias fakes','mbfake'),('TTbar fakes','ttfake')]
for pk,pn in(('prompt W/Z','wz'),('TTbar W','ttw')):
    for c,cn in NPC:
        for zoom in(False,True):
            f,ax=plt.subplots(figsize=(10,7.5)); ymin=1/max(mask[c].sum(),1)
            for k,st in zip(S,['-','--',':']):
                ep,eb=roc(S[k],mask[pk],c); ax.step(ep,eb,st,lw=2.5,label=k,where='post')
            ax.plot(cnt(te.chi2ndof.values<2.04,mask[pk])[0]/mask[pk].sum(),cnt(te.chi2ndof.values<2.04,mask[c])[0]/mask[c].sum(),'k*',ms=18,label='chi2/ndof < 2.04')
            ax.set_xlabel(f'efficiency, {pk}'); ax.set_ylabel(f'efficiency, {c.replace(" (not trained)","")}'); ax.set_yscale('log'); ax.set_xlim((0.9,1.005) if zoom else (0,1.005)); ax.set_ylim(ymin/2,1.05); ax.grid(alpha=.3)
            ax.legend(loc='upper left' if not zoom else 'lower right')
            ax.set_title(f'{c}, PU200, 20_1_0_pre5\npT>3, |eta|<2.4, odd, N {pk} {mask[pk].sum()}, N {mask[c].sum()}'+(' (zoom)' if zoom else '')+f'\n{len(sel)} selected inputs',fontsize=FS-2)
            f.tight_layout(); check_text(f); fn=f'{O}/roc_{pn}_{cn}{"_zoom" if zoom else ""}.png'; f.savefig(fn,dpi=96); plt.close(f); print('wrote',fn)
print('END ok')
