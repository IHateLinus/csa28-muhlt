"""Independent recomputation, 15 Dec 2026. Own implementation of the track-to-segment matching, written from the definition in match.py.
Per-event loop with a tracks x segments matrix. One output npz per input file: a table of true muons and a table of objects.
usage: perfile.py <slice i> <n slices>"""
import sys, os, csv, numpy as np, uproot
S='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/out/'
LIST='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut/out/full-list.txt'
CUTS='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'
OUT='/ceph/users/yagil/muhlt/check-two-paths/perfile-nodir/'
tab=np.load(S+'tables.npz'); SCALE=float(tab['scale']); DCUT=np.full(tab['D'].shape,1e30)  # direction cut off
# chambers
ch={}
for r in csv.DictReader(open(S+'chambers.csv')):
    det,st,ring=int(r['det']),int(r['st']),int(r['ring']); s=(det-1)*4+st-1
    ch[int(r['id'])]=dict(s=s,tb=8 if (s==4 and ring in (1,4)) else s,pos=np.array([float(r[k]) for k in('px','py','pz')]),
        rot=np.array([[float(r[a+b]) for b in 'xyz'] for a in 'xyz']),hb=float(r['hwbot']),ht=float(r['hwtop']),hl=float(r['hlen']))
# position cuts [ptbin][region][station] -> (x cut, y cut)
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
    """for each of set 1 the smallest dR to set 2 (99 if set 2 empty)"""
    if len(e2)==0: return np.full(len(e1),99.)
    return np.sqrt((e1[:,None]-e2[None,:])**2+dphi(p1[:,None],p2[None,:])**2).min(1)
# chamber arrays for the vectorised version
IDS=np.array(sorted(ch)); CS=np.array([ch[i]['s'] for i in IDS]); CTB=np.array([ch[i]['tb'] for i in IDS]); CPOS=np.array([ch[i]['pos'] for i in IDS]); CROT=np.array([ch[i]['rot'] for i in IDS])
CHB,CHT,CHL=[np.array([ch[i][k] for i in IDS]) for k in('hb','ht','hl')]
def nstations(ev,it):
    """number of distinct DT/CSC stations with a matched segment for track it of event ev. All segments of the event at once."""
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
BR=['evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','pumu_pt','pumu_eta','pumu_phi','pumu_bx','l3_pt','l3_eta','l3_phi','l1tk_pt','l1tk_eta','l1tk_phi',
    'trk_pt','trk_eta','trk_phi','trk_q','trk_dz','ms_id','ms_x','ms_y','ms_xerr','ms_yerr','ms_haszed','ms_hasphi','ms_dxdz','ms_dydz','ms_dxdzerr','ms_dydzerr']
files=[l.split()[:2] for l in open(LIST) if l.split() and l.split()[0] in('BsToMuMu','ZMM','MinBias')]
i0,n=int(sys.argv[1]),int(sys.argv[2])
for k,(lab,path) in enumerate(files):
    if k%n!=i0: continue
    o=OUT+lab+'_'+os.path.basename(path).replace('.root','.npz')
    if os.path.exists(o): continue
    a=uproot.open(path)['probe/t'].arrays(BR,library='np'); nev=len(a['evt']); mu=[]; ob=[]; nodd=0
    for ie in range(nev):
        if int(a['evt'][ie])%2!=1: continue
        nodd+=1; ev={b:a[b][ie] for b in BR}
        # objects
        kA=ev['l3_pt']>3; Ae,Ap,Apt=ev['l3_eta'][kA],ev['l3_phi'][kA],ev['l3_pt'][kA]
        cand=np.where(ev['trk_pt']>3)[0]; b1=np.array([it for it in cand if nstations(ev,it)>=2],int)
        Be,Bp,Bpt=ev['trk_eta'][b1],ev['trk_phi'][b1],ev['trk_pt'][b1]
        kl=ev['l1tk_pt']>2; inl1=mindr(Be,Bp,ev['l1tk_eta'][kl],ev['l1tk_phi'][kl])<0.025
        # true muons of this crossing above 2 GeV, for real/fake
        k2=ev['tp_pt']>2; kp=(ev['pumu_pt']>2)&(ev['pumu_bx']==0)
        te=np.concatenate([ev['tp_eta'][k2],ev['pumu_eta'][kp]]); tph=np.concatenate([ev['tp_phi'][k2],ev['pumu_phi'][kp]])
        for meth,e_,p_,pt_ in((0,Ae,Ap,Apt),(1,Be,Bp,Bpt),(2,Be[inl1],Bp[inl1],Bpt[inl1])):
            real=mindr(e_,p_,te,tph)<0.05
            for x in range(len(e_)): ob.append((int(a['evt'][ie]),meth,pt_[x],e_[x],p_[x],int(real[x])))
        # true muons of the study
        km=(ev['tp_pt']>3)&(np.abs(ev['tp_eta'])<2.4)&(np.hypot(ev['tp_vx'],ev['tp_vy'])<1)
        me,mp,mpt=ev['tp_eta'][km],ev['tp_phi'][km],ev['tp_pt'][km]
        fA=mindr(me,mp,Ae,Ap)<0.05; f1=mindr(me,mp,Be,Bp)<0.05; f2=mindr(me,mp,Be[inl1],Bp[inl1])<0.05
        for x in range(len(me)): mu.append((int(a['evt'][ie]),mpt[x],me[x],mp[x],int(fA[x]),int(f1[x]),int(f2[x])))
    np.savez(o,mu=np.array(mu,float).reshape(-1,7),ob=np.array(ob,float).reshape(-1,6),nev=nev,nodd=nodd,ncand=0)
    print(lab,os.path.basename(path),nev,nodd,len(mu),len(ob),flush=True)
