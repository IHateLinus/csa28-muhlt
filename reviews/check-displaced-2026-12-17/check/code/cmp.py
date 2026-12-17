import pandas as pd
K='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/out/'; pd.set_option('display.width',220); pd.set_option('display.max_rows',500); pd.set_option('display.max_columns',30)
A=['','_main2','_alt_deta','_alt_rank','_alt_phi','_alt_notime']; B=['B1','B2','B3','2nd']
for t in ('T1','T2','T3','T4','T5','T6'):
    a,b=open(K+t+'.csv').read(),open(K+t+'_main2.csv').read(); print(t,'main equals repeat',a==b)
def col(t,f,ix,v):
    o={}
    for s in A:
        d=pd.read_csv(K+t+s+'.csv'); o[s or 'main']=f(d).set_index(ix)[v]
    return pd.DataFrame(o)
print(col('T1',lambda d:d[(d.half=='odd')&(d.region=='all')&d.dxy.isin(['0-5','20-50','all'])&d.method.isin(B)],['sample','dxy','method'],'found'))
print(col('T2',lambda d:d[(d.half=='odd')&(d.region=='all')&d.dxy.isin(['0-5','20-50','all'])&d.tp_pt.isin(['5-10','30-100','30-40'])&d.method.isin(['B1','B2','B3'])],['sample','dxy','tp_pt','above','method'],'passing'))
print(col('T3',lambda d:d[(d.half=='odd')&(d.region=='all')&d.dxy.isin(['all'])&d.method.isin(['B1','B2','B3'])],['sample','dxy','tp_pt','method'],'median'))
print(col('T3',lambda d:d[(d.half=='odd')&(d.region=='all')&d.dxy.isin(['all'])&d.method.isin(['B1','B2','B3'])],['sample','dxy','tp_pt','method'],'halfwidth'))
for v in ('events','events_with_not_real'): print(v); print(col('T5',lambda d:d[(d.above.isin([3,10]))],['method','segments','pass','L1','above'],v))
