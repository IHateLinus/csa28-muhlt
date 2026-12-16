#!/usr/bin/env python3
"""Audit: re-derive Cs, Ct of cuts_T_f0.99_all.csv at the q given in that table, from my own-segment extraction (v13, even
signal events, 7 samples). Rule from recompute-blind/DEFINITIONS.md. The choice of q per cell (working point) is NOT re-derived."""
import sys, csv, numpy as np, pandas as pd
S = pd.read_csv(sys.argv[1] + "/v13/ownsegs.csv.gz"); S = S[S.apx < 998].reset_index(drop=True)
if len(sys.argv) > 4: S.loc[S.apy > 998, "apy"] = np.nan
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']; REGS = ['barrel', 'overlap', 'endcap']
key = ['sample', 'file', 'ev', 'trk', 'si']
best = S.loc[S.groupby(key).apx.idxmin()]
meas = S[S.measy == 1]
rows = []
for r in csv.DictReader(open(sys.argv[2])):
    b = BINS.index(r['ptbin']); rg = REGS.index(r['region']); det = int(r['det']); si = (det - 1) * 4 + int(r['st']) - 1; q = float(r['q'])
    nb = 1 if rg != 1 else (0 if det == 1 else 2)
    chain = []
    for bb in [b] + ([3] if b == 4 else []):
        chain += [(bb, {rg}), (bb, {rg, nb}), (bb, {0, 1, 2})]
    bs = best[best.si == si]; g = None
    for bb, rs in chain:
        g = bs[(bs.b == bb) & bs.r.isin(rs)]
        if len(g) >= 200: break
    cx = np.quantile(g.apx, q) if len(g) else np.inf
    ms = meas[meas.si == si]; e = None
    for bb, rs in chain:
        e = ms[(ms.b == bb) & ms.r.isin(rs) & (ms.apx < cx)]
        if len(e): e = e.loc[e.groupby(key).apx.idxmin()]
        if len(e) >= 200: break
    cy = np.quantile(e.apy, q) if len(e) else np.inf
    rows.append(dict(ptbin=r['ptbin'], region=r['region'], det=det, st=r['st'], q=q, Cs_theirs=float(r['Cs']), Cs_mine=cx, n_x=len(g),
                     Ct_theirs=float(r['Ct']), Ct_mine=cy, n_y=len(e)))
R = pd.DataFrame(rows); R.to_csv(sys.argv[3], index=False)
dx = np.where(np.isinf(R.Cs_theirs) & np.isinf(R.Cs_mine), 0, (R.Cs_mine / R.Cs_theirs - 1)); dy = np.where(np.isinf(R.Ct_theirs) & np.isinf(R.Ct_mine), 0, (R.Ct_mine / R.Ct_theirs - 1))
print('cells', len(R), 'max |rel diff| Cs', np.nanmax(np.abs(dx)), 'Ct', np.nanmax(np.abs(dy)), 'cells differing > 1e-4:', int(((np.abs(dx) > 1e-4) | (np.abs(dy) > 1e-4)).sum()))
print(R[(np.abs(dx) > 1e-4) | (np.abs(dy) > 1e-4)].to_string())
print(R.groupby(['ptbin','region']).q.first().unstack())
