import numpy as np
B='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/'
c=np.load(B+'out/constants.npz'); d=np.load('/ceph/users/yagil/muhlt/check-standalone/refit-evenonly.npz')
for k in c.files:
    x,y=c[k].astype(float),d[k].astype(float); nn=np.isfinite(x)!=np.isfinite(y); h=np.isfinite(x)&np.isfinite(y); dd=np.abs(x-y)[h]
    print(k,'nan pattern differs',nn.sum(),'entries differing',(dd>0).sum(),'of',h.sum(),'max abs diff',dd.max(),'max rel',(dd/(np.abs(x[h])+1e-30)).max())
