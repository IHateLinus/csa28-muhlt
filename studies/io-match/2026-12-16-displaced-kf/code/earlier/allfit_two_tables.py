"""Fit of ALL stations of a candidate together. NOT CHECKED. usage: allfit.py <processes>  (makes out/alltables.npz from EVEN prompt events)
A. Yagil, 16 Dec, "fit all". One segment per station. Data, per station s: b_s (direction minus position) and phi_s. Unknowns k = q/pT, d = distance of the line to the beam line, f = direction at the beam line.
  b_s = B_s(k) - asin(d/R_s)      phi_s = f + P_s(k) + asin(d/R_s)      B, P cubic in |k|, per station type and |eta| bin of 0.1 of the segment.
Errors: those stored with the segments + floor + scattering k^2 M, M = covariance of all b and phi of all stations (18 x 18 per |eta| bin, bins e-1, e, e+1 together) from the even prompt muons of 2 to 20 GeV, measured part removed, negative eigenvalues set to 0.
CSC segments measure v_phi/v_z. It is turned into b with the slope c of the line z against sqrt(R^2 - d^2) through all stations of the candidate, as gen.py does for two.
free: d unconstrained. beam: d = 0 within 0.01 cm, all else the same. One bad station may be dropped (3 or more stations, chi2 falls by more than CUT).
The segment of a station with several: the closest to the prediction of the best pair (gen.refit). Nothing is set on displaced muons."""
from gen import *; import uproot; from multiprocessing import Pool
NS,NE=9,m.NETA; FB,FP=float(os.environ.get('FB',1.5e-3)),float(os.environ.get('FP',.7e-3)); CUT=float(os.environ.get('CUT',20)); NSL=6; cub=m.cubic; TF=H+'/../out/alltables.npz'
def true_rows(job):
    lab,p=job; a=uproot.open(p)['probe/t'].arrays(BRT,cut='evt%2==0'); S=geo(a,m.segments(a)); _,tp,_,_=m.track_segments(a); t=[f(a['tp_'+x]) for x in('pt','eta','phi','q','vx','vy')]; pr=(t[0]>2)&(np.abs(t[1])<2.4)&(np.hypot(t[4],t[5])<1); k=np.where(S['ok']&(tp>=0)&intime(a,S))[0]; k=k[pr[tp[k]]]; o=np.lexsort((-S['nhit'][k],S['st'][k],tp[k])); k=k[o]; k=k[np.unique(tp[k]*9+S['st'][k],return_index=True)[1]]; u=tp[k]
    if not len(k): return np.zeros((0,8))
    _,mu=np.unique(u,return_inverse=True); e=np.minimum((np.abs(S['eta'][k])/.1).astype(int),NE-1); return np.c_[mu,S['st'][k],e,1/t[0][u],t[3][u]*S['b'][k],t[3][u]*m.wrap(S['phi'][k]-t[2][u]),S['eb'][k]**2,S['ep'][k]**2]
BRT=sorted(set(sa.BR)|set('tp_q tp_vx tp_vy'.split()))
def make(np_):
    with Pool(np_) as P: Q=P.map(true_rows,[(l,p) for l,p in sa.cc.paths() if l!='MinBias'],chunksize=1)
    o=0; R=[]
    for q in Q:
        if len(q): q[:,0]+=o; o=q[:,0].max()+1; R.append(q)
    R=np.concatenate(R); A_=[]
    for lo,hi,ml,mh in((0,1,.2,.5),(0,.22,.05,.2)): A_.append(tab(R,lo,hi,ml,mh))
    np.savez(TF,**{k:np.stack([a[k] for a in A_]) for k in A_[0]})
def tab(R0,lo,hi,ml,mh):
    R=R0[(R0[:,3]>=lo)&(R0[:,3]<hi)]; s,e=R[:,1].astype(int),R[:,2].astype(int); B=np.full((NS,NE,3),np.nan); P_=B.copy(); res=np.full((len(R),2),np.nan)
    for x in range(NS):
        for y in range(NE):
            c=np.where((s==x)&(e==y))[0]
            if len(c)<40: continue
            u=R[c,3]; B[x,y],h1=m.robust_cubic(u,R[c,4]); P_[x,y],h2=m.robust_cubic(u,R[c,5]); g=h1&h2; res[c[g]]=np.c_[R[c,4]-cub(u)@B[x,y],R[c,5]-cub(u)@P_[x,y]][g]
    M=np.zeros((NE,18,18)); N=np.zeros((NE,18,18)); h=np.isfinite(res[:,0])&(R[:,3]>ml)&(R[:,3]<=mh); mu=R[h,0].astype(int); ss=s[h]; ee=e[h]; v=res[h]/R[h,3:4]; n2=R[h,6:8]/R[h,3:4]**2; _,mu=np.unique(mu,return_inverse=True); V=np.zeros((mu.max()+1,18)); G=V.copy(); D=V.copy(); V[mu,ss],V[mu,9+ss]=v[:,0],v[:,1]; D[mu,ss],D[mu,9+ss]=n2[:,0],n2[:,1]; G[mu,ss]=G[mu,9+ss]=1; me=np.zeros(len(V),int); me[mu]=ee
    for y in range(NE):
        q=np.abs(me-y)<=1; n=G[q].T@G[q]; N[y]=n; M[y]=np.where(n>=30,(V[q].T@V[q]-np.diag(D[q].sum(0)))/np.maximum(n,1),0)
    print('1/pT %g-%g'%(lo,hi),'true muons even',len(V),'segments',len(R),'cells',int(np.isfinite(B[...,0]).sum())); return dict(B=B,P=P_,M=M,N=N)
def core(Y0,X,it,sd):
    """Y0 phi; X dict of slot arrays (n,NSL). returns k err d f chi2"""
    n=len(Y0); on=X['on']; k=X['k0'].copy(); lim=.9*np.where(on,X['R'],1e9).min(1); d=np.clip(X['d0'],-lim,lim) if sd>1 else np.zeros(n); ref=X['phi'][:,0]; dph=m.wrap(X['phi']-ref[:,None]); fr=np.zeros(n); u=np.maximum(np.abs(k),1e-3); big=1e4; I=np.eye(2*NSL); oo=np.c_[on,on].astype(float); ok2=oo[:,:,None]*oo[:,None,:]; w=on.astype(float); nn=w.sum(1)
    for x in range(it):
        s=np.sqrt(np.maximum(X['R']**2-d[:,None]**2,1)); ms=(w*s).sum(1)/nn; mz=(w*X['z']).sum(1)/nn; vs=(w*(s-ms[:,None])**2).sum(1); c=np.abs((w*(s-ms[:,None])*(X['z']-mz[:,None])).sum(1)/np.maximum(vs,25)); rel=np.minimum(RERR/np.sqrt(np.maximum(vs,25)),1)
        b=np.where(X['csc'],np.arcsin(np.clip(X['q']*c[:,None],-.95,.95)),X['b']); vb=X['vb']+FB**2+np.where(X['csc'],(b*rel[:,None])**2,0); C=ok2*X['M']*(u*u)[:,None,None]+(np.c_[np.where(on,vb,big),np.where(on,X['vp']+FP**2,big)])[:,:,None]*I; W=np.linalg.inv(C); W=W*ok2
        a=np.abs(k); pl=lambda T_:T_[:,:,0]*k[:,None]+T_[:,:,1]*(k*a)[:,None]+T_[:,:,2]*(k**3)[:,None]; dl=lambda T_:T_[:,:,0]+2*T_[:,:,1]*a[:,None]+3*T_[:,:,2]*(k*k)[:,None]; g=np.arcsin(np.clip(d[:,None]/X['R'],-.95,.95)); r=np.c_[b-pl(X['B'])+g,m.wrap(dph-fr[:,None]-pl(X['P'])-g)]*oo
        J=np.stack([np.c_[dl(X['B']),dl(X['P'])],np.c_[-100/s,100/s],np.c_[np.zeros_like(s),np.ones_like(s)]],2)*oo[:,:,None]; JW=np.einsum('nia,nij->naj',J,W); A=np.einsum('naj,njb->nab',JW,J); A[:,1,1]+=(100/sd)**2; A=A+np.eye(3)*1e-9; g_=np.einsum('naj,nj->na',JW,r); g_[:,1]-=(100/sd)**2*(d/100); Ai=np.linalg.inv(A)
        if x<it-1: st=np.einsum('nab,nb->na',Ai,g_); k=np.clip(k+st[:,0],-.5,.5); d=np.clip(d+100*st[:,1],-lim,lim); fr=fr+st[:,2]; u=np.maximum(np.abs(k),1e-3)
    return k,np.sqrt(np.maximum(Ai[:,0,0],0)),d,m.wrap(fr+ref),np.einsum('ni,nij,nj->n',r,W,r)
def slots(S,sg,ci,nc,Z,TA,rg):
    """one segment per station. Z = k, err, d of the best pair"""
    e=np.minimum((np.abs(S['eta'][sg])/.1).astype(int),NE-1); s=S['st'][sg]; w=rg[ci]; good=np.isfinite(TA['B'][w,s,e,0])&np.isfinite(Z[ci,0]); sg,ci,e,s,w=[x[good] for x in(sg,ci,e,s,w)]; k0,d0=Z[ci,0],Z[ci,2]; R=S['R'][sg]; g=np.arcsin(np.clip(d0/R,-.95,.95)); a=np.abs(k0); pl=lambda T_:T_[w,s,e,0]*k0+T_[w,s,e,1]*k0*a+T_[w,s,e,2]*k0**3
    fi=m.wrap(S['phi'][sg]-pl(TA['P'])-g); co=np.zeros(nc,complex); np.add.at(co,ci,np.exp(1j*fi)); rf=np.abs(m.wrap(fi-np.angle(co)[ci]))+.3*np.abs(S['b'][sg]-pl(TA['B'])+g); o=np.lexsort((rf,SID[s],ci)); sg,ci,e,s=[x[o] for x in(sg,ci,e,s)]; _,x=np.unique(ci*9+SID[s],return_index=True); sg,ci,e,s=[v[x] for v in(sg,ci,e,s)]
    n=np.bincount(ci,minlength=nc); sl=np.arange(len(ci))-(np.cumsum(n)-n)[ci]; h=sl<NSL; sg,ci,e,s,sl=[v[h] for v in(sg,ci,e,s,sl)]; F=lambda v,z=0.: (lambda q:(q.__setitem__((ci,sl),v),q)[1])(np.full((nc,NSL)+np.shape(v)[1:],z)); z_=np.abs(S['z'][sg])
    X=dict(on=F(1.)>0,R=F(S['R'][sg],500.),z=F(S['z'][sg]),phi=F(S['phi'][sg]),b=F(S['b'][sg]),q=F(np.tan(S['b'][sg])*S['R'][sg]/np.maximum(z_,1)),csc=F((~S['dt'][sg]).astype(float))>0,vb=F(S['eb'][sg]**2),vp=F(S['ep'][sg]**2),B=F(TA['B'][rg[ci],s,e]),P=F(TA['P'][rg[ci],s,e]),k0=np.nan_to_num(Z[:,0]),d0=np.nan_to_num(Z[:,2]))
    st=F(s.astype(float)).astype(int); en=np.zeros(nc,int); en[ci[sl==0]]=e[sl==0]; ix=np.c_[st,st+9]; M=TA['M'][rg,en][np.arange(nc)[:,None,None],ix[:,:,None],ix[:,None,:]]; o2=np.c_[X['on'],X['on']]; M=M*o2[:,:,None]*o2[:,None,:]; w,v=np.linalg.eigh(M); X['M']=np.einsum('nia,na,nja->nij',v,np.maximum(w,0),v); return X
def fitall(S,sg,ci,nc,Z,TA,sd=1e4,it=14):
    """tables: below 5 GeV those of all pT, scattering of 2-5 GeV. Above 5 GeV those of 4.5 GeV and up, scattering of 5-20. The fit is repeated once if its pT is on the other side"""
    rg=(np.abs(np.nan_to_num(Z[:,0]))<.2).astype(int); o=fit1(S,sg,ci,nc,Z,TA,rg,sd,it); r2=np.where(np.isfinite(o[:,0]),np.abs(o[:,0])<.2,rg).astype(int); x=r2!=rg
    if x.any(): o2=fit1(S,sg,ci,nc,Z,TA,r2,sd,it); o[x&np.isfinite(o2[:,0])]=o2[x&np.isfinite(o2[:,0])]
    return o
def fit1(S,sg,ci,nc,Z,TA,rg,sd,it):
    """k, err, d, phi, chi2, stations used"""
    out=np.full((nc,6),np.nan)
    if not nc or not len(sg): return out
    X=slots(S,sg,ci,nc,Z,TA,rg); n=X['on'].sum(1); g=n>=2; X={q:v[g] for q,v in X.items()}; 
    if not g.any(): return out
    r=np.c_[core(X['phi'],X,it,sd)]; r=np.c_[r,n[g]] if r.shape[0]==g.sum() else np.c_[r.T,n[g]]; big=np.where((n[g]>=3)&(r[:,4]>CUT))[0]
    if len(big):
        best=r[big].copy()
        for q in range(NSL):
            Y={a:v[big].copy() for a,v in X.items()}; h=Y['on'][:,q].copy(); Y['on'][:,q]=False; o2=np.c_[Y['on'],Y['on']]; Y['M']=Y['M']*o2[:,:,None]*o2[:,None,:]; t=np.c_[np.array(core(Y['phi'],Y,it,sd)).T,Y['on'].sum(1)]; b=h&(t[:,4]<best[:,4])&(t[:,4]<r[big,4]-CUT); best[b]=t[b]
        r[big]=best
    out[g]=r; return out
if __name__=='__main__': make(int(sys.argv[1]))
