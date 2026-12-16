"""Every branch of the old ntuple against the new one, same events in the same order, bit for bit. usage: compare_versions.py <old.root> <new.root>"""
import sys, uproot, awkward as ak, numpy as np
a, b = [uproot.open(p)['probe/t'] for p in sys.argv[1:3]]; ka, kb = set(a.keys()), set(b.keys()); print('events', a.num_entries, b.num_entries, '| branches', len(ka), len(kb), '| only old', sorted(ka - kb), '| only new', sorted(kb - ka)); bad = 0
for k in sorted(ka & kb):
    x, y = a[k].array(), b[k].array(); same = len(x) == len(y)
    if same and x.ndim > 1: same = bool(ak.all(ak.num(x) == ak.num(y)))
    if same:
        u, v = [ak.to_numpy(ak.flatten(z, axis=None)) if z.ndim > 1 else np.asarray(ak.to_list(z)) for z in (x, y)]; same = len(u) == len(v) and (np.array_equal(u, v, equal_nan=True) if u.dtype.kind == 'f' else bool((u == v).all()))
    if not same: bad += 1; print('DIFFERENT', k)
print('compared', len(ka & kb), 'different', bad)
