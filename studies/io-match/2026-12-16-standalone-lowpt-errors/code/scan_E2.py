"""E per station by coordinate search, score of scan_E.py (5 folds, even events), |eta| cell < 12. Start 1.8 2.3 2.7 3.2 (MB1-4), ME1 = ME2 = 2.5 ."""
from model2 import *
z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]; h=w&(z['pt']>3)&(z['pt']<200)&(z['e']<12); lo=z['pt']<5
low=z['e']<13; z={k:v[low] for k,v in z.items()}; best,h,fold,lo=best[low],h[low],fold[low],lo[low]
def score(Est):
    c=np.full(len(h),np.nan)
    for f in range(5):
        t=np.where(fold==f)[0]; M=derive2(z,best&(fold!=f),Est); p,e=z['P'][t],z['e'][t]; u=1/z['pt'][t]; V=cov(z['D'][t],M['C1'][p,e],u,M['E'][p,e]); r=z['y'][t]-F(M['A'][p,e],z['q'][t]*u); c[t]=np.linalg.slogdet(V)[1]+np.minimum(np.einsum('ni,nij,nj->n',r,np.linalg.inv(V),r),25)
    return c
pr=lambda nm,c:print(nm,'%.4f'%c[h].mean(),'pT<5 %.3f'%c[h&lo].mean(),'barrel %.4f overlap %.4f'%tuple(c[h&((z['e']<8)==b)].mean() for b in(True,False)),flush=True)
for nm,E in(('E 0',[0]*9),('2.2 all',[2.2]*9),('2.5 all',[2.5]*9)): pr(nm,score(E))
Est=np.array([1.8,2.3,2.7,3.2,2.5,2.5,2.5,2.5,2.5]); base=score(Est); pr('start '+str(Est),base); rng=np.random.default_rng(4); _,g=np.unique(z['muon'][h],return_inverse=True)
for rnd in range(2):
    for st in([0],[1],[2],[3],[4,5,6,7,8]):
        S={}
        for d in np.arange(-.8,.81,.2): q=Est.copy(); q[st]+=d; S[round(q[st[0]],2)]=score(q)
        K=list(S); X=np.stack([np.bincount(g,c[h]) for c in S.values()],1); b=K[X.sum(0).argmin()]; B=[K[X[rng.integers(0,len(X),len(X))].sum(0).argmin()] for _ in range(200)]; print('round',rnd,ST[st[0]],{k:round(float(c[h].mean()),4) for k,c in S.items()},'best',b,'16-84 %.1f %.1f'%tuple(np.percentile(B,[16,84])),flush=True); Est[st]=b
    pr('after round %d '%rnd+str(Est),score(Est))
