"""Pulls of b_a, b_b, dphi of true muons, even events, old table. Pull = (y - mean(true k)) q / sqrt(stored error^2 + FLOOR^2 + C1/pT^2), true pT. Pairs inside the windows.
Uncertainty = bootstrap over muons. Printed: muons, bias (median), width (half 16-84), |pull|>3 in %, correlation of the pulls within +-4 and the expected correlation."""
from common import *
z=load(); h0=(z['window']==1); C1=T['C1'][z['P'],z['e']]; k2=(1/z['pt'])**2; V=np.einsum('nii->ni',C1)*k2[:,None]+z['D']; R=resid(z); p=R/np.sqrt(V)
off=lambda a,b:C1[:,a,b]*k2/np.sqrt(V[:,a]*V[:,b]); E=np.c_[off(0,1),off(0,2),off(1,2)]; rng=np.random.default_rng(2)
def line(h,name):
    i=np.where(h)[0]; _,g=np.unique(z['muon'][i],return_inverse=True); n=g.max()+1; o=np.argsort(g); cnt=np.bincount(g); st=np.cumsum(cnt)-cnt; B=[]
    for _ in range(200):
        s=rng.integers(0,n,n); c=cnt[s]; jj=np.repeat(st[s],c)+np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c); q=p[i[o[jj]]]; B.append(np.r_[np.median(q,0),(np.percentile(q,84,0)-np.percentile(q,16,0))/2])
    B=np.std(B,0); q=p[i]; b=np.median(q,0); w=[w68(q[:,c]) for c in range(3)]; t=100*(np.abs(q)>3).mean(0); core=(np.abs(q)<4).all(1); c=np.corrcoef(q[core].T); f=100*(np.abs(z['chi2'][i])>10).mean()
    print(name,n,*['%.2f+-%.2f %.2f+-%.2f %.1f'%(b[a],B[a],w[a],B[3+a],t[a]) for a in range(3)],'%.2f(%.2f) %.2f(%.2f) %.2f(%.2f)'%(c[0,1],E[i,0].mean(),c[0,2],E[i,1].mean(),c[1,2],E[i,2].mean()),'%.1f'%f,sep=' | ')
print('cell | muons | b_a bias, width, %>3 | b_b | dphi | corr ab, a-dphi, b-dphi, measured(expected) | % pairs chi2>10')
for r in range(3):
    for b in range(4): line(h0&(z['r']==r)&(z['b']==b),RG[r]+' '+PN[b])
for r,L in((0,['MB1-MB2','MB1-MB3','MB1-MB4','MB2-MB3','MB2-MB4','MB3-MB4']),(1,['MB1-MB2','MB1-ME1','MB1-ME2','MB2-ME1','ME1-ME2','ME1-ME3']),(2,['ME1/1-ME2','ME1-ME2','ME1/1-ME3'])):
    for q in L:
        for b in range(4):
            h=h0&(z['r']==r)&(z['b']==b)&(np.array([pn(x) for x in range(len(PAIRS))])[z['P']]==q)
            if len(np.unique(z['muon'][h]))>=25: line(h,RG[r]+' '+q+' '+PN[b])
