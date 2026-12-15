#!/usr/bin/env python3
"""coord2-losses (15 Dec 2026), NOT CHECKED. For the L1 track of each lost muon (matched to the fix tracker muon by phi and eta
within 0.002): every stub test from the parsed TPS log, fix and c1 side by side, with propagated coord2 +- sigma, stub coord2,
delta and the coord1 / coord2 / eta match flags. Shows whether the true track's coord2 matches the stub after the scale change.
usage: coord2_of_true.py <parsed dir> <outdir>"""
import sys, numpy as np, pandas as pd
P, out = sys.argv[1:3]
mt = pd.read_csv(f'{P}/losses_matches.csv')
n = pd.read_csv('out/near_tkmu_truth.csv')
fx = n[(n['coll'] == 'fix') & (n.dr < 0.025)]
rows = []
for _, m in fx.iterrows():
    e = mt[mt.evt == m.evt]
    dp = np.abs((e.trk_phi - m.phPhi + np.pi) % (2 * np.pi) - np.pi)
    s = e[(dp < 0.002) & ((e.trk_eta - m.phEta).abs() < 0.002) & (e.c1_m == 1)]
    for _, x in s.iterrows():
        rows.append(dict(evt=m.evt, tp_pt=m.tp_pt, coll=x['coll'], layer=x.layer, barrel=x.is_barrel, st_c1=x.st_c1, st_c2=x.st_c2,
                         prop_c2=x.prop_c2, sig_c2=x.sig_c2, c2_d=x.c2_d, c2_m=x.c2_m, e1_m=x.e1_m, e2_m=x.e2_m, gq=x.gq))
R = pd.DataFrame(rows).drop_duplicates()
R.to_csv(f'{out}/coord2_of_true.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400)
print(R.to_string(index=False))
