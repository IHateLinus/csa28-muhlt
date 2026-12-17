"""Displaced candidates of MinBias against the prompt design. usage: overlap.py
Displaced = sel.npz of 2026-12-17-displaced-track (PU200, 5500 events, Kalman pT > 3) with an L1 standalone muon within 0.6. Prompt = all muons of nol1.py (L1 muons and muons without L1). Same muon if within 0.3."""
import sys,os,glob,numpy as np,uproot; H0=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x']; sys.path.insert(0,H0)
import nol1 as A; from nol1 import *
P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}; R=np.load('/ceph/users/yagil/muhlt/displaced-track-v1/mb/sel.npz')['R']; R=R[R[:,6]<.6]; n=0; tot=0
for par in(0,1):
    ids=[];T=[];off=0
    for q in sorted(glob.glob(f'{D}MinBias__{par}__*.npz')):
        p=P_[os.path.basename(q)[:-4].split('__')[2]]; _,_,k,t,_=one(('MinBias',p,par)); a=uproot.open(p)['probe/t'].arrays(['evt','lumi'],cut=f'evt%2=={par}'); ids+=list(zip(np.asarray(a.lumi).tolist(),np.asarray(a.evt).tolist())); t=t.copy(); t[:,0]+=off; off+=k; T.append(t)
    T=np.concatenate(T); M=MU[f'MinBias_{par}']; g=lambda v,pt:~(v>=2.04)|(pt>200); M=M[g(M[:,4],M[:,3])]; V=T[(T[:,7]>=2)&g(T[:,6],T[:,3])]; k_,k2=clean(M,V); W=[('L1 muon',M[k_]),('without L1',V)]; ix={k:i for i,k in enumerate(ids)}
    for r in R:
        i=ix.get((int(r[0]),int(r[1])))
        if i is None: continue
        tot+=1; o=[]
        for nm,w in W:
            w=w[w[:,0]==i]; d=dr(r[4],r[5],w).min() if len(w) else 9; o.append((nm,round(float(d),2)))
        hit=min(x[1] for x in o)<.3; n+=hit; print('displaced pT %.1f eta %.2f'%(r[3],r[4]),'real muon near',int(r[7]),o,'SAME' if hit else '')
print('displaced candidates',tot,'also in the prompt list',n)
