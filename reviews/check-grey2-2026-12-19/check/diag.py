import numpy as np, pandas as pd
D='/ceph/users/yagil/muhlt/check-final-2026-12-17/'
c=np.load(D+'displaced_MinBias.npz')['cand_both_halves']
print('ok==1 & kpt==0',((c[:,5]==1)&(c[:,4]==0)).sum(),'phi range',c[:,3].min(),c[:,3].max(),'evt parity',np.unique(c[:,1]%2,return_counts=True))
m=(c[:,5]==1)&(c[:,4]>10); print('ok&kpt>10 rows',m.sum()); print(np.round(c[m][:,:6],3))
z=np.load(D+'gun.npz'); d=z['displaced']; o=z['offline']
print('gun displaced evt parity',np.unique(d[:,1]%2,return_counts=True),'offline parity',np.unique(o[:,1]%2,return_counts=True))
print('gun ok',np.unique(d[:,5],return_counts=True),'tpt>0',(d[:,6]>0).sum(),'thits when tpt>0 min',d[d[:,6]>0,7].min())
print('offline tracker/global unique',np.unique(o[:,8]),np.unique(o[:,9]),'kind2 tracker/global',np.unique(o[o[:,2]==2][:,8:10],axis=0))
T=pd.read_csv('/ceph/users/yagil/muhlt/blind-2026-12-19-grey2/partB_truemuons.csv')
print('true muons per event',T.groupby(['lumi','evt']).size().value_counts().to_dict())
U=T[T.ours&T.off]
print('ratio medians sa,tif,opt',[round(float((U[k]/U.pt).median()),3) for k in ['sa','tif','opt']])
print('ours only',int((T.ours&~T.off).sum()),'off only',int((~T.ours&T.off).sum()))
