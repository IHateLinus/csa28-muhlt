# probe-v12 pilot check (14 Dec 2026): every branch of the v11b ntuple must be identical in the v12 ntuple on the same
# events. Events matched by (run, lumi, evt). Branch by branch, event by event, exact equality (NaN == NaN).
# usage: python3 compare_v11b_v12.py <v11b.root> <v12.root> <out.txt>
import sys
import uproot, awkward as ak, numpy as np

def tree(p):
    f = uproot.open(p)
    return f['probe/t']

a, b = tree(sys.argv[1]), tree(sys.argv[2])
ka, kb = set(a.keys()), set(b.keys())
lines = []
lines.append(f'v11b {sys.argv[1]}: {a.num_entries} events, {len(ka)} branches')
lines.append(f'v12  {sys.argv[2]}: {b.num_entries} events, {len(kb)} branches')
lines.append(f'only in v11b: {sorted(ka - kb)}')
lines.append(f'only in v12: {sorted(kb - ka)}')
ida = list(zip(*[a[k].array(library='np') for k in ('run', 'lumi', 'evt')]))
idb = list(zip(*[b[k].array(library='np') for k in ('run', 'lumi', 'evt')]))
common = sorted(set(ida) & set(idb))
ia = [ida.index(e) for e in common]
ib = [idb.index(e) for e in common]
lines.append(f'common events: {len(common)}')
same, diff = [], []
for k in sorted(ka & kb):
    xa = a[k].array()[ia]
    xb = b[k].array()[ib]
    ok = True
    try:
        fa, fb = ak.flatten(xa, axis=None), ak.flatten(xb, axis=None)
        if ak.any(ak.num(xa, axis=-1) != ak.num(xb, axis=-1)) if xa.ndim > 1 else False:
            ok = False
        elif len(fa) != len(fb):
            ok = False
        else:
            na, nb = ak.to_numpy(fa), ak.to_numpy(fb)
            if na.dtype.kind == 'f':
                ok = bool(np.all((na == nb) | (np.isnan(na) & np.isnan(nb))))
            else:
                ok = bool(np.all(na == nb))
    except Exception as e:  # strings (gt_name) and nested lists
        ok = ak.to_list(xa) == ak.to_list(xb)
    (same if ok else diff).append(k)
lines.append(f'identical branches: {len(same)} of {len(ka & kb)} common')
lines.append(f'differing branches: {diff}')
open(sys.argv[3], 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
