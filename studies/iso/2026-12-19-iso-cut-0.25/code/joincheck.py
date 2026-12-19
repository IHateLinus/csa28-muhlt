"""Row-by-row check that the relabelled isolation table and the ID table give each odd candidate the same class. Join by sample, file, evt, pT rounded 1e-4."""
import sys,numpy as np,pandas as pd; sys.argv=['x']; exec(open(__file__.replace('joincheck','recount')).read().split('rows=[]')[0])
sys.path.insert(0,S+"id/2026-12-18-bdt-ttbar/code"); import lib; d=lib.load(verbose=False); d=d[d.parity==1].copy()
m={'prompt':'prompt','ttW':'W','ttb':'b','ttc':'c'}; d['lab']=d.cls.map(m)
d.loc[d.cls.isin(['fakepu','ttfakepu']),'lab']=np.where(d.pumu[d.cls.isin(['fakepu','ttfakepu'])],'pileup','fake')
print('ID columns with evt:',[c for c in d.columns if 'ev' in c][:5])
ek='evt' if 'evt' in d.columns else 'ev'
d['k']=d['sample']+'|'+d.file.astype(str)+'|'+d[ek].astype(str)+'|'+d.pt.round(4).astype(str)
o['k']=o['sample']+'|'+o.file.astype(str)+'|'+o.evt.astype(str)+'|'+o.pt.round(4).astype(str)
j=o.merge(d[['k','lab']],on='k',how='left'); print('iso odd rows',len(o),'joined',j.lab.notna().sum())
use=j['class'].isin(['prompt','W','b','c','pileup','fake'])&j['sample'].isin(['WToMuNu','ZMM','TTbar','MinBias'])
x=j[use]; bad=x[x['class']!=x.lab]; print('used iso rows',len(x),'label differs',len(bad)); print(bad.groupby(['sample','class','lab'],dropna=False).size().to_string() if len(bad) else '')
