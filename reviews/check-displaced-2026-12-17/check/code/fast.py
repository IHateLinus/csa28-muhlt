"""Vector version of methods B1, B2, B3 written from DEFINITIONS.md alone."""
import numpy as np, itertools, csv, os
IN='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/inputs/'
PAIRS=[p for p in itertools.combinations(range(9),2) if p!=(4,5)]
PNUM=-np.ones((9,9),int)
for i,(a,b) in enumerate(PAIRS): PNUM[a,b]=i
SID=np.array([0,1,2,3,5,5,6,7,8])
SC=np.load(IN+'standalone_constants.npz'); A=SC['A']; C1=SC['C1']; WIN=SC['W']; G=SC['g']; USE=SC['use']
SW=np.load(IN+'second_pass_windows.npz'); W2=SW['W']; CHI2=SW['chi2']
ST=np.load(IN+'station_tables.npz'); B=ST['B']; P=ST['P']; M=ST['M']
VALID=np.isfinite(A[...,0]).all(-1)&np.isfinite(C1).all((-1,-2))
CH={}
with open(IN+'chambers.csv') as f:
    for r in csv.DictReader(f):
        CH[int(r['id'])]=[float(r[k]) for k in 'det st ring px py pz xx xy xz yx yy yz zx zy zz hwbot hwtop hlen'.split()]
CID=np.array(sorted(CH)); CTAB=np.array([CH[i] for i in CID])
def wrap(x): return (np.asarray(x)+np.pi)%(2*np.pi)-np.pi
def region(eta):
    a=np.abs(eta); return np.where(a<0.83,0,np.where(a<=1.24,1,2))

class Opt:  # alternative readings
    deta_hz=False   # second pass: |deta|<0.6 only when both have z
    rank_u=False    # refit: rank the pairs by the error of k taken at one common u=0.05
    phicorr=False   # phi of B2,B3 candidates from k2,d2: phi_a - P(k2) - asin(d2/R_a)
    notime=False    # no time window on the segments

def segments(m):
    """m: dict of flat ms_ arrays (float64). Returns dict, same length."""
    i=np.searchsorted(CID,m['id']); assert (CID[i]==m['id']).all()
    c=CTAB[i]; det=c[:,0].astype(int); cst=c[:,1].astype(int); ring=c[:,2].astype(int)
    dt=det==1
    st=np.where(dt,cst-1,np.where(cst==1,np.where((ring==1)|(ring==4),4,5),cst+4))
    noz=dt&(m['haszed']==0)
    y=np.where(noz,0,m['y']); dy=np.where(noz,0,m['dydz'])
    C=c[:,3:6]; ax=c[:,6:9]; ay=c[:,9:12]; az=c[:,12:15]
    X=C+m['x'][:,None]*ax+y[:,None]*ay
    V=m['dxdz'][:,None]*ax+dy[:,None]*ay+az
    V=np.where((np.sum(V*X,1)<0)[:,None],-V,V)
    R=np.hypot(X[:,0],X[:,1]); phi=np.arctan2(X[:,1],X[:,0]); z=X[:,2]; eta=np.arcsinh(z/R)
    vr=V[:,0]*np.cos(phi)+V[:,1]*np.sin(phi); vp=-V[:,0]*np.sin(phi)+V[:,1]*np.cos(phi); vz=np.abs(V[:,2])
    with np.errstate(all='ignore'):
        b=np.where(dt,np.arctan2(vp,vr),np.arctan(vp/vz*np.abs(z)/R))
        t=np.where(dt,V[:,2]/vr-z/R,vr/vz-R/np.abs(z))
        f=np.where(dt,np.cos(b)**2,np.abs(z)/R)
    eb=np.minimum(1,m['dxdzerr']*f); ep=m['xerr']/R
    hz=~dt|(m['haszed']==1)
    time=m['time']+np.where(dt,0.014,0.174)
    novalid=dt&((m['time']==0)|(m['time']<=-998))
    intime=novalid|(np.abs(time)<=12.5)|Opt.notime
    return dict(st=st,sid=SID[st],dt=dt,R=R,phi=phi,z=z,eta=eta,b=b,t=t,eb=eb,ep=ep,hz=hz,intime=intime,
                usable=(m['hasphi']==1)&np.isfinite(b)&intime,hasphi=m['hasphi']==1,ch=c,cst=cst,ring=ring)

def makepairs(S,idx):
    """pairs (a,b) with st_a<st_b, not (4,5), among segment indices idx of one event"""
    st=S['st'][idx]; i,j=np.nonzero((st[:,None]<st[None,:])&~((st[:,None]==4)&(st[None,:]==5)))
    return idx[i],idx[j]

def pairvars(S,a,b):
    p=PNUM[S['st'][a],S['st'][b]]
    eta=np.where(~S['hz'][a]&S['hz'][b],S['eta'][b],S['eta'][a])
    e=np.minimum((np.abs(eta)/0.1).astype(int),24)
    return p,e,eta,wrap(S['phi'][b]-S['phi'][a])

def poly(c,k): return c[...,0]*k+c[...,1]*k*np.abs(k)+c[...,2]*k**3
def dpoly(c,k): return c[...,0]+2*c[...,1]*np.abs(k)+3*c[...,2]*k**2

def D0(S,a,b):
    return np.stack([S['eb'][a]**2+0.0015**2,S['eb'][b]**2+0.0015**2,S['ep'][a]**2+S['ep'][b]**2+0.001**2],-1)

def fit1(S,a,b,p,e,y3):
    n=len(a); k=np.zeros(n); u=np.full(n,0.15)
    Y=np.stack([S['b'][a],S['b'][b],y3],-1); D=D0(S,a,b); Ac=A[p,e]; C=C1[p,e]; I=np.eye(3)
    def w(u): return np.linalg.inv(C*(u**2)[:,None,None]+D[:,:,None]*I)
    for _ in range(4):
        Wm=w(u); r=Y-poly(Ac,k[:,None]); J=dpoly(Ac,k[:,None]); WJ=np.einsum('nij,nj->ni',Wm,J)
        k=np.clip(k+(WJ*r).sum(1)/(WJ*J).sum(1),-0.5,0.5); u=np.abs(k)
    Wm=w(u); r=Y-poly(Ac,k[:,None]); J=dpoly(Ac,k[:,None])
    return k,np.einsum('ni,nij,nj->n',r,Wm,r),1/np.sqrt(np.einsum('ni,nij,nj->n',J,Wm,J))

def windows1(S,a,b,p,e,eta,y3):
    both=S['hz'][a]&S['hz'][b]
    v=np.stack([np.abs(S['b'][a]),np.abs(S['b'][b]),np.abs(y3),np.where(both,np.abs(S['eta'][b]-S['eta'][a]),0),
       np.where(S['hz'][a],np.abs(S['t'][a]),0),np.where(S['hz'][b],np.abs(S['t'][b]),0)],-1)
    return (v<=WIN[p,e]).all(1)&np.isfinite(A[p,e,0,0])&USE[p]

def confirm(S,a,b,idx):
    """for each pair number of confirming stations and list of confirming segments. a,b global, idx segments of the event"""
    pos={g:i for i,g in enumerate(idx)}; n=len(idx)
    ia=np.array([pos[x] for x in a],int); ib=np.array([pos[x] for x in b],int)
    K=np.zeros((n,n),bool); K[ia,ib]=True; K|=K.T
    L=K[ia]&K[ib]; sid=S['sid'][idx]
    L&=(sid[None,:]!=sid[ia][:,None])&(sid[None,:]!=sid[ib][:,None])
    H=np.stack([(L&(sid==s)).any(1) for s in (0,1,2,3,5,6,7,8)],1) if n else np.zeros((0,8))
    return H.sum(1),L,ia,ib

def first_pass(S,evts):
    """evts: list of segment index arrays (usable), one per event. returns list of candidate dicts"""
    aa=[];bb=[];ev=[]
    for i,idx in enumerate(evts):
        a,b=makepairs(S,idx); aa.append(a);bb.append(b);ev.append(np.full(len(a),i))
    a=np.concatenate(aa);b=np.concatenate(bb);ev=np.concatenate(ev)
    p,e,eta,y3=pairvars(S,a,b); m=windows1(S,a,b,p,e,eta,y3)
    a,b,ev,p,e,eta,y3=[x[m] for x in (a,b,ev,p,e,eta,y3)]
    k,chi2,sk=fit1(S,a,b,p,e,y3)
    keep=(chi2<10)|((chi2<20)&(np.abs(k)>0.1)&(e<8))
    a,b,ev,e,eta,k,sk=[x[keep] for x in (a,b,ev,e,eta,k,sk)]
    cands=[]; lo=np.searchsorted(ev,np.arange(len(evts)+1))
    for i,idx in enumerate(evts):
        s=slice(lo[i],lo[i+1])
        if lo[i+1]==lo[i]: continue
        cnt,L,ia,ib=confirm(S,a[s],b[s],idx)
        lab=np.arange(len(idx))
        while True:
            new=lab.copy(); mn=np.minimum(lab[ia],lab[ib]); np.minimum.at(new,ia,mn); np.minimum.at(new,ib,mn)
            if (new==lab).all(): break
            lab=new
        kk=k[s]; ss=sk[s]
        for c in np.unique(lab[ia]):
            q=np.nonzero(lab[ia]==c)[0]; o=q[np.lexsort((ss[q],-cnt[q]))[0]]; j=lo[i]+o
            K=k[j]; ak=abs(K); g=G[S['st'][a[j]],e[j]]; g=np.where(np.isfinite(g),g,0)
            phi=wrap(S['phi'][a[j]]-np.sign(K)*(g[0]*ak+g[1]*ak**2+g[2]*ak**3))
            segs=np.unique(np.concatenate([a[s][q],b[s][q]]))
            cands.append(dict(ev=i,k1=K,eta=eta[j],phi=float(phi),segs=segs,nconf=int(cnt[o]),pas=1))
    return cands

def fit2(S,a,b,p,e,y3):
    Ra,Rb,za,zb=S['R'][a],S['R'][b],S['z'][a],S['z'][b]
    ba,bb=S['b'][a],S['b'][b]; ca,cb=~S['dt'][a],~S['dt'][b]
    qa=np.tan(ba)*Ra/np.maximum(np.abs(za),1); qb=np.tan(bb)*Rb/np.maximum(np.abs(zb),1)
    lim=0.9*np.minimum(Ra,Rb); n=len(a); k=np.zeros(n); d=np.zeros(n); u=np.full(n,0.15)
    D=D0(S,a,b); Ac=A[p,e]; C=C1[p,e]; I=np.eye(3)
    for it in range(12):
        sa=np.sqrt(Ra**2-d**2); sb=np.sqrt(Rb**2-d**2); ds=sb-sa
        ds=np.where(np.abs(ds)<5,np.where(ds<0,-5.,5.),ds); c=(zb-za)/ds; rel=np.minimum(1.5*1.414/np.abs(ds),1)
        b1=np.where(ca,np.arcsin(np.clip(qa*np.abs(c),-.95,.95)),ba); b2=np.where(cb,np.arcsin(np.clip(qb*np.abs(c),-.95,.95)),bb)
        dd=D.copy(); dd[:,0]+=np.where(ca,(b1*rel)**2,0); dd[:,1]+=np.where(cb,(b2*rel)**2,0)
        Wm=np.linalg.inv(C*(u**2)[:,None,None]+dd[:,:,None]*I)
        ga=-np.arcsin(d/Ra); gb=-np.arcsin(d/Rb)
        r=np.stack([b1-ga,b2-gb,y3-(ga-gb)],-1)
        r-=poly(Ac,k[:,None])
        J=np.stack([dpoly(Ac,k[:,None]),np.stack([-1/sa,-1/sb,-1/sa+1/sb],-1)],-1)
        JW=np.einsum('nia,nij->naj',J,Wm); H=JW@J; v=np.einsum('naj,nj->na',JW,r)
        det=H[:,0,0]*H[:,1,1]-H[:,0,1]**2
        if it==11: break
        k=np.clip(k+(H[:,1,1]*v[:,0]-H[:,0,1]*v[:,1])/det,-.5,.5)
        d=np.clip(d+(H[:,0,0]*v[:,1]-H[:,0,1]*v[:,0])/det,-lim,lim); u=np.abs(k)
    chi2=np.einsum('ni,nij,nj->n',r,Wm,r); sk=np.sqrt(H[:,1,1]/det)
    if Opt.rank_u:
        H5=np.einsum('nia,nij,njb->nab',J,np.linalg.inv(C*0.0025+dd[:,:,None]*I),J); fit2.sk5=np.sqrt(H5[:,1,1]/(H5[:,0,0]*H5[:,1,1]-H5[:,0,1]**2))
    tl=np.arctan2(1,c)
    def th(i): 
        return np.where(S['dt'][i],np.arctan2(1,S['t'][i]+S['z'][i]/S['R'][i]),np.arctan2(S['t'][i]+S['R'][i]/np.maximum(np.abs(S['z'][i]),1),np.sign(S['z'][i])))
    L=np.stack([za-c*sa,wrap(th(a)-tl),wrap(th(b)-tl),S['eta'][b]-S['eta'][a]],-1)
    L[~(S['hz'][a]&S['hz'][b])]=0
    return k,d,chi2,sk,L

def refit(S,cands):
    aa=[];bb=[];ci=[]
    for i,c in enumerate(cands):
        a,b=makepairs(S,c['segs']); aa.append(a);bb.append(b);ci.append(np.full(len(a),i))
        c['ok2']=False
    if not cands: return
    a=np.concatenate(aa);b=np.concatenate(bb);ci=np.concatenate(ci)
    p,e,eta,y3=pairvars(S,a,b); m=USE[p]&VALID[p,e]
    a,b,ci,p,e,y3=[x[m] for x in (a,b,ci,p,e,y3)]
    k,d,chi2,sk,L=fit2(S,a,b,p,e,y3); sk=fit2.sk5 if Opt.rank_u else sk; sk=np.where(np.isfinite(sk)&np.isfinite(k),sk,np.inf)
    for j in np.lexsort((sk,ci)):
        c=cands[ci[j]]
        if not c['ok2'] and np.isfinite(sk[j]): c.update(ok2=True,k2=k[j],d2=d[j],sk2=sk[j],chi22=chi2[j],a=a[j])

def second_pass(S,evts,cands,chicut):
    used=[set() for _ in evts]
    for c in cands: used[c['ev']].update(c['segs'].tolist())
    aa=[];bb=[];ev=[]; rest=[]
    for i,idx in enumerate(evts):
        idx=np.array([x for x in idx if x not in used[i]],int); rest.append(idx)
        a,b=makepairs(S,idx); aa.append(a);bb.append(b);ev.append(np.full(len(a),i))
    a=np.concatenate(aa);b=np.concatenate(bb);ev=np.concatenate(ev)
    p,e,eta,y3=pairvars(S,a,b)
    de=np.abs(S['eta'][b]-S['eta'][a])
    if Opt.deta_hz: de=np.where(S['hz'][a]&S['hz'][b],de,0)
    m=(np.abs(y3)<1.2)&(np.abs(S['b'][a])<1.2)&(np.abs(S['b'][b])<1.2)&(de<0.6)&USE[p]&VALID[p,e]&(chicut[p]>0)
    a,b,ev,p,e,y3=[x[m] for x in (a,b,ev,p,e,y3)]
    k,d,chi2,sk,L=fit2(S,a,b,p,e,y3)
    m=(np.abs(d)<100)&(np.abs(k)<0.4999)&(chi2<chicut[p])&(np.abs(L)<=W2[p]).all(1)
    a,b,ev,k,d,chi2,sk=[x[m] for x in (a,b,ev,k,d,chi2,sk)]
    out=[]; lo=np.searchsorted(ev,np.arange(len(evts)+1))
    for i,idx in enumerate(rest):
        if lo[i]==lo[i+1]: continue
        s=slice(lo[i],lo[i+1]); cnt,L,ia,ib=confirm(S,a[s],b[s],idx); taken=np.zeros(len(idx),bool)
        for j in np.lexsort((sk[s],-cnt)):
            if taken[ia[j]] or taken[ib[j]]: continue
            mem=L[j]&~taken; mem[ia[j]]=mem[ib[j]]=True; taken|=mem; g=lo[i]+j
            out.append(dict(ev=i,k2=k[g],d2=d[g],sk2=sk[g],chi22=chi2[g],eta=S['eta'][a[g]],phi=S['phi'][a[g]],segs=idx[mem],nconf=int(cnt[j]),pas=2,ok2=True,a=a[g]))
    return out

_MC={}
def mblock(e,sts):
    key=(e,)+tuple(sts)
    if key not in _MC:
        ii=list(sts)+[9+s for s in sts]; m=M[e][np.ix_(ii,ii)]; w,v=np.linalg.eigh((m+m.T)/2); _MC[key]=(v*np.clip(w,0,None))@v.T
    return _MC[key]

def fitall_batch(S,I,e1,k0,d0):
    """I: (n,m) segment indices ordered by sid. returns k,d,chi2"""
    n,m=I.shape; st=S['st'][I]; e=np.minimum((np.abs(S['eta'][I])/0.1).astype(int),24)
    Mp=np.stack([mblock(int(e1[i]),st[i].tolist()) for i in range(n)])
    R,z,b,phi=S['R'][I],S['z'][I],S['b'][I],S['phi'][I]; csc=~S['dt'][I]; Bc=B[st,e]; Pc=P[st,e]
    q=np.tan(b)*R/np.maximum(np.abs(z),1); lim=0.9*R.min(1); k=k0.copy(); d=np.clip(d0,-lim,lim); f=np.zeros(n)
    dphi=wrap(phi-phi[:,:1]); I2=np.eye(2*m)
    for it in range(14):
        s=np.sqrt(np.maximum(R**2-d[:,None]**2,1)); s0=s-s.mean(1,keepdims=True); z0=z-z.mean(1,keepdims=True)
        vs=np.maximum((s0**2).sum(1),25); c=np.abs((s0*z0).sum(1))/vs; rel=np.minimum(1.5/np.sqrt(vs),1)
        bb=np.where(csc,np.arcsin(np.clip(q*c[:,None],-.95,.95)),b); g=np.arcsin(np.clip(d[:,None]/R,-.95,.95))
        K=k[:,None]; r=np.concatenate([bb-poly(Bc,K)+g,wrap(dphi-f[:,None]-poly(Pc,K)-g)],1)
        dg=np.concatenate([S['eb'][I]**2+.001**2+np.where(csc,(bb*rel[:,None])**2,0),S['ep'][I]**2+.0002**2],1)
        u=np.maximum(np.abs(k),.001); Wm=np.linalg.inv(Mp*(u**2)[:,None,None]+dg[:,:,None]*I2)
        if it==13: break
        h=1/np.sqrt(R**2-d[:,None]**2)
        J=np.stack([np.concatenate([dpoly(Bc,K),dpoly(Pc,K)],1),np.concatenate([-h,h],1),np.concatenate([np.zeros((n,m)),np.ones((n,m))],1)],-1)
        JW=np.einsum('nia,nij->naj',J,Wm); H=JW@J; v=np.einsum('naj,nj->na',JW,r); H[:,1,1]+=1e-8; v[:,1]-=1e-8*d
        dx=np.linalg.solve(H,v[:,:,None])[:,:,0]
        k=np.clip(k+dx[:,0],-.5,.5); d=np.clip(d+dx[:,1],-lim,lim); f=f+dx[:,2]
    return k,d,np.einsum('ni,nij,nj->n',r,Wm,r)

def fit_stations(S,cands):
    sel=[]; 
    for c in cands:
        if not c['ok2']: continue
        c['k3']=c['k2']; c['d3']=c['d2']; c['n3']=0; c['drop']=-1
        g=c['segs']; e=np.minimum((np.abs(S['eta'][g])/0.1).astype(int),24); st=S['st'][g]; m=np.isfinite(B[st,e,0]); g,e,st=g[m],e[m],st[m]
        if len(g)==0: continue
        a=np.arcsin(np.clip(c['d2']/S['R'][g],-.95,.95)); fi=wrap(S['phi'][g]-poly(P[st,e],c['k2'])-a); fm=np.angle(np.exp(1j*fi).sum())
        sc=np.abs(wrap(fi-fm))+.3*np.abs(S['b'][g]-poly(B[st,e],c['k2'])+a)
        pick=[]
        for s in np.unique(S['sid'][g]):
            q=np.nonzero(S['sid'][g]==s)[0]; pick.append(q[np.argmin(sc[q])])
        pick=pick[:6]
        if len(pick)<2: continue
        c['fs']=g[pick]; sel.append(c)
    def run(jobs):  # jobs: list of (segs,k0,d0)
        res=[None]*len(jobs); L=np.array([len(j[0]) for j in jobs])
        for m in np.unique(L):
            q=np.nonzero(L==m)[0]; I=np.array([jobs[i][0] for i in q]); e1=np.minimum((np.abs(S['eta'][I[:,0]])/0.1).astype(int),24)
            k,d,x=fitall_batch(S,I,e1,np.array([jobs[i][1] for i in q]),np.array([jobs[i][2] for i in q]))
            for j,i in enumerate(q): res[i]=(k[j],d[j],x[j])
        return res
    if not sel: return
    r1=run([(c['fs'],c['k2'],c['d2']) for c in sel]); jobs=[];own=[]
    for c,(k,d,x) in zip(sel,r1):
        if np.isfinite(k) and np.isfinite(x): c.update(k3=k,d3=d,chi23=x,n3=len(c['fs']))
        if len(c['fs'])>=3 and x>20:
            for j in range(len(c['fs'])): jobs.append((np.delete(c['fs'],j),c['k2'],c['d2'])); own.append((c,j))
    if jobs:
        best={}
        for (c,j),(k,d,x) in zip(own,run(jobs)):
            if np.isfinite(x) and np.isfinite(k) and (id(c) not in best or x<best[id(c)][3]): best[id(c)]=(c,k,d,x,j)
        for c,k,d,x,j in best.values():
            if x<c['chi23']-20: c.update(k3=k,d3=d,chi23=x,n3=len(c['fs'])-1,drop=j)

def reco(S,evts,chicut=CHI2):
    c1=first_pass(S,evts); refit(S,c1); c2=second_pass(S,evts,c1,chicut); fit_stations(S,c1+c2)
    if Opt.phicorr:
        for c in c1+c2:
            if c['ok2']:
                a=c['a']; e=min(int(abs(S['eta'][a])/0.1),24); q=P[S['st'][a],e]
                if np.isfinite(q).all(): c['phi']=float(wrap(S['phi'][a]-poly(q,c['k2'])-np.arcsin(np.clip(c['d2']/S['R'][a],-.95,.95))))
    return c1,c2
