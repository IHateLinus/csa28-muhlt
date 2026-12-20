"""BsToMuMu and ZMM displaced candidates for the tracker track search, as mbev.py of 2026-12-17-displaced-track does for MinBias.
Needed for option C (A. Yagil 19 Dec, read 14:23 PT, "c") in the prompt table under rule B: the signal candidates had no tracker track search.
Candidates of combined-v1/sig (sig_cands.py of 2026-12-17-combined): segments left by our tracks (form 1), step 1 or three stations,
Kalman pT > 3, an L1 standalone muon within 0.6 (the displaced muons rule B uses), odd events (rule B tables are odd events).
Writes /ceph/users/yagil/muhlt/displaced-track-v1/sig/<sample><i>.txt (candidates), <sample><i>-ev.txt (events), <sample><i>-files.txt.
usage: sigev.py"""
import os,sys,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); W='/ceph/users/yagil/muhlt/combined-v1/sig/'; O='/ceph/users/yagil/muhlt/displaced-track-v1/sig/'
os.makedirs(O,exist_ok=True); wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa
for lab in ('BsToMuMu','ZMM'):
    T=np.load(W+lab+'.npz')['T']; K={};N={};F={}
    for i in range(4):
        for r in np.loadtxt(f'{W}{lab}-{i}-kf1.txt',ndmin=2): K[tuple(int(v) for v in r[:3])]=1/max(abs(r[4]),1e-4) if r[3]==0 else 0.
        for l in open(f'{W}{lab}-{i}.txt'):
            q=l.split()
            if not q: continue
            k=tuple(int(v) for v in q[:3]); N[k]=int(q[4]); F[k]=(i,l)
    L1={}
    for l_,p in sa.cc.paths():
        if l_==lab:
            a=uproot.open(p)['probe/t'].arrays(['evt','lumi','l1sa_eta','l1sa_phi'])
            for e in range(len(a)): L1[int(a.lumi[e]),int(a.evt[e])]=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]
    R=[]
    for r in T:
        k=tuple(int(v) for v in r[:3]); pt=K.get(k,0.)
        if k[1]%2==1 and r[3]==1 and (r[4]==1 or N.get(k,0)>=3) and pt>3 and k in F:
            l=L1.get(k[:2],np.zeros((0,2))); d=np.hypot(l[:,0]-r[6],wrap(l[:,1]-r[7])).min() if len(l) else 99
            if d<.6: R.append(k)
    print(lab,'candidates',len(R),'events',len({x[:2] for x in R}))
    for i in range(4):
        k=[q for q in R if F[q][0]==i]
        open(f'{O}{lab}{i}.txt','w').writelines(F[q][1] if F[q][1].endswith('\n') else F[q][1]+'\n' for q in k)
        open(f'{O}{lab}{i}-ev.txt','w').writelines(sorted({f'1:{q[0]}:{q[1]}\n' for q in k}))
        open(f'{O}{lab}{i}-files.txt','w').write(open(f'{W}{lab}-{i}-files.txt').read())
        print(' list',i,'candidates',len(k),'events',len({q[:2] for q in k}))
print('END ok')
