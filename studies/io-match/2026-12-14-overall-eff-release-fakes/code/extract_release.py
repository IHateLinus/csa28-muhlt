#!/usr/bin/env python3
"""Overall efficiency with the release HLT muons and fake rates (14 Dec 2026). NOT CHECKED, candidate.

Copy of studies/io-match/2026-12-14-overall-eff/code/extract_overall.py. Every output of that script is written
unchanged (per_muon.csv byte-identical on the same files; tracks.csv and per_event.csv keep all old columns in the same
order). Added:
  tracks.csv      extra columns at the end, truth of each stored track:
                    tm_prompt / tm_dif   number of truth muons (tp_*) with tp_trk == this track (the link the
                                         efficiency uses) whose production radius is < 1 cm / >= 1 cm (any pT, any eta)
                    trk_tp_r             production radius of the muon trk_tp points to (reco-to-sim link; nan if none)
                    dr_tp_j, dr_tp, dr_tp_r  nearest truth muon (any radius, any pT) to the track at the vertex
                                         (track eta, phi against tp eta, phi), its dR and production radius
  release.csv     one row per hltPhase2L3Muons object (l3_*): pt, eta, phi, q, type, nearest truth muon (any radius,
                  any pT) at the vertex: dr_tp_j, dr_tp, dr_tp_r, dr_tp_pt (rule of code/analysis/compare_ab_v1.py build)
  release_mu.csv  one row per prompt truth muon of per_muon.csv (same order): for the release, the nearest l3 object
                  with l3_pt > 3 and with any pT: dR and its pT, and the count within 0.025 and 0.05.
-- original docstring follows --
Overall efficiency study (14 Dec 2026): per-muon, per-track and per-event tables from probe v13 ntuples.

Copy of studies/io-match/2026-12-14-seeded-io-postfix/code/extract_postfix.py (unchanged definitions), with extra
per-muon columns used only to label why a muon is missed (overall-eff README, "Causes"):
  tp_index, tp_nst_dt, tp_nst_csc, tp_nl1trk, tp_l1trk_pt      truth: sim stations reached, L1 tracks linked to the muon
  tkfix_linked, tkfix_link_pt, tkfix_link_dr_trk                fixed L1 tracker muon whose L1 track is linked to the muon
  sa_reach, sa_dr, sa_pt, sa_tf, sa_deta, sa_dphi, sa_surf      nearest l1sb prompt SA by rule R1 (compare_ab_v1.truth_dr,
                                                                dR < 0.1); deta/dphi of the muon's track to that SA as the
                                                                window test computes them; sa_surf = track has a surface position
  sa_win_deta                                                   eta window of that SA's track finder
Originally copied from studies/io-match/2026-12-14-seeded-io/code/seeded_io.py (function one) and
studies/io-match/2026-12-14-minbias-fakes/code/minbias_fakes.py (function per_track). Every definition is kept except:
  - the L1 tracker muon cone (A_DR in analyze_postfix.py, 0.025; here both 0.02 and 0.025 are evaluated),
  - the track pT threshold (PT_MIN in analyze_postfix.py, 3 GeV; here flags are stored for every track with pT > 2,
    the threshold is applied in the analysis so the 2-3 GeV loss can be shown),
  - the L1 tracker muon collection: l1tk_* (released) and l1tkfix_* (barrel stub eta fix), chosen with --l1.
Kept unchanged (from seeded_io.py):
  - outside-in (B): track inside the windows of an l1sb prompt SA muon at its station (compare_ab_v1.in_windows, fallback).
  - inside-out station requirement (io): >= 2 DT/CSC stations with a segment passing the provisional cuts of
    overlap.cuts() (pT > 15 tentative cuts, below 15 loose flat 99.5% dx and dy).
  - seeded inside-out with collection c and cone r: track within dR < r of an object of c at the origin, and io.
  - prompt truth muon: tp_pt > 2, |tp_eta| < 2.4, production radius < 1 cm. Its track: tp_trk.
The ntuple runs the inside-out builder only on tracks with pT > 2 (release setting) and propagates only tracks with
pT > 2 to the muon surfaces (trkPtMinOTS), so no method can find a track below 2 GeV.
Outputs (one row each):
  per_muon.csv      prompt truth muon, flags of its track (0 when no track)
  tracks.csv        every track with pT > 2 that is inside a seed (B windows, or any cone 0.025 of either collection)
                    and passes B or has >= 1 station; flags, trk_tp (truth: < 0 = not a signal-interaction muon)
  per_event.csv     seeds and tracks per event
usage: extract_postfix.py [--l1 l1tk,l1tkfix] <outdir> <label>=<file> ...  (several files with one label are one sample)
"""
import sys, os, argparse
import numpy as np, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'code/analysis'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-y-conditions/code'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-overlap-outin/code'))
import compare_ab_v1 as cab     # noqa: E402
import y_conditions as v1        # noqa: E402
import overlap as ov             # noqa: E402

CONES = {'c020': 0.02, 'c025': 0.025}   # 0.02 = pre-fix studies; 0.025 = A. Yagil 14 Dec about 16:24 PT "Dr<0.025 cone."
PT_STORE = 2.0                          # tracks stored from 2 GeV (the old threshold) so the analysis can apply 2 or 3


def one(lab, f, hi, lo, colls):
    s, m, o = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    ok = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    nst = s[ok][['ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['ev', 'trk']).size()
    nst = {k: v for k, v in nst.items()}
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'trk_mb1_phi', 'trk_me2_phi', 'tp_pt', 'tp_eta', 'tp_phi',
          'tp_vx', 'tp_vy', 'tp_trk', 'tp_motherId', 'tp_nst_dt', 'tp_nst_csc', 'tp_nl1trk', 'tp_l1trk_pt']
    br += [f'tp_{st}_{c}' for st in ('dt1', 'dt2', 'csc1', 'csc2') for c in ('eta', 'phi')]
    br += [f'l1sb_{c}' for c in cab.SA_COLS] + ['l1tkfix_tp', 'l1tkfix_pt']
    br += ['l3_pt', 'l3_eta', 'l3_phi', 'l3_q', 'l3_type']
    br += [f'{c}_{x}' for c in colls for x in ('eta', 'phi', 'pt', 'tp_pdg')]
    a = uproot.open(f)['probe/t'].arrays(br)
    fb = os.path.basename(f)
    mus, trk, evs, rel, rel_mu = [], [], [], [], []
    for ie in range(len(a)):
        e = a[ie]
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        sa = cab.sa_dict(e, 'l1sb')
        inB = (cab.in_windows(sa, tpt, teta, np.asarray(e.trk_mb1_phi), np.asarray(e.trk_me2_phi), 'fallback').any(axis=0)
               if len(sa['pt']) else np.zeros(len(tpt), bool))
        ns = np.array([nst.get((ie, k), 0) for k in range(len(tpt))], int)
        io = ns >= 2
        flags = {'inB': inB}
        ev = {'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'n_l1sb_prompt': len(sa['pt']),
              'tracks_pt2': int((tpt > 2).sum()), 'tracks_pt3': int((tpt > 3).sum()), 'n_tp': len(e.tp_pt)}
        for c in colls:
            le, lp = np.asarray(e[f'{c}_eta']), np.asarray(e[f'{c}_phi'])
            ev[f'n_{c}'] = len(le)
            if len(le):
                dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
                dmin = dr.min(axis=0)
            else:
                dmin = np.full(len(tpt), np.inf)
            for cn, cv in CONES.items():
                flags[f'in_{c}_{cn}'] = dmin < cv
                ev[f'cands_{c}_{cn}'] = int(((dmin < cv) & (tpt > 2)).sum())
            flags[f'dr_{c}'] = dmin
        evs.append(ev)
        # added: truth muons linked to each track by tp_trk (sim-to-reco, best quality), split prompt / decay in flight
        tpr = np.hypot(np.asarray(e.tp_vx, float), np.asarray(e.tp_vy, float))
        tptrk = np.asarray(e.tp_trk, int)
        tpeta = np.asarray(e.tp_eta, float); tpphi = np.asarray(e.tp_phi, float); tppt = np.asarray(e.tp_pt, float)
        l3pt = np.asarray(e.l3_pt, float); l3eta = np.asarray(e.l3_eta, float); l3phi = np.asarray(e.l3_phi, float)
        l3q = np.asarray(e.l3_q, int); l3ty = np.asarray(e.l3_type, int)
        for i3 in range(len(l3pt)):
            d = np.hypot(l3eta[i3] - tpeta, cab.dphi(l3phi[i3], tpphi)) if len(tpeta) else np.zeros(0)
            jn = int(np.argmin(d)) if len(d) else -1
            rel.append({'sample': lab, 'file': fb, 'ev': ie, 'l3': i3, 'pt': l3pt[i3], 'eta': l3eta[i3], 'phi': l3phi[i3],
                        'q': int(l3q[i3]), 'type': int(l3ty[i3]), 'dr_tp_j': jn,
                        'dr_tp': float(d[jn]) if jn >= 0 else np.nan, 'dr_tp_r': float(tpr[jn]) if jn >= 0 else np.nan,
                        'dr_tp_pt': float(tppt[jn]) if jn >= 0 else np.nan})
        anyseed = inB.copy()
        for c in colls:
            anyseed |= flags[f'in_{c}_c025']
        sel = (tpt > PT_STORE) & anyseed & (inB | (ns >= 1))
        for k in np.flatnonzero(sel):
            r = {'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'trk': int(k), 'pt': float(tpt[k]),
                 'eta': float(teta[k]), 'trk_tp': int(ttp[k]), 'nst': int(ns[k]), 'io': int(io[k]), 'B': int(inB[k])}
            for c in colls:
                for cn in CONES:
                    r[f'in_{c}_{cn}'] = int(flags[f'in_{c}_{cn}'][k])
                r[f'dr_{c}'] = float(flags[f'dr_{c}'][k])
            jp = np.flatnonzero((tptrk == k) & (tpr < 1)); jd = np.flatnonzero((tptrk == k) & (tpr >= 1))
            r['tm_prompt'] = len(jp); r['tm_dif'] = len(jd)
            r['trk_tp_r'] = float(tpr[ttp[k]]) if ttp[k] >= 0 else np.nan
            d = np.hypot(teta[k] - tpeta, cab.dphi(tphi[k], tpphi)) if len(tpeta) else np.zeros(0)
            jn = int(np.argmin(d)) if len(d) else -1
            r['dr_tp_j'] = jn; r['dr_tp'] = float(d[jn]) if jn >= 0 else np.nan
            r['dr_tp_r'] = float(tpr[jn]) if jn >= 0 else np.nan
            trk.append(r)
        for j in range(len(e.tp_pt)):
            pt, eta = float(e.tp_pt[j]), float(e.tp_eta[j])
            if not (pt > 2 and abs(eta) < 2.4 and np.hypot(float(e.tp_vx[j]), float(e.tp_vy[j])) < 1):
                continue
            k = int(e.tp_trk[j]); has = k >= 0
            r = {'sample': lab, 'file': fb, 'ev': ie, 'evt': int(e.evt), 'tp_pt': pt, 'tp_eta': eta,
                 'tp_phi': float(e.tp_phi[j]), 'motherId': int(e.tp_motherId[j]), 'region': cab.region(abs(eta)),
                 'trk': k, 'trk_pt': float(tpt[k]) if has else np.nan, 'nst': int(ns[k]) if has else 0,
                 'io': int(has and io[k]), 'B': int(has and inB[k])}
            for c in colls:
                for cn in CONES:
                    r[f'in_{c}_{cn}'] = int(has and flags[f'in_{c}_{cn}'][k])
                r[f'dr_{c}'] = float(flags[f'dr_{c}'][k]) if has else np.nan
            # cause labels (overall-eff): truth reach and the nearest SA by rule R1
            r.update({'tp_index': j, 'tp_nst_dt': int(e.tp_nst_dt[j]), 'tp_nst_csc': int(e.tp_nst_csc[j]),
                      'tp_nl1trk': int(e.tp_nl1trk[j]), 'tp_l1trk_pt': float(e.tp_l1trk_pt[j])})
            lk = np.flatnonzero(np.asarray(e.l1tkfix_tp) == j)
            r['tkfix_linked'] = len(lk)
            r['tkfix_link_pt'] = float(np.asarray(e.l1tkfix_pt)[lk].max()) if len(lk) else np.nan
            if len(lk) and has:
                le, lp = np.asarray(e.l1tkfix_eta)[lk], np.asarray(e.l1tkfix_phi)[lk]
                r['tkfix_link_dr_trk'] = float(np.hypot(teta[k] - le, cab.dphi(tphi[k], lp)).min())
            else:
                r['tkfix_link_dr_trk'] = np.nan
            ref = {'vtx': (eta, float(e.tp_phi[j]))}
            for st in ('dt1', 'dt2', 'csc1', 'csc2'):
                ref[st] = (float(e[f'tp_{st}_eta'][j]), float(e[f'tp_{st}_phi'][j]))
            d = [cab.truth_dr(sa, i, ref) for i in range(len(sa['pt']))]
            jb = int(np.argmin(d)) if d else -1
            r['sa_dr'] = float(d[jb]) if d else np.nan
            r['sa_reach'] = int(bool(d) and d[jb] < cab.SA_TRUTH_DR)
            for c_ in ('sa_pt', 'sa_tf', 'sa_deta', 'sa_dphi', 'sa_surf', 'sa_win_deta'):
                r[c_] = np.nan
            if r['sa_reach']:
                tf = int(sa['tf'][jb]); r['sa_pt'] = float(sa['pt'][jb]); r['sa_tf'] = tf
                r['sa_win_deta'] = cab.WIN_DETA[tf]
                if has:
                    mb1, me2 = float(e.trk_mb1_phi[k]), float(e.trk_me2_phi[k])
                    # surface choice copied from compare_ab_v1.in_windows, 'fallback'
                    if cab.FAM[tf] == 'bmtf':
                        sp = mb1
                    elif cab.FAM[tf] == 'emtf':
                        sp = me2
                    else:
                        sp = me2 if me2 > -900 else mb1
                    r['sa_surf'] = int(sp > -900)
                    r['sa_deta'] = float(abs(sa['eta'][jb] - teta[k]))
                    r['sa_dphi'] = float(abs(cab.dphi(sa['phi'][jb], sp))) if sp > -900 else np.nan
            mus.append(r)
            # added: release HLT muons near this prompt truth muon (vertex eta, phi on both sides)
            drl = np.hypot(eta - l3eta, cab.dphi(float(e.tp_phi[j]), l3phi)) if len(l3pt) else np.zeros(0)
            rm = {'sample': lab, 'file': fb, 'ev': ie, 'tp_index': j}
            for nm, sel in (('pt3', l3pt > 3), ('any', np.ones(len(l3pt), bool))):
                d = drl[sel]
                jb = int(np.argmin(d)) if len(d) else -1
                rm[f'l3_{nm}_mindr'] = float(d[jb]) if jb >= 0 else np.nan
                rm[f'l3_{nm}_pt'] = float(l3pt[sel][jb]) if jb >= 0 else np.nan
                rm[f'l3_{nm}_n025'] = int((d < 0.025).sum()); rm[f'l3_{nm}_n050'] = int((d < 0.05).sum())
            rel_mu.append(rm)
    return pd.DataFrame(mus), pd.DataFrame(trk), pd.DataFrame(evs), pd.DataFrame(rel), pd.DataFrame(rel_mu)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--l1', default='l1tk,l1tkfix', help='L1 tracker muon collections: l1tk (released), l1tkfix (fixed)')
    ap.add_argument('out'); ap.add_argument('inputs', nargs='+')
    A = ap.parse_args()
    colls = A.l1.split(',')
    for c in colls:
        assert c == 'l1tk' or c == 'l1tkfix', c
    os.makedirs(A.out, exist_ok=True)
    hi, lo = ov.cuts()
    M, T, E, RL, RM = [], [], [], [], []
    for x in A.inputs:
        lab, f = x.split('=', 1)
        m, t, e, rl, rm = one(lab, f, hi, lo, colls)
        print(f'{lab} {os.path.basename(f)}: {len(e)} events, {len(m)} prompt muons, {len(t)} track rows, '
              f'{len(rl)} release HLT muons', flush=True)
        M.append(m); T.append(t); E.append(e); RL.append(rl); RM.append(rm)
    pd.concat(M, ignore_index=True).to_csv(f'{A.out}/per_muon.csv', index=False, float_format='%.6g')
    pd.concat(T, ignore_index=True).to_csv(f'{A.out}/tracks.csv', index=False, float_format='%.6g')
    pd.concat(E, ignore_index=True).to_csv(f'{A.out}/per_event.csv', index=False)
    pd.concat(RL, ignore_index=True).to_csv(f'{A.out}/release.csv', index=False, float_format='%.6g')
    pd.concat(RM, ignore_index=True).to_csv(f'{A.out}/release_mu.csv', index=False, float_format='%.6g')
    print('EXTRACT END ok', flush=True)


if __name__ == '__main__':
    main()
