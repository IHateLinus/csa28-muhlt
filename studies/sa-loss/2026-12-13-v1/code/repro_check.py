# Compare stored (HLT) and rerun l1tSAMuonsGmt prompt muons, event by event, per track-finder region.
import pandas as pd, numpy as np, sys
sa = pd.read_csv(sys.argv[1] + '/sa_muons.csv')
def reg(tf): return 'barrel' if tf == 0 else ('overlap' if tf in (1, 2) else 'endcap')
sa['reg'] = sa.tf.map(reg)
keys = ['run', 'lumi', 'evt']
allev = sa[keys].drop_duplicates()
for r in ['endcap', 'overlap', 'barrel']:
    a = sa[(sa.coll == 'sa_hlt') & (sa.reg == r)]; b = sa[(sa.coll == 'sa_rerun') & (sa.reg == r)]
    nsame = nexact = ndiff = 0; diffs = []
    for k, ga in a.groupby(keys):
        pass
    ev = pd.concat([a[keys], b[keys]]).drop_duplicates()
    for _, kk in ev.iterrows():
        sel = lambda d: d[(d.run == kk.run) & (d.lumi == kk.lumi) & (d.evt == kk.evt)].sort_values(['pt', 'eta', 'phi'])
        x = sel(a); y = sel(b)
        if len(x) == len(y) and np.allclose(x[['pt', 'eta', 'phi']].values, y[['pt', 'eta', 'phi']].values, atol=1e-3) and \
                (x.nstub.values == y.nstub.values).all():
            nexact += 1
        else:
            ndiff += 1; diffs.append((tuple(kk), x[['pt', 'eta', 'phi', 'tf', 'nstub']].values.tolist(), y[['pt', 'eta', 'phi', 'tf', 'nstub']].values.tolist()))
    print(f'{r}: stored muons {len(a)}, rerun muons {len(b)}, events with any: {len(ev)}, identical events {nexact}, differing events {ndiff}')
    for d in diffs[:10]: print('   diff', d)
print('events in dump', len(allev))
