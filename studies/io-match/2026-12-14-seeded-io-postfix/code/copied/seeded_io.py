#!/usr/bin/env python3
"""L1-seeded inside-out: only tracks inside a cone around an L1 object are matched to segments (14 Dec 2026).

A. Yagil 14 Dec 2026 about 12:5x PT: "also inside/out should be seeded by a L1 object and focused on it cone-wise".
Per event, a general track (pT > 2) is a candidate when it is inside
  (a) a cone dR < A_DR around an L1 tracker muon (l1tk), at the origin, A_DR = 0.02 [choice, from studies/io-seed/2026-12-14-v1:
      own-track dR q99 0.006 to 0.016 by sample], or
  (b) the windows of an L1 SA muon of the bypass list at its station (Path B windows, compare_ab_v1.in_windows, unchanged).
A candidate is an inside-out muon when it has >= 2 DT/CSC stations with a segment passing the provisional cuts of
studies/io-match/2026-12-14-overlap-outin (pT > 15 tentative cuts, below 15 loose flat 99.5% dx and dy).
Per prompt truth muon: B (outside-in Path B), IOa, IOb, IOab (seeded inside-out by a, b, either), unseeded IO for reference.
Other tracks (trk_tp < 0) passing, per event, for the same definitions. All events. usage: seeded_io.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'code/analysis'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-y-conditions/code'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-overlap-outin/code'))
import compare_ab_v1 as cab
import y_conditions as v1
import overlap as ov
A_DR = 0.02


def one(lab, f, hi, lo):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size()
    nst = {k: v for k, v in nst.items()}
    br = ['trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk',
          'l1tk_eta', 'l1tk_phi'] + [f'l1sb_{c}' for c in cab.SA_COLS]
    a = uproot.open(f)['probe/t'].arrays(br)
    mus, oth = [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        sa = cab.sa_dict(e, 'l1sb')
        inB = (cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback').any(axis=0)
               if len(sa['pt']) else np.zeros(len(tpt), bool))
        le, lp = np.asarray(e.l1tk_eta), np.asarray(e.l1tk_phi)
        if len(le):
            dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
            inA = (dr < A_DR).any(axis=0) & (tpt > 2)
        else:
            inA = np.zeros(len(tpt), bool)
        io = np.array([nst.get((ie, k), 0) >= 2 for k in range(len(tpt))]) & (tpt > 2)
        oo = (ttp < 0) & (tpt > 2)
        oth.append({'sample': lab, 'ev': ie, 'B': int((oo & inB).sum()), 'IOa': int((oo & inA & io).sum()), 'IOb': int((oo & inB & io).sum()),
                    'IOab': int((oo & (inA | inB) & io).sum()), 'IO_unseeded': int((oo & io).sum()), 'cands_a': int(inA.sum()),
                    'cands_b': int(inB.sum()), 'tracks': int((tpt > 2).sum())})
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j]); has = k >= 0 and tpt[k] > 2
            f_ = lambda x: int(has and bool(x[k]))
            mus.append({'sample': lab, 'ev': ie, 'tp_pt': pt, 'tp_eta': eta, 'region': cab.region(abs(eta)), 'trk': int(has),
                        'B': f_(inB), 'IOa': f_(inA & io), 'IOb': f_(inB & io), 'IOab': f_((inA | inB) & io), 'IO_unseeded': f_(io)})
    return pd.DataFrame(mus), pd.DataFrame(oth)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = ov.cuts()
    M, O = zip(*[one(*x.split('=', 1), hi, lo) for x in sys.argv[2:]])
    M = pd.concat(M, ignore_index=True); O = pd.concat(O, ignore_index=True)
    M.to_csv(f'{out}/per_muon.csv', index=False, float_format='%.4g'); O.to_csv(f'{out}/per_event.csv', index=False)
    M['ptbin'] = pd.cut(M.tp_pt, [2, 5, 10, 15, 30, 80, 1e4], right=False).astype(str)
    cols = ['B', 'IOa', 'IOb', 'IOab', 'IO_unseeded']
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    for by in (['sample'], ['sample', 'region'], ['sample', 'ptbin']):
        t = M.groupby(by).agg(muons=('trk', 'size'), with_track=('trk', 'sum'), **{c: (c, 'sum') for c in cols}).reset_index()
        t['B_or_IOa'] = M.assign(x=M.B | M.IOa).groupby(by).x.sum().values
        t.to_csv(f'{out}/muons_by_{"_".join(by)}.csv', index=False)
        P(f'\nPrompt muons found, per {by}'); P(t.to_string(index=False))
    e = O.groupby('sample').agg(events=('ev', 'size'), **{c: (c, 'mean') for c in cols + ['cands_a', 'cands_b', 'tracks']}).reset_index()
    e.to_csv(f'{out}/other_per_event.csv', index=False, float_format='%.4g')
    P('\nOther tracks (trk_tp < 0, pT > 2) passing, mean per event; cands_* = tracks inside the seed cones; tracks = all tracks pT > 2')
    P(e.round(3).to_string(index=False))
    rep.close()


if __name__ == '__main__':
    main()
