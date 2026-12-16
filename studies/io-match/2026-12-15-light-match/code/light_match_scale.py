"""Light track-to-segment matching, prototype (15 Dec 2026). NOT CHECKED.
Question it settles: can a formula replace the stepping propagation (50 ms) and find the same muons with the same MinBias candidates?
Track at the beam line (pt, eta, phi, q, dz) -> direction at a station: phi + q*(a1 u + a2 u^2 + a3 u^3), tan(lambda)*(1 + b0 + b1 u^2 + b2 u^3), u = 1/pt.
a, b and the position errors sx^2, sy^2 = c0 + c1 u^2 are tables per station and |eta| bin of 0.05, fitted to the full propagation stored in
the ntuple, EVEN BsToMuMu events, tracks > 3 GeV. The straight line from (0, 0, dz) along that direction is cut with the plane of the chamber of each segment.
Errors include the spread of the formula around the full propagation, floor at the 1% smallest propagation error. ME1/1 has its own table.
Cuts: the checked pull cuts f = 0.99, unchanged, >= 2 DT/CSC stations. Counted on ODD events. Compared with the full propagation on the same events.
usage: light_match.py <outdir> <list: label path>"""
import sys,csv,os as _o; SC=float(_o.environ["CUTSCALE"])
import csv,uproot,numpy as np,awkward as ak,os,time
from collections import Counter
out=sys.argv[1]; os.makedirs(out,exist_ok=True); H=os.path.dirname(os.path.abspath(__file__)); EDGE=5.0
G=np.genfromtxt(H+'/../out/chambers.csv',delimiter=',',names=True,dtype=None,encoding=None); o=np.argsort(G['id']); G=G[o]; gid=G['id'].astype(np.int64)
P=np.c_[G['px'],G['py'],G['pz']]; R=np.stack([np.c_[G['xx'],G['xy'],G['xz']],np.c_[G['yx'],G['yy'],G['yz']],np.c_[G['zx'],G['zy'],G['zz']]],1); gs=((G['det']-1)*4+G['st']-1).astype(int); gt=np.where((gs==4)&((G['ring']==1)|(G['ring']==4)),8,gs)  # ME1/1 has its own table, it is closer
B=['3-4','4-5','5-10','10-200']; RG=['barrel','overlap','endcap']; C=np.zeros((5,3,8,2))
for r in csv.DictReader(open('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv')): C[B.index(r['ptbin']) if r['ptbin'] in B else 4,RG.index(r['region']),(int(r['det'])-1)*4+int(r['st'])-1]=[float(r['Cs']),float(r['Ct'])]
NE=52; f=lambda x,t=float:ak.to_numpy(ak.flatten(x)).astype(t); off=lambda x:np.concatenate([[0],np.cumsum(ak.to_numpy(ak.num(x)))[:-1]])
BR='evt trk_pt trk_eta trk_phi trk_q trk_dz trk_tp tp_pt tp_eta tp_vx tp_vy tp_trk io_ch_trk io_ch_id io_ch_x io_ch_y io_ch_xerr io_ch_yerr io_ch_edgex io_ch_edgey io_seg_ch io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed ms_id ms_x ms_y ms_xerr ms_yerr ms_haszed ms_hasphi'.split()
L=[l.split() for l in open(sys.argv[2]) if l.strip()]; D=[(l,uproot.open(p)['probe/t'].arrays(BR)) for l,p in L]
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
# ---- fit
X=[];ed=[]
for l,a in D:
    if l!='BsToMuMu': continue
    ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_ch_id))); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int); id_=f(a.io_ch_id,np.int64); g=np.searchsorted(gid,id_); g[g>=len(gid)]=0; pt=f(a.trk_pt)[t]
    k=(gid[g]==id_)&(pt>3)&(ak.to_numpy(a.evt)[ev]%2==0); g=g[k]; t=t[k]
    ed.append(np.c_[f(a.io_ch_edgex)[k],f(a.io_ch_edgey)[k]])
    v=np.einsum('nji,nj->ni',R[g],np.c_[f(a.io_ch_x)[k],f(a.io_ch_y)[k],np.zeros(k.sum())])+P[g]
    X.append(np.c_[gt[g],np.abs(f(a.trk_eta)[t]),f(a.trk_q)[t]*wrap(np.arctan2(v[:,1],v[:,0])-f(a.trk_phi)[t]),(v[:,2]-f(a.trk_dz)[t])/np.hypot(v[:,0],v[:,1])/np.sinh(f(a.trk_eta)[t])-1,1/pt[k],f(a.io_ch_xerr)[k],f(a.io_ch_yerr)[k]])
X=np.concatenate(X); ed=np.concatenate(ed); print('fit rows',len(X),'edge x,y max',ed.max(0).round(2))
A=np.full((9,NE,3),np.nan); Bt=np.zeros((9,NE,3)); S=np.full((9,NE,4),np.nan); e=np.minimum((X[:,1]/.05).astype(int),NE-1)
for s in range(9):
    for b in range(NE):
        z=X[(X[:,0]==s)&(e==b)]
        if len(z)<30: continue
        u=z[:,4]; w=1/np.maximum(u,.02)
        for it in range(2):
            A[s,b]=np.linalg.lstsq(np.c_[u,u**2,u**3]*w[:,None],z[:,2]*w,rcond=None)[0]; r=(z[:,2]-np.c_[u,u**2,u**3]@A[s,b])*w; kk=np.abs(r)<5*np.median(np.abs(r))*1.48+1e-9; z,u,w=z[kk],u[kk],w[kk]
        kk=np.isfinite(z[:,3])&(np.abs(z[:,3])<.5) if b>1 else np.zeros(len(z),bool)
        if kk.sum()>30: Bt[s,b]=np.linalg.lstsq(np.c_[np.ones(kk.sum()),u[kk]**2,u[kk]**3],z[kk,3],rcond=None)[0]
        q=np.c_[np.ones(len(u)),u**2]
        # error^2 = propagation error^2 + (formula - propagation)^2, so the formula pays for its own imprecision
        rad=[430,512,618,718,0,0,0,0,0][s] or [0,0,0,0,700,828,935,1025,600][s]/np.sinh(max(.05*(b+.5),.5)); lo=rad*np.hypot(1,np.sinh(.05*(b+.5)) if s<4 else 0)
        fx=(z[:,2]-np.c_[u,u**2,u**3]@A[s,b])*rad; ft=z[:,3]-np.c_[np.ones(len(u)),u**2,u**3]@Bt[s,b]; fy=np.where(np.abs(ft)<.5,ft,0)*rad*(np.sinh(.05*(b+.5)) if s<4 else 1)
        for j,v in ((0,fx),(1,fy)):
            e2=z[:,5+j]**2; c=np.linalg.lstsq(q/e2[:,None],(e2+v**2)/e2,rcond=None)[0]; S[s,b,2*j:2*j+2]=np.maximum(c,[np.percentile(e2,1),0])
np.savez(out+'/tables.npz',A=A,Bt=Bt,S=S)
# ---- use
def station_count(t,s,n): return np.bincount(np.unique(t*8+s)//8,minlength=n)
tot=Counter(); res=[]; tm=0
for l,a in D:
    n=len(a); pt,eta,phi,q,dz=[f(a['trk_'+x]) for x in('pt','eta','phi','q','dz')]; nt=len(pt); to=off(a.trk_pt); evt=ak.to_numpy(a.evt); cb=np.select([pt<4,pt<5,pt<10,pt<200],[0,1,2,3],4); ae=np.abs(eta); cr=np.select([ae<.83,ae<1.24],[0,1],2)
    # full propagation
    ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.io_seg_dx))); cc=off(a.io_ch_trk)[ev]+f(a.io_seg_ch,int); t=to[ev]+f(a.io_ch_trk,int)[cc]; g=np.searchsorted(gid,f(a.io_ch_id,np.int64)[cc]); g[g>=len(gid)]=0; k=(gid[g]==f(a.io_ch_id,np.int64)[cc])&(pt[t]>3); s=gs[g]; my=(s>3)|(f(a.io_seg_haszed,int)==1); px=np.abs(f(a.io_seg_pullx)); py=np.abs(f(a.io_seg_pully)); c=C[cb[t],cr[t],s]
    k&=(np.abs(f(a.io_seg_dx))<50)&(px<c[:,0])&(~my|(py<c[:,1])); FF=station_count(t[k],s[k],nt)>=2
    # light: all pairs of tracks > 3 and segments of the same event
    T0=time.process_time()
    tev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.trk_pt))); ti=np.where(pt>3)[0]; mo=off(a.ms_id); mn=ak.to_numpy(ak.num(a.ms_id)); rep=mn[tev[ti]]; tt=np.repeat(ti,rep); m=np.repeat(mo[tev[ti]],rep)+np.arange(rep.sum())-np.repeat(np.cumsum(rep)-rep,rep)
    g=np.searchsorted(gid,f(a.ms_id,np.int64))[m]; s=gs[g]; b=np.minimum((ae[tt]/.05).astype(int),NE-1); u=1/pt[tt]; tb=gt[g]; aa=A[tb,b]; ok=np.isfinite(aa[:,0])&(f(a.ms_hasphi,int)[m]==1); tt,m,g,s,b,u,aa,tb=[x[ok] for x in(tt,m,g,s,b,u,aa,tb)]
    ph=phi[tt]+q[tt]*(u*(aa[:,0]+u*(aa[:,1]+u*aa[:,2]))); bb=Bt[tb,b]; tl=np.sinh(eta[tt])*(1+bb[:,0]+u*u*(bb[:,1]+u*bb[:,2])); d=np.c_[np.cos(ph),np.sin(ph),tl]; w=P[g].copy(); w[:,2]-=dz[tt]
    nz=R[g,2]; lam=(nz*w).sum(1)/(nz*d).sum(1); v=d*lam[:,None]-w; x=(R[g,0]*v).sum(1); y=(R[g,1]*v).sum(1)
    hl=G['hlen'][g]; hw=G['hwbot'][g]+(G['hwtop'][g]-G['hwbot'][g])*np.clip((y+hl)/(2*hl),0,1); my=(s>3)|(f(a.ms_haszed,int)[m]==1); sx2=S[tb,b,0]+S[tb,b,1]*u*u; sy2=S[tb,b,2]+S[tb,b,3]*u*u; c=SC*C[cb[tt],cr[tt],s]; dx=f(a.ms_x)[m]-x; dy=f(a.ms_y)[m]-y
    k=(lam>0)&(np.abs(x)<hw+EDGE)&(np.abs(y)<hl+EDGE)&(np.abs(dx)<50)&(dx**2<c[:,0]**2*(sx2+f(a.ms_xerr)[m]**2))&(~my|(dy**2<c[:,1]**2*(sy2+f(a.ms_yerr)[m]**2)))
    FL=station_count(tt[k],s[k],nt)>=2; tm+=time.process_time()-T0; tot['pairs']+=len(tt); tot['ev']+=n
    odd=evt[tev]%2==1; pev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.tp_pt))); sel=(f(a.tp_pt)>3)&(np.abs(f(a.tp_eta))<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1)&(evt[pev]%2==1); mt=f(a.tp_trk,int); mi=np.where(mt>=0,to[pev]+mt,-1)[sel]; h=mi>=0
    if l=='BsToMuMu':
        tot['mu']+=len(mi); F1,F2=FF[mi[h]],FL[mi[h]]; tot['mu_full']+=F1.sum(); tot['mu_light']+=F2.sum(); tot['mu_both']+=(F1&F2).sum()
        for x_ in np.where(F1!=F2)[0]: tot[('lost ' if F1[x_] else 'gained ')+RG[cr[mi[h]][x_]]+' '+(B+['>200'])[cb[mi[h]][x_]]]+=1
        for r in range(3):
            j=cr[mi[h]]==r; tot['full '+RG[r]]+=F1[j].sum(); tot['light '+RG[r]]+=F2[j].sum()
    if l=='MinBias': tot['mb_ev']+=int((evt%2==1).sum()); tot['mb_full']+=(FF&odd).sum(); tot['mb_light']+=(FL&odd).sum(); tot['mb_both']+=(FF&FL&odd).sum()
for k,v in tot.items(): print(k,int(v))
vv=S[X[:,0].astype(int),e]; uu=X[:,4]
for s in range(9):
    k=X[:,0]==s; print('table',s,'error formula/full x, 10 50 90%:',np.nanpercentile(np.sqrt(vv[k,0]+vv[k,1]*uu[k]**2)/X[k,5],[10,50,90]).round(2))
print('pairs per event %.0f'%(tot['pairs']/tot['ev']),' numpy time per event %.3f ms'%(1e3*tm/tot['ev']))
# closeness of the formula to the full propagation, odd-free sample: the fit rows themselves
sx=X[:,0].astype(int); u=X[:,4]; dphi=X[:,2]-(u*(A[sx,e,0]+u*(A[sx,e,1]+u*A[sx,e,2]))); rr=np.where(sx<4,np.array([430,512,618,718,0,0,0,0,0.])[sx],np.array([0,0,0,0,700,828,935,1025.,600.])[sx]/np.sinh(np.maximum(X[:,1],.5)))
for s in range(9):
    k=(sx==s)&np.isfinite(dphi); print(['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4','ME1/1'][s],'|formula - full|/error, 50 90 99%:',np.percentile(np.abs(dphi[k]*rr[k]/X[k,5]),[50,90,99]).round(2))
w=csv.writer(open(out+'/totals.csv','w')); w.writerow(['quantity','value']); w.writerows([[k,int(v)] for k,v in tot.items()]); print('END ok')
