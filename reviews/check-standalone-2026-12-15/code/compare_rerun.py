"""compare my rerun of the builder on a sublist with the stored candidates, and my refit with the stored constants"""
import numpy as np, sys
B='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/'
a=np.load('/ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz'); b=np.load('/ceph/users/yagil/muhlt/check-standalone/rerun-sub.npz')
idx=[int(x)-1 for x in open('out/sub-idx.txt').read().replace(':',' ').split()[0::3]]
print('file rows',idx)
Fa,Fb=a['files'],b['files']; na=Fa[:,1]+Fa[:,2]; oa=np.r_[0,np.cumsum(na)]; nb=Fb[:,1]+Fb[:,2]; ob=np.r_[0,np.cumsum(nb)]
print('stored: files',len(Fa),'events',na.sum(),'cands',a['cand'].shape,'mu',a['mu'].shape)
print('files rows identical:',np.array_equal(Fa[idx],Fb))
for key in ('cand','mu'):
    A,Bm=a[key],b[key]; sel=[]
    for n,i in enumerate(idx):
        h=(A[:,0]>=oa[i])&(A[:,0]<oa[i+1]); x=A[h].copy(); x[:,0]+=ob[n]-oa[i]; sel.append(x)
    X=np.concatenate(sel); print(key,'stored rows',X.shape,'mine',Bm.shape,'identical',X.shape==Bm.shape and np.array_equal(X,Bm,equal_nan=True))
    if X.shape==Bm.shape: print('  max abs diff',np.nanmax(np.abs(X-Bm)))
c=np.load(B+'out/constants.npz'); d=np.load('/ceph/users/yagil/muhlt/check-standalone/refit-constants.npz')
for k in c.files: print('const',k,c[k].shape,'identical',np.array_equal(c[k],d[k],equal_nan=True))
