"""Choice of E per region on even events, 5 folds by muon. Score = mean over pairs of log det V + min(r V^-1 r, 25) at the true pT (smaller is better), pairs inside the windows, pT 3-200."""
from model import *
z,best=loadbest(); w=z['window']==1; M0=derive(z,best,[0,0,0]); d=np.nanmax(np.abs(M0['C1']-T['C1'])/np.abs(T['C1']).max((2,3),keepdims=True)); print('E=0 against stored table, max relative difference C1',d,' A',np.nanmax(np.abs(M0['A']-T['A'])))
fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]
def score(E,**kw):
    c=np.full(len(w),np.nan)
    for f in range(5):
        t=np.where(fold==f)[0]; M=derive(z,best&(fold!=f),E,**kw); p,e=z['P'][t],z['e'][t]; u=1/z['pt'][t]; s=s_of(u,M['E'][e]); r=z['y'][t]-F(M['A'][p,e],z['q'][t]*(s if M['ms'] else u)); V=z['D'][t][:,:,None]*np.eye(3)+M['C1'][p,e]*(s*s)[:,None,None]
        c[t]=np.linalg.slogdet(V)[1]+np.minimum(np.einsum('ni,nij,nj->n',r,np.linalg.inv(V),r),25)
    return c
rc=rcell(z['e']); h=w&(z['pt']>3)&(z['pt']<200)
for kw in({},{'mean':'s'}):
    S={E:score([E]*3,**kw) for E in np.arange(0,2.61,.2)}; print('mean',kw or 'k')
    b0=[S[0.][h&(rc==r)] for r in range(3)]
    for E,c in S.items(): print('E %.1f'%E,*['%.4f'%c[h&(rc==r)].mean() for r in range(3)],'| pT 3-5:',*['%.3f'%c[h&(rc==r)&(z['pt']<5)].mean() for r in range(3)])
    for r in range(3):
        mu=z['muon'][h&(rc==r)]; _,g=np.unique(mu,return_inverse=True); X=np.stack([np.bincount(g,c[h&(rc==r)]) for c in S.values()],1); rng=np.random.default_rng(3); Es=list(S); B=[Es[X[rng.integers(0,len(X),len(X))].sum(0).argmin()] for _ in range(300)]; print(RG[r],'best E %.1f'%Es[X.sum(0).argmin()],'bootstrap 16-84 %.1f-%.1f'%tuple(np.percentile(B,[16,84])))
