"""Print what truth occurs among the candidates: tp_motherId (via trk_tp), trk_any_pdg, pumu match. usage: classes.py"""
import pandas as pd,numpy as np; d=pd.read_csv(__file__.rsplit('/code',1)[0]+'/out/cands.csv')
for s,g in d.groupby('sample'):
    print('==',s,len(g),'candidates')
    m=g[g.trk_tp>=0]; print(' with a signal-event muon (trk_tp>=0):',len(m),' tp_motherId:',m.motherId.value_counts().to_dict())
    print('  tp vertex r>1 cm among them:',int((m.tp_r>1).sum()))
    o=g[g.trk_tp<0]; print(' without (trk_tp<0):',len(o),' trk_any_pdg:',o.any_pdg.value_counts().head(10).to_dict())
    mu=o[o.any_pdg.abs()==13]; print('  of which muons (|pdg|=13):',len(mu),' any_evt==0:',int((mu.any_evt==0).sum()),' pumu within 0.05:',int((mu.pumu_dr<.05).sum()),' pumu_mother of those:',mu[mu.pumu_dr<.05].pumu_mother.value_counts().to_dict())
    nm=o[o.any_pdg.abs()!=13]; print('  not muon:',len(nm),' with pumu within 0.05:',int((nm.pumu_dr<.05).sum()))
print('NaN chi2ndof:',int(d.chi2ndof.isna().sum()),' NaN fit_dxy:',int(d.fit_dxy.isna().sum()))
