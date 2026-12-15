#!/usr/bin/env python3
"""pT-binned inside-out station windows (15 Dec 2026): extraction. NOT CHECKED.

Request A. Yagil 15 Dec 2026 12:42-12:50 PT, "this is bad. we already saw that we need diff treatment of 3-4, 4-5, 5-10,
10-200, >200", "window size will differ a lot". Study README: ../README.md.

Writes, per sample set, the inputs from which every window set is applied offline (analyze_ptw.py):
  segments.csv.gz every DT/CSC segment row of y_conditions.load() (imported unchanged): residuals |dx|, |dy| of the segment to
                the track in the chamber (io_seg_dx, io_seg_dy), measy (CSC, or DT with z), own (io_seg_tp == trk_tp),
                cls (0 = track not linked to truth, 1 = prompt truth muon pT > 2, |eta| < 2.4, r < 1 cm, 2 = other truth)
  tracks.csv.gz every track with pT > 2 that has >= 1 DT/CSC segment row or is inside outside-in windows (B):
                pt, eta, trk_tp, B, in_l1tkc1_c025 and dr_l1tkc1 (L1 tracker muons of the l1-patch-test dump, variant c1)
  per_muon.csv.gz prompt truth muons (pT > 2, |eta| < 2.4, r < 1 cm) with their track index and track pT
  per_event.csv.gz one row per event
Definitions copied unchanged from studies/io-match/2026-12-15-overall-eff-coord2/code/extract_overall_dump.py:
  B (compare_ab_v1.in_windows, l1sb, 'fallback'), the l1tkc1 dump reading and the 0.025 cone, the prompt truth definition.
The station-pass flags (io) are NOT computed here; they depend on the window set and are computed in analyze_ptw.py.
usage: extract_ptw.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'code/analysis'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-y-conditions/code'))
import compare_ab_v1 as cab     # noqa: E402
import y_conditions as v1        # noqa: E402

DUMP = '/ceph/users/yagil/muhlt/l1test/out-patch/all'
CONE = 0.025                    # A. Yagil 14 Dec about 16:24 PT "Dr<0.025 cone."
SEGCOLS = ['ev', 'evt', 'trk', 'det', 'st', 'dx', 'dy', 'measy', 'own', 'cls', 'trk_pt', 'trk_eta']


def one(lab, f):
    s, _, _ = v1.load(lab, f)
    fb = os.path.basename(f)
    seg = s[SEGCOLS].copy()
    seg['measy'] = seg.measy.astype(int); seg['own'] = seg.own.astype(int)
    seg.insert(0, 'file', fb); seg.insert(0, 'sample', lab)
    hasseg = set(zip(s.ev.values, s.trk.values))
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy',
          'tp_trk'] + [f'l1sb_{c}' for c in cab.SA_COLS]
    a = uproot.open(f)['probe/t'].arrays(br)
    dpath = f"{DUMP}/{lab}/{fb.replace('.root', '')}_tkmu.csv"
    d = pd.read_csv(dpath, usecols=['evt', 'coll', 'phEta', 'phPhi', 'phPt'])
    devt = set(pd.read_csv(dpath.replace('_tkmu.csv', '_stubs.csv'), usecols=['evt']).evt) | set(d.evt)
    assert not (devt - set(int(x) for x in a['evt'])), 'dump has events the ntuple lacks'
    c1 = {ev: (x.phEta.values, x.phPhi.values) for ev, x in d[d['coll'] == 'c1'].groupby('evt')}
    E0 = (np.zeros(0), np.zeros(0))
    mus, trk, evs = [], [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        sa = cab.sa_dict(e, 'l1sb')
        inB = (cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback').any(axis=0)
               if len(sa['pt']) else np.zeros(len(tpt), bool))
        le, lp = c1.get(int(e.evt), E0)
        if len(le):
            dmin = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None])).min(axis=0)
        else:
            dmin = np.full(len(tpt), np.inf)
        evs.append({'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'n_l1tkc1': len(le),
                    'tracks_pt3': int((tpt > 3).sum())})
        hs = np.array([(ie, k) in hasseg for k in range(len(tpt))], bool)
        for k in np.flatnonzero((tpt > 2) & (hs | inB)):
            trk.append({'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'trk': int(k), 'pt': float(tpt[k]),
                        'eta': float(teta[k]), 'trk_tp': int(ttp[k]), 'B': int(inB[k]),
                        'in_l1tkc1_c025': int(dmin[k] < CONE), 'dr_l1tkc1': float(dmin[k])})
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j])
            mus.append({'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'tp_pt': pt, 'tp_eta': eta,
                        'region': cab.region(abs(eta)), 'trk': k, 'trk_pt': float(tpt[k]) if k >= 0 else np.nan})
    return seg, pd.DataFrame(mus), pd.DataFrame(trk), pd.DataFrame(evs)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    S, M, T, E = [], [], [], []
    for x in sys.argv[2:]:
        lab, f = x.split('=', 1)
        s, m, t, e = one(lab, f)
        print(f'{lab} {os.path.basename(f)}: {len(e)} events, {len(m)} prompt muons, {len(t)} tracks, {len(s)} segment rows', flush=True)
        S.append(s); M.append(m); T.append(t); E.append(e)
    pd.concat(S, ignore_index=True).to_csv(f'{out}/segments.csv.gz', index=False, float_format='%.6g')
    pd.concat(M, ignore_index=True).to_csv(f'{out}/per_muon.csv.gz', index=False, float_format='%.6g')
    pd.concat(T, ignore_index=True).to_csv(f'{out}/tracks.csv.gz', index=False, float_format='%.6g')
    pd.concat(E, ignore_index=True).to_csv(f'{out}/per_event.csv.gz', index=False)
    print('EXTRACT END ok', flush=True)


if __name__ == '__main__':
    main()
