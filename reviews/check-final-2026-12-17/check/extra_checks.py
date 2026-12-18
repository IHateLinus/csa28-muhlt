import numpy as np, pickle, awkward as ak, collections
D='/ceph/users/yagil/muhlt/check-final-2026-12-17/'; C='/home/users/yagil/csa28/exchange/muhlt/reviews/check-final-2026-12-17/check/'
l1=np.load(D+'prompt_BsToMuMu.npz')['l1muons']
u,inv,c=np.unique(l1,axis=0,return_inverse=True,return_counts=True); print('Bs duplicate l1muon rows:',u[c>1])
for s in ['BsToMuMu','ZMM','MinBias']:
    l=np.load(D+f'prompt_{s}.npz')['l1muons']; k1=l[l[:,6]==1]
    cnt=collections.Counter((int(r[0]),int(r[1]),r[2],r[3],r[4]) for r in k1)
    print(s,'kind1 repeated (same event eta phi pt):',sum(v-1 for v in cnt.values() if v>1))
    print(s,'l1muons pt>200 rows:',l[l[:,4]>200])
a=pickle.load(open(C+'nt_gun.pkl','rb')); odd=ak.to_numpy(a.evt)%2==1
print('gun odd events with any l3:',int(ak.sum(ak.num(a.l3_pt[odd])>0)),'l3 with pt>3:',int(ak.sum(a.l3_pt[odd]>3)),'l1sa total:',int(ak.sum(ak.num(a.l1sa_eta[odd]))), 'l1tkfix:',int(ak.sum(ak.num(a.l1tkfix_pt[odd]))))
print('gun tp_vx range',float(ak.min(a.tp_vx)),float(ak.max(a.tp_vx)),'tp per event',collections.Counter(ak.to_numpy(ak.num(a.tp_pt))))
g=np.load(D+'gun.npz'); print('gun displaced ok values',np.unique(g['displaced'][:,5]),'kpt==0',int(np.sum(g['displaced'][:,4]==0)),'tpt>0',int(np.sum(g['displaced'][:,6]>0)))
print('gun offline columns sample', g['offline'][:3])
