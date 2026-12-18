"""|dxy|/error as its own output, not a BDT input. Third pass: the beam width added to the error in quadrature (A. Yagil's plan, 17 Dec 2026),
error' = sqrt(err^2 + (wx sin phi)^2 + (wy cos phi)^2), wx, wy = BeamWidthX, BeamWidthY of offlineBeamSpot (HLT) of the raw files of the same event (beamspot.py), phi = track phi.
|dxy| and err from the HLT track fit (reco::Track dxy() and dxyError(), relative to (0,0)). Also the old |dxy|/err for comparison.
Efficiency of |dxy|/error' < 2, 3, 5 per class and per pT bin, odd half, counts with 68% Clopper-Pearson errors. usage: dxy.py. Output out/dxy_eff.csv."""
import os,sys,numpy as np,pandas as pd; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from lib import load,fmt,cnt,PT,O
d=load(False); te=d[d.parity==1]
CL={'prompt W/Z':te.cls=='prompt','strict W/Z mother':te.strict,'prompt Upsilon':te.cls=='ups','TTbar W':te.cls=='ttW','TTbar b to mu X':te.cls=='ttb','TTbar c to mu X':te.cls=='ttc',
    'BsToMuMu b':te.cls=='b','MinBias pileup muons':(te.cls=='fakepu')&te.pumu,'MinBias fakes':(te.cls=='fakepu')&~te.pumu,'TTbar pileup muons':(te.cls=='ttfakepu')&te.pumu,'TTbar fakes':(te.cls=='ttfakepu')&~te.pumu}
R=[]
for v,vn in(('sdxy_bs',"|dxy|/error' (beam width added)"),('sdxy','|dxy|/error (track fit only)')):
    for c in(2,3,5):
        for nm,lo,hi in [('all',3,1e9)]+PT:
            inb=((te.pt>=lo)&(te.pt<hi)).values; R.append([vn,f'< {c}',nm]+[fmt(*cnt(te[v].values<c,m.values&inb)) for m in CL.values()])
T=pd.DataFrame(R,columns=['quantity','cut','pT (GeV)']+list(CL)); T.to_csv(O+'/dxy_eff.csv',index=False); print(T.T.to_string())
for v in('sdxy','sdxy_bs'): print('median',v,{k:round(float(te[v][m].median()),2) for k,m in CL.items()})
print('beam spot of the candidates (um): wx',sorted(set((1e4*d.wx_cm).round(2))),'wy',sorted(set((1e4*d.wy_cm).round(2))),'x0',sorted(set((1e4*d.x0_cm).round(2))),'y0',sorted(set((1e4*d.y0_cm).round(2))))
print('median track dxy error (um):',{k:round(float(1e4*te.fit_dxyerr[m].median()),2) for k,m in CL.items()}); print('END ok')
