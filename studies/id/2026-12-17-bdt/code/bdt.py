"""Prompt-muon ID BDT. Train on even events, test on odd. usage: bdt.py [main|noadxy]
noadxy = same, with |dxy| removed from the candidate inputs (|dxy| and |dxy|/error together give the dxy error, which follows 1/pT).
Input out/cands.csv (build.py). No isolation and no variable built from other tracks among the inputs.
Classes (A. Yagil 17 Dec request, literal reading, see README):
  prompt     = WToMuNu or ZMM candidate whose track is matched (trk_tp) to a muon with tp_motherId |id| 23 or 24
  prompt13   = WToMuNu or ZMM candidate matched to a muon with tp_motherId |id| 13 (muon after radiation). Not trained on, reported on the odd half as a second prompt test
  b          = BsToMuMu candidate matched to a muon with a b-hadron mother (|id| 5xx or 5xxx)
  fakepu     = MinBias candidate with no signal-event muon (trk_tp < 0). Sub-split: pileup muon = |trk_any_pdg| 13, fake = anything else
Weights in training: prompt total 1/2, b total 1/4, fakepu total 1/4, each candidate of a class the same weight.
Model: sklearn HistGradientBoostingClassifier, 100 trees, depth 3, learning rate 0.1, no early stopping (deterministic).
Selection: forward, on the odd half. Metric = weighted AUC (same class weights). A variable is added if its best AUC gain is above 2 sigma of a paired bootstrap (200 resamples of odd candidates)."""
import os,sys,json,numpy as np,pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HGB; from sklearn.metrics import roc_auc_score; from scipy.stats import beta
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out'); d=pd.read_csv(O+'/cands.csv')
WZ=d['sample'].isin(['WToMuNu','ZMM']); am=d.motherId.abs(); isb=((am//100)%10==5)&(am<1000)|((am//1000)==5)
d['cls']=''; d.loc[WZ&(d.trk_tp>=0)&((am==23)|(am==24)),'cls']='prompt'; d.loc[WZ&(d.trk_tp>=0)&(am==13),'cls']='prompt13'
d.loc[(d['sample']=='BsToMuMu')&(d.trk_tp>=0)&isb,'cls']='b'; d.loc[(d['sample']=='MinBias')&(d.trk_tp<0),'cls']='fakepu'
d['pumu']=(d.cls=='fakepu')&(d.any_pdg.abs()==13); d['adxy']=d.dxy.abs(); d['sdxy']=d.dxy.abs()/d.fit_dxyerr; d['aeta']=d.eta.abs()
VAR=sys.argv[1] if len(sys.argv)>1 else 'main'; X_='' if VAR=='main' else '_'+VAR
CAND=[v for v in ['chi2ndof','adxy','sdxy','nhits','pixel','lost','stations'] if not (VAR=='noadxy' and v=='adxy')]; KIN=['pt','aeta']
NAME={'chi2ndof':'chi2/ndof','adxy':'|dxy|','sdxy':'|dxy|/error','nhits':'hits','pixel':'pixel hits','lost':'lost hits','stations':'muon stations','pt':'pT','aeta':'|eta|'}
print('candidates by sample, class and half'); print(d.groupby(['sample','cls','parity']).size().unstack().fillna(0).astype(int).to_string())
U=d[d.cls!='']; tr=U[(U.parity==0)&(U.cls!='prompt13')]; te=U[(U.parity==1)]; te4=te[te.cls!='prompt13']
def wts(g):
    w=np.zeros(len(g)); f={'prompt':.5,'b':.25,'fakepu':.25}
    for c,v in f.items(): m=(g.cls==c).values; w[m]=v/max(m.sum(),1)
    return w
y_tr=(tr.cls=='prompt').values.astype(int); w_tr=wts(tr); y_te=(te4.cls=='prompt').values.astype(int); w_te=wts(te4)
def fit(V):
    m=HGB(max_iter=100,max_depth=3,learning_rate=.1,early_stopping=False,random_state=0); m.fit(tr[V].values,y_tr,sample_weight=w_tr); return m
def score(m,V,g): return m.decision_function(g[V].values)
rng=np.random.default_rng(1); BS=[rng.integers(0,len(te4),len(te4)) for _ in range(200)]
def auc(s,idx=None):
    if idx is None: return roc_auc_score(y_te,s,sample_weight=w_te)
    return roc_auc_score(y_te[idx],s[idx],sample_weight=w_te[idx])
def eff_at(s,g,target):   # threshold where the odd prompt efficiency reaches target, then efficiencies of every class
    sp=np.sort(s[(g.cls=='prompt').values]); n=len(sp); k=int(np.ceil(target*n)); t=sp[n-k]
    return t
def cnt(s,g,t,m): m=m.values if hasattr(m,'values') else m; return int((s[m]>=t).sum()),int(m.sum())
def cp(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    lo=beta.ppf(.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(.84,k+1,n-k) if k<n else 1.; return k/n,lo,hi
def fmt(k,n):
    p,lo,hi=cp(k,n); return f'{k}/{n} = {100*p:.2f}% (+{100*(hi-p):.2f} -{100*(p-lo):.2f})' if n else '0/0'
# forward selection
log=[]; sel=[]; prev=None; rest=list(CAND)
while rest:
    R=[]
    for v in rest:
        m=fit(sel+[v]); s=score(m,sel+[v],te4); a=auc(s)
        if prev is None: da=np.array([auc(s,i) for i in BS]); g=a; sg=np.std(da)
        else: da=np.array([auc(s,i)-auc(prev,i) for i in BS]); g=a-auc(prev); sg=np.std(da)
        R.append((v,a,g,sg,s)); print(f'  try {sel+[v]}: AUC {a:.4f} gain {g:+.4f} +- {sg:.4f}')
    v,a,g,sg,s=max(R,key=lambda r:r[1])
    ok=prev is None or g>2*sg; log.append(dict(step=len(sel)+1,added=v,auc=round(a,4),gain=round(g,4),sigma=round(sg,4),kept=bool(ok),tried={r[0]:round(r[1],4) for r in R}))
    print('step',len(sel)+1,'best',v,'AUC %.4f gain %+.4f +- %.4f'%(a,g,sg),'kept' if ok else 'not kept, stop')
    if not ok: break
    sel.append(v); rest.remove(v); prev=s
json.dump(log,open(O+'/selection'+X_+'.json','w'),indent=1); print('selected',sel)
models={'BDT':sel,'BDT + pT, |eta|':sel+KIN}
S={k:score(fit(V),V,te) for k,V in models.items()}; S['chi2/ndof alone']=-te.chi2ndof.values
mask={'prompt':te.cls=='prompt','prompt13':te.cls=='prompt13','b':te.cls=='b','fakepu':te.cls=='fakepu','pileup muon':te.pumu,'fake':(te.cls=='fakepu')&~te.pumu}
# working points
rows=[]
for k,s in S.items():
    for tg in(.95,.98,.99):
        t=eff_at(s,te,tg); rows.append([k,f'{int(tg*100)}%',t]+[cnt(s,te,t,mask[c]) for c in mask])
t204=-2.04; rows.append(['chi2/ndof < 2.04 cut','cut',t204]+[(int((te.chi2ndof.values[mask[c].values]<2.04).sum()),int(mask[c].sum())) for c in mask])
ep=rows[-1][3][0]/rows[-1][3][1]
for k in('BDT','BDT + pT, |eta|'):
    s=S[k]; sp=np.sort(s[mask['prompt'].values]); n=len(sp); kk=rows[-1][3][0]; t=sp[n-kk]; rows.append([k,'same prompt eff as cut',t]+[cnt(s,te,t,mask[c]) for c in mask])
W=pd.DataFrame([[r[0],r[1],r[2]]+[f'{a}/{b}' for a,b in r[3:]] for r in rows],columns=['method','prompt efficiency target','threshold']+list(mask)); W.to_csv(O+'/working_points'+X_+'.csv',index=False)
print('\nWORKING POINTS (odd half)');
for r in rows: print(' |'.join([r[0],r[1]]+[f' {c}: '+fmt(*r[3+i]) for i,c in enumerate(mask)]))
# efficiency by pT and region at the 98% point
PT=[('3-5',3,5),('5-10',5,10),('10-20',10,20),('>20',20,1e9)]; RG=[('barrel <0.83',0,.83),('overlap 0.83-1.24',.83,1.24),('endcap 1.24-2.4',1.24,2.4)]
B=[]
for k in('BDT','BDT + pT, |eta|','chi2/ndof alone'):
    s=S[k]; t=eff_at(s,te,.98)
    for var,bins in(('pt',PT),('aeta',RG)):
        for nm,lo,hi in bins:
            inb=(te[var]>=lo)&(te[var]<hi); B.append([k,'pT' if var=='pt' else 'region',nm]+[fmt(*cnt(s,te,t,mask[c]&inb)) for c in('prompt','prompt13','b','fakepu')])
BB=pd.DataFrame(B,columns=['method','variable','bin','prompt (W,Z mother)','prompt (muon mother)','b decay','fake or pileup']); BB.to_csv(O+'/bins_98'+X_+'.csv',index=False); print('\nBINS at 98% prompt (odd)'); print(BB.to_string(index=False))
# drop-one on the selected set and on the set with kinematics
D1=[]
for base in(sel,sel+KIN):
    sb=score(fit(base),base,te4); a0=auc(sb); tb=eff_at(sb,te4,.98)
    for v in base:
        V=[x for x in base if x!=v]
        if not V: continue
        s=score(fit(V),V,te4); da=np.array([auc(s,i)-auc(sb,i) for i in BS]); t=eff_at(s,te4,.98)
        D1.append([' '.join(NAME[x] for x in base),NAME[v],round(auc(s),4),round(auc(s)-a0,4),round(np.std(da),4),'%d/%d'%cnt(s,te4,t,te4.cls=='b'),'%d/%d'%cnt(sb,te4,tb,te4.cls=='b'),'%d/%d'%cnt(s,te4,t,te4.cls=='fakepu'),'%d/%d'%cnt(sb,te4,tb,te4.cls=='fakepu')])
DD=pd.DataFrame(D1,columns=['inputs','dropped','AUC without','AUC change','bootstrap sigma','b eff at 98% without','b eff at 98% with all','fake/pu eff at 98% without','fake/pu eff at 98% with all']); DD.to_csv(O+'/drop_one'+X_+'.csv',index=False); print('\nDROP ONE'); print(DD.to_string(index=False))
m=fit(sel); from sklearn.inspection import permutation_importance
pi=permutation_importance(m,te4[sel].values,y_te,sample_weight=w_te,scoring='roc_auc',n_repeats=20,random_state=0); print('\npermutation importance (AUC drop, odd):',{NAME[v]:(round(a,4),round(b,4)) for v,a,b in zip(sel,pi.importances_mean,pi.importances_std)})
# ROC plots
FS=20; plt.rcParams.update({'font.size':FS,'axes.titlesize':FS,'axes.labelsize':FS,'xtick.labelsize':FS,'ytick.labelsize':FS,'legend.fontsize':FS-2})
def roc(s,c):
    sp=s[mask['prompt'].values]; sb=s[mask[c].values]; ts=np.unique(sp)[::-1]; ep=np.array([(sp>=t).mean() for t in ts]); eb=np.array([(sb>=t).mean() for t in ts]); return ep,eb
lab={'b':'b decays (BsToMuMu)','fakepu':'fakes and pileup muons (MinBias)'}
for c in('b','fakepu'):
    for zoom in(False,True):
        f,ax=plt.subplots(figsize=(10,7.5))
        for k,st in zip(S,['-','--',':']):
            ep_,eb_=roc(S[k],c); ax.step(ep_,eb_,st,lw=2.5,label=k,where='post')
        r=[x for x in rows if x[1]=='cut'][0]; i=list(mask).index(c); ax.plot(r[3][0]/r[3][1],r[3+i][0]/r[3+i][1],'k*',ms=18,label='chi2/ndof < 2.04')
        ax.set_xlabel('prompt efficiency (W, Z), odd events'); ax.set_ylabel(f'efficiency, {"b decays" if c=="b" else "fakes and pileup"}'); ax.set_yscale('log')
        ax.set_xlim((0.9,1.005) if zoom else (0,1.005)); ax.set_ylim(1e-3,1.05); ax.grid(alpha=.3); ax.legend(loc='upper left')
        n_p=int(mask['prompt'].sum()); n_c=int(mask[c].sum())
        ax.set_title(f'{lab[c]} PU200, 20_1_0_pre5\npT>3, |eta|<2.4, odd half, N prompt {n_p}, N {n_c}'+(' (zoom)' if zoom else '')+'\nBDT inputs '+', '.join(NAME[v] for v in sel),fontsize=FS-2)
        f.tight_layout()
        for tx in f.findobj(matplotlib.text.Text):
            if tx.get_text(): assert tx.get_fontsize()*96/72>=24, (tx.get_text(),tx.get_fontsize())   # >= 24 px when the plot is shown 960 px wide (half a 1920 slide)
        fn=f'{O}/roc_{c}{"_zoom" if zoom else ""}{X_}.png'; f.savefig(fn,dpi=96); plt.close(f); print('wrote',fn)
# b decays against prompt, both with pT > 10, where the two pT spectra overlap
f,ax=plt.subplots(figsize=(10,7.5)); hp=(mask['prompt']&(te.pt>10)).values; hb=(mask['b']&(te.pt>10)).values
for k,st in zip(S,['-','--',':']):
    sp=S[k][hp]; sb=S[k][hb]; ts=np.unique(sp)[::-1]; ax.step([(sp>=t).mean() for t in ts],[(sb>=t).mean() for t in ts],st,lw=2.5,label=k,where='post')
ax.plot((te.chi2ndof.values[hp]<2.04).mean(),(te.chi2ndof.values[hb]<2.04).mean(),'k*',ms=18,label='chi2/ndof < 2.04')
ax.set_xlabel('prompt efficiency (W, Z), odd events'); ax.set_ylabel('efficiency, b decays'); ax.set_yscale('log'); ax.set_xlim(0.9,1.005); ax.set_ylim(1e-2,1.05); ax.grid(alpha=.3); ax.legend(loc='lower right')
ax.set_title(f'b decays (BsToMuMu) PU200, 20_1_0_pre5\npT>10, |eta|<2.4, odd half, N prompt {hp.sum()}, N b {hb.sum()} (zoom)\nBDT inputs '+', '.join(NAME[v] for v in sel),fontsize=FS-2); f.tight_layout()
for tx in f.findobj(matplotlib.text.Text):
    if tx.get_text(): assert tx.get_fontsize()*96/72>=24
fn=f'{O}/roc_b_pt10{X_}.png'; f.savefig(fn,dpi=96); plt.close(f); print('wrote',fn)
te.assign(**{f'score {k}':S[k] for k in S}).to_csv(O+'/test_scores'+X_+'.csv',index=False); print('END ok')
