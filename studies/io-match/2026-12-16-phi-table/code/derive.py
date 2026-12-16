"""Version 3, phi in u, u^3, u^4, u^5, weight 1/(release x error). The rest as version 2:
COPY of two-paths-consistent/code/derive.py with a new fit of z (16 Dec 2026), Bt and Bd in u^2, u^3, u^4, weight 1/(release y error in the same unit), all |eta| bins.
Original header: Tables, pull scale and direction cuts of our own matching. EVEN events only (15 Dec 2026). NOT CHECKED. usage: derive.py [scale fixed by hand, table gets the suffix -scale<x>]
1 tables: tracks > 3 GeV of all 7 signal samples, fitted to the stored release propagation (io_ch_*), position and direction.
2 pull scale: grid of 0.05 fixed beforehand, the one whose number of MinBias candidates (pull cuts only, even events) is nearest to the release propagation with the checked f = 0.99 cuts.
3 direction cuts: q = 0.98 (inherited from the direction-cut study) of the own segment with the smallest pull x passing the scaled pull cuts, prompt muon tracks, signal samples.
  Per pT bin, region, station. Below 200 entries the pT bin, then all (FIXME coarse fallback, count printed)."""
import sys; from match import *; from collections import Counter
Q=.98; NMIN=200; GRID=[.70,.75,.80,.85,.90,.95,1.0]
X=BR+'trk_tp tp_pt tp_eta tp_vx tp_vy tp_trk io_ch_trk io_ch_id io_ch_x io_ch_y io_ch_xerr io_ch_yerr io_ch_dxdz io_ch_dydz io_ch_dxdzerr io_ch_dydzerr io_seg_ch io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed io_seg_tp io_seg_dxdz io_seg_dydz'.split()
def even(p): return uproot.open(p)['probe/t'].arrays(X,cut='evt%2==0')
D=[(l,even(p)) for l,p in files()]
# ---- 1 tables
Z=[]
for l,a in D:
    if l=='MinBias': continue
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_ch_id))); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int); id_=f(a.io_ch_id,np.int64); g=np.searchsorted(gid,id_); g[g>=len(gid)]=0; pt=f(a.trk_pt)[t]; k=(gid[g]==id_)&(pt>3)&(np.abs(f(a.io_ch_dxdz))<50)&(np.abs(f(a.io_ch_dydz))<50); g=g[k]; t=t[k]
    to=lambda x,y,z:np.einsum('nji,nj->ni',R[g],np.c_[x,y,z]); lx,ly=f(a.io_ch_dxdz)[k],f(a.io_ch_dydz)[k]
    v=to(f(a.io_ch_x)[k],f(a.io_ch_y)[k],np.zeros(k.sum()))+P[g]; w=to(lx,ly,np.ones(k.sum())); w*=np.sign((w*v).sum(1))[:,None]
    ph,eta,q,sh=f(a.trk_phi)[t],f(a.trk_eta)[t],f(a.trk_q)[t],np.sinh(f(a.trk_eta)[t])
    Z.append(np.c_[gt[g],np.abs(eta),q*wrap(np.arctan2(v[:,1],v[:,0])-ph),(v[:,2]-f(a.trk_dz)[t])/np.hypot(v[:,0],v[:,1])/sh-1,1/pt[k],f(a.io_ch_xerr)[k],f(a.io_ch_yerr)[k],
        q*wrap(np.arctan2(w[:,1],w[:,0])-ph),w[:,2]/np.hypot(w[:,0],w[:,1])/sh-1,f(a.io_ch_dxdzerr)[k],f(a.io_ch_dydzerr)[k],lx,ly,g,ph,q,sh])
Z=np.concatenate(Z); print('fit rows',len(Z)); e=np.minimum((Z[:,1]/.05).astype(int),NE-1)
PH=lambda u:np.c_[u,u**3,u**4,u**5]
def fit(z,cp,ct,b):
    u=z[:,4]; w=1/z[:,5 if cp==2 else 9]; keep=np.ones(len(z),bool); X=PH(u)
    for it in range(3):
        A=np.linalg.lstsq(X[keep]*w[keep,None],z[keep,cp]*w[keep],rcond=None)[0]; r=np.abs(z[:,cp]-X@A)*w; keep=r<5*1.48*np.median(r)+1e-12
    Bt=np.zeros(3); k=keep&np.isfinite(z[:,ct])&((np.abs(z[:,ct])<.5)|(b<2)); wy=np.abs(z[:,16])/z[:,6 if ct==3 else 10]
    if k.sum()>30:
        for it in range(3):
            Bt=np.linalg.lstsq(np.c_[u**2,u**3,u**4][k]*wy[k,None],z[k,ct]*wy[k],rcond=None)[0]; r=np.abs(z[:,ct]-np.c_[u**2,u**3,u**4]@Bt)*wy; k&=r<5*1.48*np.median(r[k])+1e-12
    else: print('FIXME no z fit, table',s,'eta bin',b,'rows',int(k.sum()))
    return A,Bt,keep
def errfit(u,e2,v):  # error^2 = propagation error^2 + (formula - propagation)^2
    c=np.linalg.lstsq(np.c_[np.ones(len(u)),u**2]/e2[:,None],(e2+v**2)/e2,rcond=None)[0]; return np.maximum(c,[np.percentile(e2,1),0])
T={k:np.zeros((NT,NE,n)) for k,n in (('A',4),('Bt',3),('S',4),('Ad',4),('Bd',3),('Sd',4))}; T['ok']=np.zeros((NT,NE),bool); clo={s:[] for s in range(NT)}
for s in range(NT):
    for b in range(NE):
        z=Z[(Z[:,0]==s)&(e==b)]
        if len(z)<30: continue
        T['ok'][s,b]=True; A,Bt,keep=fit(z,2,3,b); T['A'][s,b],T['Bt'][s,b]=A,Bt; y=z[keep]; u=y[:,4]
        rad=[430,512,618,718,0,0,0,0,0][s] or [0,0,0,0,700,828,935,1025,600][s]/np.sinh(max(.05*(b+.5),.5)); fx=(y[:,2]-PH(u)@A)*rad; ft=y[:,3]-np.c_[u**2,u**3,u**4]@Bt; fy=np.where(np.abs(ft)<.5,ft,0)*rad*(np.sinh(.05*(b+.5)) if s<4 else 1)
        T['S'][s,b]=np.r_[errfit(u,y[:,5]**2,fx),errfit(u,y[:,6]**2,fy)]
        A,Bt,keep=fit(z,7,8,b); T['Ad'][s,b],T['Bd'][s,b]=A,Bt; y=z[keep]; u=y[:,4]
        lx,ly=local_dir(y[:,13].astype(int),y[:,14]+y[:,15]*(PH(u)@A),y[:,16]*(1+np.c_[u**2,u**3,u**4]@Bt)); rx,ry=y[:,11]-lx,y[:,12]-ly
        T['Sd'][s,b]=np.r_[errfit(u,y[:,9]**2,rx),errfit(u,y[:,10]**2,ry)]; clo[s].append(np.c_[np.abs(rx)/y[:,9],np.abs(ry)/y[:,10],y[:,9],y[:,10]])
for s in range(NT): c=np.concatenate(clo[s]); print(['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4','ME1/1'][s],'direction |formula - release|/release error, 50 90 99%, x',np.percentile(c[:,0],[50,90,99]).round(2),'y',np.percentile(c[:,1],[50,90,99]).round(2),'median release error',np.median(c[:,2:],0).round(4))
# ---- 2 scale
N=Counter(); PP=[]
for l,a in D:
    p=pairs(a,T); PP.append(p)
    if l not in('BsToMuMu','MinBias'): continue
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_seg_dx))); c=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int)[c]; pt,eta=f(a.trk_pt),f(a.trk_eta); id_=f(a.io_ch_id,np.int64)[c]; g=np.searchsorted(gid,id_); g[g>=len(gid)]=0; s=gs[g]
    my=(s>3)|(f(a.io_seg_haszed,int)==1); cc=C[ptbin(pt[t]),region(eta[t]),s]; k=(gid[g]==id_)&(pt[t]>3)&(np.abs(f(a.io_seg_dx))<50)&(np.abs(f(a.io_seg_pullx))<cc[:,0])&(~my|(np.abs(f(a.io_seg_pully))<cc[:,1]))
    r=np.zeros(len(pt),int); np.bitwise_or.at(r,t[k],1<<s[k]); F={'release':nst(r)>=2}
    for x in GRID: F[x]=nst(mask(p,passes(p,x)))>=2
    pev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.tp_pt))); sel=(f(a.tp_pt)>3)&(np.abs(f(a.tp_eta))<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); mt=f(a.tp_trk,int); mi=(off(a.trk_pt)[pev]+mt)[sel&(mt>=0)]
    N[l,'events']+=len(a); N[l,'muons']+=int(sel.sum())
    for x,v in F.items(): N[l,x]+=int(v[mi].sum() if l=='BsToMuMu' else v.sum())
print('EVEN events, pull cuts only. MinBias events',N['MinBias','events'],'BsToMuMu muons',N['BsToMuMu','muons'])
for x in ['release']+GRID: print('  ',x,'muons found',N['BsToMuMu',x],'MinBias candidates',N['MinBias',x])
SC=min(GRID,key=lambda x:abs(N['MinBias',x]-N['MinBias','release'])); SC=float(sys.argv[1]) if len(sys.argv)>1 else SC; TAG='-scale%g'%SC if len(sys.argv)>1 else ''; print('scale chosen',SC)
# ---- 3 direction cuts
E=[]; lost=Counter()
for (l,a),p in zip(D,PP):
    if l=='MinBias': continue
    to=off(a.trk_pt); ttp=f(a.trk_tp,int); tpt=f(a.tp_pt); sel=(tpt>3)&(np.abs(f(a.tp_eta))<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); pr=np.zeros(p['nt'],bool); k=ttp>=0; pr[k]=sel[off(a.tp_pt)[p['tev'][k]]+ttp[k]]
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_seg_dx))); c=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); t=to[ev]+f(a.io_ch_trk,int)[c]; k=pr[t]&(f(a.io_seg_tp,int)==ttp[t]); sid=f(a.io_ch_id,np.int64)[c]
    own=set(zip(t[k],sid[k],f(a.io_seg_dxdz,np.float32)[k],f(a.io_seg_dydz,np.float32)[k])); ms=(f(a.ms_dxdz,np.float32),f(a.ms_dydz,np.float32))  # the same segment has the same direction
    ix=np.where(passes(p,SC)&pr[p['t']])[0]; o=np.array([(p['t'][i],p['id'][i],ms[0][p['m'][i]],ms[1][p['m'][i]]) in own for i in ix],bool); lost['muon segments passing pull cuts']+=len(ix); lost['of them own']+=int(o.sum()); ix=ix[o]
    ix=ix[np.lexsort((p['px'][ix],p['s'][ix],p['t'][ix]))]; _,u=np.unique(p['t'][ix]*8+p['s'][ix],return_index=True); ix=ix[u]; E.append(np.c_[p['cb'][ix],p['cr'][ix],p['s'][ix],p['ax'][ix],p['ay'][ix],p['my'][ix]])
E=np.concatenate(E); W=np.full((5,3,8,2),1e9); fb=Counter(); print(dict(lost),'segments used',len(E))
for b in range(5):
    for r in range(3):
        for s in range(8):
            for v in (0,1):
                z=E[(E[:,2]==s)&((v==0)|(E[:,5]==1))]
                for lev,h in enumerate([z[(z[:,0]==b)&(z[:,1]==r)],z[z[:,0]==b],z]):
                    if len(h)>=NMIN: break
                fb[lev if len(h)>=NMIN else 'few']+=1
                if len(h): W[b,r,s,v]=np.quantile(h[:,3+v],Q)
print('threshold source (0 own cell, 1 pT bin, 2 all)',dict(fb)); print('direction cut x, median over cells',np.median(W[W[...,0]<1e8][:,0]).round(2))
np.savez(OUT+'tables'+TAG+'.npz',scale=SC,D=W,**T)
# ---- text file for the CMSSW module
with open(OUT+'tables'+TAG+'.txt','w') as o:
    print(len(G),file=o)
    for i,g in enumerate(G): print(g['id'],gs[i],gt[i],*['%.9g'%g[k] for k in 'px py pz xx xy xz yx yy yz zx zy zz hwbot hwtop hlen'.split()],file=o)
    for s in range(NT):
        for b in range(NE): print(int(T['ok'][s,b]),*['%.8g'%x for x in np.r_[tuple(T[k][s,b] for k in('A','Bt','S','Ad','Bd','Sd'))]],file=o)
    for x in np.concatenate([np.where(C<1e8,SC*C,1e9),W],-1).reshape(-1,4): print(*['%.8g'%v for v in x],file=o)
print('END ok')
