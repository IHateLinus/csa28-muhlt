#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Fixed barrel stubs: eta1 (from z) versus eta2 (from the slope k), per wheel and station.
NOT CHECKED. In the fix (code/patch.diff of stub-test-v2), eta1 = asinh(z / R_station) / etaLSB and eta2 = asinh(k) / etaLSB,
with z = offline_eta1 (cm) and k = offline_eta2 (dz/dr) of L1TPhase2GMTBarrelStubProcessor::buildStubwithZandkSlope.
For a track from near the origin both give the same eta, so eta2 - eta1 should be near 0 for etaQuality 3 stubs.
Reads out/<job>/<job>_stubs.csv (b_tps, type 1 = barrel). Prints a table per wheel and station.
usage: check_eta2.py <outdir>
"""
import sys
import numpy as np, pandas as pd

out = sys.argv[1]
s = pd.concat([pd.read_csv(f'{out}/{j}/{j}_stubs.csv') for j in ['lost', 'miss']])
s = s[(s['coll'] == 'b_tps') & (s.type == 1)]
print('barrel tps stubs (fixed) by etaQuality:', s.etaQuality.value_counts().to_dict())
q3 = s[s.etaQuality == 3].copy()
q3['d'] = q3.eta2 - q3.eta1
q3['flip'] = (np.sign(q3.eta1) != np.sign(q3.eta2)) & (q3.eta1.abs() > 3)
print('etaQuality 3: per wheel and station, n, median eta1, median eta2, median eta2 - eta1, n opposite sign (|eta1| > 3)')
for (w, st), g in q3.groupby(['etaRegion', 'depth']):
    print(f'  wheel {w:+d} st {st}: n {len(g)}, eta1 {g.eta1.median():+.0f}, eta2 {g.eta2.median():+.0f}, d {g.d.median():+.0f}, flips {int(g.flip.sum())}')
print('wheel sums:')
for w, g in q3.groupby('etaRegion'):
    print(f'  wheel {w:+d}: n {len(g)}, opposite sign {int(g.flip.sum())}, |eta2 - eta1| <= 3: {int((g.d.abs() <= 3).sum())}')
print(q3[['evt', 'etaRegion', 'phiRegion', 'depth', 'eta1', 'eta2', 'offline_eta1', 'offline_eta2']].head(30).to_string())
