"""Two ways to join prompt and displaced, where they differ. usage: options.py
A (proposal of 13:48) every L1 standalone muon without an HLT track goes to the displaced path.
B (A. Yagil, 17 Dec, "drop any of the SA ones that in-out found a track for") the displaced path runs as measured, a displaced muon near a muon with a track is dropped, and the L1 standalone muons without a track are dropped from the prompt path.
Both keep the muons with a track. They differ by the L1 standalone muons without a track that the displaced path does not find. A keeps them, B loses them.
Gun: gunprompt.npz (prompt objects near each true muon) and gun.npz of 2026-12-17-displaced-track (displaced with L1). Odd events.
BsToMuMu, ZMM: true muons found only by a standalone without a track (nol1.py lists), odd. The displaced path was not run on these samples, so for them B is the lower edge (all lost) and A the upper.
MinBias: standalones without a track that are fakes, odd, and whether a displaced candidate (sel.npz, any L1) lies within 0.3."""
import sys,os,glob,numpy as np,uproot; H0=os.path.dirname(os.path.abspath(__file__)); I=H0+'/../../'; sys.argv=['x']; sys.path.insert(0,I+'2026-12-17-prompt-no-l1/code')
from nol1 import *; I='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-17-combined/../'
X=np.load('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-17-combined/out/gunprompt.npz')['X']; G=np.load(I+'2026-12-17-displaced-track/out/gun.npz')['R']; D_=G[:,4]>0; tk=np.isin(X[:,2],[0,1,3]); sa2=X[:,2]==2; dx=G[:,2]
print('GUN, true displaced muons 4326. kept with a track (both)',tk.sum(),'| standalone without track and displaced found (both, displaced pT)',(sa2&D_).sum(),'| standalone without track, displaced path misses it: A keeps',(sa2&~D_).sum(),'B loses | displaced only, no prompt object (both keep)',(D_&(X[:,2]<0)).sum())
print('   so A',(tk|sa2|D_).sum(),'B',(tk|D_).sum())
for lo,hi in((0,5),(5,20),(20,50)): h=(dx>=lo)&(dx<hi); print('   dxy',lo,hi,h.sum(),'A',(h&(tk|sa2|D_)).sum(),'B',(h&(tk|D_)).sum())
h=sa2&~D_; print('   the ones only A keeps, true pT 3-10, 10-30, >30:',[(h&(G[:,0]>=a)&(G[:,0]<b)).sum() for a,b in((3,10),(10,30),(30,1e9))],'| dxy median %.1f'%np.median(dx[h]))
P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}; SEL=np.load('/ceph/users/yagil/muhlt/displaced-track-v1/mb/sel.npz')['R']
for l in('BsToMuMu','ZMM','MinBias'):
    par=1; R=MU[f'{l}_{par}']; g=lambda v,pt:~(v>=2.04)|(pt>200); R=R[g(R[:,4],R[:,3])]; T=[];off=0;ids=[]
    for q in sorted(glob.glob(f'{D}{l}__{par}__*.npz')):
        p=P_[os.path.basename(q)[:-4].split('__')[2]]; _,_,k,t,_=one((l,p,par)); t=t.copy(); t[:,0]+=off; off+=k; T.append(t)
        if l=='MinBias': a=uproot.open(p)['probe/t'].arrays(['evt','lumi'],cut=f'evt%2=={par}'); ids+=list(zip(np.asarray(a.lumi).tolist(),np.asarray(a.evt).tolist()))
    T=np.concatenate(T); isL={(int(x[0]),np.float32(x[3])) for x in R[R[:,7]<2]}; V=T[(T[:,7]>=2)&g(T[:,6],T[:,3])]; V=V[[(int(x[0]),np.float32(x[3])) not in isL for x in V]]; k,k2=clean(R,V); A=R[k2]; s2=A[A[:,7]==2]; wt=np.r_[A[A[:,7]<2][:,:4],V[:,:4]]; c=N.LD(par)[l]
    if l!='MinBias':
        mu=c['mu']; f_=lambda Z,d:(near(mu[:,:3],Z[:,:3],d)[0]>=0) if len(Z) else np.zeros(len(mu),bool); only=f_(s2,.2)&~f_(wt,.05)
        print(l,'odd, true muons',len(mu),'found with a track',f_(wt,.05).sum(),'| found only by a standalone without track',only.sum(),'(A keeps them, B keeps them only if the displaced path finds them) | pT of them',np.round(np.sort(mu[only,3]),1).tolist())
    else:
        fk=near(s2[:,:3],c['real'],.2)[0]<0; ix={k:i for i,k in enumerate(ids)}; S=[(ix[(int(r[0]),int(r[1]))],r[4],r[5],r[3],r[6]) for r in SEL if (int(r[0]),int(r[1])) in ix]; S=np.array(S)
        hasd=np.array([len(S) and bool(((S[:,0]==x[0])&(np.hypot(S[:,1]-x[1],wrap(S[:,2]-x[2]))<.3)).any()) for x in s2],bool)
        print('MinBias odd, 2750 events. standalones without track',len(s2),'fakes',fk.sum(),'real',(~fk).sum(),'| fakes with a displaced candidate near (any L1)',(fk&hasd).sum(),'| fakes A keeps, B loses',(fk&~hasd).sum(),'| events with such a fake above 3, 5, 10 GeV',[len(set(s2[fk&(s2[:,3]>c_),0])) for c_ in(3,5,10)])
print('END ok')
