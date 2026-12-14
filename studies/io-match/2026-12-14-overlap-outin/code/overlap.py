#!/usr/bin/env python3
"""Which prompt muons does the inside-out matching find that the outside-in path (Path B) does not? (14 Dec 2026)

A. Yagil 14 Dec 2026 about 12:2x PT: "agree w recommendation 1. we can also check while at it it it was alrady found by the out-in.
(I suspect the out-in first may be the better place to start due to its relative sparcity is this correct?)"
Per prompt truth muon (pT > 2, |eta| < 2.4, r < 1 cm), probe-v11b pilot ntuples:
  B found     Path B as in studies/compare-ab/2026-12-13-v1 (chosen setup 'Bfix': L1 SA bypass list l1sb, prompt kind, OMTF surface
              ME2 with MB1 fallback): the muon's general track (tp_trk) is inside the windows of any l1sb SA. in_windows() imported
              from code/analysis/compare_ab_v1.py, unchanged.
  IO found    the muon's track (pT > 2) has >= 2 DT/CSC stations with a segment passing the PROVISIONAL cuts [choice]:
              track pT > 15: dx and dy cuts of studies/io-match/2026-12-14-dx-highpt (pT>15 q=0.995, tentative);
              track pT < 15: flat dx 99.5% and dy 99.5% of studies/io-match/2026-12-14-y-conditions-v2 (no low-pT selection yet).
  seed a      an L1 tracker muon with l1tk_tp == the muon (seed of the L1-seeded inside-out option a).
All events used (no cut is set here). usage: overlap.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))  # repo top
sys.path.insert(0, os.path.join(R, 'code/analysis'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-y-conditions/code'))
import compare_ab_v1 as cab
import y_conditions as v1
ST = {'DT1': (1, 1), 'DT2': (1, 2), 'DT3': (1, 3), 'DT4': (1, 4), 'CSC1': (2, 1), 'CSC2': (2, 2), 'CSC3': (2, 3), 'CSC4': (2, 4)}


def cuts():
    hp = pd.read_csv(os.path.join(R, 'studies/io-match/2026-12-14-dx-highpt/out/cuts.csv'))
    hp = hp[hp.tag == 'pT>15 q=0.995']
    hi = {ST[r.station]: (r.dx_cut, r.dy_cut if np.isfinite(r.dy_cut) else np.inf) for r in hp.itertuples()}
    v2 = os.path.join(R, 'studies/io-match/2026-12-14-y-conditions-v2/out')
    dx = pd.read_csv(f'{v2}/dx_cuts_flat.csv'); dy = pd.read_csv(f'{v2}/dy_cuts.csv'); dy = dy[dy.dx_form == 'flat']
    dyd = {r.station: r.dycut for r in dy.itertuples()}
    lo = {ST[r.station]: (r.dx_flat, dyd.get(r.station, np.inf)) for r in dx.itertuples()}
    return hi, lo


def one(lab, f, hi, lo):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size()
    nst = {k: v for k, v in nst.items()}
    br = ['trk_pt', 'trk_eta', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk', 'l1tk_tp'] + \
         [f'l1sb_{c}' for c in cab.SA_COLS]
    a = uproot.open(f)['probe/t'].arrays(br)
    rows = []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta)
        sa = cab.sa_dict(e, 'l1sb')
        inw = cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback')
        inB = inw.any(axis=0) if len(sa['pt']) else np.zeros(len(tpt), bool)
        l1tp = set(np.asarray(e.l1tk_tp).tolist())
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j])
            has = k >= 0 and tpt[k] > 2
            rows.append({'sample': lab, 'ev': ie, 'tp': j, 'tp_pt': pt, 'tp_eta': eta, 'region': cab.region(abs(eta)),
                         'trk': int(has), 'B': int(has and inB[k]), 'IO': int(has and nst.get((ie, k), 0) >= 2),
                         'seed_a': int(j in l1tp)})
    return pd.DataFrame(rows)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = cuts()
    df = pd.concat([one(*x.split('=', 1), hi, lo) for x in sys.argv[2:]], ignore_index=True)
    df.to_csv(f'{out}/per_muon.csv', index=False, float_format='%.4g')
    df['ptbin'] = pd.cut(df.tp_pt, [2, 5, 10, 15, 30, 80, 1e4], right=False).astype(str)
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    def tab(g):
        return pd.Series({'muons': len(g), 'with_track': g.trk.sum(), 'B': g.B.sum(), 'IO': g.IO.sum(), 'B_or_IO': (g.B | g.IO).sum(),
                          'IO_not_B': (g.IO & ~g.B.astype(bool)).sum(), 'B_not_IO': (g.B & ~g.IO.astype(bool)).sum(),
                          'IO_not_B_seed_a': (g.IO & ~g.B.astype(bool) & g.seed_a).sum()})
    for by in (['sample'], ['sample', 'region'], ['sample', 'ptbin']):
        t = df.groupby(by).apply(tab).reset_index()
        t.to_csv(f'{out}/overlap_by_{"_".join(by)}.csv', index=False)
        P(f'\nPer {by}: B = outside-in Path B found, IO = inside-out >= 2 stations (provisional cuts); IO_not_B_seed_a = of those, with an L1 tracker muon')
        P(t.to_string(index=False))
    rep.close()


if __name__ == '__main__':
    main()
