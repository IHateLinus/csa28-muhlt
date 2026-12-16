"""Do the muons with one own segment stop in the muon system? Uses muons_reach.csv (simulated stations) and the ntuple (simulated hit counts, reconstructed hits). NOT CHECKED. usage: stop.py
Group A: only release, cause one station or none, 2+ simulated stations. Control: found by both, same region and pT, 2+ simulated stations.
Hits per station = all simulated DT+CSC hits of the muon / its simulated DT+CSC stations. A full DT chamber gives about 12, a CSC chamber 6."""
import sys,os; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code')
from match import *; import pandas as pd; O=os.path.dirname(os.path.abspath(__file__))+'/../out/'
M=pd.read_csv(O+'muons_reach.csv',keep_default_na=False); M=M[(M['sample']=='BsToMuMu')&(M.release==1)]; M=M.copy(); M['ndt']=-1; M['ncsc']=-1
M['maxst']=0
for lab,path in files():
    if lab!='BsToMuMu': continue
    a=uproot.open(path)['probe/t'].arrays('run lumi evt tp_eta tp_phi tp_ndt tp_ncsc'.split(),cut='evt%2==1'); ix={(int(r),int(l),int(e)):i for i,(r,l,e) in enumerate(zip(a.run,a.lumi,a.evt))}
    for r in M.itertuples():
        i=ix.get((r.run,r.lumi,r.evt))
        if i is None: continue
        j=int(np.argmin(np.hypot(np.asarray(a.tp_eta[i])-r.eta,wrap(np.asarray(a.tp_phi[i])-r.phi)))); M.loc[r.Index,['ndt','ncsc']]=[int(a.tp_ndt[i][j]),int(a.tp_ncsc[i][j])]
assert (M.ndt>=0).all(); M['hps']=(M.ndt+M.ncsc)/M.reach.clip(lower=1); one=M.why.isin(['one station with own segment','no own segment in window'])&(M.ours==0)
M['grp']=np.where(one,'A lost, one station',np.where(M.ours==1,'control, both find','other')); Z=M[(M.reach>=2)&(M.grp!='other')]
print('simulated stations, all',pd.crosstab([M.grp,M.region],M.reach).to_string())
b=Z[Z.region=='barrel']; print('\nbarrel, DT hits beyond 12 per earlier station = hits left in the last station, reach>=2, DT only'); b=b[(b.csc==0)].copy(); b['last']=b.ndt-12*(b.dt-1)
for g,h in b.groupby(['grp','ptbin']): print(g,'n',len(h),'DT hits per station median %.1f'%h.hps.median(),'| hits left for the last station: <=4',(h['last']<=4).sum(),' 5-8',((h['last']>4)&(h['last']<=8)).sum(),' >8',(h['last']>8).sum())
print('\noverlap+endcap, hits per station median'); print(Z[Z.region!='barrel'].groupby(['region','grp','ptbin']).hps.describe()[['count','25%','50%','75%']].round(1).to_string())
print('\nreach by pT of the lost'); print(pd.crosstab([M[one].region,M[one].ptbin],M[one].reach)); M.to_csv(O+'stop.csv',index=False)
