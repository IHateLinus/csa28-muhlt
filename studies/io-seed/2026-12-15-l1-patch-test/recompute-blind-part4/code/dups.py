import pandas as pd, numpy as np
from scipy.stats import binomtest
O='/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part4/check/out'
T=pd.read_csv(O+'/tkmu_flagged.csv')
kk=['sample','file','evt','coll','hwPt','hwEta','hwPhi']
d=T[T.duplicated(kk,keep=False)]
print('dup rows by sample,coll:',d.groupby(['sample','coll']).size().to_dict())
print('max multiplicity:',T.groupby(kk).size().max())
print('dup rows unmatched:',d.groupby(['sample','coll']).unmatched.sum().to_dict())
print('dup rows barrel:',d.groupby(['sample','coll']).barrel.sum().to_dict())
U=T.drop_duplicates(kk)
rows=[]
for s in ['BsToMuMu','MinBias']:
  for reg in ['all','barrel']:
    S=U[(U['sample']==s)&((U.barrel) if reg=='barrel' else True)]
    rows.append({'sample':s,'region':reg,**{v:f"{int(S[S.coll==v].unmatched.sum())} of {int((S.coll==v).sum())}" for v in 'DGHQZ'}})
print('\nTable 3a deduplicated'); print(pd.DataFrame(rows).to_string(index=False))
k=['sample','file','evt','hwPt','hwEta','hwPhi']
Gk=set(map(tuple,U[U.coll=='G'][k].values))
rows=[]
for s in ['BsToMuMu','MinBias']:
  for reg in ['all','barrel']:
    S=U[(U['sample']==s)&((U.barrel) if reg=='barrel' else True)]
    for v in 'DHQZ':
      Vk=set(map(tuple,U[U.coll==v][k].values))
      new=sum(tuple(x) not in Gk for x in S[(S.coll==v)&S.unmatched][k].values)
      gone=sum(tuple(x) not in Vk for x in S[(S.coll=='G')&S.unmatched][k].values)
      p=1.0 if new+gone==0 else binomtest(new,new+gone).pvalue
      rows.append({'sample':s,'region':reg,'variant':v,'new':new,'gone':gone,'p':p})
print('\nTable 3b deduplicated'); print(pd.DataFrame(rows).to_string(index=False))
# matched-to-G-key but different matched status? (ph identical so impossible) ; boundary checks
tr=pd.read_csv(O+'/prompt_bs_truth_found.csv')
for b in [0.83,1.24,2.4]:
  print('truth |eta| within 1e-4 of',b,':',int((abs(tr.eta.abs()-b)<1e-4).sum()),' tkmu |phEta| within 1e-4:',int((abs(T.phEta.abs()-b)<1e-4).sum()))
print('truth pt exactly at bin edges:',int(tr.pt.isin([3,4,5,10]).sum()))
# events without any tkmu in all variants
