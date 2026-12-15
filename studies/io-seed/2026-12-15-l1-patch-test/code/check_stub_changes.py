#!/usr/bin/env python3
"""l1-patch-test: which tps stub fields change per variant vs fixed L1 (rows in the same order). NOT CHECKED.
usage: check_stub_changes.py <outdir>"""
import sys, numpy as np, pandas as pd
out = sys.argv[1]
s = pd.concat([pd.read_csv(f'{out}/{j}/{j}_stubs.csv').assign(job=j) for j in ['lost', 'miss', 'minbias']], ignore_index=True)
F = ['type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality', 'coord1', 'coord2', 'eta1', 'eta2', 'id',
     'offline_coord1', 'offline_coord2', 'offline_eta1', 'offline_eta2']
f = s[s['coll'] == 'fix_tps'].reset_index(drop=True)
for v in ['c1_tps', 'c3_tps', 'c4_tps']:
    x = s[s['coll'] == v].reset_index(drop=True)
    assert len(x) == len(f) and (x[['job', 'evt', 'idx']].values == f[['job', 'evt', 'idx']].values).all()
    ch = {c: int((x[c] != f[c]).sum()) for c in F}
    print(v, 'rows', len(x), 'changed per field', {k: n for k, n in ch.items() if n})
    bar = f['type'] == f['type'].iloc[0] if False else None
    d = x['eta2'] != f['eta2']
    if d.any():
        print('  eta2 changed rows by etaRegion (wheel)', x[d].etaRegion.value_counts().sort_index().to_dict(),
              ' all barrel etaQ3 stubs by wheel', f[(f.etaQuality == 3) & (f.depth.between(1, 4))].etaRegion.value_counts().sort_index().to_dict())
        print('  |eta2 - eta1| > 3 among etaQ>0 barrel: fixed', int(((f.eta2 - f.eta1).abs()[d] > 3).sum()), 'of', int(d.sum()),
              ', variant', int(((x.eta2 - x.eta1).abs()[d] > 3).sum()), 'of', int(d.sum()))
        print('  offline_eta2 fixed -> variant, first 5 changed:', list(zip(f.offline_eta2[d].head(), x.offline_eta2[d].head(), f.offline_eta1[d].head())))
    d = x['coord2'] != f['coord2']
    if d.any():
        r = (x.coord2[d] / f.coord2[d].replace(0, np.nan)).abs()
        print('  coord2 changed', int(d.sum()), 'median |variant/fixed|', round(float(r.median()), 2), 'quantiles 10/90',
              round(float(r.quantile(.1)), 2), round(float(r.quantile(.9)), 2), 'variant coord2 range', int(x.coord2[d].min()), int(x.coord2[d].max()))
    kmtf_untouched = 'kmtf not dumped'
print('rows in c3 stubs with |offline_eta2| > 1:', int((s[s['coll'] == 'c3_tps'].offline_eta2.abs() > 1).sum()),
      ' fixed:', int((f.offline_eta2.abs() > 1).sum()))
