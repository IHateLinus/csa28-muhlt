"""Correction with the energy loss per station. Even events. NOT CHECKED.
Covariance of (b_a, b_b, dphi) = measured + C1_mn s_m s_n, s_m = u / max(1 - E_m u, SMIN), u = |k| : the local momentum pT - E_m replaces pT.
E of b_a = E[station a], of b_b = E[station b], of dphi = E[station a] (the inner one). |eta| cell >= 12 keeps the stored table (E = 0).
C1 is measured again as in light_sa.fit, with residual_m / s_m in place of residual_m pT, also in the 4 sigma removal. The mean bending stays a cubic in 1/pT."""
from model import *
SMIN=.25; PA=np.array([a for a,b in PAIRS]); PBO=np.array([b for a,b in PAIRS])
def e3(Est,ncell=12):
    E=np.zeros((len(PAIRS),m.NETA,3)); Est=np.asarray(Est,float)
    for n,q in((0,PA),(1,PBO),(2,PA)): E[:,:ncell,n]=Est[q][:,None]
    return E
def s3(u,E): return u[:,None]/np.maximum(1-E*u[:,None],SMIN)
def derive2(z,sel,Est,ncell=12,trunc=True,endcap_stored=True,nsig=None):
    A=T['A'].copy(); C1=T['C1'].copy(); E=e3(Est,ncell); u=1/z['pt']; Y=z['y']*z['q'][:,None]; s=s3(u,E[z['P'],z['e']]); sm=np.maximum(s,.02)
    for p in np.unique(z['P']):
        inp=sel&(z['P']==p); res=np.full((len(u),3),np.nan); hc=np.zeros(len(u),bool)
        for e in np.unique(z['e'][inp]):
            c=np.where(inp&(z['e']==e))[0]
            if len(c)<25: continue
            h=np.ones(len(c),bool)
            for n in range(3): A[p,e,n],hh=robust(u[c],1/sm[c,n],Y[c,n]); h&=hh
            res[c]=Y[c]-m.cubic(u[c])@A[p,e].T; hc[c]=h|(not trunc)
        for e in np.unique(z['e'][inp]):
            lo=inp&(np.abs(z['e']-e)<=1)&hc&(u>.05)
            if lo.sum()<25: continue
            v=res[lo]/s[lo]; c=(v.T@v-np.diag((z['D'][lo]/s[lo]**2).sum(0)))/lo.sum(); l,U=np.linalg.eigh(c); C1[p,e]=U@np.diag(np.maximum(l,1e-6))@U.T
    if endcap_stored: A[:,ncell:]=T['A'][:,ncell:]; C1[:,ncell:]=T['C1'][:,ncell:]
    return dict(A=A,C1=C1,E=E)
def cov(D,C1,u,E): s=s3(u,E); return D[:,:,None]*np.eye(3)+C1*s[:,:,None]*s[:,None,:]
def curv2(y,D,M,p,e,starts=(0.,),it_=5):
    """light_sa.curvature, only the covariance is changed. starts = start values of k, the smallest chi2 is kept"""
    A,C1,E=M['A'][p,e],M['C1'][p,e],M['E'][p,e]; R=None
    for k0 in starts:
        k=np.full(len(y),k0); u=np.full(len(y),.15 if k0==0 else abs(k0))
        for it in range(it_):
            Wm=np.linalg.inv(cov(D,C1,u,E)); a=np.abs(k); r=y-F(A,k); J=A[:,:,0]+2*A[:,:,1]*a[:,None]+3*A[:,:,2]*(k*k)[:,None]; JW=np.einsum('ni,nij->nj',J,Wm); I=(JW*J).sum(1); c=np.einsum('ni,nij,nj->n',r,Wm,r)
            if it<it_-1: k=np.clip(k+(JW*r).sum(1)/I,-.5,.5); u=np.abs(k)
        N=(k,1/np.sqrt(I),c); R=N if R is None else tuple(np.where(N[2]<R[2],b,a) for a,b in zip(R,N))
    return R
def method(y,D,M,T_,P,e,starts=(0.,),hybrid=False,reach=False,e_reach=None):
    """k, its error, chi2 as used in the counting. hybrid: k and its error from light_sa.curvature with the stored table, only chi2 uses the corrected covariance (at that k, corrected mean).
    reach: a pair whose fitted pT is below the E of its outer station is refused, such a muon does not get there"""
    if hybrid:
        k,sk,_=C_STORED(y,D,T_,P,e); u=np.abs(k); r=y-F(M['A'][P,e],k); c=np.einsum('ni,nij,nj->n',r,np.linalg.inv(cov(D,M['C1'][P,e],u,M['E'][P,e])),r)
    else: k,sk,c=curv2(y,D,M,P,e,starts=starts)
    if reach: c=np.where(np.abs(k)*M['E'][P,e,1]>1,np.inf,c)
    return k,sk,c
C_STORED=m.curvature
