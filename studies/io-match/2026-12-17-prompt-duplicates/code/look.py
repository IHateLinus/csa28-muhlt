"""Where the duplicates of the prompt design come from, EVEN events. usage: look.py    muons = out/muons.npz of 2026-12-17-prompt-id with chi2/ndof < 2.04 (A. Yagil, 17 Dec, "ok")
Duplicate = one true muon with more than one of our muons (track within 0.05, SA alone within 0.2). For every muon from L1 standalone the nearest muon from L1 tracker of the event."""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','even']; sys.path.insert(0,H0+'/../../2026-12-17-sa-with-track/code')
import cone as N; from derive import *; Z=np.load(H0+'/../../2026-12-17-prompt-id/out/muons.npz')
def dr(a,b): return np.hypot(a[1]-b[:,1],wrap(a[2]-b[:,2]))
for l in('BsToMuMu','ZMM','MinBias'):
    R=Z[f'{l}_0']; R=R[~(R[:,4]>=2.04)]; c=N.LD(0)[l]; mu=c['mu'] if l!='MinBias' else c['real']; by={e:R[R[:,0]==e] for e in np.unique(R[:,0])}; D=[];own={}
    for x,t in enumerate(mu):
        q=by.get(t[0]); 
        if q is None: continue
        h=q[dr(t,q)<q[:,8]]; D.append(len(h)>1)
        if len(h)>1: k=tuple(sorted(h[:,7].astype(int))); own[k]=own.get(k,0)+1
    print('\n',l,'true muons',len(mu),'with more than one of ours',sum(D),'by source (0 L1 tracker, 1 L1 standalone with track, 2 L1 standalone without)',own)
    S=R[R[:,7]>0]; T=[]
    for s in S:
        q=by[s[0]]; q=q[q[:,7]==0]; d=dr(s,q); y=d.argmin() if len(q) else -1; a=mu[mu[:,0]==s[0]]; g=dr(s,a)<s[8] if len(a) else np.zeros(0,bool); g2=np.array([(dr(t,q)<.05).any() for t in a[g]]) if len(q) and g.any() else np.zeros(g.sum(),bool); new=g.any() and not g2.all(); T.append((s[7],d[y] if y>=0 else 9,new,g.any() and g2.all(),s[3],q[y,3] if y>=0 else 0))
    T=np.array(T,float)
    for src in(1,2):
        for nm,h in(('new true muon',T[:,2]>0),('second copy',T[:,3]>0),('fake',(T[:,2]==0)&(T[:,3]==0))):
            v=np.sort(T[(T[:,0]==src)&h,1]); print('  source',src,nm,len(v),'dR to nearest L1 tracker muon, counts <.02 .05 .1 .15 .2 .3 .5 1:',[int((v<x).sum()) for x in(.02,.05,.1,.15,.2,.3,.5,1)])
    # pairs among the two kinds alone
    for a,b in((0,0),(1,1),(1,2),(2,2)):
        n=[0]*5
        for q in by.values():
            i=np.where(q[:,7]==a)[0]; j=np.where(q[:,7]==b)[0]
            for u in i:
                for v in j:
                    if a!=b or u<v:
                        d=dr(q[u],q[v:v+1])[0]
                        for w,t in enumerate((.02,.05,.1,.2,.3)): n[w]+=d<t
        print('  pairs of sources',a,b,'closer than .02 .05 .1 .2 .3:',n)
