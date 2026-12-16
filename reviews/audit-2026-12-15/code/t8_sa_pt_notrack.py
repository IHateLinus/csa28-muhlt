# Audit test 8: sa_pt.py with NO inner-track information: segments without a z view get y = 0 (chamber centre) and dy/dz = 0
"""Light standalone muon, step 1 (15 Dec 2026). NOT CHECKED. Can two segments alone give pT with a formula?
Segments of prompt muons (truth linked, own hits). Global position and direction from the chamber planes. For a pair of stations:
b1, b2 = phi(direction) - phi(position), dphi = phi2 - phi1. q/pT = linear in (b1, b2, dphi) per station pair and |eta| bin 0.1 (signal events even),
tested on odd. Truth pT is tp_pt. Pair used = the first available in ORDER. usage: sa_pt.py <list: label path>"""
import sys,os,csv,uproot,numpy as np,awkward as ak
H='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone/code'; G=np.genfromtxt(H+'/../../2026-12-15-light-match/out/chambers.csv',delimiter=',',names=True,dtype=None,encoding=None); G=G[np.argsort(G['id'])]; gid=G['id'].astype(np.int64)
P=np.c_[G['px'],G['py'],G['pz']]; R=np.stack([np.c_[G['xx'],G['xy'],G['xz']],np.c_[G['yx'],G['yy'],G['yz']],np.c_[G['zx'],G['zy'],G['zz']]],1); gs=((G['det']-1)*4+G['st']-1).astype(int); gs=np.where((gs==4)&((G['ring']==1)|(G['ring']==4)),8,gs)
N=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4','ME11']; ORDER=[(8,5),(4,5),(8,6),(4,6),(0,1),(0,2),(0,3),(1,2),(0,4),(0,5),(1,4),(1,3),(8,7),(4,7),(2,3),(5,6),(5,7),(6,7)]
f=lambda x,t=float:ak.to_numpy(ak.flatten(x)).astype(t); off=lambda x:np.concatenate([[0],np.cumsum(ak.to_numpy(ak.num(x)))[:-1]]); wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
BR='evt trk_pt tp_pt tp_eta tp_q tp_vx tp_vy io_ch_id io_ch_x io_ch_y io_ch_dxdz io_ch_dydz io_seg_ch io_seg_dx io_seg_dy io_seg_dxdz io_seg_dydz io_seg_tp io_seg_hasphi io_seg_haszed io_seg_nhit'.split()
U=[];n=0;M=[]
for l in open(sys.argv[1]):
    lab,p=l.split()[:2]
    if lab=='MinBias': continue
    a=uproot.open(p)['probe/t'].arrays(BR); ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_seg_dx))); c=off(a.io_ch_id)[ev]+f(a.io_seg_ch,int); i=f(a.io_ch_id,np.int64)[c]; g=np.searchsorted(gid,i); g[g>=len(gid)]=0; tp=f(a.io_seg_tp,int); po=off(a.tp_pt)
    pt=f(a.tp_pt); sel=(pt>2)&(np.abs(f(a.tp_eta))<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); pev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.tp_pt)))
    k=(gid[g]==i)&(tp>=0)&(f(a.io_seg_hasphi,int)==1); k[k]&=sel[po[ev[k]]+tp[k]]; j=po[ev]+tp
    lo=np.c_[f(a.io_ch_x)[c]+f(a.io_seg_dx),f(a.io_ch_y)[c]+f(a.io_seg_dy),np.zeros(len(c))]; zed=(gs[g]>3)|(f(a.io_seg_haszed,int)==1); lo[~zed,1]=0.0
    d=np.c_[f(a.io_seg_dxdz),np.where(zed,f(a.io_seg_dydz),0.0),np.ones(len(c))]
    lo,d,g_,j_=lo[k],d[k],g[k],j[k]; X=np.einsum('nji,nj->ni',R[g_],lo)+P[g_]; V=np.einsum('nji,nj->ni',R[g_],d); V*=np.sign((V*X).sum(1))[:,None]
    s=gs[g_]; ph=np.arctan2(X[:,1],X[:,0]); be=wrap(np.arctan2(V[:,1],V[:,0])-ph); et=np.arcsinh(X[:,2]/np.hypot(X[:,0],X[:,1]))
    key=n+j_; o=np.lexsort((-f(a.io_seg_nhit)[k],s,key)); _,u=np.unique(key[o]*9+s[o],return_index=True); o=o[u]   # most hits per station
    T=np.full((len(pt),9,3),np.nan); T[j_[o],s[o]]=np.c_[ph,be,et][o]; U.append(T[sel]); M.append(np.c_[pt,f(a.tp_q),f(a.tp_eta),ak.to_numpy(a.evt)[pev]%2,np.full(len(pt),['BsToMuMu','Upsilon1S','EtaBToJpsiJpsi','ZMM','WToMuNu','ZpToMM_m6000','SingleMuPt1000'].index(lab))][sel]); n+=len(pt)
U=np.concatenate(U); M=np.concatenate(M); pt=M[:,0]; kap=M[:,1]/pt; odd=M[:,3]==1; print('muons',len(M),'with >=2 stations',(np.isfinite(U[:,:,0]).sum(1)>=2).sum())
pred=np.full(len(M),np.nan); used=np.full(len(M),-1)
for ip,(a,b) in enumerate(ORDER):
    k=np.isfinite(U[:,a,0])&np.isfinite(U[:,b,0]); e=(np.abs(U[:,a,2])/.1).astype(int,copy=False) if 0 else np.where(k,np.nan_to_num(np.abs(U[:,a,2]))/.1,0).astype(int)
    F=np.c_[U[:,a,1],U[:,b,1],wrap(U[:,b,0]-U[:,a,0])]
    for q in np.unique(e[k]):
        z=k&(e==q); tr=z&~odd&(pt>3)
        if tr.sum()<60: continue
        w=1/np.maximum(np.abs(kap[tr]),.02); A=F[tr]; c=np.linalg.lstsq(A*w[:,None],kap[tr]*w,rcond=None)[0]
        for _ in range(2):
            r=(kap[tr]-A@c)*w; h=np.abs(r)<4*1.48*np.median(np.abs(r)); c=np.linalg.lstsq((A*w[:,None])[h],(kap[tr]*w)[h],rcond=None)[0]
        t=z&(used<0); pred[t]=F[t]@c; used[t]=ip
rows=[]
for rn,lo,hi in (('barrel',0,.83),('overlap',.83,1.24),('endcap',1.24,2.4)):
    for pl,ph_ in ((3,4),(4,5),(5,10),(10,30),(30,60),(60,1e4)):
        s=odd&(pt>=pl)&(pt<ph_)&(np.abs(M[:,2])>=lo)&(np.abs(M[:,2])<hi); h=s&(used>=0); r=pred[h]/kap[h]-1
        if h.sum()<20: continue
        q=np.percentile(r,[16,50,84]); rows.append([rn,pl,int(ph_),int(s.sum()),int(h.sum()),round(h.sum()/s.sum(),3),round(q[1],3),round((q[2]-q[0])/2,3),round(float((pred[h]*kap[h]>0).mean()),3)])
print('region ptlo pthi muons with_pair fraction bias sigma(1/pt) right_charge'); [print(*r) for r in rows]
w=csv.writer(open(sys.argv[2],'w')); w.writerow('region,ptlo,pthi,muons,with_pair,fraction,bias,sigma_rel_1overpt,right_charge'.split(',')); w.writerows(rows)
