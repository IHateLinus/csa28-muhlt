import numpy as np, uproot, awkward as ak
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
a=np.load('/ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz'); F=a['files']; M=a['mu']; C=a['cand']
for L in range(8):
    f=F[F[:,0]==L]; m=M[M[:,9]==L]; print(LAB[L],'files',len(f),'even',int(f[:,1].sum()),'odd',int(f[:,2].sum()),'tp rows',int((m[:,10]==1).sum()),'pumu rows',int((m[:,10]==0).sum()))
p=M[M[:,10]==0]; print('pumu pt min',p[:,1].min(),'bx values',np.unique(p[:,11],return_counts=True))
print('pumu bx0 pt<1:',((p[:,11]==0)&(p[:,1]<1)).sum(), 'pumu r quantiles',np.percentile(p[:,5],[10,50,90]))
t=M[M[:,10]==1]; print('tp pt min',t[:,1].min(),'tp r>1 frac',(t[:,5]>1).mean())
f='/ceph/users/yagil/muhlt/probe-v14-prod-v1/RelValBsToMuMu_14TeV/00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root'
t=uproot.open(f)['probe/t']; print([k for k in t.keys() if k.startswith(('tp_','pumu_','evt','run','lumi','ms_'))])
e=t['evt'].array(library='np'); print('evt',e[:10],'unique',len(np.unique(e)),len(e))
