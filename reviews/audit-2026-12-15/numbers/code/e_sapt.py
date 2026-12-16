#!/usr/bin/env python3
"""Audit item e: two-segment pT spread, own implementation of the definitions in the header of
studies/io-match/2026-12-15-light-standalone/code/sa_pt.py (choices the header leaves open are taken from its code: 60 muons minimum
per fit cell, weights 1/max(|q/pT|, 0.02), two rounds of 4 x 1.48 MAD outlier removal, eta bin from the first station's position,
segment with most hits per station, local y and dy/dz of the propagated track for DT segments without z).
usage: e_sapt.py <out dir>"""
import sys, os, numpy as np, uproot, awkward as ak, pandas as pd
from multiprocessing import Pool
O = sys.argv[1]
REPO = '/home/users/yagil/csa28/exchange/muhlt'
G = pd.read_csv(REPO + '/studies/io-match/2026-12-15-light-match/out/chambers.csv').sort_values('id').reset_index(drop=True)
GID = G.id.values.astype(np.int64); POS = G[['px', 'py', 'pz']].values
AX = G[['xx', 'xy', 'xz']].values; AY = G[['yx', 'yy', 'yz']].values; AZ = G[['zx', 'zy', 'zz']].values
S9 = ((G.det.values - 1) * 4 + G.st.values - 1).astype(int); S9 = np.where((S9 == 4) & ((G.ring.values == 1) | (G.ring.values == 4)), 8, S9)
ORDER = [(8, 5), (4, 5), (8, 6), (4, 6), (0, 1), (0, 2), (0, 3), (1, 2), (0, 4), (0, 5), (1, 4), (1, 3), (8, 7), (4, 7), (2, 3), (5, 6), (5, 7), (6, 7)]
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
jobs = [l.split()[:2] for l in open(REPO + '/studies/io-match/2026-12-15-light-standalone/out/list.txt') if l.strip()]
jobs = [(l, p) for l, p in jobs if l != 'MinBias' and 'RUN END rc=0' in open(p[:-5] + '.log').read()]


def one(arg):
    lab, p = arg
    a = uproot.open(p)['probe/t'].arrays(['evt', 'tp_pt', 'tp_eta', 'tp_q', 'tp_vx', 'tp_vy', 'io_ch_id', 'io_ch_x', 'io_ch_y', 'io_ch_dydz',
                                          'io_seg_ch', 'io_seg_dx', 'io_seg_dy', 'io_seg_dxdz', 'io_seg_dydz', 'io_seg_tp', 'io_seg_hasphi',
                                          'io_seg_haszed', 'io_seg_nhit'])
    rows = []
    for e in a:
        ppt = np.asarray(e.tp_pt, float); peta = np.asarray(e.tp_eta, float)
        sel = (ppt > 2) & (np.abs(peta) < 2.4) & (np.hypot(np.asarray(e.tp_vx, float), np.asarray(e.tp_vy, float)) < 1)
        if not sel.any(): continue
        ch = np.asarray(e.io_seg_ch, int); ids = np.asarray(e.io_ch_id, np.int64)[ch]
        g = np.searchsorted(GID, ids); g[g >= len(GID)] = 0
        tp = np.asarray(e.io_seg_tp, int)
        k = (GID[g] == ids) & (tp >= 0) & (np.asarray(e.io_seg_hasphi, int) == 1)
        st = S9[g]; zed = (st >= 4) | (np.asarray(e.io_seg_haszed, int) == 1)
        cx = np.asarray(e.io_ch_x, float)[ch]; cy = np.asarray(e.io_ch_y, float)[ch]
        lx = cx + np.asarray(e.io_seg_dx, float); ly = np.where(zed, cy + np.asarray(e.io_seg_dy, float), cy)
        sx = np.asarray(e.io_seg_dxdz, float); sy = np.where(zed, np.asarray(e.io_seg_dydz, float), np.asarray(e.io_ch_dydz, float)[ch])
        nh = np.asarray(e.io_seg_nhit, float)
        gp = POS[g] + lx[:, None] * AX[g] + ly[:, None] * AY[g]
        gd = sx[:, None] * AX[g] + sy[:, None] * AY[g] + AZ[g]
        gd *= np.sign((gd * gp).sum(1))[:, None]
        php = np.arctan2(gp[:, 1], gp[:, 0]); bend = wrap(np.arctan2(gd[:, 1], gd[:, 0]) - php); etp = np.arcsinh(gp[:, 2] / np.hypot(gp[:, 0], gp[:, 1]))
        for j in np.flatnonzero(sel):
            r = [lab, int(e.evt), ppt[j], peta[j], float(e.tp_q[j])] + [np.nan] * 27
            for s in range(9):
                i = np.flatnonzero(k & (tp == j) & (st == s))
                if len(i):
                    b = i[np.argmax(nh[i])]          # most hits, first in storage order on ties
                    r[5 + 3 * s:8 + 3 * s] = [php[b], bend[b], etp[b]]
            rows.append(r)
    return rows


if __name__ == '__main__':
    print('files', len(jobs), pd.Series([j[0] for j in jobs]).value_counts().to_dict(), flush=True)
    with Pool(8) as P:
        rows = sum(P.map(one, jobs, chunksize=1), [])
    cols = ['sample', 'evt', 'tp_pt', 'tp_eta', 'tp_q'] + [f'{v}{s}' for s in range(9) for v in ('phi', 'bend', 'eta')]
    M = pd.DataFrame(rows, columns=cols); M.to_csv(O + '/e_muons.csv.gz', index=False, float_format='%.7g')
    U = M[cols[5:]].values.reshape(len(M), 9, 3); pt = M.tp_pt.values; kap = M.tp_q.values / pt; odd = M.evt.values % 2 == 1
    print('prompt muons (pT > 2)', len(M), 'with >= 2 stations', int((np.isfinite(U[:, :, 0]).sum(1) >= 2).sum()))
    pred = np.full(len(M), np.nan); used = np.full(len(M), -1)
    for ip, (a, b) in enumerate(ORDER):
        has = np.isfinite(U[:, a, 0]) & np.isfinite(U[:, b, 0])
        eb = np.where(has, np.abs(np.nan_to_num(U[:, a, 2])) / 0.1, 0).astype(int)
        F = np.c_[U[:, a, 1], U[:, b, 1], wrap(U[:, b, 0] - U[:, a, 0])]
        for q in np.unique(eb[has]):
            cell = has & (eb == q); tr = cell & ~odd & (pt > 3)
            if tr.sum() < 60: continue
            w = 1 / np.maximum(np.abs(kap[tr]), 0.02); X = F[tr] * w[:, None]; y = kap[tr] * w
            c = np.linalg.lstsq(X, y, rcond=None)[0]
            for _ in range(2):
                r = y - X @ c; h = np.abs(r) < 4 * 1.48 * np.median(np.abs(r)); c = np.linalg.lstsq(X[h], y[h], rcond=None)[0]
            t = cell & (used < 0); pred[t] = F[t] @ c; used[t] = ip
    rng = np.random.default_rng(1); out = []
    for rn, lo, hi in (('barrel', 0, .83), ('overlap', .83, 1.24), ('endcap', 1.24, 2.4)):
        for pl, ph in ((3, 4), (4, 5), (5, 10), (10, 30), (30, 60), (60, 1e4)):
            s = odd & (pt >= pl) & (pt < ph) & (np.abs(M.tp_eta.values) >= lo) & (np.abs(M.tp_eta.values) < hi); h = s & (used >= 0)
            if h.sum() < 20: continue
            r = pred[h] / kap[h] - 1; q = np.percentile(r, [16, 50, 84])
            bs = [np.diff(np.percentile(rng.choice(r, len(r)), [16, 84]))[0] / 2 for _ in range(500)]
            out.append(dict(region=rn, ptlo=pl, pthi=int(ph), muons=int(s.sum()), with_pair=int(h.sum()), fraction=round(h.sum() / s.sum(), 3),
                            bias=round(q[1], 3), sigma=round((q[2] - q[0]) / 2, 3), sigma_err=round(float(np.std(bs)), 3),
                            right_charge=round(float((pred[h] * kap[h] > 0).mean()), 3)))
    R = pd.DataFrame(out); R.to_csv(O + '/e_sa_pt_mine.csv', index=False); print(R.to_string(index=False)); print('END ok')
