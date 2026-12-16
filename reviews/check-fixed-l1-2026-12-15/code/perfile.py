"""Blind check 15 Dec 2026 (fixed L1). Per ntuple file: table of true muons and table of objects for the five sets, odd events.
The function nstations and its tables are taken from reviews/check-two-paths-2026-12-15/code/perfile_vec.py (matching only). The rest is new.
usage: perfile.py <slice i> <n slices>"""
import sys, os, csv, glob, numpy as np, uproot
S='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/out/'
CUTS='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'
NT='/ceph/users/yagil/muhlt/probe-v14-prod-v1/'; NPZ='/ceph/users/yagil/muhlt/release-fixed-l1-v1/prod/'
OUT='/ceph/users/yagil/muhlt/check-fixed-l1/perfile/'
DS=['RelValBsToMuMu_14TeV','RelValZMM_14','RelValMinBias_14TeV']
tab=np.load(S+'tables.npz'); SCALE=float(tab['scale']); DCUT=tab['D']
ch={}
for r in csv.DictReader(open(S+'chambers.csv')):
    det,st,ring=int(r['det']),int(r['st']),int(r['ring']); s=(det-1)*4+st-1
    ch[int(r['id'])]=dict(s=s,tb=8 if (s==4 and ring in (1,4)) else s,pos=np.array([float(r[k]) for k in('px','py','pz')]),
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
def dphi(a,b): return (a-b+np.pi)%(2*np.pi)-np.pi
def mindr(e1,p1,e2,p2):
    if len(e2)==0: return np.full(len(e1),99.)
    return np.sqrt((e1[:,None]-e2[None,:])**2+dphi(p1[:,None],p2[None,:])**2).min(1)
IDS=np.array(sorted(ch)); CS=np.array([ch[i]['s'] for i in IDS]); CTB=np.array([ch[i]['tb'] for i in IDS]); CPOS=np.array([ch[i]['pos'] for i in IDS]); CROT=np.array([ch[i]['rot'] for i in IDS])
CHB,CHT,CHL=[np.array([ch[i][k] for i in IDS]) for k in('hb','ht','hl')]
def nstations(ev,it):
    pt,eta,phi,q,dz=[float(ev['trk_'+k][it]) for k in('pt','eta','phi','q','dz')]
    u=1./pt; b=min(int(abs(eta)/0.05),51); cb=iptb(pt); cr=ireg(eta)
    if len(ev['ms_id'])==0: return 0
    g=np.searchsorted(IDS,ev['ms_id'].astype(np.int64)); assert (IDS[g]==ev['ms_id']).all()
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
    return len(set(s[good].tolist()))
# ---------------- new code from here ----------------
BR=['run','lumi','evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx','l3_pt','l3_eta','l3_phi',
    'l1tk_pt','l1tk_eta','l1tk_phi','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi',
    'trk_pt','trk_eta','trk_phi','trk_q','trk_dz','ms_id','ms_x','ms_y','ms_xerr','ms_yerr','ms_haszed','ms_hasphi','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr']
files=[(d,f) for d in DS for f in sorted(glob.glob(NT+d+'/*.root'))]
i0,n=int(sys.argv[1]),int(sys.argv[2])
for k,(lab,path) in enumerate(files):
    if k%n!=i0: continue
    base=os.path.basename(path)[:-5]; o=OUT+lab+'__'+base+'.npz'
    if os.path.exists(o): continue
    a=uproot.open(path)['probe/t'].arrays(BR,library='np'); nev=len(a['evt'])
    z=np.load(NPZ+lab+'/'+base+'.npz'); zev=z['ev']; zl3=z['l3']; zfix=z['fix']
    odd=np.where(a['evt'].astype(np.int64)%2==1)[0]
    ntev=np.stack([a[x][odd].astype(np.int64) for x in('run','lumi','evt')],1)
    # job check 1: event list of the npz equals the odd events of the ntuple (same order, and as sets)
    same_order=(zev.shape==ntev.shape) and bool((zev==ntev).all())
    same_set=set(map(tuple,zev.tolist()))==set(map(tuple,ntev.tolist()))
    key={tuple(r):i for i,r in enumerate(zev.tolist())}; ndup=len(zev)-len(key)
    l3idx=zl3[:,0].astype(int); fixidx=zfix[:,0].astype(int)
    mu=[]; ob=[]; nfixobj=0; nfixbad=0; fixmaxd=0.; nfixev_bad=0
    for jo,ie in enumerate(odd):
        ev={b:a[b][ie] for b in BR}; iz=key.get(tuple(ntev[jo].tolist()),-1)
        # A2
        r=zl3[l3idx==iz]; r=r[r[:,1]>3]; A2e,A2p,A2pt=r[:,2],r[:,3],r[:,1]
        # job check 2: fix array of the npz against l1tkfix_* of the ntuple, this event
        fx=zfix[fixidx==iz][:,1:]; nt=np.stack([ev['l1tkfix_'+x].astype(float) for x in('pt','eta','phi')],1)
        nfixobj+=len(nt)
        if len(fx)!=len(nt): nfixbad+=abs(len(fx)-len(nt)); nfixev_bad+=1
        elif len(fx):
            fs=fx[np.lexsort(fx.T[::-1])]; ns=nt[np.lexsort(nt.T[::-1])]; dd=np.abs(fs-ns).max(); fixmaxd=max(fixmaxd,dd)
            if dd>1e-5: nfixev_bad+=1; nfixbad+=int((np.abs(fs-ns).max(1)>1e-5).sum())
        kA=ev['l3_pt']>3; A1e,A1p,A1pt=[ev['l3_'+x][kA].astype(float) for x in('eta','phi','pt')]
        cand=np.where(ev['trk_pt']>3)[0]; b0=np.array([it for it in cand if nstations(ev,it)>=2],int)
        Be,Bp,Bpt=[ev['trk_'+x][b0].astype(float) for x in('eta','phi','pt')]
        kl=ev['l1tk_pt']>2; in1=mindr(Be,Bp,ev['l1tk_eta'][kl].astype(float),ev['l1tk_phi'][kl].astype(float))<0.025
        kf=ev['l1tkfix_pt']>2; in2=mindr(Be,Bp,ev['l1tkfix_eta'][kf].astype(float),ev['l1tkfix_phi'][kf].astype(float))<0.025
        k2=ev['tp_pt']>2; kp=(ev['pumu_pt']>2)&(ev['pumu_bx']==0)
        te=np.concatenate([ev['tp_eta'][k2],ev['pumu_eta'][kp]]).astype(float); tph=np.concatenate([ev['tp_phi'][k2],ev['pumu_phi'][kp]]).astype(float)
        sets=[(A1e,A1p,A1pt),(A2e,A2p,A2pt),(Be,Bp,Bpt),(Be[in1],Bp[in1],Bpt[in1]),(Be[in2],Bp[in2],Bpt[in2])]
        for m,(e_,p_,pt_) in enumerate(sets):
            real=mindr(e_,p_,te,tph)<0.05
            for x in range(len(e_)): ob.append((jo,m,pt_[x],e_[x],p_[x],int(real[x])))
        km=(ev['tp_pt']>3)&(np.abs(ev['tp_eta'])<2.4)&(np.hypot(ev['tp_vx'],ev['tp_vy'])<1)
        me,mp,mpt=[ev['tp_'+x][km].astype(float) for x in('eta','phi','pt')]
        f=[mindr(me,mp,e_,p_)<0.05 for (e_,p_,pt_) in sets]
        for x in range(len(me)): mu.append((jo,mpt[x],me[x],mp[x])+tuple(int(ff[x]) for ff in f))
    chk=dict(nev=nev,nodd=len(odd),nzev=len(zev),same_order=same_order,same_set=same_set,ndup=ndup,nfixobj=nfixobj,nfixnpz=len(zfix),nfixbad=nfixbad,nfixev_bad=nfixev_bad,fixmaxd=fixmaxd,
             l3idx_ok=bool(((l3idx>=0)&(l3idx<len(zev))).all()) if len(l3idx) else True)
    np.savez(o,mu=np.array(mu,float).reshape(-1,9),ob=np.array(ob,float).reshape(-1,6),evt=ntev,**chk)
    print(lab,base,chk,len(mu),len(ob),flush=True)
