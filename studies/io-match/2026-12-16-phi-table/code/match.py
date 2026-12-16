"""Version 3. phi = phi + q(a0 u + a1 u^3 + a2 u^4 + a3 u^5) for position and direction, in place of u, u^2, u^3. The rest as version 2:
COPY of two-paths-consistent/code/match.py with a new z form (16 Dec 2026). NOT CHECKED. Only change: tan(lambda) = sinh(eta)(1 + b0 u^2 + b1 u^3 + b2 u^4), for position and direction, in place of 1 + b0 + b1 u^2 + b2 u^3.
Original header: Our own track-to-segment matching with the direction cut (15 Dec 2026). NOT CHECKED. Shared by derive.py, evaluate.py, compare_module.py.
Position part as in studies/io-match/2026-12-15-light-match/code/light_match.py. Added: direction of the track at the chamber from a second table of the
same form, phi_dir = phi + q(a1 u + a2 u^2 + a3 u^3), tan(lambda)_dir = sinh(eta)(1 + b0 + b1 u^2 + b2 u^3), u = 1/pt, turned into the chamber frame (dx/dz, dy/dz).
Direction errors c0 + c1 u^2. Cut |d(dx/dz)| / hypot(segment err, table err) < Dx, the same in y for segments that measure y."""
import os,csv,numpy as np,uproot,awkward as ak
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/../out/'; EDGE=5.0; NE=52; NT=9
LIST='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut/out/full-list.txt'
CUTS='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'
G=np.genfromtxt(OUT+'chambers.csv',delimiter=',',names=True,dtype=None,encoding=None); G=G[np.argsort(G['id'])]; gid=G['id'].astype(np.int64)
P=np.c_[G['px'],G['py'],G['pz']]; R=np.stack([np.c_[G['xx'],G['xy'],G['xz']],np.c_[G['yx'],G['yy'],G['yz']],np.c_[G['zx'],G['zy'],G['zz']]],1)
gs=((G['det']-1)*4+G['st']-1).astype(int); gt=np.where((gs==4)&((G['ring']==1)|(G['ring']==4)),8,gs)  # ME1/1 has its own table
B=['3-4','4-5','5-10','10-200']; RG=['barrel','overlap','endcap']; C=np.full((5,3,8,2),np.nan)
for r in csv.DictReader(open(CUTS)): C[B.index(r['ptbin']) if r['ptbin'] in B else 4,RG.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1]=[float(r['Cs'] or 'nan'),float(r['Ct'] or 'nan')]
C=np.where(np.isfinite(C),C,1e9)  # MB4 has no y cut
f=lambda x,t=float:ak.to_numpy(ak.flatten(x)).astype(t); off=lambda x:np.concatenate([[0],np.cumsum(ak.to_numpy(ak.num(x)))[:-1]]).astype(int)
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
ptbin=lambda pt:np.select([pt<4,pt<5,pt<10,pt<200],[0,1,2,3],4)
region=lambda e:np.select([np.abs(e)<.83,np.abs(e)<1.24],[0,1],2)
def files(): return [l.split()[:2] for l in open(LIST) if l.strip()]
BR='evt trk_pt trk_eta trk_phi trk_q trk_dz ms_id ms_x ms_y ms_xerr ms_yerr ms_haszed ms_hasphi ms_dxdz ms_dydz ms_dxdzerr ms_dydzerr'.split()
def local_dir(g,ph,tl):
    d=np.c_[np.cos(ph),np.sin(ph),tl]; z=(R[g,2]*d).sum(1); return (R[g,0]*d).sum(1)/z,(R[g,1]*d).sum(1)/z
def pairs(a,T):
    """every track above 3 GeV with every phi-measuring segment of its event. Returns indices and the four pulls, pre-cut on geometry and |dx| < 50 cm"""
    n=len(a); pt,eta,phi,q,dz=[f(a['trk_'+x]) for x in('pt','eta','phi','q','dz')]; ae=np.abs(eta); tev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.trk_pt)))
    ti=np.where(pt>3)[0]; mo=off(a.ms_id); mn=ak.to_numpy(ak.num(a.ms_id)); rep=mn[tev[ti]]; t=np.repeat(ti,rep); m=np.repeat(mo[tev[ti]],rep)+np.arange(rep.sum())-np.repeat(np.cumsum(rep)-rep,rep)
    ids=f(a.ms_id,np.int64); gg=np.searchsorted(gid,ids); assert (gid[gg]==ids).all()
    g=gg[m]; tb=gt[g]; b=np.minimum((ae[t]/.05).astype(int),NE-1); k=T['ok'][tb,b]&(f(a.ms_hasphi,int)[m]==1); t,m,g,tb,b=[x[k] for x in(t,m,g,tb,b)]; npair=len(t); u=1/pt[t]; s=gs[g]
    aa,bb,S=T['A'][tb,b],T['Bt'][tb,b],T['S'][tb,b]
    ph=phi[t]+q[t]*u*(aa[:,0]+u*u*(aa[:,1]+u*(aa[:,2]+u*aa[:,3]))); tl=np.sinh(eta[t])*(1+u*u*(bb[:,0]+u*(bb[:,1]+u*bb[:,2]))); d=np.c_[np.cos(ph),np.sin(ph),tl]; w=P[g].copy(); w[:,2]-=dz[t]
    nz=R[g,2]; lam=(nz*w).sum(1)/(nz*d).sum(1); v=d*lam[:,None]-w; x=(R[g,0]*v).sum(1); y=(R[g,1]*v).sum(1)
    hl=G['hlen'][g]; hw=G['hwbot'][g]+(G['hwtop'][g]-G['hwbot'][g])*np.clip((y+hl)/(2*hl),0,1); dx=f(a.ms_x)[m]-x; dy=f(a.ms_y)[m]-y
    k=(lam>0)&(np.abs(x)<hw+EDGE)&(np.abs(y)<hl+EDGE)&(np.abs(dx)<50); t,m,g,tb,b,u,s,S,dx,dy=[z[k] for z in(t,m,g,tb,b,u,s,S,dx,dy)]
    my=(s>3)|(f(a.ms_haszed,int)[m]==1); px=np.abs(dx)/np.sqrt(S[:,0]+S[:,1]*u*u+f(a.ms_xerr)[m]**2); py=np.where(my,np.abs(dy)/np.sqrt(S[:,2]+S[:,3]*u*u+f(a.ms_yerr)[m]**2),0)
    aa,bb,S=T['Ad'][tb,b],T['Bd'][tb,b],T['Sd'][tb,b]
    lx,ly=local_dir(g,phi[t]+q[t]*u*(aa[:,0]+u*u*(aa[:,1]+u*(aa[:,2]+u*aa[:,3]))),np.sinh(eta[t])*(1+u*u*(bb[:,0]+u*(bb[:,1]+u*bb[:,2]))))
    ax=np.abs(f(a.ms_dxdz)[m]-lx)/np.sqrt(S[:,0]+S[:,1]*u*u+f(a.ms_dxdzerr)[m]**2); ay=np.where(my,np.abs(f(a.ms_dydz)[m]-ly)/np.sqrt(S[:,2]+S[:,3]*u*u+f(a.ms_dydzerr)[m]**2),0)
    return dict(t=t,m=m,s=s,cb=ptbin(pt[t]),cr=region(eta[t]),px=px,py=py,ax=ax,ay=ay,my=my,npair=npair,nt=len(pt),tev=tev,id=gid[g])
def passes(p,scale,D=None):
    c=scale*C[p['cb'],p['cr'],p['s']]; k=(p['px']<c[:,0])&(p['py']<c[:,1])
    if D is not None: d=D[p['cb'],p['cr'],p['s']]; k&=(p['ax']<d[:,0])&(p['ay']<d[:,1])
    return k
def mask(p,k): r=np.zeros(p['nt'],int); np.bitwise_or.at(r,p['t'][k],1<<p['s'][k]); return r
nst=lambda m:sum((m>>i)&1 for i in range(8))
def load_tables():
    z=np.load(OUT+'tables.npz'); return {k:z[k] for k in z.files}
