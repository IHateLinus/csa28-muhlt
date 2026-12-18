"""Does the displaced path find the prompt muons that only a standalone without a track finds. usage: check14.py
The muons, odd BsToMuMu and ZMM, as options.py. Displaced candidates, sig_cands.py and runsig.sh, on the segments left by HLT tracks, kept as in mbev.py (step 1, or step 2 with three stations, Kalman pT > 3), with an L1 standalone muon within 0.6. Found within 0.3 of the true muon."""
import sys,os,glob,numpy as np,uproot; I=os.path.dirname(os.path.abspath(__file__))+'/../../'; sys.argv=['x']; sys.path.insert(0,I+'2026-12-17-prompt-no-l1/code')
from nol1 import *
O='/ceph/users/yagil/muhlt/combined-v1/sig/'; P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}
for l in('BsToMuMu','ZMM'):
    T_=np.load(f'{O}{l}.npz')['T']; K={};Nst={}
    for i in range(4):
        if not os.path.exists(f'{O}{l}-{i}-kf1.txt'): continue
        for r in np.loadtxt(f'{O}{l}-{i}-kf1.txt',ndmin=2): K[tuple(int(v) for v in r[:3])]=1/max(abs(r[4]),1e-4) if r[3]==0 else 0.
        for x in open(f'{O}{l}-{i}.txt'):
            q=x.split()
            if q: Nst[tuple(int(v) for v in q[:3])]=int(q[4])
    L1={}; par=1; R=MU[f'{l}_{par}']; g=lambda v,pt:~(v>=2.04)|(pt>200); R=R[g(R[:,4],R[:,3])]; T=[];off=0;ids=[]
    for q in sorted(glob.glob(f'{D}{l}__{par}__*.npz')):
        p=P_[os.path.basename(q)[:-4].split('__')[2]]; _,_,k,t,_=one((l,p,par)); t=t.copy(); t[:,0]+=off; off+=k; T.append(t); a=uproot.open(p)['probe/t'].arrays(['evt','lumi','l1sa_eta','l1sa_phi'],cut=f'evt%2=={par}')
        for e in range(len(a)): ids.append((int(a.lumi[e]),int(a.evt[e]))); L1[ids[-1]]=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]
    T=np.concatenate(T); isL={(int(x[0]),np.float32(x[3])) for x in R[R[:,7]<2]}; V=T[(T[:,7]>=2)&g(T[:,6],T[:,3])]; V=V[[(int(x[0]),np.float32(x[3])) not in isL for x in V]]; k,k2=clean(R,V); A=R[k2]; s2=A[A[:,7]==2]; wt=np.r_[A[A[:,7]<2][:,:4],V[:,:4]]; c=N.LD(par)[l]; mu=c['mu']
    f_=lambda Z,d:(near(mu[:,:3],Z[:,:3],d)[0]>=0) if len(Z) else np.zeros(len(mu),bool); only=np.where(f_(s2,.2)&~f_(wt,.05))[0]
    by={}
    for r in T_:
        kk=tuple(int(v) for v in r[:3]); pt=K.get(kk,0.)
        if r[3]==1 and (r[4]==1 or Nst.get(kk,0)>=3) and pt>3: by.setdefault(kk[:2],[]).append((r[6],r[7],pt))
    nfound=0; nall=0; good=0
    for x in only:
        e=ids[int(mu[x,0])]; z=np.array(by.get(e,[])).reshape(-1,3); l1=L1[e]; d=np.hypot(z[:,0]-mu[x,1],wrap(z[:,1]-mu[x,2])) if len(z) else np.zeros(0); j=d.argmin() if len(d) else -1
        hasl1=j>=0 and len(l1)>0 and np.hypot(l1[:,0]-z[j,0],wrap(l1[:,1]-z[j,1])).min()<.6; ok=j>=0 and d[j]<.3 and hasl1; nfound+=ok
        print(l,'true pT %.1f eta %.2f'%(mu[x,3],mu[x,1]),'| nearest displaced candidate',('dR %.2f pT %.1f'%(d[j],z[j,2])) if j>=0 else 'none','| L1 standalone within 0.6',hasl1,'| FOUND' if ok else '| not found')
    print(l,'found by the displaced path',nfound,'of',len(only),'| jobs read',sum(os.path.exists(f'{O}{l}-{i}-kf1.txt') for i in range(4)))
print('END ok')
