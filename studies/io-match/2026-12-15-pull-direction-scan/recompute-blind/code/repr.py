import pandas as pd
O='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/'
t=pd.read_csv(O+'table2.csv'); t=t[(t.ptbin!='all')&(t.region!='all')]; print(t.groupby('set',sort=False)[['k','n','bkg']].sum())
