"""E of the ME stations for |eta| cell 8-13, pairs MB-ME and ME-ME apart, and size of the b residual of DT segments with few phi hits. Even events. NOT CHECKED."""
from model2 import *
z,best=loadbest(); w=z['window']==1; fold=(np.random.default_rng(5).permutation(int(z['muon'].max())+1)%5)[z['muon'].astype(int)]; h=w&(z['pt']>3)&(z['pt']<200)
def score(Est):
    c=np.full(len(w),np.nan)
    for f in range(5):
        t=np.where(fold==f)[0]; M=derive2(z,best&(fold!=f),Est,ncell=14,endcap_stored=True); p,e=z['P'][t],z['e'][t]; u=1/z['pt'][t]; V=cov(z['D'][t],M['C1'][p,e],u,M['E'][p,e]); r=z['y'][t]-F(M['A'][p,e],z['q'][t]*u); c[t]=np.linalg.slogdet(V)[1]+np.minimum(np.einsum('ni,nij,nj->n',r,np.linalg.inv(V),r),25)
    return c
EV=[0,.5,1,1.5,2,2.5,3]; R=[score([2.2,2.7,2.9,3.8]+[E]*5) for E in EV]; rng=np.random.default_rng(2); ov=(z['e']>=8)&(z['e']<14)
for nm,x in(('MB-MB, cells 8-11',(z['st_b']<4)&ov),('MB-ME',(z['st_a']<4)&(z['st_b']>3)&ov),('ME-ME cells <12',(z['st_a']>3)&(z['e']<12)),('ME-ME cells 12-13',(z['st_a']>3)&ov&(z['e']>=12)),('MB-ME and ME-ME, cells 8-13',(z['st_b']>3)&ov)):
    s=h&x; _,g=np.unique(z['muon'][s],return_inverse=True); X=np.stack([np.bincount(g,c[s]) for c in R],1); B=[EV[X[rng.integers(0,len(X),len(X))].sum(0).argmin()] for _ in range(300)]; print(nm,s.sum(),*['%.3f'%c[s].mean() for c in R],'| pT<5',*['%.3f'%c[s&(z['pt']<5)].mean() for c in R],'| best 16-84',np.percentile(B,[16,84]))
r=np.abs(resid(z)); print('\n|b residual| (rad), barrel, pT 10-200, stored mean: phi hits, n, 50 68 84 90 95 99 %')
for n0,n1 in((3,3),(4,4),(5,6),(7,8)):
    v=np.r_[r[h&best&(z['e']<8)&(z['pt']>10)&(z['nphi_a']>=n0)&(z['nphi_a']<=n1),0],r[h&best&(z['e']<8)&(z['pt']>10)&(z['nphi_b']>=n0)&(z['nphi_b']<=n1),1]]; print(f'{n0}-{n1}',len(v),np.percentile(v,[50,68,84,90,95,99]).round(4) if len(v) else '')
b3=(z['pt']>3)&(z['pt']<10)&w&best&(z['e']<8); s_=np.r_[z['nphi_a'][b3],z['nphi_b'][b3]]; print('share of barrel segments in pairs by phi hits',{int(k):round(float((s_==k).mean()),3) for k in np.unique(s_)})
