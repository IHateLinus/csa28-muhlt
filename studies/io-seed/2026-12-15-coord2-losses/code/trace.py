#!/usr/bin/env python3
"""coord2-losses (15 Dec 2026), NOT CHECKED. For each lost muon: the fix tracker muon that found it (out/near_tkmu_truth.csv),
its premuon in the cleanAll lists of fix and c1 (parsed TPS log, matched by track phi and eta within 0.002), the premuon's
stubs, quality and kept/discarded in each variant, and for a c1 discard the kept c1 premuons that share a stub ID with it.
usage: trace.py <parsed dir> <outdir>"""
import sys, numpy as np, pandas as pd
P, out = sys.argv[1:3]
cl = pd.read_csv(f'{P}/losses_clean.csv')
n = pd.read_csv('out/near_tkmu_truth.csv')
fx = n[(n['coll'] == 'fix') & (n.dr < 0.025)]
ID = ['id0', 'id1', 'id2', 'id3', 'id4']
rows, lines = [], []
for _, m in fx.iterrows():
    r = dict(evt=m.evt, tp_pt=m.tp_pt, tp_eta=m.tp_eta, region=m.region, fix_tk_hwQual=m.hwQual, fix_tk_nst=m.nStations,
             fix_tk_layers=m.stub_layers)
    for c in ('fix', 'c1'):
        e = cl[(cl.evt == m.evt) & (cl['coll'] == c)]
        dp = np.abs((e.phi - m.phPhi + np.pi) % (2 * np.pi) - np.pi)
        s = e[(dp < 0.002) & ((e.eta - m.phEta).abs() < 0.002)]
        r[f'{c}_npre'] = len(s)
        if len(s):
            p = s.iloc[0]
            r[f'{c}_quality'] = p.quality
            r[f'{c}_q_layers'] = ' '.join(str(int(p[f'q{i}'])) for i in range(5))
            r[f'{c}_stubs'] = ' '.join(str(int(p[x])) for x in ID)
            r[f'{c}_decision'] = p.decision
            if c == 'c1' and p.decision == 'discarded':
                ids = set(int(p[x]) for x in ID) - {4095}
                k = e[e.decision == 'kept']
                sh = k[k[ID].isin(ids).any(axis=1)]
                r['c1_winners'] = '; '.join(f'pt{w.pt:.2f} eta{w.eta:.3f} phi{w.phi:.3f} Q{int(w.quality)} stubs ' + ' '.join(str(int(w[x])) for x in ID)
                                            for _, w in sh.iterrows())
    rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(f'{out}/trace.csv', index=False)
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 200)
print(R.to_string(index=False))
