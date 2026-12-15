#!/usr/bin/env python3
"""coord2-losses (15 Dec 2026), NOT CHECKED. For each prompt BsToMuMu truth muon found by the fixed L1 (fix) and not by
fixed L1 + coord2 scale (c1) in l1-patch-test part 3: the fix tracker muon(s) that found it and the c1 (and fix) tracker
muons of the same event within dR < 0.5 of the truth direction. Found = phEta/phPhi within 0.025 (as part 3).
usage: losses.py <outdir>"""
import sys, numpy as np, pandas as pd
out = sys.argv[1]
T = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/tables-all/truth_muon_changes.csv'
A = '/ceph/users/yagil/muhlt/l1test/out-patch/all'
t = pd.read_csv(T)
t = t[(t['sample'] == 'BsToMuMu') & (t.prompt == 1) & (t.c1_found == 0) & (t.fix_found == 1) & (t.pt > 2) & (t.eta.abs() < 2.4)]
print('lost muons', len(t))
rows = []
for _, m in t.iterrows():
    k = pd.read_csv(f'{A}/{m.job}_tkmu.csv', dtype={'stub_layers': str, 'stub_types': str})
    k = k[(k.evt == m.evt) & k['coll'].isin(['fix', 'c1'])].copy()
    dp = (k.phPhi - m.phi + np.pi) % (2 * np.pi) - np.pi
    k['dr'] = np.hypot(k.phEta - m.eta, dp)
    for _, x in k[k.dr < 0.5].sort_values(['coll', 'dr']).iterrows():
        rows.append(dict(job=m.job.split('/')[1][:8], evt=m.evt, itp=m.itp, tp_pt=round(m.pt, 3), tp_eta=round(m.eta, 3), region=m.region,
                         coll=x['coll'], idx=x.idx, dr=round(x.dr, 4), phPt=x.phPt, phEta=x.phEta, phPhi=x.phPhi, hwPt=x.hwPt, hwEta=x.hwEta, hwPhi=x.hwPhi,
                         hwQual=x.hwQual, nStations=x.nStations, stub_layers=x.stub_layers, nMatches=x.nMatches))
R = pd.DataFrame(rows)
R.to_csv(f'{out}/near_tkmu.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
print(R.to_string(index=False))
