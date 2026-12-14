#!/usr/bin/env python3
"""Question A: second general tracks accepted next to a real prompt muon (14 Dec 2026).

Request: A. Yagil 14 Dec 2026 about 15:08 PT, "do all as suggested" (two small questions, this is the first).
Definitions imported unchanged from studies/io-match/2026-12-14-seeded-io/code/seeded_io.py.
per_event() below repeats the per-event block of seeded_io.one line for line (inB, inA, io), and keeps per-track flags.
Its per-event counts of other tracks (trk_tp < 0, pT > 2) are asserted equal to seeded_io.one, as minbias_fakes.py does.
  outside-in : track pT > 2 inside the windows of an l1sb prompt SA muon at its station           = seeded_io "B"
  inside-out : track pT > 2 within dR < 0.02 of an L1 tracker muon and >= 2 DT/CSC stations passing = seeded_io "IOa"
  either     : outside-in or inside-out
Real prompt muon: tp_ entry with pT > 2, |eta| < 2.4, production radius < 1 cm (seeded_io selection), and with its own
track (tp_trk >= 0 and that track pT > 2). dR to other tracks is taken at the origin from the own track (trk_eta, trk_phi).
Other track: any track pT > 2 other than the own track with trk_tp < 0 or trk_tp != this muon's tp index.
Split: other_unmatched (trk_tp < 0), other_tp (trk_tp >= 0, another tp_ entry).
usage: dup_near_muons.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio          # noqa: E402
cab, v1, ov = sio.cab, sio.v1, sio.ov
DRS = (0.1, 0.3)
PATHS = ('outside_in', 'inside_out', 'either')


def per_event(lab, f, hi, lo):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size()
    nst = {k: v for k, v in nst.items()}
    br = ['trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk',
          'l1tk_eta', 'l1tk_phi'] + [f'l1sb_{c}' for c in cab.SA_COLS]
    a = uproot.open(f)['probe/t'].arrays(br)
    mus, trk_rows, ev_rows = [], [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        sa = cab.sa_dict(e, 'l1sb')
        inB = (cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback').any(axis=0)
               if len(sa['pt']) else np.zeros(len(tpt), bool))
        le, lp = np.asarray(e.l1tk_eta), np.asarray(e.l1tk_phi)
        if len(le):
            dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
            inA = (dr < sio.A_DR).any(axis=0) & (tpt > 2)
        else:
            inA = np.zeros(len(tpt), bool)
        io = np.array([nst.get((ie, k), 0) >= 2 for k in range(len(tpt))]) & (tpt > 2)
        # --- end of the copied block ---
        acc = {'outside_in': (tpt > 2) & inB, 'inside_out': (tpt > 2) & inA & io}
        acc['either'] = acc['outside_in'] | acc['inside_out']
        oo = (ttp < 0) & (tpt > 2)
        ev_rows.append({'sample': lab, 'ev': ie, 'B': int((oo & inB).sum()), 'IOa': int((oo & inA & io).sum())})
        # prompt muons with own track
        own = []
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j]); has = k >= 0 and tpt[k] > 2
            row = {'sample': lab, 'ev': ie, 'tp': j, 'tp_pt': pt, 'tp_eta': eta, 'region': cab.region(abs(eta)), 'own_trk': int(has)}
            if has:
                own.append((j, k))
                d = np.hypot(teta - teta[k], cab.dphi(tphi, tphi[k]))
                other = (tpt > 2) & (np.arange(len(tpt)) != k) & ((ttp < 0) | (ttp != j))
                for p in PATHS:
                    row[f'own_{p}'] = int(acc[p][k])
                    for R_ in DRS:
                        sel = other & acc[p] & (d < R_)
                        row[f'n_{p}_{R_}'] = int(sel.sum())
                        row[f'n_{p}_{R_}_unmatched'] = int((sel & (ttp < 0)).sum())
                        row[f'n_{p}_{R_}_tp'] = int((sel & (ttp >= 0)).sum())
            mus.append(row)
        # accepted tracks with trk_tp < 0 (seeded_io "other"): distance to the nearest prompt muon own track
        for k in np.flatnonzero(oo & acc['either']):
            if own:
                ks = np.array([kk for _, kk in own])
                d = np.hypot(teta[ks] - teta[k], cab.dphi(tphi[ks], tphi[k]))
                im = int(d.argmin()); dmin = float(d[im]); jn = own[im][0]
            else:
                dmin, jn = np.nan, -1
            trk_rows.append({'sample': lab, 'ev': ie, 'trk': int(k), 'pt': float(tpt[k]), 'eta': float(teta[k]),
                             'phi': float(tphi[k]), 'outside_in': int(acc['outside_in'][k]), 'inside_out': int(acc['inside_out'][k]),
                             'dr_nearest_mu': dmin, 'nearest_tp': jn, 'n_prompt_mu_with_trk': len(own)})
    return pd.DataFrame(mus), pd.DataFrame(trk_rows), pd.DataFrame(ev_rows)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = ov.cuts()
    M, T = [], []
    for x in sys.argv[2:]:
        lab, f = x.split('=', 1)
        m, t, e = per_event(lab, f, hi, lo)
        mref, oth = sio.one(lab, f, hi, lo)
        for c in ('B', 'IOa'):
            assert (e[c].values == oth[c].values).all(), (lab, c)
        # per-muon flags reproduce seeded_io.one per muon (same order of muons)
        assert len(m) == len(mref) and (m.own_trk.values == mref.trk.values).all(), (lab, 'muons')
        mm = m.fillna({'own_outside_in': 0, 'own_inside_out': 0})
        assert (mm.own_outside_in.values.astype(int) == mref.B.values).all(), (lab, 'own B')
        assert (mm.own_inside_out.values.astype(int) == mref.IOa.values).all(), (lab, 'own IOa')
        # the per-track table reproduces the same counts
        for c, p in (('B', 'outside_in'), ('IOa', 'inside_out')):
            mine = t.groupby('ev')[p].sum().reindex(range(len(e)), fill_value=0).values if len(t) else np.zeros(len(e), int)
            assert (mine == oth[c].values).all(), (lab, c, 'per-track')
        print(f'{lab}: {len(e)} events, {len(m)} prompt muons, cross-check with seeded_io.one OK', flush=True)
        m['file'] = os.path.basename(f); t['file'] = os.path.basename(f)
        M.append(m); T.append(t)
    M = pd.concat(M, ignore_index=True); T = pd.concat(T, ignore_index=True)
    M.to_csv(f'{out}/per_muon.csv', index=False, float_format='%.5g')
    T.to_csv(f'{out}/accepted_other_tracks.csv', index=False, float_format='%.5g')
    print('RUN END ok')


if __name__ == '__main__':
    main()
