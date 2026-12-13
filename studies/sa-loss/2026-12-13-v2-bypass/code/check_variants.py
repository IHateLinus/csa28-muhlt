# Event-by-event equality of SA prompt collections (pt, eta, phi, tf, nstub) between pairs of collections.
import pandas as pd, numpy as np, sys
sa = pd.read_csv(sys.argv[1], dtype={'stub_layers': str}); sa = sa[sa.coll != '_event_']
keys = ['run', 'lumi', 'evt']
def comp(a, b):
    A = sa[sa.coll == a]; B = sa[sa.coll == b]
    ev = pd.concat([A[keys], B[keys]]).drop_duplicates()
    ga = dict(tuple(A.groupby(keys))); gb = dict(tuple(B.groupby(keys)))
    nd = 0
    for k in map(tuple, ev.values):
        x = ga.get(k, A.iloc[:0]).sort_values(['pt', 'eta', 'phi'])[['pt', 'eta', 'phi', 'tf', 'nstub']].values
        y = gb.get(k, B.iloc[:0]).sort_values(['pt', 'eta', 'phi'])[['pt', 'eta', 'phi', 'tf', 'nstub']].values
        if x.shape != y.shape or not np.allclose(x, y, atol=1e-3): nd += 1
    print(f'{a} vs {b}: muons {len(A)} vs {len(B)}, events with muons {len(ev)}, differing events {nd}')
for a, b in [('hlt', 'saloss'), ('saloss', 'rel'), ('fwd_rel', 'fwd_bz')]:
    comp(a, b)
