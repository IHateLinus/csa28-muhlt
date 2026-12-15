#!/usr/bin/env python3
"""Barrel low-pT hole (15 Dec 2026, A. Yagil "go w all", item 2): why prompt BsToMuMu barrel muons of 3-5 GeV are missed by the
union (outside-in or inside-out seeded by fixed L1 + coord2 scale). Cross table of the existing cause label (overall-eff
definitions, NOT CHECKED) against the number of muon stations the truth muon reaches in sim (tp_nst_dt + tp_nst_csc).
Input: studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv
usage: breakdown.py <outdir>"""
import sys, pandas as pd
IN = '/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv'
out = sys.argv[1]
m = pd.read_csv(IN)
with open(f'{out}/breakdown.txt', 'w') as f:
    for pb in ['3-4', '4-5', '5-10']:
        b = m[(m['sample'] == 'BsToMuMu') & (m.region == 'barrel') & (m.ptbin == pb)].copy()
        b['sim'] = (b.tp_nst_dt + b.tp_nst_csc).clip(upper=2).map({0: '0 st', 1: '1 st', 2: '>=2 st'})
        b['result'] = b.EI.map({1: 'found'}).fillna(b.cause)
        t = pd.crosstab(b.result, b.sim, margins=True)
        t.to_csv(f'{out}/barrel_{pb}_cause_x_simstations.csv')
        f.write(f'== BsToMuMu prompt barrel {pb} GeV (union, fixed L1 + coord2)\n{t.to_string()}\n')
        r = b.sim == '>=2 st'
        f.write(f'found / reaching >= 2 stations in sim: {int(b[r].EI.sum())} / {int(r.sum())}\n\n')
print(open(f'{out}/breakdown.txt').read())
