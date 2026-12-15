import pandas as pd, numpy as np, glob, os
O='/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/check/out'
T=pd.read_csv(f'{O}/truth_found.csv')
S=T[(T['sample']=='BsToMuMu')&(np.hypot(T.vx,T.vy)<1)&(T.eta.abs()<2.4)&(T.pt>2)].copy()
S['file']=S.file+'.root'
P=pd.read_csv('/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/union/per_muon.csv')
P=P[P['sample']=='BsToMuMu']
m=S.merge(P,left_on=['file','evt','idx'],right_on=['file','evt','tp_index'],how='outer',indicator=True)
print(m._merge.value_counts())
print(m[m._merge!='both'][['file','evt','idx','tp_index','pt','tp_pt','eta','tp_eta','vx','vy']].to_string())
b=m[m._merge=='both']; print('max |dpt|',(b.pt-b.tp_pt).abs().max(),'max |deta|',(b.eta-b.tp_eta).abs().max())
print('l1 BsToMuMu files',S.file.nunique(),'union files',P.file.nunique(),'union evts',P[['file','evt']].drop_duplicates().shape[0])
E=pd.read_csv('/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/union/minbias_events.csv')
L=pd.concat([pd.read_csv(f).assign(file=os.path.basename(f)[:-11]+'.root') for f in glob.glob('/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/l1/MinBias/*_events.csv')])
mm=E.merge(L,on=['file','evt'],how='outer',indicator=True); print('minbias union vs l1 events', mm._merge.value_counts().to_dict())
print(mm[mm._merge!='both'].groupby(['_merge','file']).size().to_string())
