#!/usr/bin/env python3
"""Per-candidate table for a first cut-based low-pT selection of inside-out candidates seeded by L1 tracker muons (14 Dec 2026).

Request: A. Yagil 14 Dec 2026 ~14:50 PT "do all in parallel" (item 3, first cut-based low-pT selection). Low-pT edge 10 GeV
(~14:15 PT). Real = prompt signal muons. Background = everything else, decays in flight and pileup muons included (~13:38 PT).

Candidate  general track with 2 <= trk_pt < 10 GeV, |trk_eta| < 2.4, within dR < seeded_io.A_DR (0.02) of an L1 tracker muon
           at the origin (same cone as studies/io-match/2026-12-14-seeded-io). The seed = the L1 tracker muon nearest in dR.
Station    DT (MB1-4) or CSC (ME1-4) station crossed by the track. It passes when a segment in it passes the provisional cuts
           of seeded_io (overlap.cuts(), track pT < 15 branch: flat 99.5% |dx| and |dy| of y-conditions-v2), unchanged.
Best seg   per station, the passing segment with the smallest |dx|. Its |dx|, |pull x| (io_seg_pullx, NaN when not stored),
           |dy| (only when the segment measures y), hits (io_seg_nhit).
nseg       per station, all segments in the 50 cm ntuple window (no cut), the shower proxy available in v11b.
Class      real: trk_tp >= 0, that signal muon is prompt (tp_pt > 2, |tp_eta| < 2.4, r < 1 cm) and the track is its tp_trk.
           sig_nonprompt: trk_tp >= 0 otherwise. other: trk_tp < 0. In MinBias every candidate is background.
Loaders imported unchanged: y_conditions.load (segments), seeded_io (A_DR, overlap cuts), compare_ab_v1 (region, dphi).
Also writes per prompt muon (own track 2-10 GeV, |eta| < 2.4) whether its track is a candidate (seeding efficiency).
usage: build.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio  # noqa: E402
v1, ov, cab = sio.v1, sio.ov, sio.cab
PTLO, PTHI = 2.0, 10.0
SNAME = {(1, 1): 'MB1', (1, 2): 'MB2', (1, 3): 'MB3', (1, 4): 'MB4', (2, 1): 'ME1', (2, 2): 'ME2', (2, 3): 'ME3', (2, 4): 'ME4'}


def one(lab, f, lo):
    s, _, _ = v1.load(lab, f)
    a2 = uproot.open(f)['probe/t'].arrays(['io_seg_pullx', 'io_seg_nhit'])
    px = np.asarray(ak.flatten(a2.io_seg_pullx)).astype(float); nh = np.asarray(ak.flatten(a2.io_seg_nhit)).astype(int)
    assert len(px) >= s.index.max() + 1
    s['apx'] = np.where(px[s.index.values] > -998, np.abs(px[s.index.values]), np.nan)  # same row mapping as lowpt-v1
    s['nhit'] = nh[s.index.values]
    C = np.array([lo[(d, t)] for d, t in zip(s.det, s.st)])
    s['ok'] = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    key = ['ev', 'trk', 'det', 'st']
    nseg = s.groupby(key).size().rename('nseg')
    p = s[s.ok]
    best = p.loc[p.groupby(key).dx.idxmin(), key + ['dx', 'apx', 'dy', 'measy', 'nhit']].set_index(key)
    best['dy'] = np.where(best.measy, best.dy, np.nan)
    st = pd.concat([nseg, best], axis=1).reset_index()
    st['passed'] = st.dx.notna()
    st['station'] = [SNAME[(d, t)] for d, t in zip(st.det, st.st)]
    stg = {k: g for k, g in st.groupby(['ev', 'trk'])}

    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk',
          'l1tk_pt', 'l1tk_eta', 'l1tk_phi', 'l1tk_qual', 'l1tk_nst', 'l1tk_tp_pdg']
    a = uproot.open(f)['probe/t'].arrays(br)
    rows, srows, mus = [], [], []
    for ie in range(len(a)):
        e = a[ie]; evt = int(e.evt)
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        le, lp = np.asarray(e.l1tk_eta), np.asarray(e.l1tk_phi)
        tpp, tpe = np.asarray(e.tp_pt), np.asarray(e.tp_eta); tpr = np.hypot(np.asarray(e.tp_vx), np.asarray(e.tp_vy))
        tptrk = np.asarray(e.tp_trk)
        if len(le) and len(tpt):
            dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
            near = dr.argmin(axis=0); drmin = dr.min(axis=0)
        else:
            near = np.zeros(len(tpt), int); drmin = np.full(len(tpt), np.inf)
        cand = (drmin < sio.A_DR) & (tpt >= PTLO) & (tpt < PTHI) & (np.abs(teta) < 2.4)
        # prompt muons, seeding efficiency
        for j in range(len(tpp)):
            if not (tpp[j] > 2 and abs(tpe[j]) < 2.4 and tpr[j] < 1):
                continue
            k = int(tptrk[j])
            if k < 0 or not (PTLO <= tpt[k] < PTHI and abs(teta[k]) < 2.4):
                continue
            mus.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': evt, 'trk': k, 'tp_pt': float(tpp[j]),
                        'pt': float(tpt[k]), 'eta': float(teta[k]), 'region': cab.region(abs(float(teta[k]))),
                        'dr_l1tk': float(drmin[k]), 'candidate': int(bool(cand[k]))})
        for k in np.where(cand)[0]:
            tp = int(ttp[k])
            if tp >= 0:
                prompt = tpp[tp] > 2 and abs(tpe[tp]) < 2.4 and tpr[tp] < 1 and int(tptrk[tp]) == k
                cls = 'real' if prompt else 'sig_nonprompt'
            else:
                cls = 'other'
            j = int(near[k])
            r = {'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': evt, 'parity': 'even' if evt % 2 == 0 else 'odd',
                 'trk': int(k), 'cls': cls, 'pt': float(tpt[k]), 'eta': float(teta[k]), 'region': cab.region(abs(float(teta[k]))),
                 'ptbin': '2-5' if tpt[k] < 5 else '5-10', 'dr_l1tk': float(drmin[k]), 'l1tk_pt': float(e.l1tk_pt[j]),
                 'l1tk_qual': int(e.l1tk_qual[j]), 'l1tk_nst': int(e.l1tk_nst[j]), 'l1tk_tp_pdg': int(e.l1tk_tp_pdg[j])}
            g = stg.get((ie, int(k)))
            pas = g[g.passed] if g is not None else None
            r['nst_window'] = 0 if g is None else len(g)
            r['npass'] = 0 if pas is None else len(pas)
            r['inner'] = int(pas.st.min()) if r['npass'] else 0
            r['outer'] = int(pas.st.max()) if r['npass'] else 0
            r['nseg_window'] = 0 if g is None else int(g.nseg.sum())
            for nm in SNAME.values():
                h = g[g.station == nm] if g is not None else None
                ok = h is not None and len(h) and bool(h.passed.iloc[0])
                r[f'pass_{nm}'] = int(ok)
                r[f'nseg_{nm}'] = int(h.nseg.iloc[0]) if h is not None and len(h) else 0
                for v in ('dx', 'apx', 'dy', 'nhit'):
                    r[f'{v}_{nm}'] = float(h[v].iloc[0]) if ok else np.nan
            rows.append(r)
            if g is not None:
                for t in g.itertuples():
                    srows.append({'sample': lab, 'file': r['file'], 'ev': ie, 'evt': evt, 'trk': int(k), 'cls': cls,
                                  'station': t.station, 'det': t.det, 'st': t.st, 'nseg': t.nseg, 'passed': int(t.passed),
                                  'dx': t.dx, 'apx': t.apx, 'dy': t.dy, 'nhit': t.nhit})
    print(f'{lab} {os.path.basename(f)}: {len(a)} events, {len(rows)} candidates, {len(mus)} prompt muons with track 2-10 GeV',
          flush=True)
    ev = pd.DataFrame({'sample': lab, 'file': os.path.basename(f), 'ev': np.arange(len(a)), 'evt': np.asarray(a.evt).astype(int)})
    return pd.DataFrame(rows), pd.DataFrame(srows), pd.DataFrame(mus), ev


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    _, lo = ov.cuts()
    print('provisional cuts below 15 GeV (|dx|, |dy| cm):', {SNAME[k]: v for k, v in lo.items()}, flush=True)
    T, S, M, E = zip(*[one(*x.split('=', 1), lo) for x in sys.argv[2:]])
    pd.concat(E, ignore_index=True).to_csv(f'{out}/events.csv', index=False)
    T = pd.concat(T, ignore_index=True); S = pd.concat(S, ignore_index=True); M = pd.concat(M, ignore_index=True)
    T.to_csv(f'{out}/candidates.csv.gz', index=False, float_format='%.5g')
    S.to_csv(f'{out}/candidate_stations.csv.gz', index=False, float_format='%.5g')
    M.to_csv(f'{out}/prompt_muons_seeding.csv', index=False, float_format='%.5g')
    print(T.groupby(['sample', 'cls', 'region', 'ptbin']).size().to_string())
    print('BUILD END')


if __name__ == '__main__':
    main()
