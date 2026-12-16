"""Own implementation of DEFINITIONS.md. One ntuple in, one pickle of plain per-object rows out."""
import sys,os,pickle,itertools,math
import numpy as np,uproot,csv
INP='/ceph/users/yagil/muhlt/blind-2026-12-16-final/inputs/'
OUT='/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/out/parts/'
T=dict(np.load(INP+'tables.npz')); SC=dict(np.load(INP+'standalone_constants.npz'))
# ---------------- chambers
CH={}
rows=list(csv.DictReader(open(INP+'chambers.csv')))
cid=np.array([int(r['id']) for r in rows],dtype=np.int64); o=np.argsort(cid); cid=cid[o]
def col(k,t=float): return np.array([t(r[k]) for r in rows])[o]
cdet,cst,cring=col('det',int),col('st',int),col('ring',int)
cP=np.stack([col('px'),col('py'),col('pz')],1); cX=np.stack([col('xx'),col('xy'),col('xz')],1)
cY=np.stack([col('yx'),col('yy'),col('yz')],1); cZ=np.stack([col('zx'),col('zy'),col('zz')],1)
cwb,cwt,chl=col('hwbot'),col('hwtop'),col('hlen')
cs=(cdet-1)*4+cst-1
me11=(cdet==2)&(cst==1)&((cring==1)|(cring==4))
ctb=np.where(me11,8,cs)
csa=np.where(cdet==1,cst-1,np.where(me11,4,np.where(cst==1,5,cst+4)))   # standalone station
def cidx(ids):
    ids=np.asarray(ids,dtype=np.int64); i=np.clip(np.searchsorted(cid,ids),0,len(cid)-1)
    return i,cid[i]==ids
# ---------------- position cuts
PB=['3-4','4-5','5-10','10-200','>200'];RG=['barrel','overlap','endcap']
CS=np.full((5,3,8),np.inf);CT=np.full((5,3,8),np.inf)
for r in csv.DictReader(open(INP+'position_cuts.csv')):
    i=(PB.index(r['ptbin']),RG.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1)
    CS[i]=float(r['Cs']) if r['Cs'] else np.inf; CT[i]=float(r['Ct']) if r['Ct'] else np.inf
SCALE=float(T['scale'])
def reg(eta): a=np.abs(eta); return np.where(a<0.83,0,np.where(a<1.24,1,2))
def wrap(d): return (d+np.pi)%(2*np.pi)-np.pi
def drmat(e1,p1,e2,p2): return np.hypot(e1[:,None]-e2[None,:],wrap(p1[:,None]-p2[None,:]))
def anyin(e1,p1,e2,p2,c): return (drmat(e1,p1,e2,p2)<c).any(1) if len(e2) and len(e1) else np.zeros(len(e1),bool)
# ---------------- crossings. arrays broadcast (track quantities, chamber index)
def direction(A,B,tb,b,u,q,phi,eta):
    a=A[tb,b];c=B[tb,b]
    p=phi+q*(a[...,0]*u+a[...,1]*u**2+a[...,2]*u**3)
    tl=np.sinh(eta)*(1+c[...,0]*u**2+c[...,1]*u**3+c[...,2]*u**4)
    return np.stack([np.cos(p),np.sin(p),tl],-1)
def cross(trk,it,ic):
    """trk dict of arrays, it track index, ic chamber index (same shape)"""
    u=1/trk['pt'][it];q=trk['q'][it];eta=trk['eta'][it];phi=trk['phi'][it]
    tb=ctb[ic];b=np.minimum((np.abs(eta)/0.05).astype(int),51)
    d=direction(T['A'],T['Bt'],tb,b,u,q,phi,eta)
    O=np.zeros(d.shape);O[...,2]=trk['dz'][it]
    dn=(d*cZ[ic]).sum(-1)
    with np.errstate(all='ignore'): t=((cP[ic]-O)*cZ[ic]).sum(-1)/dn
    R=O+t[...,None]*d-cP[ic]
    return dict(ok=T['ok'][tb,b]&(t>0),x=(R*cX[ic]).sum(-1),y=(R*cY[ic]).sum(-1),tb=tb,b=b,u=u,q=q,eta=eta,phi=phi)
def match(trk,seg):
    """returns boolean [ntrk,nseg]. seg: ic,x,y,xe,ye,dx,dy,dxe,dye,hasy (only hasphi=1)"""
    n,m=len(trk['pt']),len(seg['ic'])
    if n==0 or m==0: return np.zeros((n,m),bool)
    uic,inv=np.unique(seg['ic'],return_inverse=True)
    it,jc=np.meshgrid(np.arange(n),np.arange(len(uic)),indexing='ij')
    c=cross(trk,it,uic[jc]);ic=uic[jc]
    hl=chl[ic];f=np.clip((c['y']+hl)/(2*hl),0,1);hw=cwb[ic]+f*(cwt[ic]-cwb[ic])
    ins=c['ok']&(np.abs(c['y'])<hl+5)&(np.abs(c['x'])<hw+5)
    dd=direction(T['Ad'],T['Bd'],c['tb'],c['b'],c['u'],c['q'],c['phi'],c['eta'])
    dz=(dd*cZ[ic]).sum(-1);lx=(dd*cX[ic]).sum(-1)/dz;ly=(dd*cY[ic]).sum(-1)/dz
    S=T['S'][c['tb'],c['b']];Sd=T['Sd'][c['tb'],c['b']];u2=c['u']**2
    g=lambda a:a[:,inv]
    rx=np.abs(seg['x'][None]-g(c['x']));ry=np.abs(seg['y'][None]-g(c['y']))
    px=rx/np.sqrt(g(S[...,0]+S[...,1]*u2)+seg['xe']**2)
    py=np.where(seg['hasy'],ry/np.sqrt(g(S[...,2]+S[...,3]*u2)+seg['ye']**2),0)
    ax=np.abs(seg['dx'][None]-g(lx))/np.sqrt(g(Sd[...,0]+Sd[...,1]*u2)+seg['dxe']**2)
    ay=np.where(seg['hasy'],np.abs(seg['dy'][None]-g(ly))/np.sqrt(g(Sd[...,2]+Sd[...,3]*u2)+seg['dye']**2),0)
    ib=np.digitize(trk['pt'],[4,5,10,200]);ir=reg(trk['eta']);st=cs[seg['ic']]
    I=(ib[:,None],ir[:,None],st[None])
    return g(ins)&(rx<50)&(px<SCALE*CS[I])&(py<SCALE*CT[I])&(ax<T['D'][...,0][I])&(ay<T['D'][...,1][I])
# ---------------- standalone
PN=-np.ones((9,9),int)
for i,p in enumerate([p for p in itertools.combinations(range(9),2) if p!=(4,5)]): PN[p]=i
def sa_prep(seg):
    ic=seg['ic'];hz=seg['hasy'];y=np.where(hz,seg['y'],0.);dy=np.where(hz,seg['dy'],0.)
    X=cP[ic]+seg['x'][:,None]*cX[ic]+y[:,None]*cY[ic]
    V=seg['dx'][:,None]*cX[ic]+dy[:,None]*cY[ic]+cZ[ic]
    V=np.where(((V*X).sum(1)<0)[:,None],-V,V)
    r=np.hypot(X[:,0],X[:,1]);phi=np.arctan2(X[:,1],X[:,0]);z=X[:,2]
    vr=(V[:,0]*X[:,0]+V[:,1]*X[:,1])/r;vp=(-V[:,0]*X[:,1]+V[:,1]*X[:,0])/r;vz=np.abs(V[:,2])
    dt=cdet[ic]==1
    with np.errstate(all='ignore'):
        b=np.where(dt,np.arctan2(vp,vr),np.arctan(vp/vz*np.abs(z)/r))
        t=np.where(dt,V[:,2]/vr-z/r,vr/vz-r/np.abs(z))
        eb=np.minimum(1,seg['dxe']*np.where(dt,np.cos(b)**2,np.abs(z)/r))
    tm=seg['time']+np.where(dt,0.014,0.174)
    nov=dt&((seg['time']==0)|(seg['time']<=-998))
    good=np.isfinite(b)&(nov|(np.abs(tm)<=12.5))
    return dict(st=csa[ic],phi=phi,eta=np.arcsinh(z/r),b=b,t=t,eb=eb,ep=seg['xe']/r,hz=hz,good=good)
def sa_run(s,sel):
    """sel = segments allowed. returns candidates (pt,q,eta,phi,nst,nseg)"""
    I=np.flatnonzero(s['good']&sel)
    if len(I)<2: return np.zeros((0,6))
    st=s['st'][I];ia,ib=np.nonzero(PN[st[:,None],st[None,:]]>=0);a=I[ia];b=I[ib]
    if not len(a): return np.zeros((0,6))
    p=PN[s['st'][a],s['st'][b]]
    eta=np.where(~s['hz'][a]&s['hz'][b],s['eta'][b],s['eta'][a]);e=np.minimum((np.abs(eta)/0.1).astype(int),24)
    y=np.stack([s['b'][a],s['b'][b],wrap(s['phi'][b]-s['phi'][a])],1)
    both=s['hz'][a]&s['hz'][b]
    v=np.column_stack([np.abs(y),np.where(both,np.abs(s['eta'][b]-s['eta'][a]),0),np.where(s['hz'][a],np.abs(s['t'][a]),0),np.where(s['hz'][b],np.abs(s['t'][b]),0)])
    k0=SC['use'][p]&np.isfinite(SC['A'][p,e,0,0])&(v<=SC['W'][p,e]).all(1)
    a,b,p,e,y,eta=a[k0],b[k0],p[k0],e[k0],y[k0],eta[k0]
    if not len(a): return np.zeros((0,6))
    A=SC['A'][p,e];C1=SC['C1'][p,e]
    C0=np.zeros((len(a),3,3))
    C0[:,0,0]=s['eb'][a]**2+0.0015**2;C0[:,1,1]=s['eb'][b]**2+0.0015**2;C0[:,2,2]=s['ep'][a]**2+s['ep'][b]**2+0.001**2
    k=np.zeros(len(a));u=np.full(len(a),0.15)
    def lin(k,u):
        F=A[:,:,0]*k[:,None]+A[:,:,1]*(k*np.abs(k))[:,None]+A[:,:,2]*(k**3)[:,None]
        J=A[:,:,0]+2*A[:,:,1]*np.abs(k)[:,None]+3*A[:,:,2]*(k**2)[:,None]
        W=np.linalg.inv(C0+C1*(u**2)[:,None,None]);R=y-F
        return np.einsum('ni,nij,nj->n',J,W,R),np.einsum('ni,nij,nj->n',J,W,J),np.einsum('ni,nij,nj->n',R,W,R)
    for _ in range(4):
        n,d,_c=lin(k,u);k=np.clip(k+n/d,-0.5,0.5);u=np.abs(k)
    n,d,chi=lin(k,u);err=1/np.sqrt(d)
    ke=(chi<10)|((chi<20)&(np.abs(k)>0.1)&(e<8))
    a,b,p,e,k,eta,err=a[ke],b[ke],p[ke],e[ke],k[ke],eta[ke],err[ke]
    if not len(a): return np.zeros((0,6))
    # links
    N=len(s['st']);adj=np.zeros((N,N),bool);adj[a,b]=True;adj[b,a]=True
    stm=np.where(s['st']==5,4,s['st'])
    par=list(range(N))
    def root(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    for i,j in zip(a,b): par[root(i)]=root(j)
    rt=np.array([root(i) for i in a])
    cnt=np.array([len(set(stm[np.flatnonzero(adj[i]&adj[j])])-{stm[i],stm[j]}) for i,j in zip(a,b)])
    G=np.where(np.isfinite(SC['g']),SC['g'],0)
    out=[]
    for c in np.unique(rt):
        m=np.flatnonzero(rt==c);m=m[np.lexsort((err[m],-cnt[m]))[0]]
        ak=abs(k[m]);g=G[s['st'][a[m]],e[m]]
        ph=s['phi'][a[m]]-np.sign(k[m])*(g[0]*ak+g[1]*ak**2+g[2]*ak**3)
        out.append((1/ak if ak>0 else np.inf,np.sign(k[m]),eta[m],wrap(ph),cnt[m]+2,len(set(a[rt==c])|set(b[rt==c]))))
    return np.array(out,float)
BR=['run','lumi','evt']+['tp_'+x for x in 'pt eta phi q vx vy'.split()]+['trk_'+x for x in 'pt eta phi q dz tp'.split()]+\
 ['l1tkfix_'+x for x in 'pt eta phi'.split()]+['ms_'+x for x in 'id det st ring hasphi haszed x y xerr yerr dxdz dydz dxdzerr dydzerr time'.split()]+\
 ['pumu_'+x for x in 'pt eta phi bx'.split()]+['io_ch_'+x for x in 'trk id x y'.split()]
def events(fn):
    arr=uproot.open(fn)['probe/t'].arrays(BR,library='np')
    for i in range(len(arr['run'])):
        yield {k:(arr[k][i] if k in('run','lumi','evt') else np.asarray(arr[k][i],dtype=np.int64 if k in('tp_q','trk_q','trk_tp','ms_id','ms_det','ms_st','ms_ring','ms_hasphi','ms_haszed','pumu_bx','io_ch_trk','io_ch_id') else float)) for k in BR}
def build(E):
    m=E['trk_pt']>3;trk=dict(pt=E['trk_pt'][m],eta=E['trk_eta'][m],phi=E['trk_phi'][m],q=E['trk_q'][m],dz=E['trk_dz'][m],tp=E['trk_tp'][m],orig=np.flatnonzero(m))
    ic,known=cidx(E['ms_id']);use=known&(E['ms_hasphi']==1)
    seg=dict(ic=ic[use],hasy=((E['ms_det']==2)|(E['ms_haszed']==1))[use],x=E['ms_x'][use],y=E['ms_y'][use],xe=E['ms_xerr'][use],ye=E['ms_yerr'][use],dx=E['ms_dxdz'][use],dy=E['ms_dydz'][use],dxe=E['ms_dxdzerr'][use],dye=E['ms_dydzerr'][use],time=E['ms_time'][use])
    bad=dict(unknown=int((~known).sum()),detmis=int(((cdet[ic]!=E['ms_det'])|(cst[ic]!=E['ms_st'])|(cring[ic]!=E['ms_ring']))[known].sum()),cscbadt=int(((E['ms_det']==2)&(E['ms_time']<=-998)).sum()),nseg=len(ic),cscnophi=int(((E['ms_det']==2)&(E['ms_hasphi']!=1)).sum()))
    return trk,seg,bad
def process(sample,fn,iof=0):
    R=dict(ev=[],mu=[],tk=[],sa=[],pos=[],bad={})
    for ie,E in enumerate(events(fn)):
        trk,seg,bad=build(E)
        for k,v in bad.items(): R['bad'][k]=R['bad'].get(k,0)+v
        M=match(trk,seg);ss=cs[seg['ic']]
        ns=np.zeros(len(trk['pt']),int)
        for s in range(8): ns+=M[:,ss==s].any(1) if (ss==s).any() else 0
        r=reg(trk['eta']);U=ns>=np.array([1,1,2])[r];V=ns>=2
        l=E['l1tkfix_pt']>2;le,lp=E['l1tkfix_eta'][l],E['l1tkfix_phi'][l]
        L=anyin(trk['eta'],trk['phi'],le,lp,0.025)
        claimed=M[U].any(0) if U.any() else np.zeros(len(ss),bool)
        S=sa_prep(seg)
        ca=sa_run(S,np.ones(len(ss),bool));cr=sa_run(S,~claimed)
        ev=(iof,ie);odd=int(E['evt']%2)
        # true
        tm=(E['tp_pt']>3)&(np.abs(E['tp_eta'])<2.4)&(np.hypot(E['tp_vx'],E['tp_vy'])<1)
        te,tp=E['tp_eta'][tm],E['tp_phi'][tm]
        pm=(E['pumu_pt']>2)&(E['pumu_bx']==0);t2=E['tp_pt']>2
        re=np.r_[E['tp_eta'][t2],E['pumu_eta'][pm]];rp=np.r_[E['tp_phi'][t2],E['pumu_phi'][pm]]
        R['ev'].append(ev+(int(E['run']),int(E['lumi']),int(E['evt']),odd,int(tm.sum()),len(trk['pt']),len(ss),int(t2.sum()),int(pm.sum())))
        W2=(U&L)|V
        f=lambda m:anyin(te,tp,trk['eta'][m],trk['phi'][m],0.05)
        fl=[f(m) for m in (U&L,U,V&L,V,W2)]
        sf=[]
        for c in (ca,cr):
            cl=anyin(c[:,2],c[:,3],le,lp,0.2)
            for x in (3,5,10):
                for L1 in (0,1):
                    m=(c[:,0]>x)&(cl if L1 else True);sf.append(anyin(te,tp,c[m,2],c[m,3],0.2))
        sep=drmat(te,tp,te,tp)+9*np.eye(len(te));near=sep.min(1) if len(te)>1 else np.full(len(te),9.)
        for j,i in enumerate(np.flatnonzero(tm)):
            R['mu'].append(ev+(odd,i,E['tp_pt'][i],te[j],tp[j],int(E['tp_q'][i]),int(reg(te[j])),near[j])+tuple(int(x[j]) for x in fl+sf))
        rl=anyin(trk['eta'],trk['phi'],re,rp,0.05)
        for i in np.flatnonzero(U|V): R['tk'].append(ev+(odd,trk['pt'][i],trk['eta'][i],trk['phi'][i],int(r[i]),int(ns[i]),int(U[i]),int(V[i]),int(L[i]),int(rl[i]),int(trk['tp'][i])))
        for form,c in ((0,ca),(1,cr)):
            cl=anyin(c[:,2],c[:,3],le,lp,0.2);rr=anyin(c[:,2],c[:,3],re,rp,0.2)
            for i in range(len(c)):
                if c[i,0]>3: R['sa'].append(ev+(odd,form)+tuple(c[i])+(int(reg(c[i,2])),int(cl[i]),int(rr[i])))
        if sample in('BsToMuMu','ZMM'):
            ic,kn=cidx(E['io_ch_id']);t=E['io_ch_trk']
            full=dict(pt=E['trk_pt'],eta=E['trk_eta'],phi=E['trk_phi'],q=E['trk_q'],dz=E['trk_dz'])
            g=np.flatnonzero(kn&(t>=0)&(t<len(full['pt'])));g=g[(full['pt'][t[g]]>3)&(E['trk_tp'][t[g]]>=0)]
            if len(g):
                c=cross(full,t[g],ic[g]);hl=chl[ic[g]];hw=cwb[ic[g]]+np.clip((c['y']+hl)/2/hl,0,1)*(cwt[ic[g]]-cwb[ic[g]])
                ins=(np.abs(c['y'])<hl+5)&(np.abs(c['x'])<hw+5)
                R['pos'].append(np.column_stack([np.full(len(g),odd),cs[ic[g]],c['tb'],full['pt'][t[g]],full['eta'][t[g]],c['ok'],ins,c['x']-E['io_ch_x'][g],c['y']-E['io_ch_y'][g],E['io_ch_x'][g],E['io_ch_y'][g]]))
    return R
if __name__=='__main__':
    from multiprocessing import Pool
    L=[l.split() for l in open(INP+'files.txt') if l.strip()]
    ids=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(L))
    def go(i):
        import time;t=time.time();R=process(L[i][0],L[i][1],i);R['sample']=L[i][0];R['file']=L[i][1]
        pickle.dump(R,open(OUT+'%03d.pkl'%i,'wb'));print(i,L[i][0],len(R['ev']),len(R['mu']),R['bad'],'%.0fs'%(time.time()-t),flush=True)
    if len(ids)==0: sys.exit()
    with Pool(int(sys.argv[1])) as p: list(p.imap_unordered(go,ids))
