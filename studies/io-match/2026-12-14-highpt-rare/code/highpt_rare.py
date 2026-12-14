#!/usr/bin/env python3
"""How rare are tracks above 200 GeV with consistent muon hits (14 Dec 2026).

A. Yagil 14 Dec 2026 ~14:10 PT: "on 4. in case we have a track of >200GeV and consistent muon hits, we pass it. These should
be rare (need to check..". Per file: general tracks with pT > PTMIN, and of those how many have >= 1 and >= 2 DT/CSC stations
with a segment passing the seeded_io provisional cuts (unchanged; pT > 15 cuts apply). Truth class: prompt signal muon
(trk_tp >= 0, tp prompt) or other. usage: highpt_rare.py <outcsv> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio  # noqa: E402
v1, ov = sio.v1, sio.ov
PTMIN = 200.


def one(lab, f, hi, lo):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size().to_dict()
    a = uproot.open(f)['probe/t'].arrays(['trk_pt', 'trk_eta', 'trk_tp'])
    rows = []
    for ie in range(len(a)):
        pt = np.asarray(a.trk_pt[ie]); tp = np.asarray(a.trk_tp[ie]); eta = np.asarray(a.trk_eta[ie])
        for k in np.where(pt > PTMIN)[0]:
            rows.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'trk': int(k), 'pt': float(pt[k]),
                         'eta': float(eta[k]), 'trk_tp': int(tp[k]), 'nst': nst.get((ie, k), 0)})
    return pd.DataFrame(rows, columns=['sample', 'file', 'ev', 'trk', 'pt', 'eta', 'trk_tp', 'nst']), len(a)


def main():
    out = sys.argv[1]
    hi, lo = ov.cuts()
    T, N = [], {}
    for x in sys.argv[2:]:
        lab, f = x.split('=', 1)
        t, n = one(lab, f, hi, lo); T.append(t); N[lab] = N.get(lab, 0) + n
    T = pd.concat(T, ignore_index=True)
    T.to_csv(out, index=False, float_format='%.5g')
    for lab, n in N.items():
        t = T[T['sample'] == lab]
        for cls, g in (('signal muon', t[t.trk_tp >= 0]), ('other', t[t.trk_tp < 0])):
            print(f'{lab:14s} events {n:5d} {cls:12s} tracks>200 {len(g):4d}  >=1 st {(g.nst >= 1).sum():4d}  >=2 st {(g.nst >= 2).sum():4d}')


if __name__ == '__main__':
    main()
