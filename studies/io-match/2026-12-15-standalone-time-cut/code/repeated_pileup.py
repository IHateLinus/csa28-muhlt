# how often is the same crossing-0 pileup muon, or the same fake track muon, seen in several of the 2750 odd MinBias events
import sys,numpy as np,uproot
from collections import Counter,defaultdict
from multiprocessing import Pool
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import time_cut as t
m,own=t.m,t.own
def one(p):
    a=uproot.open(p)['probe/t'].arrays(t.BR+['evt'],cut='evt%2==1'); n=len(a); rep=lambda x:np.repeat(np.arange(n),t.num(x)); col=lambda pre:np.c_[rep(a[pre+'_pt']),t.flat(a[pre+'_eta']),t.flat(a[pre+'_phi']),t.flat(a[pre+'_pt'])]
    q=own.pairs(a,t.TO); k=own.passes(q,t.SC,t.DC); M=own.nst(own.mask(q,k))>=2; bx=t.flat(a.pumu_bx,int); pp=t.flat(a.pumu_pt)>2; mu=col('pumu')[pp&(bx==0)]; tin=np.r_[col('tp')[t.flat(a.tp_pt)>2],mu][:,:3]
    x=col('trk')[M]; fk=x[~t.near(x[:,:3],tin,.05)]; l=col('l3')[t.flat(a.l3_pt)>3]; lf=l[~t.near(l[:,:3],tin,.05)]; return mu,fk,lf,n
if __name__=='__main__':
    J=[p.replace('probe-v14-prod-v1','probe-v15-prod-v1') for l,p in own.files() if l=='MinBias']
    with Pool(8) as P: Q=P.map(one,J,chunksize=1)
    print('events',sum(q[3] for q in Q))
    for i,nm,tol in ((0,'true pileup muons of crossing 0',1e-4),(1,'our fakes, no L1',3e-3),(2,'release fakes, L1 as released',3e-3)):
        A=[]; b=0
        for q in Q: z=q[i].copy(); z[:,0]+=b; b+=q[3]; A.append(z)
        A=np.concatenate(A); n=len(A); par=list(range(n))
        def f(u):
            while par[u]!=u: u=par[u]
            return u
        o=np.argsort(A[:,1])
        for a_ in range(n):
            for c in range(a_+1,n):
                u,v=o[a_],o[c]
                if A[v,1]-A[u,1]>tol: break
                if abs(m.wrap(A[u,2]-A[v,2]))<tol and abs(A[u,3]/A[v,3]-1)<.05 and A[u,0]!=A[v,0]: par[f(u)]=f(v)
        g=Counter(f(u) for u in range(n)); s2=sum(v*v for v in g.values()); print(nm,'objects',n,'distinct',len(g),'group sizes',sorted(Counter(g.values()).items()),'error is larger than sqrt(N) by %.3f'%(s2/n)**.5)
