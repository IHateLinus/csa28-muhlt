#!/usr/bin/env python3
"""Barrel L1 tracker muon seeding: per prompt muon table (14 Dec 2026).

Question (A. Yagil, approved 14 Dec ~15:08 PT "do all as suggested"): why do low-pT barrel muons have no L1 tracker muon
in the dR < 0.02 cone (BsToMuMu barrel 2-5 GeV 19/202, studies/io-match/2026-12-14-lowpt-cuts-v1/out/seeding_eff.csv)?
Another seed, a looser cone, or an L1 issue?

Per prompt muon (tp_pt > 2, |tp_eta| < 2.4, production radius < 1 cm, as in lowpt-cuts-v1 and all muhlt studies):
  own track      tp_trk (general track truth-matched by hits); trk_pt, trk_eta at the origin. Region and pT bin use the
                 TRACK |eta| and pT (as seeding_eff.csv); truth values also stored.
  in cone        any L1 tracker muon (l1tk, release l1tTkMuonsGmt as stored in the RAW) within dR < 0.02 of the own track
                 at the origin (l1tk eta, phi vs trk eta, phi): the seeded inside-out rule (seeded_io.A_DR).
  dr_l1tk_any    min dR(own track, any l1tk). Also counts of l1tk within 0.1 and 0.3.
  own l1tk       l1tk whose L1 track has this muon as truth (l1tk_tp == tp index). dr_l1tk_own = min dR(own track, own l1tk).
  L1 track       tp_nl1trk: L1 tracks (l1tTTTracksFromTrackletEmulation:Level1TTTracks, the GMT tracker-muon input) whose
                 truth (TTTrackAssociationMap, findTrackingParticlePtr) is this muon. tp_l1trk_pt their highest pT.
  muon system    sim hits of the muon itself: tp_ndt, tp_nst_dt (distinct DT stations), tp_ncsc, tp_nst_csc, tp_nrpc,
                 tp_nst_rpc; has_simDT1/2 = tp_dt1_r / tp_dt2_r > -900 (mean position of own sim hits in MB1 / MB2).
  segments       io_seg rows of the own track (io_ch_trk == tp_trk) whose segment is owned by this muon (io_seg_tp == tp
                 index), per station MB1-MB4, ME1-ME4 (no dx cut, the 50 cm ntuple window). Also own segments attached to ANY
                 track (seg_any_*): a segment is only stored when some track was matched to it in the window.
  L1 SA          l1sb (GMT bypass list, prompt kind 0, pT > 0) and l1sa (release list): min over SA of the decided truth
                 rule distance (compare_ab_v1.truth_dr: dR between SA eta and truth eta at the vertex, SA phi and truth phi
                 at the SA's own station, barrel DT st1 else st2). Found when < 0.1 (SA_TRUTH_DR).
  event          n_l1tk in the event. The GMT keeps at most 12 tracker muons per event (TPS.cc, sort(..., 12)).
usage: build.py <outdir> <label>=<file> ...      Reads only. Writes <outdir>/per_muon.csv.gz, events.csv.gz. Deletes nothing.
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'code/analysis'))
import compare_ab_v1 as cab  # noqa: E402  (region, dphi, sa_dict, truth_dr, SA_TRUTH_DR copied there from sa_choice_v8)

A_DR = 0.02  # = seeded_io.A_DR (not imported: seeded_io pulls heavy loaders)
STN = {(1, 1): 'MB1', (1, 2): 'MB2', (1, 3): 'MB3', (1, 4): 'MB4', (2, 1): 'ME1', (2, 2): 'ME2', (2, 3): 'ME3', (2, 4): 'ME4'}
BR = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_q', 'tp_vx', 'tp_vy', 'tp_motherId', 'tp_trk',
      'tp_ndt', 'tp_nst_dt', 'tp_ncsc', 'tp_nst_csc', 'tp_nrpc', 'tp_nst_rpc', 'tp_nl1trk', 'tp_l1trk_pt',
      'l1tk_pt', 'l1tk_eta', 'l1tk_phi', 'l1tk_tp', 'l1tk_tp_pdg', 'l1tk_qual', 'l1tk_nst',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_tp']
BR += [f'tp_{s}_{c}' for s in ('dt1', 'dt2', 'csc1', 'csc2') for c in ('eta', 'phi', 'r')]
BR += [f'{p}_{c}' for p in ('l1sa', 'l1sb') for c in ('pt', 'eta', 'phi', 'tf', 'kind')]


def ptbin(x):
    for lo, hi in ((2, 3), (3, 5), (5, 10), (10, 20)):
        if lo <= x < hi:
            return f'{lo}-{hi}'
    return '>20' if x >= 20 else '<2'


def one(lab, f):
    a = uproot.open(f)['probe/t'].arrays(BR)
    rows, evs = [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi)
        le = np.asarray(e.l1tk_eta); lp = np.asarray(e.l1tk_phi); ltp = np.asarray(e.l1tk_tp)
        evs.append({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': int(e.evt), 'n_l1tk': len(le),
                    'l1tk_pt_min': float(np.min(e.l1tk_pt)) if len(le) else np.nan})
        # segments: per (track, station) own-segment counts
        chtrk = np.asarray(e.io_ch_trk); chdet = np.asarray(e.io_ch_det); chst = np.asarray(e.io_ch_st)
        sch = np.asarray(e.io_seg_ch); stp = np.asarray(e.io_seg_tp)
        sa = {p: cab.sa_dict(e, p) for p in ('l1sa', 'l1sb')}
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j])
            r = {'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': int(e.evt), 'tp': j, 'tp_pt': pt, 'tp_eta': eta,
                 'tp_q': int(e.tp_q[j]), 'tp_motherId': int(e.tp_motherId[j]), 'region_truth': cab.region(abs(eta)),
                 'trk': k, 'has_trk': int(k >= 0)}
            if k >= 0:
                r.update(trk_pt=float(tpt[k]), trk_eta=float(teta[k]), region=cab.region(abs(float(teta[k]))),
                         ptbin=ptbin(float(tpt[k])))
                if len(le):
                    dr = np.hypot(teta[k] - le, cab.dphi(tphi[k], lp))
                    i0 = int(np.argmin(dr))
                    r.update(dr_l1tk_any=float(dr[i0]), n_l1tk_01=int((dr < 0.1).sum()), n_l1tk_03=int((dr < 0.3).sum()),
                             near_l1tk_tp=int(ltp[i0]), near_l1tk_pdg=int(e.l1tk_tp_pdg[i0]), near_l1tk_pt=float(e.l1tk_pt[i0]))
                    own = np.where(ltp == j)[0]
                    if len(own):
                        i1 = own[np.argmin(dr[own])]
                        r.update(dr_l1tk_own=float(dr[i1]), own_l1tk_pt=float(e.l1tk_pt[i1]), own_l1tk_eta=float(le[i1]),
                                 own_l1tk_nst=int(e.l1tk_nst[i1]), own_l1tk_qual=int(e.l1tk_qual[i1]))
            else:
                r.update(trk_pt=np.nan, trk_eta=np.nan, region=cab.region(abs(eta)), ptbin=ptbin(pt))
            r.setdefault('dr_l1tk_any', np.inf); r.setdefault('n_l1tk_01', 0); r.setdefault('n_l1tk_03', 0)
            r.setdefault('dr_l1tk_own', np.inf)
            r['n_l1tk_own'] = int((ltp == j).sum())
            r['in_cone'] = int(r['dr_l1tk_any'] < A_DR)
            r['n_l1tk_event'] = len(le)
            for c in ('ndt', 'nst_dt', 'ncsc', 'nst_csc', 'nrpc', 'nst_rpc', 'nl1trk'):
                r[f'tp_{c}'] = int(e[f'tp_{c}'][j])
            r['tp_l1trk_pt'] = float(e.tp_l1trk_pt[j])
            for s in ('dt1', 'dt2', 'csc1', 'csc2'):
                r[f'has_sim_{s}'] = int(float(e[f'tp_{s}_r'][j]) > -900)
            own_any = stp == j
            for (d, s), nm in STN.items():
                seg_rows_ch = sch[own_any]
                r[f'seg_any_{nm}'] = int(((chdet[seg_rows_ch] == d) & (chst[seg_rows_ch] == s)).sum()) if len(seg_rows_ch) else 0
                if k >= 0 and len(seg_rows_ch):
                    r[f'seg_own_{nm}'] = int(((chtrk[seg_rows_ch] == k) & (chdet[seg_rows_ch] == d) & (chst[seg_rows_ch] == s)).sum())
                else:
                    r[f'seg_own_{nm}'] = 0
            ref = {'vtx': (eta, float(e.tp_phi[j]))}
            for s in ('dt1', 'dt2', 'csc1', 'csc2'):
                ref[s] = (float(e[f'tp_{s}_eta'][j]), float(e[f'tp_{s}_phi'][j]))
            for p in ('l1sa', 'l1sb'):
                d = [cab.truth_dr(sa[p], i, ref) for i in range(len(sa[p]['pt']))]
                b = int(np.argmin(d)) if d else -1
                r[f'dr_{p}'] = float(d[b]) if d else np.inf
                r[f'{p}_tf'] = int(sa[p]['tf'][b]) if d else -1
                r[f'{p}_pt'] = float(sa[p]['pt'][b]) if d else np.nan
            rows.append(r)
    print(f'{lab} {os.path.basename(f)}: {len(a)} events, {len(rows)} prompt muons', flush=True)
    return pd.DataFrame(rows), pd.DataFrame(evs)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    M, E = zip(*[one(*x.split('=', 1)) for x in sys.argv[2:]])
    M = pd.concat(M, ignore_index=True); E = pd.concat(E, ignore_index=True)
    M.to_csv(f'{out}/per_muon.csv.gz', index=False, float_format='%.5g')
    E.to_csv(f'{out}/events.csv.gz', index=False, float_format='%.5g')
    print('BUILD END', len(M), 'muons', len(E), 'events')


if __name__ == '__main__':
    main()
