#!/usr/bin/env python3
"""Objects per event of each step of the tentative muon path in MinBias PU200 (no signal muon), next to the signal samples.

Request: A. Yagil 14 Dec 2026 about 13:18 PT, "launch agents as said" (agent 2, MinBias fake rate of the path steps).
Definitions: imported unchanged from studies/io-match/2026-12-14-seeded-io/code/seeded_io.py.
  - seeded_io.one(...) is called as is. Its per-event counts (other tracks, trk_tp < 0, pT > 2) are the reference.
  - per_track() below repeats the per-event block of seeded_io.one line for line (inB, inA, io), and in addition writes one
    row per track with pT > 2 that passes B, IOa or IOb. Its per-event counts are asserted equal to seeded_io.one.
  B    outside-in Path B: track inside the windows of an l1sb prompt SA at its station (compare_ab_v1.in_windows, fallback).
  IOa  track within dR < seeded_io.A_DR (0.02) of an L1 tracker muon at the origin, and >= 2 DT/CSC stations passing cuts.
  IOb  B candidate and >= 2 DT/CSC stations.   IOab  IOa or IOb.
  A track is counted once per event, however many seeds it is near (any over seeds).
Truth: tp_ holds only muons of the signal interaction (bx 0, event 0) with pT > 0.5 (MuhltProbeNtuple.cc l. 476-482).
  trk_tp >= 0: track's best TP is such a muon. trk_tp < 0: anything else (pileup particle of any kind, a non-muon of the
  signal interaction, or no TP). For IOa tracks the pdgId of the L1 track of the nearest L1 tracker muon (l1tk_tp_pdg,
  any interaction) is kept as a proxy truth of the seed.
usage: minbias_fakes.py <outdir> <label>=<file> ...   (several files with the same label are one sample)
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio          # noqa: E402  (also sets up compare_ab_v1, y_conditions, overlap on sys.path)
cab, v1, ov = sio.cab, sio.v1, sio.ov


def per_track(lab, f, hi, lo):
    """Copy of the per-event block of seeded_io.one (unchanged cuts), plus per-track rows and seed counts."""
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size()
    nst = {k: v for k, v in nst.items()}
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy',
          'tp_trk', 'tp_motherId', 'l1tk_eta', 'l1tk_phi', 'l1tk_pt', 'l1tk_tp_pdg'] + [f'l1sb_{c}' for c in cab.SA_COLS]
    a = uproot.open(f)['probe/t'].arrays(br)
    trows, erows, prows = [], [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        sa = cab.sa_dict(e, 'l1sb')
        inB = (cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback').any(axis=0)
               if len(sa['pt']) else np.zeros(len(tpt), bool))
        le, lp = np.asarray(e.l1tk_eta), np.asarray(e.l1tk_phi)
        lpdg = np.asarray(e.l1tk_tp_pdg)
        if len(le):
            dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
            inA = (dr < sio.A_DR).any(axis=0) & (tpt > 2)
            near = dr.argmin(axis=0)
        else:
            inA = np.zeros(len(tpt), bool); near = np.full(len(tpt), -1)
        io = np.array([nst.get((ie, k), 0) >= 2 for k in range(len(tpt))]) & (tpt > 2)
        ns = np.array([nst.get((ie, k), 0) for k in range(len(tpt))])
        sel = (tpt > 2) & (inB | (inA & io))
        for k in np.flatnonzero(sel):
            trows.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': int(e.evt), 'trk': int(k),
                          'pt': float(tpt[k]), 'eta': float(teta[k]), 'trk_tp': int(ttp[k]), 'nst': int(ns[k]),
                          'B': int(inB[k]), 'IOa': int(inA[k] & io[k]), 'IOb': int(inB[k] & io[k]),
                          'IOab': int((inA[k] | inB[k]) & io[k]),
                          'seedA_pdg': int(lpdg[near[k]]) if inA[k] else 0})
        erows.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': int(e.evt),
                      'n_l1tk': len(le), 'n_l1tk_mu': int((np.abs(lpdg) == 13).sum()), 'n_l1sb_prompt': len(sa['pt']),
                      'cands_a': int(inA.sum()), 'cands_b': int(inB.sum()), 'tracks': int((tpt > 2).sum()),
                      'n_tp': len(e.tp_pt)})
        for j in range(len(e.tp_pt)):
            k = int(e.tp_trk[j])
            prows.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'tp_pt': float(e.tp_pt[j]),
                          'tp_eta': float(e.tp_eta[j]), 'tp_r': float(np.hypot(e.tp_vx[j], e.tp_vy[j])),
                          'motherId': int(e.tp_motherId[j]), 'trk': k, 'trk_pt': float(tpt[k]) if k >= 0 else np.nan,
                          'B': int(k >= 0 and inB[k]), 'IOa': int(k >= 0 and inA[k] and io[k]),
                          'IOb': int(k >= 0 and inB[k] and io[k]), 'IOab': int(k >= 0 and (inA[k] or inB[k]) and io[k])})
    return pd.DataFrame(trows), pd.DataFrame(erows), pd.DataFrame(prows)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = ov.cuts()
    T, E, P, REF = [], [], [], []
    for x in sys.argv[2:]:
        lab, f = x.split('=', 1)
        t, e, p = per_track(lab, f, hi, lo)
        _, oth = sio.one(lab, f, hi, lo)        # reference counts, seeded_io unchanged
        # cross-check: per-track rows with trk_tp < 0 reproduce seeded_io per-event counts exactly
        for c in ('B', 'IOa', 'IOb', 'IOab'):
            mine = (t[t.trk_tp < 0].groupby('ev')[c].sum().reindex(range(len(e)), fill_value=0).values
                    if len(t) else np.zeros(len(e), int))
            assert (mine == oth[c].values).all(), (lab, f, c)
        for c in ('cands_a', 'cands_b', 'tracks'):
            assert (e[c].values == oth[c].values).all(), (lab, f, c)
        print(f'{lab} {os.path.basename(f)}: {len(e)} events, cross-check with seeded_io.one OK', flush=True)
        oth['file'] = os.path.basename(f)
        T.append(t); E.append(e); P.append(p); REF.append(oth)
    pd.concat(T, ignore_index=True).to_csv(f'{out}/passing_tracks.csv', index=False, float_format='%.5g')
    pd.concat(E, ignore_index=True).to_csv(f'{out}/per_event_seeds.csv', index=False)
    pd.concat(P, ignore_index=True).to_csv(f'{out}/truth_muons.csv', index=False, float_format='%.5g')
    pd.concat(REF, ignore_index=True).to_csv(f'{out}/per_event_seeded_io_one.csv', index=False)
    print('RUN END ok')


if __name__ == '__main__':
    main()
