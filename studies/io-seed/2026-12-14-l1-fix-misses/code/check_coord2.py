#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Barrel coord2 (bending) scale: stub versus propagation. NOT CHECKED.

Barrel tps stub coord2 = kmtf stub coord2 / 256 (Phase2L1TGMTStubProducer.cc convertToHybrid, "stub.coord2() / 256");
kmtf coord2 = phiBend of the DT primitive, offline_coord2 = phiBend * 0.49e-3 rad (L1TPhase2GMTBarrelStubProcessor.cc,
setOfflineQuantities). Barrel propagated coord2 = dphi_c2 >> PHISHIFT (TPSAlgorithm.cc line 381), the same shift as coord1,
whose unit is 2 pi / 1024 rad.
Test. For every fixed-L1 test of a DT stub that passes coord1 and an eta test (a likely true track-stub pair), compare
prop_c2 with st_c2 and with offline_coord2 / (2 pi / 1024). If the two coord2 are on the same scale, prop_c2 / st_c2 is
near 1. If the stub unit is 0.49e-3 * 256 = 0.125 rad, the ratio is near 0.125 / 0.00614 = 20.4.
Also: per layer qualities of the premuons in the cleaning losses (q > 32 on a layer means coord1 and coord2 both matched,
TPSAlgorithm.cc lines 532-536).
Inputs out/<job>/<job>_matches.csv, _stubs.csv, _clean.csv, out/cleaning_competitors.csv. Prints only.
usage: check_coord2.py <outdir>
"""
import sys
import numpy as np, pandas as pd

out = sys.argv[1]
rows = []
for j in ['lost', 'miss']:
    m = pd.read_csv(f'{out}/{j}/{j}_matches.csv'); s = pd.read_csv(f'{out}/{j}/{j}_stubs.csv')
    m = m[(m.coll == 'fix') & (m.is_barrel == 1) & (m.c1_m == 1) & ((m.e1_m == 1) | (m.e2_m == 1))]
    s = s[(s['coll'] == 'b_tps') & (s.type == 1)]
    x = m.merge(s, left_on=['evt', 'layer', 'st_c1', 'st_c2', 'st_eta1', 'st_eta2'],
                right_on=['evt', 'tfLayer', 'coord1', 'coord2', 'eta1', 'eta2'], how='inner')
    x = x.drop_duplicates(['evt', 'itrk', 'layer', 'st_c1', 'st_c2', 'st_eta1', 'st_eta2'])
    rows.append(x)
x = pd.concat(rows)
x['stub_c2_in_c1_units'] = x.offline_coord2 / (2 * np.pi / 1024)
print(f'DT stub tests passing coord1 and eta (fixed L1): {len(x)}; tracks pT {x.trk_pt.min():.1f}-{x.trk_pt.max():.1f} GeV')
nz = x[x.st_c2 != 0]
print(f'  with stub coord2 != 0: {len(nz)}; median prop_c2 / st_c2 = {np.median(nz.prop_c2 / nz.st_c2):.1f} '
      f'(16-84%: {np.percentile(nz.prop_c2 / nz.st_c2, 16):.1f} to {np.percentile(nz.prop_c2 / nz.st_c2, 84):.1f})')
nz2 = x[x.stub_c2_in_c1_units.abs() > 5]
print(f'  median prop_c2 / (offline_coord2 in 2pi/1024 units) = {np.median(nz2.prop_c2 / nz2.stub_c2_in_c1_units):.2f} '
      f'(16-84%: {np.percentile(nz2.prop_c2 / nz2.stub_c2_in_c1_units, 16):.2f} to {np.percentile(nz2.prop_c2 / nz2.stub_c2_in_c1_units, 84):.2f}, n {len(nz2)})')
print(f'  coord2 matched (|prop_c2 - st_c2| <= sigma): {int(x.c2_m.sum())} of {len(x)}')
print('  per layer: n, median |prop_c2|, median |st_c2|, median |offline_coord2 in coord units|')
for L, g in x.groupby('layer'):
    print(f'    L{L}: {len(g)}, {g.prop_c2.abs().median():.0f}, {g.st_c2.abs().median():.0f}, {g.stub_c2_in_c1_units.abs().median():.0f}')
print(x[['evt', 'trk_q', 'trk_pt', 'layer', 'prop_c2', 'sig_c2', 'st_c2', 'offline_coord2', 'stub_c2_in_c1_units', 'c2_m']].head(25).to_string())

print('\nCleaning losses (fixed L1): per layer qualities of the lost premuon and of the premuons sharing its stubs')
cc = pd.read_csv(f'{out}/cleaning_competitors.csv')
for j in ['lost', 'miss']:
    cl = pd.read_csv(f'{out}/{j}/{j}_clean.csv'); cl = cl[cl.coll == 'fix']
    for _, c in cc[cc.coll == 'fix'].iterrows():
        o = cl[(cl.evt == c.evt) & (abs(cl.pt - c.other_pt) < 1e-6) & (abs(cl.eta - c.other_eta) < 1e-6)]
        if len(o):
            o = o.iloc[0]
            print(f'  evt {c.evt} tp {c.itp}: own q {c.own_quality}; other pt {o.pt} q {o.quality} per layer '
                  f'{[o.q0, o.q1, o.q2, o.q3, o.q4]} ({o.decision}), shares layers {c.shared_layers}')
