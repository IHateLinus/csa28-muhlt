"""General fit and pair finding for a muon that does not come from the beam line. NOT CHECKED. Module.
Segment pair a inside, b outside. Unknowns k = q/pT and d = distance of the line to the beam line.
  b = angle direction minus position in the transverse plane, b_a = A0(k) - asin(d/R_a), b_b = A1(k) - asin(d/R_b), phi_b - phi_a = A2(k) - asin(d/R_a) + asin(d/R_b). A, C1 = today's prompt tables.
  CSC segments measure v_phi/v_z. Today it is turned into b with the slope of the POSITION, true only for a muon from the beam line. Here the slope is that of the line through the two segments, c = (z_b - z_a)/(s_b - s_a), s = sqrt(R^2 - d^2), error of R 1.5 cm.
  chi2 has 1 degree of freedom. z0 = z_a - c s_a. th_a, th_b = polar angle of the segment minus that of the line.
Pass 2 windows (z0, th_a, th_b, eta_b - eta_a, per pair type) hold 99.5% and chi2 99% of the gun muons, EVEN events, set by derive.py. |d| < 100 cm, pT > 2.
Candidate = pair confirmed by most other stations, then smallest error, with its confirming segments. All pairs using one of these are dropped, repeat."""
import sys,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa; from sa import m,T,SID,OFF,reg
f=m.flat; DMAX=100.; RERR=1.5; PRE=dict(dphi=1.2,b=1.2,deta=.6)
def geo(a,S): S['R']=f(a.ms_xerr)/np.maximum(S['ep'],1e-12); S['z']=S['R']*np.sinh(S['eta']); S['dt']=S['st']<4; return S
def fit(S,i,j,it=12):
    """k, error of k, d, chi2, longitudinal values (n,4), finite table"""
    P,e,eta,y,w,D=m.pair_values(S,i,j); n=len(i); A,C1=T['A'][P,e],T['C1'][P,e]; ok=np.isfinite(A[:,0,0])&np.isfinite(C1).all((1,2)); A=np.nan_to_num(A); C1=np.where(np.isfinite(C1),C1,0)
    Ra,Rb,za,zb=S['R'][i],S['R'][j],S['z'][i],S['z'][j]; ca,cb=~S['dt'][i],~S['dt'][j]; qa,qb=np.tan(y[:,0])*Ra/np.maximum(np.abs(za),1),np.tan(y[:,1])*Rb/np.maximum(np.abs(zb),1); lim=.9*np.minimum(Ra,Rb); k=np.zeros(n); d=np.zeros(n); u=np.full(n,.15)
    for x in range(it):
        sa_,sb_=np.sqrt(Ra**2-d**2),np.sqrt(Rb**2-d**2); ds=sb_-sa_; ds=np.where(np.abs(ds)<5,np.where(ds<0,-5,5),ds); c=(zb-za)/ds; ac=np.abs(c); rel=np.minimum(RERR*1.414/np.abs(ds),1.)
        ba=np.where(ca,np.arcsin(np.clip(qa*ac,-.95,.95)),y[:,0]); bb=np.where(cb,np.arcsin(np.clip(qb*ac,-.95,.95)),y[:,1]); Y=np.c_[ba,bb,y[:,2]]
        E=D.copy(); E[:,0]+=np.where(ca,(ba*rel)**2,0); E[:,1]+=np.where(cb,(bb*rel)**2,0); W=np.linalg.inv(E[:,:,None]*np.eye(3)+C1*(u*u)[:,None,None]); a=np.abs(k)
        F=A[:,:,0]*k[:,None]+A[:,:,1]*(k*a)[:,None]+A[:,:,2]*(k**3)[:,None]; J=A[:,:,0]+2*A[:,:,1]*a[:,None]+3*A[:,:,2]*(k*k)[:,None]; ga,gb=np.arcsin(d/Ra),np.arcsin(d/Rb); G=np.c_[-ga,-gb,-ga+gb]; g=100*np.c_[-1/sa_,-1/sb_,-1/sa_+1/sb_]
        r=Y-F-G; Wj=np.einsum('nij,nj->ni',W,J); Wg=np.einsum('nij,nj->ni',W,g); kk=(J*Wj).sum(1); kg=(g*Wj).sum(1); gg=(g*Wg).sum(1); det=np.maximum(kk*gg-kg**2,1e-12); rk=(r*Wj).sum(1); rg=(r*Wg).sum(1)
        if x<it-1: k=np.clip(k+(gg*rk-kg*rg)/det,-.5,.5); d=np.clip(d+100*(kk*rg-kg*rk)/det,-lim,lim); u=np.abs(k)
    th=lambda q,h: np.where(S['dt'][q],np.arctan2(1,S['t'][q]+S['z'][q]/S['R'][q]),np.arctan2(S['t'][q]+S['R'][q]/np.maximum(np.abs(S['z'][q]),1),np.sign(S['z'][q]))); tl=np.arctan2(1,c); hz=S['hz']; both=hz[i]&hz[j]
    L=np.c_[np.where(both,za-c*sa_,0),np.where(both,m.wrap(th(i,0)-tl),0),np.where(both,m.wrap(th(j,0)-tl),0),np.where(both,S['eta'][j]-S['eta'][i],0)]
    return k,np.sqrt(gg/det),d,np.einsum('ni,nij,nj->n',r,W,r),L,ok
def pre(S,idx):
    i,j=m.same_event_pairs(S,idx); h=(np.abs(m.wrap(S['phi'][j]-S['phi'][i]))<PRE['dphi'])&(np.abs(S['b'][i])<PRE['b'])&(np.abs(S['b'][j])<PRE['b'])&(np.abs(S['eta'][j]-S['eta'][i])<PRE['deta'])&T['use'][m.PID[S['st'][i],S['st'][j]]]; return i[h],j[h]
def find(S,idx,W2):
    """candidates: ev k err chi2 eta phi nst d first last | segments, candidate"""
    i,j=pre(S,idx); E0=np.zeros((0,10)),np.zeros(0,int),np.zeros(0,int)
    if not len(i): return E0
    P=m.PID[S['st'][i],S['st'][j]]; k,sk,d,c,L,ok=fit(S,i,j); h=ok&(np.abs(d)<DMAX)&(np.abs(k)<.4999)&(c<W2['chi2'][P])&(np.abs(L)<=W2['W'][P]).all(1); i,j,k,sk,d,c=[x[h] for x in(i,j,k,sk,d,c)]
    if not len(i): return E0
    sid=SID[S['st']]; N={}
    for q,(a,b) in enumerate(zip(i.tolist(),j.tolist())): N.setdefault(a,{})[b]=q; N.setdefault(b,{})[a]=q
    conf=[[l for l in N[a].keys()&N[b].keys() if sid[l]!=sid[a] and sid[l]!=sid[b]] for a,b in zip(i.tolist(),j.tolist())]; sup=np.array([len({sid[l] for l in x}) for x in conf]); used=set(); B=[];sg=[];ci=[];ns=[]
    for q in np.lexsort((sk,-sup)):
        a,b=int(i[q]),int(j[q])
        if a in used or b in used: continue
        x=[a,b]+[l for l in conf[q] if l not in used]; used.update(x); ci+=[len(B)]*len(x); sg+=x; B.append(q); ns.append(len({sid[l] for l in x}))
    B=np.array(B); return np.c_[S['ev'][i[B]],k[B],sk[B],c[B],S['eta'][i[B]],S['phi'][i[B]],ns,d[B],S['st'][i[B]],S['st'][j[B]]],np.array(sg),np.array(ci)
def refit(S,sg,ci,nc):
    """beam-free pT of given candidates: among the pairs of their segments the one with the smallest error. k, err, d, chi2"""
    Z=np.full((nc,4),np.nan)
    if not nc: return Z
    o=np.argsort(ci,kind='stable'); sg,ci=sg[o],ci[o]; n=np.bincount(ci,minlength=nc); st=np.cumsum(n)-n; I=np.repeat(np.arange(len(sg)),n[ci]); J=np.repeat(st[ci],n[ci])+np.arange(len(I))-np.repeat(np.cumsum(n[ci])-n[ci],n[ci]); K=ci[I]; i,j=sg[I],sg[J]; P=m.PID[S['st'][i],S['st'][j]]; h=(P>=0); h[h]&=T['use'][P[h]]; i,j,K=i[h],j[h],K[h]
    k,sk,d,c,_,ok=fit(S,i,j); i,k,sk,d,c,K=[x[ok] for x in(i,k,sk,d,c,K)]; o=np.lexsort((sk,K)); u,x=np.unique(K[o],return_index=True); b=o[x]; Z[u]=np.c_[k,sk,d,c][b]; return Z
def intime(a,S): tm=f(a.ms_time); dt=S['dt']; good=~dt|((tm>-998)&(tm!=0)); return ~good|(np.abs(tm-np.where(dt,OFF[1],OFF[0]))<12.5)
