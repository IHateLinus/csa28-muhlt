"""Like-for-like check of whether the BDT separates prompt muons from the non-prompt at the same pT. In each pT bin, AUC of each prompt class (Upsilon, W/Z, TTbar W)
against each non-prompt class, odd half, from out/cands.csv. Only bins with at least 10 candidates on each side. Error = std of 500 bootstrap resamples. 0.5 = no separation.
Methods: BDT selected, BDT all quality inputs, chi2/ndof alone (score = -chi2/ndof). usage: ptcheck.py"""
import os,numpy as np,pandas as pd; from sklearn.metrics import roc_auc_score; O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; rng=np.random.default_rng(2); R=[]
t=pd.read_csv(O+'cands.csv'); t=t[t.parity==1].copy(); t['pumu']=t.pumu.astype(bool); t['score_chi2']=-t.chi2ndof
P={'prompt Upsilon':t.cls=='ups','prompt W/Z':t.cls=='prompt','TTbar W':t.cls=='ttW'}
N={'TTbar b to mu X':t.cls=='ttb','TTbar c to mu X':t.cls=='ttc','BsToMuMu b':t.cls=='b','MinBias pileup muons':(t.cls=='fakepu')&t.pumu,'MinBias fakes':(t.cls=='fakepu')&~t.pumu,
   'TTbar pileup muons':(t.cls=='ttfakepu')&t.pumu,'TTbar fakes':(t.cls=='ttfakepu')&~t.pumu}
for lo,hi in((3,5),(5,10),(10,20),(20,1e9)):
    inb=(t.pt>=lo)&(t.pt<hi)
    for p in P:
        for c in N:
            a=t[inb&P[p]]; b=t[inb&N[c]]
            if len(a)<10 or len(b)<10: continue
            for sc,sn in(('score_selected','BDT selected'),('score_all','BDT all quality inputs'),('score_chi2','chi2/ndof alone')):
                y=np.r_[np.ones(len(a)),np.zeros(len(b))]; A=roc_auc_score(y,np.r_[a[sc].values,b[sc].values])
                bs=[roc_auc_score(y,np.r_[rng.choice(a[sc].values,len(a)),rng.choice(b[sc].values,len(b))]) for _ in range(500)]
                R.append([f'{lo:g}-{hi:g}' if hi<1e9 else f'>{lo:g}',p,len(a),c,len(b),sn,f'{A:.3f} +- {np.std(bs):.3f}'])
T=pd.DataFrame(R,columns=['pT (GeV)','prompt','N prompt','non-prompt','N non-prompt','method','AUC']); T.to_csv(O+'ptcheck.csv',index=False); print(T.to_string(index=False)); print('END ok')
