"""Tables of the release-only study from out/muons.csv and out/objects.csv. usage: tables.py"""
import os,pandas as pd
O=os.path.dirname(os.path.abspath(__file__))+'/../out/'; pd.set_option('display.width',230,'display.max_rows',300,'display.max_columns',60)
m=pd.read_csv(O+'muons.csv',keep_default_na=False); m['who']=m.release.map({1:'R',0:'-'})+m.ours.map({1:'O',0:'-'})
print(m.groupby('sample')[['release','ours','ours_noL1']].sum(),'\n',m.groupby('sample').size())
print(m.groupby(['sample','region','who']).size().unstack(fill_value=0))
for s in ['BsToMuMu','ZMM']:
    r=m[(m['sample']==s)&(m.who=='R-')]; print('\n=====',s,'release only',len(r)); print(pd.crosstab(r.why,[r.region,r.ptbin],margins=True)); print(pd.crosstab(r.why,[r.rel_global,r.rel_nst],margins=True)); print(pd.crosstab(r.why,r.ours_nst))
r=m[(m['sample']=='BsToMuMu')&(m.who=='R-')]
print(r[r.why.str.contains('cut|station')].groupby('why').own_failed.apply(lambda x:x.str.split('|').explode().value_counts().head(25)).to_string())
print(pd.crosstab([r.region,r.all_st],r.why).to_string())
q=m[(m['sample']=='BsToMuMu')&(m.who=='-O')]; print('ours only, release nst n/a; by region pt'); print(pd.crosstab(q.region,q.ptbin,margins=True))
o=pd.read_csv(O+'objects.csv',keep_default_na=False); R=o[o.chain=='release']; print('release MinBias objects by real, global, stations'); print(R.groupby(['real','rel_global','nst']).size().unstack(fill_value=0)); print(R.groupby(['region','real']).size().unstack())
Q=o[o.chain=='ours']; print('ours with fixed L1, MinBias tracks by stations (1 = fails our rule)'); print(Q.groupby(['region','real','nst']).size().unstack(fill_value=0))
