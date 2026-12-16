"""How the spread grows at low pT. Even events, best segments, pairs inside the windows. NOT CHECKED. Residual b_a of the pairs with the station inside, b_b with it outside, dphi per pair: scattering part
 = sqrt(half 16-84 width^2 - mean measured variance), times pT (rad GeV). Constant with pT if the error grows as 1/pT. Residual minus its median in the bin. E from w = c / (1 - E/pT) by least squares with bootstrap errors.
Segments are counted once per muon (first pair)."""
from model import *
z,best=loadbest(); h0=best&(z['window']==1); R=resid(z); B=[3,3.5,4,4.5,5,6,8,12,20]; rng=np.random.default_rng(1)
print('quantity | '+' | '.join('%g-%g'%(B[i],B[i+1]) for i in range(8))+' | E GeV')
def row(nm,h,n):
    i=np.where(h)[0]; i=i[np.unique(z['muon'][i],return_index=True)[1]]; g=np.searchsorted(B,z['pt'][i],'right')-1; i=i[(g>=0)&(g<8)]; g=g[(g>=0)&(g<8)]
    def est(i,g):
        x,y,s=[],[],[]
        for b in range(8):
            j=i[g==b]
            if len(j)<15: x.append(np.nan); y.append(np.nan); s.append(0); continue
            p=np.median(z['pt'][j]); x.append(p); y.append(np.sqrt(max(w68(R[j,n])**2-np.mean(z['D'][j,n]),1e-8))*p); s.append(len(j))
        x,y,s=map(np.array,(x,y,s)); ok=s>0; best_=(np.inf,0)
        for E in np.arange(-1,3.3,.05):
            f=1/(1-E/np.maximum(x[ok],E+.2)); c=(s[ok]*y[ok]/f).sum()/s[ok].sum(); q=(s[ok]*(y[ok]/f/c-1)**2).sum()
            if q<best_[0]: best_=(q,E)
        return y,s,best_[1]
    y,s,E=est(i,g); bs=[est(i[k],g[k])[2] for k in(rng.integers(0,len(i),len(i)) for _ in range(60))]; print(nm,*['-' if np.isnan(a) else '%.3f (%d)'%(a,b) for a,b in zip(y,s)],'%.2f (%.2f to %.2f)'%(E,*np.percentile(bs,[16,84])),sep=' | ')
for rg,lo,hi in(('barrel',0,8),('overlap',8,12),('endcap',12,25)):
    er=(z['e']>=lo)&(z['e']<hi)
    for s in range(9):
        for nm,c,n in(('b',z['st_a']==s,0),('b',z['st_b']==s,1)):
            h=h0&er&c
            if len(np.unique(z['muon'][h&(z['pt']<20)]))>150: row(f'{rg} {ST[s]} {nm} '+('inside' if n==0 else 'outside'),h,n)
    for p in np.unique(z['P']):
        h=h0&er&(z['P']==p)
        if len(np.unique(z['muon'][h&(z['pt']<20)]))>150: row(f'{rg} {pn(p)} dphi',h,2)
