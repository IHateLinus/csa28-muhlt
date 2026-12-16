#!/usr/bin/env python3
"""Audit: items a, b, c from my extraction. usage: a_tables.py <ceph dir> <out dir>"""
import sys, numpy as np, pandas as pd
I, O = sys.argv[1:3]
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']; REGS = ['barrel', 'overlap', 'endcap']
rng = np.random.default_rng(1)
for v in ('v13', 'v14'):
    M = pd.read_csv(f'{I}/{v}/muons.csv.gz')
    M['odd'] = M.evt % 2 == 1
    M['b'] = np.digitize(M.tp_pt, [4, 5, 10, 200]); M['r'] = np.digitize(M.tp_eta.abs(), [0.83, 1.24])
    M['unseeded'] = (M.trk >= 0) & (M.trk_pt > 3) & (M.nst >= 2)
    M['unseeded_dx50'] = (M.trk >= 0) & (M.trk_pt > 3) & (M.nst50 >= 2)
    M['seeded'] = M.unseeded & (M.drl1 < 0.025)
    M['hastrk3'] = (M.trk >= 0) & (M.trk_pt > 3)
    rows = []
    for s in M['sample'].unique():
        m = M[(M['sample'] == s) & M.odd]
        for b in range(5):
            for r in range(3):
                g = m[(m.b == b) & (m.r == r)]
                rows.append(dict(version=v, sample=s, ptbin=BINS[b], region=REGS[r], n=len(g), has_trk3=int(g.hastrk3.sum()),
                                 unseeded=int(g.unseeded.sum()), unseeded_dx50=int(g.unseeded_dx50.sum()),
                                 seeded=int(g.seeded.sum()), release_l3=int(g.l3.sum())))
    R = pd.DataFrame(rows); R.to_csv(f'{O}/ab_muons_{v}.csv', index=False)
    B = R[R['sample'] == 'BsToMuMu']
    print(v, 'BsToMuMu odd, per bin and region'); print(B.drop(columns=['version', 'sample']).to_string(index=False))
    print(v, 'per region'); print(B.groupby('region', sort=False)[['n', 'has_trk3', 'unseeded', 'unseeded_dx50', 'seeded', 'release_l3']].sum())
    print(v, 'per sample'); print(R.groupby('sample', sort=False)[['n', 'has_trk3', 'unseeded', 'unseeded_dx50', 'seeded', 'release_l3']].sum())
    E = pd.read_csv(f'{I}/{v}/events.csv.gz'); E = E[(E['sample'] == 'MinBias') & (E.evt % 2 == 1)]
    if len(E):
        T = pd.read_csv(f'{I}/{v}/tracks.csv.gz'); T = T[(T['sample'] == 'MinBias') & (T.evt % 2 == 1) & (T.nst >= 2) & (T.pt > 3)]
        rows = []
        for nm, c in (('unseeded', 'n_unseeded'), ('unseeded_dx50', 'n_unseeded_dx50'), ('seeded', 'n_seeded'), ('release_l3', 'n_l3')):
            x = E[c].values; n = len(x)
            bs = rng.choice(x, (2000, n)).mean(axis=1)
            rows.append(dict(method=nm, events=n, objects=int(x.sum()), per_event=x.mean(), sem=x.std(ddof=1) / np.sqrt(n),
                             boot16=np.percentile(bs, 16), boot84=np.percentile(bs, 84), events_with=int((x > 0).sum())))
        Rc = pd.DataFrame(rows); Rc.to_csv(f'{O}/c_minbias_{v}.csv', index=False); print(Rc.to_string(index=False))
        T['b'] = np.digitize(T.pt, [4, 5, 10, 200]); T['r'] = np.digitize(T.eta.abs(), [0.83, 1.24]); T['seed'] = T.drl1 < 0.025
        g = T.groupby(['b', 'r']).agg(unseeded=('pt', 'size'), seeded=('seed', 'sum'), truth_muon=('trk_tp', lambda z: (z >= 0).sum())).reset_index()
        g['ptbin'] = [BINS[i] for i in g.b]; g['region'] = [REGS[i] for i in g.r]
        g.drop(columns=['b', 'r']).to_csv(f'{O}/c_minbias_cells_{v}.csv', index=False); print(g.to_string(index=False))
        print('by region', T.groupby('r').agg(unseeded=('pt', 'size'), seeded=('seed', 'sum')).to_dict())
