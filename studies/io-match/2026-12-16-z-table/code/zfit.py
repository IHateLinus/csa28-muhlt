"""Which simple form describes z of the crossing? EVEN events, tracks above 3 GeV of the 7 signal samples, against the stored release crossing (io_ch_*). NOT CHECKED. usage: zfit.py <npy>
ratio = (z - dz)/(r sinh eta) - 1. Variants of the fit in u = 1/pT, per table and |eta| bin of 0.05. Weight = 1/(release y error). Printed: miss in local y (cm), median and 16-84 half width, per pT bin."""
import sys; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *
def rows(par):
    Z=[]
    for l,p in files():
        if l=='MinBias': continue
        a=uproot.open(p)['probe/t'].arrays('trk_pt trk_eta trk_dz io_ch_trk io_ch_id io_ch_x io_ch_y io_ch_yerr io_ch_dxdz io_ch_dydz'.split(),cut=f'evt%2=={par}'); ev=np.repeat(np.arange(len(a)),ak.to_numpy(ak.num(a.io_ch_id))); t=off(a.trk_pt)[ev]+f(a.io_ch_trk,int); i=f(a.io_ch_id,np.int64); g=np.minimum(np.searchsorted(gid,i),len(gid)-1)
        k=(gid[g]==i)&(f(a.trk_pt)[t]>3)&(np.abs(f(a.io_ch_dxdz))<50)&(np.abs(f(a.io_ch_dydz))<50); g,t=g[k],t[k]
        v=np.einsum('nji,nj->ni',R[g],np.c_[f(a.io_ch_x)[k],f(a.io_ch_y)[k],np.zeros(len(g))])+P[g]; sh=np.sinh(f(a.trk_eta)[t]); r=np.hypot(v[:,0],v[:,1]); Z.append(np.c_[gt[g],np.abs(f(a.trk_eta)[t]),f(a.trk_pt)[t],(v[:,2]-f(a.trk_dz)[t])/r/sh-1,np.where(gt[g]<4,r*np.abs(sh),r),f(a.io_ch_yerr)[k]])
    return np.concatenate(Z)
F={'today':None,'b0 u2 u3 w':lambda u:np.c_[np.ones(len(u)),u**2,u**3],'u2 u3 w':lambda u:np.c_[u**2,u**3],'u u2 u3 w':lambda u:np.c_[u,u**2,u**3],'u2 u3 u4 w':lambda u:np.c_[u**2,u**3,u**4]}
if __name__=='__main__':
    Z=rows(0); np.save(sys.argv[1],Z); T=load_tables(); s=Z[:,0].astype(int); b=np.minimum((Z[:,1]/.05).astype(int),NE-1); u=1/Z[:,2]; pred={n:np.zeros(len(Z)) for n in F}; B_=T['Bt'][s,b]; pred['today']=B_[:,0]+B_[:,1]*u**2+B_[:,2]*u**3
    for q in range(NT):
        for e in range(NE):
            h=np.where((s==q)&(b==e)&(np.abs(Z[:,3])<.5))[0]; al=(s==q)&(b==e)
            if len(h)<30: continue
            for n,fn in F.items():
                if fn is None: continue
                X=fn(u[h]); w=1/Z[h,5]; keep=np.ones(len(h),bool)
                for it in range(3):
                    c=np.linalg.lstsq(X[keep]*w[keep,None],Z[h,3][keep]*w[keep],rcond=None)[0]; r=np.abs(Z[h,3]-X@c)*w; keep=r<5*1.48*np.median(r)+1e-12
                pred[n][al]=fn(u[al])@c
    print('rows',len(Z)); SN=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4','ME1/1']; print('station pT n | release y error |',' | '.join(F))
    for q in range(NT):
        for lo,hi in((3,4),(4,5),(5,10),(10,20),(20,1e9)):
            h=(s==q)&(Z[:,2]>=lo)&(Z[:,2]<hi)
            if h.sum()<30: continue
            o=[]
            for n in F: x=np.percentile((pred[n][h]-Z[h,3])*Z[h,4],[16,50,84]); o.append('%6.1f %5.1f'%(x[1],(x[2]-x[0])/2))
            print('%-5s %2g-%-5g %6d | %5.1f | %s'%(SN[q],lo,hi if hi<1e8 else 0,h.sum(),np.median(Z[h,5]),' | '.join(o)))
    print('END ok')
