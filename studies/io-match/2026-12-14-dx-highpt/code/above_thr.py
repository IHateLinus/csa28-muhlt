#!/usr/bin/env python3
"""Add-on to dx_highpt.py: muons and other tracks ABOVE the pT threshold only, against no dx cut (the 50 cm window).
Reads out/cuts.csv for the cut values. usage: above_thr.py <outdir> <label>=<ntuple.root> [...]"""
import sys, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../2026-12-14-y-conditions/code'))
import y_conditions as v1
NAME = {'DT1': (1, 1), 'DT2': (1, 2), 'DT3': (1, 3), 'DT4': (1, 4), 'CSC1': (2, 1), 'CSC2': (2, 2), 'CSC3': (2, 3), 'CSC4': (2, 4)}
out = sys.argv[1]
S, M, O = zip(*[v1.load(*x.split('=', 1)) for x in sys.argv[2:]])
s = pd.concat(S, ignore_index=True); m = pd.concat(M, ignore_index=True)
cuts = pd.read_csv(f'{out}/cuts.csv')
key = ['sample', 'ev', 'trk', 'det', 'st']
odd_m = m[m.evt % 2 == 1]
tr = s[(s.cls == 0) & (s.evt % 2 == 1)][['sample', 'ev', 'trk', 'trk_pt']].drop_duplicates()
rows = []
def count(sel, ptmin, vn):
    nst = s[sel][key].drop_duplicates().groupby(['sample', 'ev', 'trk']).size().rename('nst').reset_index()
    mm = odd_m[odd_m.trk_pt > ptmin].merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
    tt = tr[tr.trk_pt > ptmin].merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
    for smp in sorted(m['sample'].unique()):
        a = mm[mm['sample'] == smp]; b = tt[tt['sample'] == smp]
        rows.append({'ptmin': ptmin, 'variant': vn, 'sample': smp, 'muons': len(a), 'mu_pass': int((a.nst >= 2).sum()),
                     'other_tracks': len(b), 'oth_pass': int((b.nst >= 2).sum())})
for ptmin in (10, 15):
    count(s.dx < 50, ptmin, 'no dx cut (50 cm window)')
    for tag in cuts.tag.unique():
        if not tag.startswith(f'pT>{ptmin} '):
            continue
        c = cuts[cuts.tag == tag]
        C = {NAME[r.station]: r.dx_cut for r in c.itertuples()}
        DY = {NAME[r.station]: r.dy_cut for r in c.itertuples() if np.isfinite(r.dy_cut)}
        pdx = s.dx <= np.array([C[(d, t)] for d, t in zip(s.det, s.st)])
        pdy = (~s.measy) | (s.dy < np.array([DY.get((d, t), np.inf) for d, t in zip(s.det, s.st)]))
        count(pdx, ptmin, f'{tag} dx'); count(pdx & pdy, ptmin, f'{tag} dx+dy')
R = pd.DataFrame(rows); R.to_csv(f'{out}/above_thr_odd.csv', index=False)
print(R.to_string(index=False)); print('RUN END rc=0')
