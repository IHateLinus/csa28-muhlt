import pandas as pd, numpy as np
D='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/'
pd.set_option('display.width',200,'display.max_columns',50)
K=['sample','file','ev']; KT=K+['trk']
for d in ('signal','minbias'):
    e,m,s,t=[pd.read_csv(f'{D}{d}/{n}.csv.gz') for n in('events','muons','segments','tracks')]
    print('=====',d,len(e),len(m),len(s),len(t))
    for n,x in zip('emst',(e,m,s,t)): print(n,dict(x.isna().sum()[lambda z:z>0]),'dtypes',dict(x.dtypes.astype(str)))
    print('dup events',e.duplicated(K).sum(),'dup (sample,evt)',e.duplicated(['sample','evt']).sum(),'dup tracks',t.duplicated(KT).sum(),'dup seg rows',s.duplicated().sum(),'dup mu trk',m[m.trk.notna()].duplicated(KT).sum())
    ev=e.set_index(K).evt
    for n,x in zip('mst',(m,s,t)):
        j=x.join(ev.rename('evt0'),on=K); print(n,'event missing',j.evt0.isna().sum(),'evt mismatch',(j.evt!=j.evt0).sum())
    tt=t.set_index(KT)
    j=s[KT+['trk_pt','trk_eta','is_true_muon_track']].join(tt[['pt','eta']],on=KT)
    print('seg tracks not in tracks',j.pt.isna().sum(),'pt mismatch',(abs(j.pt-j.trk_pt)>1e-4*j.pt).sum(),'eta mism',(abs(j.eta-j.trk_eta)>1e-4).sum())
    print('tracks w/o segs',len(t)-s.drop_duplicates(KT).shape[0])
    mm=m[m.trk>=0]; print('muons w/o trk',len(m)-len(mm),'neg trk',(m.trk<0).sum())
    j=mm.join(tt[['pt','eta']],on=KT); print('mu trk not in tracks',j.pt.isna().sum(),'pt mism',(abs(j.pt-j.trk_pt)>1e-4*j.pt).sum())
    tr=s[s.is_true_muon_track==1].drop_duplicates(KT)[KT]; x=tr.merge(mm[KT],how='left',indicator=True); print('true-track in seg not in muons',(x._merge!='both').sum(),'of',len(tr))
    sm=s.merge(mm[KT].drop_duplicates(),how='inner'); print('seg of muon trk with flag0',(sm.is_true_muon_track==0).sum())
    print('own & not true',((s.own==1)&(s.is_true_muon_track==0)).sum())
    a=abs(m.tp_eta); r=np.where(a<.83,'barrel',np.where(a<1.24,'overlap','endcap')); print('region mismatch',(r!=m.region).sum())
    print(s[['u','v','s','t','trk_pt','trk_eta','has_v','det','st']].describe().T); print(t[['pt','eta','in_tag']].describe().T); print(m[['tp_pt','tp_eta']].describe().T)
    print(s.groupby(['det','st']).agg(n=('u','size'),hv=('has_v','mean'),umax=('u','max'),vmax=('v','max'),vna=('v',lambda x:x.isna().sum()),sna=('s',lambda x:x.isna().sum()),tna=('t',lambda x:x.isna().sum()),sinf=('s',lambda x:np.isinf(x).sum())))
    e['odd']=e.evt%2; print(e.groupby(['sample','odd']).size().unstack())
    print('files per sample',e.groupby('sample').file.nunique().to_dict())
    o=s[(s.own==1)&(s.is_true_muon_track==1)]; print('tied min u among own',(o.groupby(KT+['det','st']).u.transform('min')==o.u).sum()-o.drop_duplicates(KT+['det','st']).shape[0])
    so=o.sort_values('u').drop_duplicates(KT+['det','st']); ss=o.sort_values('s').drop_duplicates(KT+['det','st']); print('best-u vs best-s differ',len(set(so.index)^set(ss.index))//2,'of',len(so))
    print('t undefined has_v1',((s.has_v==1)&s.t.isna()).sum(),'s na by region',s[s.s.isna()].trk_eta.abs().describe().to_dict())
