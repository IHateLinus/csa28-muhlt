"""MinBias candidates of the displaced path and the events to run the tracker track search on. usage: mbev.py
Candidates on segments left by our tracks, three stations in step 2, Kalman pT > 3 (as l1opt.py of 2026-12-17-displaced-l1), with the distance to the nearest L1 standalone muon. Writes mb/sel.npz and for each file list the events and candidates."""
import os,sys,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); W='/ceph/users/yagil/muhlt/kfseg-v1/runs/minbias/'; O='/ceph/users/yagil/muhlt/displaced-track-v1/mb/'; os.makedirs(O,exist_ok=True); wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa
T=np.load(W+'minbias.npz')['T']; K={};N={};F={}
for i in range(5):
    for r in np.loadtxt(f'{W}minbias-{i}-kf1.txt'): K[tuple(int(v) for v in r[:3])]=1/max(abs(r[4]),1e-4) if r[3]==0 else 0.
    for l in open(f'{W}minbias-{i}.txt'): q=l.split(); k=tuple(int(v) for v in q[:3]); N[k]=int(q[4]); F[k]=(i,l)
L1={}
for lab,p in sa.cc.paths():
    if lab=='MinBias':
        a=uproot.open(p)['probe/t'].arrays(['evt','lumi','l1sa_eta','l1sa_phi'])
        for e in range(len(a)): L1[int(a.lumi[e]),int(a.evt[e])]=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]
R=[]
for r in T:
    k=tuple(int(v) for v in r[:3]); pt=K.get(k,0.)
    if r[3]==1 and (r[4]==1 or N.get(k,0)>=3) and pt>3: l=L1[k[:2]]; R.append([*k,pt,r[6],r[7],np.hypot(l[:,0]-r[6],wrap(l[:,1]-r[7])).min() if len(l) else 99,r[10]])
R=np.array(R); np.savez(O+'sel.npz',R=R); print('candidates',len(R),'events',len({tuple(x) for x in R[:,:2]}),[(c,len({tuple(x) for x in R[R[:,3]>c][:,:2]}),len({tuple(x) for x in R[(R[:,3]>c)&(R[:,6]<.6)][:,:2]})) for c in(3,5,10,20)])
w=R[(R[:,6]<.6)|(R[:,3]>10)]; print('to run',len(w),'candidates in',len({tuple(x) for x in w[:,:2]}),'events')
for i in range(5):
    k=[tuple(int(v) for v in x[:3]) for x in w if F[tuple(int(v) for v in x[:3])][0]==i]; open(f'{O}mb{i}.txt','w').writelines(F[q][1] for q in k); open(f'{O}mb{i}-ev.txt','w').writelines(sorted({f'1:{q[0]}:{q[1]}\n' for q in k}))
