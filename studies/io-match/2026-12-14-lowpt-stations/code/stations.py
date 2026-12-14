#!/usr/bin/env python3
"""Which muon stations do low-pT fakes reach, compared with real low-pT muons (14 Dec 2026).

A. Yagil 14 Dec 2026 about 14:03 PT: "on the lo pT ones. I suspect these barely if ever make it to the muon system. and maybe
just get into the innermost ones." and "the main BG for these are punch through pions".
Tracks pT 2-5 GeV (track pT), |eta| < 2.4. Candidate = inside the L1 tracker muon cone, dR < seeded_io.A_DR at the origin
(same as seeded_io). Station passes when a DT/CSC segment in it passes the provisional cuts of seeded_io (ov.cuts, unchanged).
Classes: real = prompt signal muon track (BsToMuMu pilot); fake = any track in MinBias (no signal muon passes there, see
studies/io-match/2026-12-14-minbias-fakes) and trk_tp < 0 tracks in BsToMuMu.
Per candidate track: the set of passing stations (det 1 DT, 2 CSC; station 1-4), the innermost and outermost station number.
usage: stations.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio  # noqa: E402
v1, ov, cab = sio.v1, sio.ov, sio.cab


def one(lab, f, hi, lo):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    st = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates()
    anyseg = s[['ev', 'trk', 'det', 'st']].drop_duplicates()   # any segment in the 50 cm ntuple window, no cut
    P = {k: set(zip(g.det, g.st)) for k, g in st.groupby(['ev', 'trk'])}
    A = {k: set(zip(g.det, g.st)) for k, g in anyseg.groupby(['ev', 'trk'])}
    a = uproot.open(f)['probe/t'].arrays(['trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy',
                                          'l1tk_eta', 'l1tk_phi'])
    rows = []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        le, lp = np.asarray(e.l1tk_eta), np.asarray(e.l1tk_phi)
        if not len(le):
            continue
        dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None])).min(axis=0)
        tvx, tvy = np.asarray(e.tp_vx), np.asarray(e.tp_vy)
        for k in np.where((dr < sio.A_DR) & (tpt > 2) & (tpt < 5) & (np.abs(teta) < 2.4))[0]:
            tp = int(ttp[k])
            if tp >= 0:
                prompt = abs(float(e.tp_eta[tp])) < 2.4 and float(e.tp_pt[tp]) > 2 and np.hypot(tvx[tp], tvy[tp]) < 1
                cls = 'real' if prompt else 'signal_nonprompt'
            else:
                cls = 'fake'
            p = P.get((ie, k), set()); q = A.get((ie, k), set())
            rows.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'trk': int(k), 'cls': cls, 'pt': float(tpt[k]),
                         'eta': float(teta[k]), 'region': cab.region(abs(float(teta[k]))), 'npass': len(p),
                         'st_pass': ' '.join(f'{"DT" if d == 1 else "ME"}{t}' for d, t in sorted(p)),
                         'inner': min((t for _, t in p), default=0), 'outer': max((t for _, t in p), default=0),
                         'nany': len(q), 'outer_any': max((t for _, t in q), default=0)})
    return pd.DataFrame(rows)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = ov.cuts()
    T = pd.concat([one(*x.split('=', 1), hi, lo) for x in sys.argv[2:]], ignore_index=True)
    T.to_csv(f'{out}/per_track.csv', index=False, float_format='%.4g')
    print(f'{len(T)} candidate tracks written')


if __name__ == '__main__':
    main()
