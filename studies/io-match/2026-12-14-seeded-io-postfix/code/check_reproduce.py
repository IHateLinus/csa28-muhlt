#!/usr/bin/env python3
"""Reproduction check: on the 5 MinBias files used by studies/io-match/2026-12-14-minbias-fakes (probe v11b), the
pre-fix definitions (released L1, cone 0.02, pT > 2) applied to the probe v13 extraction must give the same tracks
(B 29, IOa 341, IOb 21, IOab 343 there). usage: check_reproduce.py <run folder>"""
import sys, os
import pandas as pd
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..'))
old = pd.read_csv(os.path.join(R, 'studies/io-match/2026-12-14-minbias-fakes/out/minbias/passing_tracks.csv'))
new = pd.read_csv(f'{sys.argv[1]}/minbias/tracks.csv')
new = new[new.file.isin(old.file.unique()) & (new.pt > 2)].copy()
new['IOa'] = ((new.in_l1tk_c020 == 1) & (new.io == 1)).astype(int)
new['IOb'] = ((new.B == 1) & (new.io == 1)).astype(int)
new['IOab'] = ((new.IOa == 1) | (new.IOb == 1)).astype(int)
key = ['file', 'ev', 'trk']
ok = True
for c in ('B', 'IOa', 'IOb', 'IOab'):
    a = set(map(tuple, old[old[c] == 1][key].values)); b = set(map(tuple, new[new[c] == 1][key].values))
    print(f'{c}: v11b study {len(a)}, v13 rerun {len(b)}, only old {len(a - b)}, only new {len(b - a)}')
    ok = ok and a == b
print('CHECK', 'OK' if ok else 'DIFFER')
