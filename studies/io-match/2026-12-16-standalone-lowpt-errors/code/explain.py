"""Which suspect explains how much of the excess. Even events, pairs inside the windows, muon value = smallest chi2 of its pairs. NOT CHECKED.
Each variant changes one thing of the stored method and repeats the fit of k. % of muons below 10, per region and true pT.
 today        light_sa.curvature
 scan         k from a scan of 401 values (errors at the scanned k), so no fit can end in the wrong place
 true k err   covariance at the true 1/pT (suspect 4)
 no bias      median residual of the region, pair type and pT bin taken out of y (suspect 3)
 C1 no trunc  C1 from all residuals, no 4 sigma removal (suspect 1)
 C1 per pT    C1 measured in the pT bin itself, residuals within 4 robust sigma (suspect 2)
 both         no bias + C1 per pT
 clean        only muons whose best pair has >= 90% own hits in both segments, and only pairs with that (suspect 5)"""
from common import *
z=load(); w=z['window']==1; P,e,y,D=z['P'],z['e'],z['y'],z['D']; A=T['A'][P,e]; C=T['C1'][P,e]; kt=z['q']/z['pt']; res=resid(z); n=len(P)
def fit(y,C,u0=None,it_=5):
    C0=D[:,:,None]*np.eye(3); k=np.zeros(n); u=np.full(n,.15) if u0 is None else u0
    for it in range(it_):
        Wm=np.linalg.inv(C0+C*(u*u)[:,None,None]); a=np.abs(k); J=A[:,:,0]+2*A[:,:,1]*a[:,None]+3*A[:,:,2]*(k*k)[:,None]; r=y-F(A,k); JW=np.einsum('ni,nij->nj',J,Wm); I=(JW*J).sum(1); c=np.einsum('ni,nij,nj->n',r,Wm,r)
        if it<it_-1:
            k=np.clip(k+(JW*r).sum(1)/I,-.5,.5)
            if u0 is None: u=np.abs(k)
    return k,c
def scan(y,C):
    best=np.full(n,np.inf); kb=np.zeros(n); C0=D[:,:,None]*np.eye(3)
    for k in np.linspace(-.4,.4,401):
        r=y-F(A,np.full(n,k)); Wm=np.linalg.inv(C0+C*k*k); c=np.einsum('ni,nij,nj->n',r,Wm,r); h=c<best; best[h]=c[h]; kb[h]=k
    return kb,best
grp=P*100+z['r']*10+z['b']; med=np.zeros((n,3)); Cb=C.copy(); Cn=C.copy(); ng=0
for g in np.unique(grp[w]):
    h=w&(grp==g)
    if h.sum()<20: continue
    ng+=1; med[h]=np.median(res[h],0); s=np.median(np.abs(res[h]-med[h]),0)*1.48; c=h&(np.abs(res-med)<4*s).all(1); v=(res[c]-res[c].mean(0))*z['pt'][c,None]; M=(v.T@v-np.diag((D[c]*z['pt'][c,None]**2).sum(0)))/c.sum(); l,U=np.linalg.eigh(M); Cb[h]=U@np.diag(np.maximum(l,1e-6))@U.T
for p in np.unique(P):
    for q in np.unique(e[P==p]):
        h=w&(P==p)&(np.abs(e-q)<=1)&(z['pt']<20)
        if h.sum()<20: continue
        v=res[h]*z['pt'][h,None]; M=(v.T@v-np.diag((D[h]*z['pt'][h,None]**2).sum(0)))/h.sum(); l,U=np.linalg.eigh(M); Cn[(P==p)&(e==q)]=U@np.diag(np.maximum(l,1e-6))@U.T
yb=y-med*z['q'][:,None]; cl=z['own']>=.9
V={'today':(fit(y,C),w),'scan':(scan(y,C),w),'true k err':(fit(y,C,np.abs(kt)),w),'no bias':(fit(yb,C),w),'C1 no trunc':(fit(y,Cn),w),'C1 per pT':(fit(y,Cb),w),'both':(fit(yb,Cb),w),'both+scan':(scan(yb,Cb),w),'clean':(fit(y,C),w&cl),'both, clean':(fit(yb,Cb),w&cl)}
print('groups pair type, region, pT with own C1:',ng,' max |today - stored|',np.nanmax(np.abs(V['today'][0][1]-z['chi2'])[w]))
print('variant | '+' | '.join(f'{RG[r]} {PN[b]}' for r in range(3) for b in range(3))+' | 99.5% point 3-10 barrel, overlap, endcap')
for nm,((k,c),h) in V.items():
    i=permuon(z,h,c); o=[]
    for r in range(3):
        for b in range(3): s=(z['r'][i]==r)&(z['b'][i]==b); o.append('%d/%d %.1f'%((c[i][s]<10).sum(),s.sum(),100*(c[i][s]<10).mean()))
    print(nm,*o,*['%.1f'%np.percentile(c[i][(z['r'][i]==r)&(z['b'][i]>=0)&(z['b'][i]<3)],99.5) for r in range(3)],sep=' | ')
i=permuon(z,w,z['chi2']); bad=i[(z['chi2'][i]>10)&(z['b'][i]>=0)&(z['b'][i]<3)]; good=i[(z['chi2'][i]<10)&(z['b'][i]>=0)&(z['b'][i]<3)]
print('\nmuons with smallest chi2 above 10, pT 3-10, against those below: properties of the best pair')
for r in range(3):
    for s,nm in((bad,'above'),(good,'below')):
        x=s[z['r'][s]==r]; dt=lambda c:(z['st_'+c][x]<4); npair=np.array([np.sum((z['muon']==q)&w) for q in z['muon'][x]])
        print(RG[r],nm,len(x),'own hits<90%% %.1f%%'%(100*(z['own'][x]<.9).mean()),'own<70%% %.1f%%'%(100*(z['own'][x]<.7).mean()),'DT phi hits<=5 %.1f%%'%(100*((dt('a')&(z['nphi_a'][x]<=5))|(dt('b')&(z['nphi_b'][x]<=5))).mean()),'a view missing %.1f%%'%(100*((z['hz_a'][x]==0)|(z['hz_b'][x]==0)).mean()),'one pair only %.1f%%'%(100*(npair==1).mean()),'|k fit| too small by >20%% %.1f%%'%(100*(np.abs(z['k'][x])*z['pt'][x]<.8).mean()),sep=' | ')
