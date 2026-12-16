"""Extra checks after the comparison: variant without the direction cut, fakes beyond |eta| 2.4, event bootstrap of the paired difference."""
import glob,numpy as np
D='/ceph/users/yagil/muhlt/check-two-paths/perfile-nodir/'; O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-two-paths-2026-12-15/out/'
for lab in('BsToMuMu','MinBias'):
    fs=glob.glob(D+lab+'_*.npz'); mu=np.vstack([np.load(f)['mu'] for f in fs]); ob=np.vstack([np.load(f)['ob'] for f in fs])
    print(lab,'files',len(fs),'no direction cut: true muons',len(mu),'found B1',int(mu[:,5].sum()),'B2',int(mu[:,6].sum()),'| B1 fakes',int(((ob[:,1]==1)&(ob[:,5]==0)).sum()),'real',int(((ob[:,1]==1)&(ob[:,5]==1)).sum()),'B2 fakes',int(((ob[:,1]==2)&(ob[:,5]==0)).sum()))
o=np.loadtxt(O+'my_objects_MinBias.csv',delimiter=',',skiprows=1)
k=(o[:,2]==1)&(o[:,6]==0)&(np.abs(o[:,4])>=2.4); print('B1 fakes beyond |eta| 2.4:',k.sum(),'pt',np.sort(o[k,3]).round(1),'max |eta| of B1 objects',np.abs(o[o[:,2]==1,4]).max().round(2),'A',np.abs(o[o[:,2]==0,4]).max().round(2))
m=np.loadtxt(O+'my_muons_BsToMuMu.csv',delimiter=',',skiprows=1)
rng=np.random.default_rng(1); key=(m[:,0]*10**7+m[:,1]).astype(np.int64); u,inv=np.unique(key,return_inverse=True)
for nm,k in(('all',np.ones(len(m),bool)),('barrel',np.abs(m[:,3])<0.83),('overlap',(np.abs(m[:,3])>=0.83)&(np.abs(m[:,3])<1.24)),('endcap',np.abs(m[:,3])>=1.24)):
    d=np.bincount(inv,(m[:,5]-m[:,7])*k,minlength=len(u)); b=[d[rng.integers(0,len(d),len(d))].sum() for _ in range(2000)]; print('BsToMuMu A-B2 found',nm,int(d.sum()),'event bootstrap sd',np.std(b).round(1))
fo=o[(o[:,6]==0)]; a=(fo[:,2]==0).sum(); b2=(fo[:,2]==2).sum(); print('fake ratio B2/A',round(b2/a,3),'+-',round(b2/a*np.sqrt(1/a+1/b2),3),'(independent Poisson, an upper bound of the error for the same events)')
