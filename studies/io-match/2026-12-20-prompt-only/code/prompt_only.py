"""Prompt only, no displaced path (A. Yagil 20 Dec, first menu version without the standalone, "agree"). Copy of 2026-12-17-combined/code/ruleb.py with the displaced muons left out (marked PROMPT ONLY).
NOSA: env NOSA=1 also leaves out the muons started by our standalone (kind 1, L1 standalone muon with an HLT track, found through our standalone fit). Without the standalone the first menu version has none of them. Output prompt_only_nosa.csv.
Prompt table under rule B (A. Yagil, 17 Dec 17:0x PT, "B"). usage: ruleb.py   odd events
Rule B. Objects = muons with a track (L1 muons of kind 0 and 1, and for 'all' the muons without L1), plus displaced muons not within 0.3 of a muon with a track. L1 standalone muons without a track are not used.
Displaced muon = candidate on segments left by HLT tracks, step 1 or three stations, Kalman pT > 3, an L1 standalone muon within 0.6 (inputs of reviews/check-final-2026-12-17).
Found 0.05 (track), 0.3 (displaced). Fake = not within the same distance of a real muon. Columns as nol1.py, release L1 = event has an L1 tracker muon >= 3.5 GeV."""
import sys,os,glob,csv,numpy as np,uproot; I=os.path.dirname(os.path.abspath(__file__))+'/../../'; sys.argv=['x']; sys.path.insert(0,I+'2026-12-17-prompt-no-l1/code')
from nol1 import *; I=os.path.dirname(os.path.abspath(__file__))+'/../../'
CI='/ceph/users/yagil/muhlt/check-final-2026-12-17/'; P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}; w=csv.writer(open(I+'2026-12-20-prompt-only/out/prompt_only'+('_nosa' if os.environ.get('NOSA')=='1' else '')+'.csv','w')); w.writerow('sample pT N L1_muons with_no_L1 L1_muons_release_L1 with_no_L1_release_L1'.split())
BINS=[('3-4',3,4),('4-5',4,5),('5-10',5,10),('10-1e+09',10,1e9),('all',3,1e9)]
for l in('BsToMuMu','ZMM','MinBias'):
    par=1; R=MU[f'{l}_{par}']; g=lambda v,pt:~(v>=2.04)|(pt>200); R=R[g(R[:,4],R[:,3])]; R=R[R[:,7]==0] if os.environ.get('NOSA')=='1' else R;   # NOSA
    T=[];off=0;ids=[];L1={}
    for q in sorted(glob.glob(f'{D}{l}__{par}__*.npz')):
        p=P_[os.path.basename(q)[:-4].split('__')[2]]; _,_,k,t,_=one((l,p,par)); t=t.copy(); t[:,0]+=off; off+=k; T.append(t); a=uproot.open(p)['probe/t'].arrays(['evt','lumi','l1sa_eta','l1sa_phi'],cut=f'evt%2=={par}')
        for e in range(len(a)): ids.append((int(a.lumi[e]),int(a.evt[e]))); L1[len(ids)-1]=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]
    T=np.concatenate(T); ix={k:i for i,k in enumerate(ids)}; isL={(int(x[0]),np.float32(x[3])) for x in R[R[:,7]<2]}; V=T[(T[:,7]>=2)&g(T[:,6],T[:,3])]; V=V[[(int(x[0]),np.float32(x[3])) not in isL for x in V]]
    k,_=clean(R,V); A=R[k]; TL=A[A[:,7]<2][:,:4]; TA=np.r_[TL,V[:,:4]]; c=N.LD(par)[l]; lead=load(l,par)['lead']
    DC=np.load(f'{CI}displaced_{l}.npz')['cand']; DC=DC[(DC[:,5]==1)&(DC[:,4]>3)]; DM=[]
    for r in DC:
        e=ix.get((int(r[0]),int(r[1])))
        if e is None: continue
        s=L1[e]
        if len(s) and np.hypot(s[:,0]-r[2],wrap(s[:,1]-r[3])).min()<.6: DM.append((e,r[2],r[3],r[4]))
    DM=np.zeros((0,4))   # PROMPT ONLY
    def objs(TK):
        d=DM[[not len(TK[TK[:,0]==x[0]]) or np.hypot(TK[TK[:,0]==x[0]][:,1]-x[1],wrap(TK[TK[:,0]==x[0]][:,2]-x[2])).min()>=.3 for x in DM]] if len(DM) else DM
        return TK,d
    up=lambda X:X[lead[X[:,0].astype(int)]>=3.5]
    SETS=[objs(TL),objs(TA)]; SETS+=[(up(a),up(b)) for a,b in SETS]
    for b,lo,hi in BINS:
        if l=='MinBias':
            v=[sum(int(((near(X[:,:3],c['real'],d)[0]<0)&(X[:,3]>=lo)&(X[:,3]<hi)).sum()) for X,d in((a,.05),(b_,.3)) if len(X)) for a,b_ in SETS]; nb=int(c['n'])
        else:
            mu=c['mu']; h=(mu[:,3]>=lo)&(mu[:,3]<hi); nb=int(h.sum()); f_=lambda Z,d:(near(mu[:,:3],Z[:,:3],d)[0]>=0) if len(Z) else np.zeros(len(mu),bool)
            v=[int((h&(f_(a,.05)|f_(b_,.3))).sum()) for a,b_ in SETS]
        w.writerow([l,b,nb,*v]); print(l,b,nb,*v)
print('END ok')
