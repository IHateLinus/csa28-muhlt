"""Which simple form describes phi of the crossing? EVEN events, tracks above 3 GeV of the 7 signal samples, against the stored release crossing (io_ch_*). NOT CHECKED. usage: phifit.py
Found by the blind check of 16 Dec: our crossing in MB1 and MB2 is off along the bend by 3 to 5 cm, with opposite sign for the two charges.
bend = q (phi_crossing - phi_track), fitted in u = 1/pT per table and |eta| bin. Printed: miss along the bend in cm (median, 16-84 half width) per pT bin."""
import sys; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *
def rows(par):
    Z=[]
    for l,p in files():
        if l=='MinBias': continue
        a=uproot.open(p)['probe/t'].arrays('trk_pt trk_eta trk_phi trk_q io_ch_trk io_ch_id io_ch_x io_ch_y io_ch_xerr io_ch_dxdz io_ch_dydz'.split(),cut=f'evt%2=={par}'); ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_ch_id))); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int); i=f(a.io_ch_id,np.int64); g=np.minimum(np.searchsorted(gid,i),len(gid)-1)
        k=(gid[g]==i)&(f(a.trk_pt)[t]>3)&(np.abs(f(a.io_ch_dxdz))<50)&(np.abs(f(a.io_ch_dydz))<50); g,t=g[k],t[k]
        v=np.einsum('nji,nj->ni',R[g],np.c_[f(a.io_ch_x)[k],f(a.io_ch_y)[k],np.zeros(len(g))])+P[g]; r=np.hypot(v[:,0],v[:,1]); Z.append(np.c_[gt[g],np.abs(f(a.trk_eta)[t]),f(a.trk_pt)[t],f(a.trk_q)[t]*wrap(np.arctan2(v[:,1],v[:,0])-f(a.trk_phi)[t]),r,f(a.io_ch_xerr)[k]])
    return np.concatenate(Z)
pw=lambda *n:(lambda u:np.stack([u**i for i in n],1))
F={'today':(None,0),'1 2 3, weight 1/error':(pw(1,2,3),1),'1 3 4':(pw(1,3,4),1),'1 3 5':(pw(1,3,5),1),'1 4 5':(pw(1,4,5),1),'1 3 4 5':(pw(1,3,4,5),1),'1 2 3 4':(pw(1,2,3,4),1),'1 2 3 4 5':(pw(1,2,3,4,5),1)}
if __name__=='__main__':
    Z=rows(0); z_=np.load('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.npz'); s=Z[:,0].astype(int); b=np.minimum((Z[:,1]/.05).astype(int),NE-1); u=1/Z[:,2]; pred={n:np.zeros(len(Z)) for n in F}; pred['today']=(z_['A'][s,b]*np.stack([u,u**2,u**3],1)).sum(1)
    for q in range(NT):
        for e in range(NE):
            h=np.where((s==q)&(b==e))[0]
            if len(h)<30: continue
            for n,(fn,_) in F.items():
                if fn is None: continue
                X=fn(u[h]); w=Z[h,4]/Z[h,5]; keep=np.ones(len(h),bool)
                for it in range(3):
                    c=np.linalg.lstsq(X[keep]*w[keep,None],Z[h,3][keep]*w[keep],rcond=None)[0]; r=np.abs(Z[h,3]-X@c)*w; keep=r<5*1.48*np.median(r)+1e-12
                pred[n][h]=X@c
    SN=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4','ME1/1']; print('rows',len(Z),'terms are powers of 1/pT'); print('station pT n | release x error |',' | '.join(F))
    for q in range(NT):
        for lo,hi in((3,4),(4,5),(5,10),(10,20),(20,1e9)):
            h=(s==q)&(Z[:,2]>=lo)&(Z[:,2]<hi)
            if h.sum()<30: continue
            o=[]
            for n in F: x=np.percentile((pred[n][h]-Z[h,3])*Z[h,4],[16,50,84]); o.append('%5.1f %4.1f'%(x[1],(x[2]-x[0])/2))
            print('%-5s %2g-%-3g %6d | %4.1f | %s'%(SN[q],lo,hi if hi<1e8 else 0,h.sum(),np.median(Z[h,5]),' | '.join(o)))
    print('END ok')
