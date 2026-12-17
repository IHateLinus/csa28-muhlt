"""Are events independent? Look for the same muon / candidate / pileup in two events."""
from load import *
from collections import defaultdict
for s in('GUN1','GUN2'):
    d=ntuple(s)
    for nm,key in(('tp eta,phi',np.c_[d['tp_eta'],d['tp_phi']]),('tp pt,eta,phi,vx',np.c_[d['tp_pt'],d['tp_eta'],d['tp_phi'],d['tp_vx']]),('tp vx,vy',np.c_[d['tp_vx'],d['tp_vy']])):
        u,c=np.unique(key,axis=0,return_counts=True); print(s,nm,len(key),'distinct',len(u),'max repeat',c.max())
d=ntuple('MinBias'); C=np.load(IN+'candidates_minbias.npz')['C']; n=len(d['ev'])
m=d['pumu_bx']==0
# fingerprint of the bx0 pileup muon list per event
I=d['pumu_i'][m].astype(int); st=np.searchsorted(I,np.arange(n+1)); P,E,F=(d['pumu_'+x][m] for x in('pt','eta','phi'))
h=defaultdict(list)
for i in range(n): h[tuple(np.sort(P[st[i]:st[i+1]]))].append(i)
sz=[len(v) for v in h.values()]; print('MinBias events',n,'distinct bx0 pileup lists',len(h),'multiplicity',np.bincount(sz))
ev=index(d['ev'],C[:,:2])
w=C[:,7]==0; u,c=np.unique(C[w][:,3:6],axis=0,return_counts=True); print('form0 candidates',w.sum(),'distinct eta,phi,kA',len(u),np.bincount(c))
print('events with a form0 candidate',len(np.unique(ev[w])))
grp=np.empty(n,int)
for g,v in enumerate(h.values()): grp[v]=g
np.save(OUT+'pu_group.npy',grp)
print('tp muon pt>2 in',len(np.unique(d['tp_i'][d['tp_pt']>2])),'events')
# distinct single pileup muons
u,c=np.unique(np.c_[P,E,F],axis=0,return_counts=True); print('bx0 pumu',len(P),'distinct',len(u),'max repeat',c.max())
