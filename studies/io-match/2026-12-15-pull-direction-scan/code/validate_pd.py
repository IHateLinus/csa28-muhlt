#!/usr/bin/env python3
"""Validation before anything new (15 Dec 2026). NOT CHECKED.
1. The DT/CSC rows of segments_pd.csv.gz equal ptbinned-windows segments.csv.gz row by row (keys, det, st, |dx|, |dy|, measy,
   own, cls).
2. The ptbinned 'binsxreg' windows (windows.csv) applied with pdlib reproduce on ODD events: BsToMuMu truth pT > 3 IO unseeded
   3080 of 3720 and MinBias 3366 IO unseeded objects (track pT > 3) in 2750 events (summary.txt of run-20261215-1259).
3. pdlib.thresholds() with the binsxreg chains at q = 0.995 gives the windows.csv binsxreg windows.
usage: validate_pd.py <run dir>    exit 3 on failure
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdlib as L   # noqa: E402

run = sys.argv[1]
out = f'{run}/ana'; os.makedirs(out, exist_ok=True)
rep = open(f'{out}/validation.txt', 'w')


def P(*x):
    print(*x, flush=True); print(*x, file=rep, flush=True)


ok_all = True
for which in ('signal', 'minbias'):
    a = pd.read_csv(f'{run}/{which}/segments_pd.csv.gz', usecols=L.TKEY + ['det', 'st', 'dx', 'dy', 'measy', 'own', 'cls'])
    b = pd.read_csv(f'{L.PTW}/{which}/segments.csv.gz', usecols=L.TKEY + ['det', 'st', 'dx', 'dy', 'measy', 'own', 'cls'])
    same = len(a) == len(b)
    d = {}
    if same:
        for c in a.columns:
            if c in ('dx', 'dy'):
                d[c] = int((~np.isclose(a[c].values, b[c].values, rtol=2e-6, atol=1e-6)).sum())
            else:
                d[c] = int((a[c].values != b[c].values).sum())
    ok = same and all(v == 0 for v in d.values())
    ok_all &= ok
    P(f'1. {which}: rows here {len(a)}, ptbinned {len(b)}; differing rows per column {d}  {"OK" if ok else "DIFFERS"}')

W = pd.read_csv(f'{L.PTW}/ana/windows.csv')
W = W[W.set == 'binsxreg']
thr_ref = {(f'{r.bin}|{r.region}', L.STN.index((r.det, r.st))): (r.dx_window, r.dy_window) for r in W.itertuples()}
res = {}
for which in ('signal', 'minbias'):
    D = L.Data(run, which)
    D.S['cell'] = D.S.bin + '|' + D.S.reg
    wx, wy = L.seg_thr(D, 'cell', thr_ref)
    ok = (D.S.dx.values < wx) & (~D.measy | (D.S.dy.values < wy))
    io = D.nst(ok) >= 2
    IOu, IOs = L.track_flags(D, io)
    if which == 'signal':
        f = L.muon_found(D, IOu)
        m = D.M
        sel = (m['sample'] == 'BsToMuMu') & (m.tp_pt > 3) & (m.evt % 2 == 1)
        res['Bs odd muons'] = int(sel.sum()); res['Bs odd IOu'] = int(f[sel].sum())
        Ds = D
    else:
        odd = D.T.evt.values % 2 == 1
        res['MinBias odd events'] = int((D.E.evt % 2 == 1).sum()); res['MinBias odd IOu objects'] = int(IOu[odd].sum())
        res['MinBias odd IOs objects'] = int(IOs[odd].sum())
ref = {'Bs odd muons': 3720, 'Bs odd IOu': 3080, 'MinBias odd events': 2750, 'MinBias odd IOu objects': 3366,
       'MinBias odd IOs objects': 576}
for k in ref:
    P(f'2. {k:26s} here {res[k]:6d}  ptbinned {ref[k]:6d}  {"OK" if res[k] == ref[k] else "DIFFERS"}')
    ok_all &= res[k] == ref[k]

# 3. thresholds re-derived
D = Ds
cells = [f'{b}|{r}' for b in L.BINS for r in L.REGS]
chains = {}
for c in cells:
    ch = L.binsxreg_chain(tuple(c.split('|')))
    chains[c] = {det: [tuple(f'{bb}|{rr}' for rr in regs) for bb, regs in ch[det]] for det in ch}
S = D.S
ev = S[(S.cls == 1) & (S.own == 1) & (S.evt % 2 == 0)]
thr = L.thresholds(ev, (ev.bin + '|' + ev.reg).values, cells, chains, 'dx', 'dy', [0.995])[0.995]
nd = 0; mx = 0
for k, (rx, ry) in thr_ref.items():
    gx, gy = thr[k][:2]
    for g, r in ((gx, rx), (gy, ry)):
        if not (np.isinf(g) and (np.isinf(r) or np.isnan(r))):
            rel = abs(g - r) / max(abs(r), 1e-9)
            mx = max(mx, rel)
            if rel > 1e-3:   # windows.csv is written with 4 significant digits
                nd += 1
P(f'3. binsxreg windows re-derived with pdlib.thresholds: {len(thr_ref)} cell-stations, {nd} differ by > 0.1% (max rel diff {mx:.2g})'
  f'  {"OK" if nd == 0 else "DIFFERS"}')
ok_all &= nd == 0
P(f'VALIDATION {"PASSED" if ok_all else "FAILED"}')
rep.close()
sys.exit(0 if ok_all else 3)
