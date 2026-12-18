"""Like-for-like check of whether the BDT separates real prompt muons from the non-prompt at the same pT. In each pT bin, AUC of prompt Upsilon (and prompt W/Z where it has
candidates) against b decays, pileup muons and fakes, odd half, from out/test_scores*.csv. Error = std of 500 bootstrap resamples. 0.5 = no separation. usage: ptcheck.py"""
import os,numpy as np,pandas as pd; from sklearn.metrics import roc_auc_score; O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; rng=np.random.default_rng(2); R=[]
for X in('','_noups'):
    t=pd.read_csv(O+f'test_scores{X}.csv'); t['pumu']=t.pumu.astype(bool)
    cl={'prompt Upsilon':t.cls=='ups','prompt W/Z':t.cls=='prompt','b decays':t.cls=='b','pileup muons':t.pumu,'fakes':(t.cls=='fakepu')&~t.pumu}
    for lo,hi in((3,5),(5,10),(10,20)):
        inb=(t.pt>=lo)&(t.pt<hi)
        for p in('prompt Upsilon','prompt W/Z'):
            for c in('b decays','pileup muons','fakes'):
                a=t[inb&cl[p]]; b=t[inb&cl[c]]
                if len(a)<10 or len(b)<10: continue
                for sc in[c_ for c_ in t.columns if c_.startswith('score')]:
                    s=np.r_[a[sc].values,b[sc].values]; y=np.r_[np.ones(len(a)),np.zeros(len(b))]; A=roc_auc_score(y,s)
                    bs=[roc_auc_score(np.r_[np.ones(len(a)),np.zeros(len(b))],np.r_[rng.choice(a[sc].values,len(a)),rng.choice(b[sc].values,len(b))]) for _ in range(500)]
                    R.append(['with Upsilon' if X=='' else 'without Upsilon',f'{lo}-{hi}',p,len(a),c,len(b),sc[6:],f'{A:.3f} +- {np.std(bs):.3f}'])
T=pd.DataFrame(R,columns=['training','pT (GeV)','prompt','N prompt','non-prompt','N non-prompt','method','AUC']); T.to_csv(O+'ptcheck.csv',index=False); print(T.to_string(index=False)); print('END ok')
