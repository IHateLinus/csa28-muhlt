"""|dxy|/error as its own output, not a BDT input. |dxy| and its error from the HLT track fit (reco::Track dxy() and dxyError(), relative to (0,0), the beam spot of this MC).
Efficiency of |dxy|/error < 2, 3, 5 per class and per pT bin, odd half, counts with 68% Clopper-Pearson errors. usage: dxy.py. Output out/dxy_eff.csv."""
import os,sys,numpy as np,pandas as pd; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from lib import load,fmt,cnt,PT,O
d=load(False); te=d[d.parity==1]
CL={'prompt W/Z':te.cls=='prompt','strict W/Z mother':te.strict,'prompt Upsilon':te.cls=='ups','b decays':te.cls=='b','fakes and pileup':te.cls=='fakepu','pileup muons':te.pumu,'fakes':(te.cls=='fakepu')&~te.pumu}
R=[]
for c in(2,3,5):
    for nm,lo,hi in [('all',3,1e9)]+PT:
        inb=((te.pt>=lo)&(te.pt<hi)).values; R.append([f'|dxy|/error < {c}',nm]+[fmt(*cnt(te.sdxy.values<c,m.values&inb)) for m in CL.values()])
T=pd.DataFrame(R,columns=['cut','pT (GeV)']+list(CL)); T.to_csv(O+'/dxy_eff.csv',index=False); print(T.to_string(index=False))
print('median |dxy|/error per class:',{k:round(float(te.sdxy[m].median()),2) for k,m in CL.items()}); print('END ok')
