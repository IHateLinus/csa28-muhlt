"""Correction of the expected errors. Even events. NOT CHECKED.
Scattering part of the covariance: C1 s(k)^2 with s = |k| / (1 - E min(|k|, KMAX)), that is 1/(pT - E): E = effective pT lost before and in the iron, one number per region (|eta| cell <8, 8-12, >=12).
C1 is measured again per cell and its two neighbours exactly as in light_sa.fit, with 1/pT replaced by s and the 4 sigma removal done on residual / s. E = 0 must give the stored C1.
mean='s': the bending is a cubic in s in place of a cubic in 1/pT."""
from common import *
KMAX=.35
def s_of(u,E): return u/(1-E*np.minimum(u,KMAX))
rcell=lambda e: np.select([e<8,e<12],[0,1],2)
def best_segments(z):
    """one segment per station and muon, most hits, as in light_sa.fit"""
    ok=np.ones(len(z['P']),bool); s=np.r_[z['i'],z['j']]; mu=np.r_[z['muon'],z['muon']]; st=np.r_[z['st_a'],z['st_b']]; nh=np.r_[z['nh_a'],z['nh_b']]; o=np.lexsort((s,-nh,st,mu)); _,f=np.unique((mu*9+st)[o],return_index=True); b=set(zip(mu[o][f],s[o][f]))
    return np.array([(a,x) in b and (a,y) in b for a,x,y in zip(z['muon'],z['i'],z['j'])])
def robust(u,w,v):
    h=np.ones(len(u),bool)
    for _ in range(3): c=np.linalg.lstsq(m.cubic(u[h])*w[h,None],v[h]*w[h],rcond=None)[0]; r=(v-m.cubic(u)@c)*w; h=np.abs(r)<4*1.48*np.median(np.abs(r))+1e-9
    return c,h
def derive(z,sel,E,mean='k',trunc=True):
    """new A and C1. E = one number per region"""
    E=np.asarray(E,float); A=T['A'].copy(); C1=T['C1'].copy(); u=1/z['pt']; Y=z['y']*z['q'][:,None]; s=s_of(u,E[rcell(z['e'])]); x=s if mean=='s' else u
    for p in np.unique(z['P']):
        inp=sel&(z['P']==p); res=np.full((len(u),3),np.nan); hc=np.zeros(len(u),bool)
        for e in np.unique(z['e'][inp]):
            c=np.where(inp&(z['e']==e))[0]
            if len(c)<25: continue
            h=np.ones(len(c),bool); w=1/np.maximum(s[c],.02)
            for n in range(3): A[p,e,n],hh=robust(x[c],w,Y[c,n]); h&=hh
            res[c]=Y[c]-m.cubic(x[c])@A[p,e].T; hc[c]=h|(not trunc)
        for e in np.unique(z['e'][inp]):
            lo=inp&(np.abs(z['e']-e)<=1)&hc&(u>.05)
            if lo.sum()<25: continue
            v=res[lo]/s[lo,None]; c=(v.T@v-np.diag((z['D'][lo]/s[lo,None]**2).sum(0)))/lo.sum(); l,U=np.linalg.eigh(c); C1[p,e]=U@np.diag(np.maximum(l,1e-6))@U.T
    return dict(A=A,C1=C1,E=E[rcell(np.arange(m.NETA))],ms=mean=='s')
def curv(y,D,M,p,e,it_=5,two=False):
    """light_sa.curvature with the new error. M = table with A, C1, E (per |eta| cell), ms. two = also start from +-0.28 and keep the smallest chi2"""
    A,C0,C1,E=M['A'][p,e],D[:,:,None]*np.eye(3),M['C1'][p,e],M['E'][e]
    def go(k0):
        k=k0.copy(); u=np.where(k==0,.15,np.abs(k))
        for it in range(it_):
            s=s_of(u,E); Wm=np.linalg.inv(C0+C1*(s*s)[:,None,None]); a=np.abs(k)
            if M['ms']: g=s_of(a,E); dg=np.where(a<KMAX,1/(1-E*np.minimum(a,KMAX))**2,1/(1-E*KMAX)); x=np.sign(k)*g
            else: x,dg=k,1.
            r=y-F(A,x); ax=np.abs(x); J=(A[:,:,0]+2*A[:,:,1]*ax[:,None]+3*A[:,:,2]*(x*x)[:,None])*(dg[:,None] if M['ms'] else 1); JW=np.einsum('ni,nij->nj',J,Wm); I=(JW*J).sum(1); c=np.einsum('ni,nij,nj->n',r,Wm,r)
            if it<it_-1: k=np.clip(k+(JW*r).sum(1)/I,-.5,.5); u=np.abs(k)
        return k,1/np.sqrt(I),c
    R=go(np.zeros(len(y)))
    if two:
        for q in(-.28,.28):
            R2=go(np.full(len(y),q)); h=R2[2]<R[2]; R=tuple(np.where(h,b,a) for a,b in zip(R,R2))
    return R
def xval(z,best,E,fold,nf,**kw):
    """k, sk, chi2 of every pair with a table made without the muon's own fold"""
    n=len(z['P']); o=np.full((n,3),np.nan)
    for f in range(nf): t=fold==f; M=derive(z,best&~t,E,**kw); o[t]=np.stack(curv(z['y'][t],z['D'][t],M,z['P'][t],z['e'][t]),1)
    return o
def loadbest():
    """pairs with a cell of the stored table, and the one-segment-per-station flag made BEFORE that selection"""
    z=load(); b=best_segments(z); ok=z['old_cell']==1; return {k:v[ok] for k,v in z.items()},b[ok]
