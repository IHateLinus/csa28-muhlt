"""Blind check of the time cut, 15 Dec 2026. One npz per ntuple file, all events (even and odd).
Track muons: own matching, adapted from reviews/check-two-paths-2026-12-15/code/perfile_vec.py (function nstations, here it returns the mask of the segments that pass).
Standalone candidates: written new here from the definition in light_sa.py (segments, pair windows, curvature, chi2, groups of pairs that share segments).
usage: perfile.py <slice i> <n slices>"""
import sys, os, csv, glob, itertools, numpy as np, uproot
S='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/out/'
CON='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/out/constants.npz'
CUTS='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'
DATA='/ceph/users/yagil/muhlt/probe-v15-prod-v1/'; OUT='/ceph/users/yagil/muhlt/check-time-cut/perfile/'
SAMP=[('BsToMuMu','RelValBsToMuMu_14TeV'),('ZMM','RelValZMM_14'),('MinBias','RelValMinBias_14TeV')]
tab=np.load(S+'tables.npz'); SCALE=float(tab['scale']); DCUT=tab['D']; T=dict(np.load(CON))
ch={}
for r in csv.DictReader(open(S+'chambers.csv')):
    det,st,ring=int(r['det']),int(r['st']),int(r['ring']); s=(det-1)*4+st-1
    sa=st-1 if det==1 else (4 if (st==1 and ring in (1,4)) else st+4)      # station index of the standalone build, 0..8
    ch[int(r['id'])]=dict(s=s,sa=sa,tb=8 if (s==4 and ring in (1,4)) else s,pos=np.array([float(r[k]) for k in('px','py','pz')]),
        rot=np.array([[float(r[a+b]) for b in 'xyz'] for a in 'xyz']),hb=float(r['hwbot']),ht=float(r['hwtop']),hl=float(r['hlen']))
PTB=['3-4','4-5','5-10','10-200']; REG=['barrel','overlap','endcap']
PC=np.full((5,3,8,2),np.nan)
for r in csv.DictReader(open(CUTS)):
    i=PTB.index(r['ptbin']) if r['ptbin'] in PTB else 4
    PC[i,REG.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1]=[float(r['Cs']) if r['Cs'] else np.nan,float(r['Ct']) if r['Ct'] else np.nan]
PC[~np.isfinite(PC)]=1e9
def ireg(eta):
    a=abs(eta); return 0 if a<0.83 else (1 if a<1.24 else 2)
def iptb(pt): return 0 if pt<4 else 1 if pt<5 else 2 if pt<10 else 3 if pt<200 else 4
IDS=np.array(sorted(ch)); CS=np.array([ch[i]['s'] for i in IDS]); CSA=np.array([ch[i]['sa'] for i in IDS]); CTB=np.array([ch[i]['tb'] for i in IDS]); CPOS=np.array([ch[i]['pos'] for i in IDS]); CROT=np.array([ch[i]['rot'] for i in IDS])
CHB,CHT,CHL=[np.array([ch[i][k] for i in IDS]) for k in('hb','ht','hl')]
def matchmask(ev,it,g):
    """segments of the event that pass the position and direction cuts for track it (from perfile_vec.nstations)"""
    pt,eta,phi,q,dz=[float(ev['trk_'+k][it]) for k in('pt','eta','phi','q','dz')]
    u=1./pt; b=min(int(abs(eta)/0.05),51); cb=iptb(pt); cr=ireg(eta)
    s=CS[g]; tb=CTB[g]; R=CROT[g]; good=(ev['ms_hasphi']==1)&tab['ok'][tb,b]
    def direction(A,B):
        ph=phi+q*(A[:,0]*u+A[:,1]*u*u+A[:,2]*u**3); tl=np.sinh(eta)*(1+B[:,0]+B[:,1]*u*u+B[:,2]*u**3)
        return np.stack([np.cos(ph),np.sin(ph),tl],1)
    d=direction(tab['A'][tb,b],tab['Bt'][tb,b]); E=tab['S'][tb,b]; w=CPOS[g]-np.array([0,0,dz])
    with np.errstate(all='ignore'):
        lam=(R[:,2]*w).sum(1)/(R[:,2]*d).sum(1); v=lam[:,None]*d-w; x=(R[:,0]*v).sum(1); y=(R[:,1]*v).sum(1)
        hw=CHB[g]+(CHT[g]-CHB[g])*np.clip((y+CHL[g])/(2*CHL[g]),0,1)
        dx=ev['ms_x']-x; dy=ev['ms_y']-y
        good&=(lam>0)&(np.abs(x)<hw+5)&(np.abs(y)<CHL[g]+5)&(np.abs(dx)<50)
        hasy=(s>3)|(ev['ms_haszed']==1)
        good&=np.abs(dx)/np.sqrt(E[:,0]+E[:,1]*u*u+ev['ms_xerr'].astype(float)**2)<SCALE*PC[cb,cr,s,0]
        good&=~hasy|(np.abs(dy)/np.sqrt(E[:,2]+E[:,3]*u*u+ev['ms_yerr'].astype(float)**2)<SCALE*PC[cb,cr,s,1])
        d=direction(tab['Ad'][tb,b],tab['Bd'][tb,b]); E=tab['Sd'][tb,b]; lz=(R[:,2]*d).sum(1); lx=(R[:,0]*d).sum(1)/lz; ly=(R[:,1]*d).sum(1)/lz
        good&=np.abs(ev['ms_dxdz']-lx)/np.sqrt(E[:,0]+E[:,1]*u*u+ev['ms_dxdzerr'].astype(float)**2)<DCUT[cb,cr,s,0]
        good&=~hasy|(np.abs(ev['ms_dydz']-ly)/np.sqrt(E[:,2]+E[:,3]*u*u+ev['ms_dydzerr'].astype(float)**2)<DCUT[cb,cr,s,1])
    return good,s
# ---------------- standalone build, new code ----------------
NPAIR=np.full((9,9),-1); n=0
for a_ in range(9):
    for b_ in range(a_+1,9):
        if (a_,b_)==(4,5): continue
        NPAIR[a_,b_]=n; n+=1
FLOOR2=np.array([1.5e-3,1.5e-3,1e-3])**2; CHI2MAX=10.; NETA=25
def wrap(x): return (x+np.pi)%(2*np.pi)-np.pi
def seg_global(ev,g):
    """global quantities of the segments of one event"""
    st=CSA[g]; dt=st<4; hz=(~dt)|(ev['ms_haszed']==1); R=CROT[g]
    ly=np.where(hz,ev['ms_y'],0.).astype(float); lsy=np.where(hz,ev['ms_dydz'],0.).astype(float); lx=ev['ms_x'].astype(float); lsx=ev['ms_dxdz'].astype(float)
    X=CPOS[g]+lx[:,None]*R[:,0]+ly[:,None]*R[:,1]
    V=lsx[:,None]*R[:,0]+lsy[:,None]*R[:,1]+R[:,2]
    V=V*np.sign((V*X).sum(1))[:,None]
    r=np.hypot(X[:,0],X[:,1]); phi=np.arctan2(X[:,1],X[:,0]); z=X[:,2]
    vr=V[:,0]*np.cos(phi)+V[:,1]*np.sin(phi); vp=V[:,1]*np.cos(phi)-V[:,0]*np.sin(phi); vz=np.abs(V[:,2])
    with np.errstate(all='ignore'):
        b=np.where(dt,np.arctan2(vp,vr),np.arctan(vp/vz*np.abs(z)/r))
        t=np.where(dt,V[:,2]/vr-z/r,vr/vz-r/np.abs(z))
        eb=np.minimum(ev['ms_dxdzerr'].astype(float)*np.where(dt,np.cos(b)**2,np.abs(z)/r),1.)
    return dict(st=st,hz=hz,phi=phi,eta=np.arcsinh(z/r),b=b,t=t,eb=eb,ep=ev['ms_xerr'].astype(float)/r,ok=(ev['ms_hasphi']==1)&np.isfinite(b))
def fitk(y,D,P,e):
    A=T['A'][P,e]; C1=T['C1'][P,e]; n=len(y); k=np.zeros(n); u=np.full(n,0.15); C0=np.zeros((n,3,3)); C0[:,[0,1,2],[0,1,2]]=D
    for it in range(5):
        W=np.linalg.inv(C0+C1*(u*u)[:,None,None]); a=np.abs(k)
        F=A[:,:,0]*k[:,None]+A[:,:,1]*(k*a)[:,None]+A[:,:,2]*(k**3)[:,None]
        J=A[:,:,0]+2*A[:,:,1]*a[:,None]+3*A[:,:,2]*(k*k)[:,None]; res=y-F
        JW=np.einsum('ni,nij->nj',J,W); I=(JW*J).sum(1); chi2=np.einsum('ni,nij,nj->n',res,W,res)
        if it<4: k=np.clip(k+(JW*res).sum(1)/I,-.5,.5); u=np.abs(k)
    return k,1/np.sqrt(I),chi2
def good_pairs(G):
    """all pairs of usable segments in different stations that pass the windows and the chi2 cut"""
    idx=np.where(G['ok'])[0]
    if len(idx)<2: return None
    i,j=np.meshgrid(idx,idx,indexing='ij'); i=i.ravel(); j=j.ravel(); P=NPAIR[G['st'][i],G['st'][j]]; h=P>=0; i,j,P=i[h],j[h],P[h]
    if len(i)==0: return None
    eta=np.where(G['hz'][i]|~G['hz'][j],G['eta'][i],G['eta'][j]); both=G['hz'][i]&G['hz'][j]; e=np.minimum((np.abs(eta)/.1).astype(int),NETA-1)
    y=np.c_[G['b'][i],G['b'][j],wrap(G['phi'][j]-G['phi'][i])]
    w=np.c_[y,np.where(both,G['eta'][j]-G['eta'][i],0),np.where(G['hz'][i],G['t'][i],0),np.where(G['hz'][j],G['t'][j],0)]
    D=np.c_[G['eb'][i]**2,G['eb'][j]**2,G['ep'][i]**2+G['ep'][j]**2]+FLOOR2
    h=(np.abs(w)<=T['W'][P,e]).all(1)&np.isfinite(T['A'][P,e,0,0])
    if not h.any(): return None
    i,j,P,e,eta,y,D=[x[h] for x in (i,j,P,e,eta,y,D)]
    k,sk,chi2=fitk(y,D,P,e); h=(chi2<CHI2MAX)&T['use'][P]
    return [x[h] for x in (i,j,e,eta,k,sk)]
def groups(pr,keep,G):
    """candidates from the pairs whose two segments are both in keep. union-find. returns list of (k, eta, phi0, segment rows)"""
    i,j,e,eta,k,sk=pr; h=keep[i]&keep[j]; i,j,e,eta,k,sk=[x[h] for x in (i,j,e,eta,k,sk)]
    par={}
    def find(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b in zip(i.tolist(),j.tolist()):
        ra,rb=find(a),find(b)
        if ra!=rb: par[max(ra,rb)]=min(ra,rb)
    root=np.array([find(a) for a in i.tolist()],int); out=[]
    for r in np.unique(root):
        m=np.where(root==r)[0]; b=m[np.argmin(sk[m])]; s=G['st'][i[b]]; u=abs(k[b]); g=np.nan_to_num(T['g'][s,e[b]])
        phi0=wrap(G['phi'][i[b]]-np.sign(k[b])*(g[0]*u+g[1]*u*u+g[2]*u**3))
        out.append((k[b],eta[b],phi0,np.unique(np.r_[i[m],j[m]])))
    return out
BR=['evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx','pumu_r',
    'trk_pt','trk_eta','trk_phi','trk_q','trk_dz','ms_id','ms_x','ms_y','ms_xerr','ms_yerr','ms_haszed','ms_hasphi','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr','ms_time','ms_timez','ms_nhitphi','ms_nhit']
files=[(lab,p) for lab,d in SAMP for p in sorted(glob.glob(DATA+d+'/*.root'))]
i0,nsl=int(sys.argv[1]),int(sys.argv[2])
for kf,(lab,path) in enumerate(files):
    if kf%nsl!=i0: continue
    o=OUT+lab+'_'+os.path.basename(path).replace('.root','.npz')
    if os.path.exists(o): continue
    a=uproot.open(path)['probe/t'].arrays(BR,library='np'); nev=len(a['evt']); cand=[]; segs=[]; tru=[]; tmu=[]; nc=0; nclaim=0; nok=0
    for ie in range(nev):
        ev={b:a[b][ie] for b in BR}; evt=int(ev['evt'])
        for x in range(len(ev['tp_pt'])): tru.append((ie,1,ev['tp_pt'][x],ev['tp_eta'][x],ev['tp_phi'][x],np.hypot(ev['tp_vx'][x],ev['tp_vy'][x]),0))
        for x in np.where(ev['pumu_pt']>1)[0]: tru.append((ie,0,ev['pumu_pt'][x],ev['pumu_eta'][x],ev['pumu_phi'][x],ev['pumu_r'][x],ev['pumu_bx'][x]))
        ns=len(ev['ms_id'])
        if ns==0: continue
        g=np.searchsorted(IDS,ev['ms_id'].astype(np.int64)); assert (IDS[g]==ev['ms_id']).all()
        claimed=np.zeros(ns,bool)
        for it in np.where(ev['trk_pt']>3)[0]:
            good,s=matchmask(ev,it,g)
            if len(set(s[good].tolist()))>=2:
                claimed|=good; tmu.append((ie,ev['trk_pt'][it],ev['trk_eta'][it],ev['trk_phi'][it]))
        G=seg_global(ev,g); nclaim+=int((claimed&G['ok']).sum()); nok+=int(G['ok'].sum())
        pr=good_pairs(G)
        if pr is None: continue
        for form,keep in ((0,np.ones(ns,bool)),(1,~claimed)):
            for k,eta,phi0,rows in groups(pr,keep,G):
                cand.append((ie,evt,form,k,eta,phi0,len(rows)))
                for r in rows: segs.append((nc,G['st'][r],ev['ms_time'][r],ev['ms_timez'][r],ev['ms_nhitphi'][r],ev['ms_nhit'][r],int(claimed[r]),int(ev['ms_haszed'][r])))
                nc+=1
    np.savez(o,evt=a['evt'].astype(np.int64),cand=np.array(cand,float).reshape(-1,7),segs=np.array(segs,float).reshape(-1,8),tru=np.array(tru,float).reshape(-1,7),tmu=np.array(tmu,float).reshape(-1,4),nok=nok,nclaim=nclaim)
    print(lab,os.path.basename(path),nev,len(cand),len(segs),len(tru),len(tmu),nok,nclaim,flush=True)
