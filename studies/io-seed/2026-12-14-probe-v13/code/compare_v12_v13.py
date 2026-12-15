# probe-v13 pilot check (14 Dec 2026): every branch of the v12 ntuple must be identical in the v13 ntuple on the same
# events. Events matched by (run, lumi, evt). Branch by branch, event by event, exact equality (NaN == NaN), including
# the number of entries per event. Adapted from studies/io-match/2026-12-14-shower-v12/code/compare_v11b_v12.py.
# usage: python3 compare_v12_v13.py <v12.root> <v13.root> <out.txt>
import sys
import uproot, awkward as ak, numpy as np

def tree(p):
    return uproot.open(p)['probe/t']

a, b = tree(sys.argv[1]), tree(sys.argv[2])
ka, kb = set(a.keys()), set(b.keys())
lines = []
lines.append(f'v12 {sys.argv[1]}: {a.num_entries} events, {len(ka)} branches')
lines.append(f'v13 {sys.argv[2]}: {b.num_entries} events, {len(kb)} branches')
lines.append(f'only in v12: {sorted(ka - kb)}')
lines.append(f'only in v13: {sorted(kb - ka)}')
ida = list(zip(*[a[k].array(library='np') for k in ('run', 'lumi', 'evt')]))
idb = list(zip(*[b[k].array(library='np') for k in ('run', 'lumi', 'evt')]))
common = sorted(set(ida) & set(idb))
ia = [ida.index(e) for e in common]
ib = [idb.index(e) for e in common]
lines.append(f'common events: {len(common)} (v12 only {len(set(ida) - set(idb))}, v13 only {len(set(idb) - set(ida))})')
same, diff = [], []
nobj = {}
for k in sorted(ka & kb):
    xa = a[k].array()[ia]
    xb = b[k].array()[ib]
    try:
        if xa.ndim > 1 and ak.any(ak.num(xa, axis=1) != ak.num(xb, axis=1)):
            ok = False
        else:
            fa, fb = ak.flatten(xa, axis=None), ak.flatten(xb, axis=None)
            nobj[k] = len(fa)
            if len(fa) != len(fb):
                ok = False
            else:
                na, nb = ak.to_numpy(fa), ak.to_numpy(fb)
                if na.dtype.kind == 'f':
                    ok = bool(np.all((na == nb) | (np.isnan(na) & np.isnan(nb))))
                else:
                    ok = bool(np.all(na == nb))
    except Exception:  # strings (gt_name) and nested lists
        ok = ak.to_list(xa) == ak.to_list(xb)
    (same if ok else diff).append(k)
lines.append(f'identical branches: {len(same)} of {len(ka & kb)} common')
lines.append(f'differing branches: {diff}')
lines.append('entries (all events) of some branches: ' + ', '.join(f'{k} {nobj.get(k)}' for k in
             ('l1tk_pt', 'l1sa_pt', 'l1sb_pt', 'trk_pt', 'io_ch_trk', 'io_seg_dx', 'io_ch_nrh', 'tp_pt') if k in nobj))
# v13 additions
for k in sorted(kb - ka):
    lines.append(f'v13 new branch {k}: {len(ak.flatten(b[k].array(), axis=None))} entries')
open(sys.argv[3], 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
