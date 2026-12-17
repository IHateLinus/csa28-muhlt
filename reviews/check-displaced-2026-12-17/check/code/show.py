import pandas as pd,sys
K='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/out/'; s=sys.argv[1] if len(sys.argv)>1 else ''
pd.set_option('display.width',220); pd.set_option('display.max_rows',500); pd.set_option('display.max_columns',30)
M=['B1','B2','B3','2nd','S0','S1','S2','L1SA']
t=pd.read_csv(K+f'T1{s}.csv'); t=t[t.half=='odd']; p=t.pivot_table(index=['sample','region','dxy','muons'],columns='method',values='found',sort=False)[M]; print('T1 odd found'); print(p)
t=pd.read_csv(K+f'T2{s}.csv'); t=t[(t.half=='odd')&(t.region=='all')]; print('T2 odd all regions passing'); print(t.pivot_table(index=['sample','above','dxy','tp_pt','muons'],columns='method',values='passing',sort=False)[M+['2nd_k3']])
t=pd.read_csv(K+f'T3{s}.csv'); t=t[(t.half=='odd')]
for g in ('all','barrel','overlap','endcap'):
  for v in ('median','halfwidth','share_pos'):
    print('T3',g,v); print(t[t.region==g].pivot_table(index=['sample','dxy','tp_pt'],columns='method',values=v,sort=False))
t=pd.read_csv(K+f'T4{s}.csv'); print('T4'); print(t.pivot_table(index=['region','dxy','muons'],columns='object',values='found',sort=False))
t=pd.read_csv(K+f'T5{s}.csv'); print('T5 events'); t['v']=t.events.astype(str)+' ('+t.events_with_not_real.astype(str)+')'; print(t.pivot_table(index=['method','segments','pass','L1'],columns='above',values='v',sort=False,aggfunc='first'))
t=pd.read_csv(K+f'T6{s}.csv'); print('T6'); t['v']=t.events.astype(str)+' ('+t.events_with_not_real.astype(str)+')'; print(t.pivot_table(index=['method','condition'],columns='above',values='v',sort=False,aggfunc='first'))
