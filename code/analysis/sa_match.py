#!/usr/bin/env python3
"""muhlt: L1 standalone (SA) muons for the outside-in path (13 Dec 2026, ntuple probe-v7).

Step 1. KMTF rerun check: every stored prompt barrel SA muon (l1tSAMuonsGmt:prompt, tf = bmtf) must have a rerun
        SA muon (muhltKMTF:prompt) with identical hwPt, hwEta, hwPhi in the same event.
Step 2. Where is the SA phi defined: per truth muon, the prompt SA muon nearest in eta (|deta| < SA_DETA, eta of the
        SA is vertex-like) among those within |dphi| < SA_DPHI_LOOSE of the truth muon at the vertex or at any of
        its own stations. This loose association is a diagnostic only, used to find the reference surface; it is not
        the truth rule of the study. Then dphi(SA, truth) at the vertex, DT st1, DT st2, CSC st1, CSC st2,
        by SA track finder and truth pT.
Step 4 (v2, decided by A. Yagil 13 Dec 09:38 PT). Truth rule: an SA muon is truth-matched to a truth muon if
        dR(SA, truth muon at the SA reference station) < SA_TRUTH_DR, with deta = eta(SA) - eta(truth at the vertex).
        Reference station: bmtf DT st1, or DT st2 when the truth muon has no DT st1 hits (v3: measured, muons in the
        DT wheel gaps have barrel SA muons at DT st2), emtf CSC st2, omtf the smallest dR over DT st1, DT st2, CSC st1, CSC st2
        (OMTF reference measured to follow DT st2 when present, else CSC st1; choice, stated on the page).
        Nearest such SA per truth muon. Then deta and dphi separately against the truth-matched general track at the
        muon surface: bmtf MB1, emtf ME2, omtf MB1, ME1/2 and ME2 shown.
Step 5 (v4, A. Yagil 13 Dec 09:58 PT). Prompt truth muons by default (production radius < 1 cm). Matching windows at
        the SA station: |deta| < 0.2 barrel, < 0.1 overlap and endcap; |dphi| < 0.08 all, with deta = eta(SA) - eta(track
        at the vertex), dphi = phi(SA) - phi(track on the surface: barrel MB1, overlap ME2, endcap ME2). For each truth-
        matched SA with a truth-matched track: is the true track inside the windows, how many general tracks with
        pT > 2 GeV are inside, and is the true track the nearest in dR inside the windows.
        The truth rule (dR < 0.1) already bounds deta, so the window efficiency is also given for SA muons associated by
        phi only (|dphi(SA, truth at the SA station)| < 0.05, |deta(SA, truth at vertex)| < 0.5, nearest in phi).
        FIXME: barrel SA at DT st2 (muon without DT st1 hits) is still compared with the track at MB1.
Step 3. Matching: dR(SA, truth-matched general track) at the muon surface (track swum out: MB1 cylinder, ME1/2 or
        ME2 plane) and at the origin (barrel: KMTF rerun phi at the vertex against the track phi at the vertex).

usage: sa_match.py <probe1.root,...> <outdir> <label>
SA list (v6, 13 Dec 2026): environment SA_LIST=l1sa (default, the stored l1tSAMuonsGmt) or SA_LIST=l1sb (probe-v9 and later:
the GMT bypass list, EMTF++ rels >= 120 and barrel stub eta from z, adopted by A. Yagil 13 Dec 12:17 PT). Every step uses
the chosen list.
Writes per_muon.csv (data behind every number), summary.txt and PNG plots.
Definitions (choices, to be shown to A. Yagil): at a muon surface, deta = eta(SA) - eta(track at the vertex), since the
SA eta is a vertex-like eta (KMTF: fit of gen eta against kSlope; EMTF, OMTF: not checked), and dphi = phi(SA) - phi of
the track position on the surface. Surface per SA track finder: bmtf MB1 cylinder, emtf ME2 plane, omtf shown at MB1,
ME1/2 and ME2. At the origin (bmtf only): dphi = KMTF rerun phi at vertex - track phi at the vertex.
"""
import sys, os, csv
import numpy as np
import awkward as ak
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TP_PT_MIN = 2.0
SA_DETA = 0.3          # diagnostic association, step 2 (choice, to be shown to A. Yagil)
SA_DPHI_LOOSE = 1.0    # diagnostic association, step 2 (choice, to be shown to A. Yagil)
SA_TRUTH_DR = float(os.environ.get("SA_TRUTH_DR", "0.1"))  # truth rule, step 4 (A. Yagil 13 Dec 09:38 PT, "do all your suggestions"); env only for a sensitivity check
# A. Yagil 13 Dec 11:37 PT, "get rid of the eta match for the barrel or make it consistent with the chamber's
# resolution/length": barrel window = one DT wheel length seen from MB1 (approximate eta extent of wheel 0, 1, 2 at r = 433 cm: 0.58, 0.49, 0.38, from nominal wheel z edges, not read from the geometry),
# taken as 0.5. WIN_DETA_BARREL=99 gives no barrel eta match (sensitivity, studies/sa-match/2026-12-13-v5/sensitivity-no-barrel-eta).
WIN_DETA = {0: float(os.environ.get("WIN_DETA_BARREL", "0.5")), 1: 0.1, 2: 0.1, 3: 0.1, 4: 0.1}
WIN_DPHI = 0.08                                         # A. Yagil 13 Dec 09:52 PT
SURF_OF_TF = {0: 'mb1', 1: 'me2', 2: 'me2', 3: 'me2', 4: 'me2'}
TRK_PT_MIN = 2.0  # tracks below are not propagated to the muon surfaces in the ntuple
REF_OF_TF = {0: ['dt1'], 1: ['dt1', 'dt2', 'csc1', 'csc2'], 2: ['dt1', 'dt2', 'csc1', 'csc2'], 3: ['csc2'], 4: ['csc2']}
PT_BINS = [2, 5, 10, 20, 50, 1e9]
TF_NAME = {0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'}
REFS = ['vtx', 'dt1', 'dt2', 'csc1', 'csc2']
SA = os.environ.get('SA_LIST', 'l1sa')  # branch prefix of the SA list
assert SA == 'l1sa' or SA == 'l1sb', SA


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def main(fn, outdir, label):
    os.makedirs(outdir, exist_ok=True)
    a = ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in fn.split(',')])
    out = []
    # step 1
    n_st, n_ok = 0, 0
    for e in a:
        k = (np.asarray(e[f'{SA}_kind']) == 0) & (np.asarray(e[f'{SA}_tf']) == 0)
        stored = set(zip(np.asarray(e[f'{SA}_hwpt'])[k], np.asarray(e[f'{SA}_hweta'])[k], np.asarray(e[f'{SA}_hwphi'])[k]))
        rerun = set(zip(np.asarray(e.rsa_hwpt), np.asarray(e.rsa_hweta), np.asarray(e.rsa_hwphi)))
        n_st += len(stored)
        n_ok += len(stored & rerun)
    out.append(f'{label}: {len(a)} events; SA list {SA}')
    out.append(f'Step 1, KMTF rerun: {n_ok} of {n_st} {SA} prompt barrel SA muons have an identical rerun SA muon '
               f'(hwPt, hwEta, hwPhi)')
    # steps 2 and 3, per truth muon
    rows = []
    for ie, e in enumerate(a):
        sa_k = np.asarray(e[f'{SA}_kind']) == 0
        sa = {c: np.asarray(e[f'{SA}_{c}'])[sa_k] for c in ('pt', 'eta', 'phi', 'tf', 'hwpt', 'hweta', 'hwphi', 'q', 'qual')}
        rs = {c: np.asarray(e[f'rsa_{c}']) for c in ('hwpt', 'hweta', 'hwphi', 'phiv', 'phim', 'nstub')}
        for t in range(len(e.tp_pt)):
            pt = float(e.tp_pt[t])
            if pt <= TP_PT_MIN:
                continue
            ref = {'vtx': (float(e.tp_eta[t]), float(e.tp_phi[t]))}
            for s in REFS[1:]:
                ref[s] = (float(e[f'tp_{s}_eta'][t]), float(e[f'tp_{s}_phi'][t]))
            r = dict(event=ie, tp_pt=pt, tp_eta=ref['vtx'][0], tp_phi=ref['vtx'][1], tp_q=int(e.tp_q[t]),
                     tp_r=float(np.hypot(e.tp_vx[t], e.tp_vy[t])), tp_mother=int(e.tp_motherId[t]),
                     tp_ndt=int(e.tp_ndt[t]), tp_ncsc=int(e.tp_ncsc[t]))
            for s in REFS[1:]:
                r[f'tp_{s}_eta'], r[f'tp_{s}_phi'] = ref[s]
                r[f'tp_{s}_r'] = float(e[f'tp_{s}_r'][t]); r[f'tp_{s}_z'] = float(e[f'tp_{s}_z'][t])
            # diagnostic SA association
            best, bde = -1, SA_DETA
            for j in range(len(sa['pt'])):
                if sa['pt'][j] <= 0:
                    continue
                de = abs(sa['eta'][j] - ref['vtx'][0])
                close = any(abs(dphi(sa['phi'][j], ref[s][1])) < SA_DPHI_LOOSE for s in REFS if ref[s][0] > -900)
                if de < bde and close:
                    best, bde = j, de
            r['sa'] = best
            for c in ('pt', 'eta', 'phi', 'tf', 'q', 'qual'):
                r[f'sa_{c}'] = float(sa[c][best]) if best >= 0 else np.nan
            for s in REFS:
                ok = best >= 0 and ref[s][0] > -900
                r[f'dphi_sa_{s}'] = float(dphi(sa['phi'][best], ref[s][1])) if ok else np.nan
            # step 4 truth rule
            tbest, tdr, nrule = -1, SA_TRUTH_DR, 0
            for j in range(len(sa['pt'])):
                if sa['pt'][j] <= 0:
                    continue
                dmin = np.inf
                stations = REF_OF_TF[int(sa['tf'][j])]
                if stations == ['dt1'] and ref['dt1'][0] < -900:
                    stations = ['dt2']  # v3: barrel SA phi is at DT st2 when the muon has no DT st1 hits
                for st in stations:
                    if ref[st][0] > -900:
                        dmin = min(dmin, float(np.hypot(sa['eta'][j] - ref['vtx'][0], dphi(sa['phi'][j], ref[st][1]))))
                if dmin < SA_TRUTH_DR:
                    nrule += 1
                    if dmin < tdr:
                        tbest, tdr = j, dmin
            # step 5: windows around the truth-matched SA, and around the phi-only associated SA
            pbest, bp = -1, 0.05
            for j in range(len(sa['pt'])):
                if sa['pt'][j] <= 0 or abs(sa['eta'][j] - ref['vtx'][0]) >= 0.5:
                    continue
                stations = REF_OF_TF[int(sa['tf'][j])]
                if stations == ['dt1'] and ref['dt1'][0] < -900:
                    stations = ['dt2']
                for st in stations:
                    if ref[st][0] > -900 and abs(dphi(sa['phi'][j], ref[st][1])) < bp:
                        pbest, bp = j, abs(dphi(sa['phi'][j], ref[st][1]))
            jt = int(e.tp_trk[t])
            r['p_sa_tf'], r['p_true_in'] = np.nan, np.nan
            if pbest >= 0 and jt >= 0 and int(e.trk_pt[jt] > TRK_PT_MIN):
                tf = int(sa['tf'][pbest])
                spj = float(e[f'trk_{SURF_OF_TF[tf]}_phi'][jt])
                if spj > -900:
                    r['p_sa_tf'] = float(tf)
                    r['p_true_in'] = float(abs(sa['eta'][pbest] - float(e.trk_eta[jt])) < WIN_DETA[tf]
                                           and abs(dphi(sa['phi'][pbest], spj)) < WIN_DPHI)
            r['w_true_in'], r['w_ntrk'], r['w_true_nearest'] = np.nan, np.nan, np.nan
            if tbest >= 0 and jt >= 0:
                tf = int(sa['tf'][tbest])
                sp_ = np.asarray(e[f'trk_{SURF_OF_TF[tf]}_phi'])
                te_ = np.asarray(e.trk_eta)
                ok = (np.asarray(e.trk_pt) > TRK_PT_MIN) & (sp_ > -900)
                dE = sa['eta'][tbest] - te_
                dP = dphi(sa['phi'][tbest], sp_)
                inw = ok & (np.abs(dE) < WIN_DETA[tf]) & (np.abs(dP) < WIN_DPHI)
                r['w_true_in'] = float(inw[jt])
                r['w_ntrk'] = float(inw.sum())
                if inw[jt]:
                    d_ = np.where(inw, np.hypot(dE, dP), np.inf)
                    r['w_true_nearest'] = float(int(np.argmin(d_)) == jt)
            r['t_sa'] = tbest
            r['t_nsa'] = nrule
            r['t_dr_truth'] = tdr if tbest >= 0 else np.nan
            for c in ('pt', 'eta', 'phi', 'tf'):
                r[f't_sa_{c}'] = float(sa[c][tbest]) if tbest >= 0 else np.nan
            # KMTF rerun partner of a barrel SA: identical hw words
            r['sa_phiv'] = np.nan
            if best >= 0 and sa['tf'][best] == 0:
                m = (rs['hwpt'] == sa['hwpt'][best]) & (rs['hweta'] == sa['hweta'][best]) & (rs['hwphi'] == sa['hwphi'][best])
                if m.sum() >= 1:
                    r['sa_phiv'] = float(rs['phiv'][np.argmax(m)])
            # truth-matched general track
            j = int(e.tp_trk[t])
            r['trk'] = j
            for c in ('pt', 'eta', 'phi'):
                r[f'trk_{c}'] = float(e[f'trk_{c}'][j]) if j >= 0 else np.nan
            for s in ('mb1', 'me1', 'me2'):
                for c in ('eta', 'phi', 'r', 'z'):
                    v = float(e[f'trk_{s}_{c}'][j]) if j >= 0 else -999.
                    r[f'trk_{s}_{c}'] = v if v > -900 else np.nan
            rows.append(r)
    with open(os.path.join(outdir, 'per_muon.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    R = {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0]}
    n = len(R['tp_pt'])
    out.append(f'Truth muons pT > {TP_PT_MIN}: {n}; with a diagnostic SA association: {int(np.sum(R["sa"] >= 0))}')
    out.append('Step 2, median |dphi(SA, truth)| [rad] by SA track finder and truth pT, (N), per reference:')
    for tf in ('bmtf', 'omtf', 'emtf'):
        sel_tf = np.array([TF_NAME.get(int(x), '') == tf if not np.isnan(x) else False for x in R['sa_tf']])
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            m = sel_tf & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            parts = []
            for s in REFS:
                v = np.abs(R[f'dphi_sa_{s}'][m]); v = v[~np.isnan(v)]
                parts.append(f'{s} {np.median(v):.3f} ({len(v)})' if len(v) else f'{s} - (0)')
            out.append(f'  {tf} pT ({lo},{hi:g}]: ' + ', '.join(parts))
    # step 3: SA against its truth-matched general track (both sides truth: diagnostic SA association, hit-associated track)
    def dr(de, dp):
        return np.sqrt(de ** 2 + dp ** 2)
    tfn = np.array([TF_NAME.get(int(x), 'none') if not np.isnan(x) else 'none' for x in R['sa_tf']])
    has = (R['sa'] >= 0) & (R['trk'] >= 0)
    de = R['sa_eta'] - R['trk_eta']
    D = {}
    D['bmtf at MB1'] = (tfn == 'bmtf', dr(de, dphi(R['sa_phi'], R['trk_mb1_phi'])))
    D['bmtf at origin (KMTF phi at vertex)'] = (tfn == 'bmtf', dr(de, dphi(R['sa_phiv'], R['trk_phi'])))
    D['bmtf at origin (SA phi as stored)'] = (tfn == 'bmtf', dr(de, dphi(R['sa_phi'], R['trk_phi'])))
    for sf in ('mb1', 'me1', 'me2'):
        D[f'omtf at {sf.upper()}'] = (tfn == 'omtf', dr(de, dphi(R['sa_phi'], R[f'trk_{sf}_phi'])))
    D['emtf at ME2'] = (tfn == 'emtf', dr(de, dphi(R['sa_phi'], R['trk_me2_phi'])))
    D['emtf at ME1/2'] = (tfn == 'emtf', dr(de, dphi(R['sa_phi'], R['trk_me1_phi'])))
    out.append('Step 3, dR(SA, truth-matched track): N with SA and track, N with a value, median, 68% and 95% quantiles, '
               'by truth pT')
    for name, (m0, v) in D.items():
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = m0 & has & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            x = v[m]; x = x[~np.isnan(x)]
            q = np.quantile(x, [0.5, 0.68, 0.95]) if len(x) else [np.nan] * 3
            out.append(f'  {name}, pT ({lo},{hi:g}]: N {int(m.sum())}, with value {len(x)}, median {q[0]:.3f}, '
                       f'68% {q[1]:.3f}, 95% {q[2]:.3f}')
    # step 2b: dR(SA, truth muon at the SA reference station), deta against the truth eta at the vertex
    # (basis of a proposed SA truth rule; reference per track finder: bmtf DT st1, emtf CSC st2, omtf all shown)
    T = {}
    det = R['sa_eta'] - R['tp_eta']
    T['bmtf vs truth DT st1'] = (tfn == 'bmtf', dr(det, R['dphi_sa_dt1']))
    for st in ('dt1', 'dt2', 'csc1', 'csc2'):
        T[f'omtf vs truth {st}'] = (tfn == 'omtf', dr(det, R[f'dphi_sa_{st}']))
    T['emtf vs truth CSC st2'] = (tfn == 'emtf', dr(det, R['dphi_sa_csc2']))
    out.append('Step 2b, dR(SA, truth at station): N, median, 68%, 95%, max, by truth pT')
    for name, (m0, v) in T.items():
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = m0 & (R['sa'] >= 0) & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            x = v[m]; x = x[~np.isnan(x)]
            q = np.quantile(x, [0.5, 0.68, 0.95, 1.0]) if len(x) else [np.nan] * 4
            out.append(f'  {name}, pT ({lo},{hi:g}]: N {len(x)}, median {q[0]:.3f}, 68% {q[1]:.3f}, 95% {q[2]:.3f}, '
                       f'max {q[3]:.3f}')
    # step 5
    prm = R['tp_r'] < 1.0
    out.append(f'Step 5, windows (|deta| < {WIN_DETA[0]:g} barrel, 0.1 elsewhere; |dphi| < {WIN_DPHI}), prompt truth muons with a '
               f'truth-matched SA and a truth-matched track, by SA track finder and truth pT: true track inside k/N; '
               f'tracks (pT > {TRK_PT_MIN}) inside: mean, max, N with more than 1; true track nearest k/(true inside)')
    tfn5 = np.array([TF_NAME.get(int(x), 'none') if not np.isnan(x) else 'none' for x in R['t_sa_tf']])
    for tf in ('bmtf', 'omtf', 'emtf'):
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = prm & (tfn5 == tf) & ~np.isnan(R['w_true_in']) & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            if m.sum() == 0:
                continue
            ti = R['w_true_in'][m]; nt = R['w_ntrk'][m]; tn = R['w_true_nearest'][m]
            out.append(f'  {tf} pT ({lo},{hi:g}]: true inside {int(ti.sum())}/{int(m.sum())}; tracks inside mean '
                       f'{nt.mean():.2f}, max {int(nt.max())}, more than 1: {int((nt > 1).sum())}; true nearest '
                       f'{int(np.nansum(tn))}/{int(np.sum(~np.isnan(tn)))}')
    tfp = np.array([TF_NAME.get(int(x), 'none') if not np.isnan(x) else 'none' for x in R['p_sa_tf']])
    out.append('Step 5b, true track inside the windows for SA muons associated by phi only (prompt truth muons), k/N:')
    for tf in ('bmtf', 'omtf', 'emtf'):
        parts = []
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = prm & (tfp == tf) & ~np.isnan(R['p_true_in']) & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            if m.sum():
                parts.append(f'({lo},{hi:g}] {int(R["p_true_in"][m].sum())}/{int(m.sum())}')
        out.append(f'  {tf}: ' + ', '.join(parts))
    # plots: one panel per case, full range 0 to 1.0 with overflow counted, truth pT bins as curves
    cases = list(D.items())
    fig, axs = plt.subplots(3, 3, figsize=(15, 12))
    bins = np.linspace(0, 1.0, 51)
    for ax, (name, (m0, v)) in zip(axs.flat, cases):
        for lo, hi in [(2, 10), (10, 50), (50, 1e9)]:
            m = m0 & has & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            x = v[m]; nnan = int(np.isnan(x).sum()); x = x[~np.isnan(x)]
            nof = int((x > 1.0).sum())
            ax.hist(np.clip(x, 0, 0.9999), bins=bins, histtype='step', lw=1.5,
                    label=f'pT ({lo},{hi:g}]: N={len(x)}, >1.0: {nof}, no value: {nnan}')
        ax.set_title(name, fontsize=10)
        ax.set_xlabel('dR(L1 SA, truth-matched general track)')
        ax.set_ylabel('truth muons')
        ax.set_yscale('log')
        ax.legend(fontsize=7)
    for ax in list(axs.flat)[len(cases):]:
        ax.axis('off')
    fig.suptitle(f'{label}. L1 SA (prompt) vs truth-matched HLT general track. CMSSW_20_1_0_pre5 PU200 D128. '
                 f'Last bin holds overflow. Not checked.', fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'dr_sa_track.png'), dpi=110)
    # step 4: truth rule, efficiency and separate deta, dphi to the truth-matched track
    out.append(f'Step 4, truth rule dR(SA, truth at SA station) < {SA_TRUTH_DR}: truth muons with a matched SA, by |eta| '
               f'region (truth eta) and truth pT, k/N; muons with more than one SA passing')
    aeta = np.abs(R['tp_eta'])
    regions = [('|eta|<0.83', aeta < 0.83), ('0.83-1.24', (aeta >= 0.83) & (aeta < 1.24)),
               ('1.24-2.4', (aeta >= 1.24) & (aeta < 2.4)), ('>2.4', aeta >= 2.4)]
    for rname, rmask0 in regions:
      for pname, pmask in (('all', np.ones(n, bool)), ('prompt (production r < 1 cm)', R['tp_r'] < 1.0)):
        rmask = rmask0 & pmask
        parts = []
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = rmask & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            parts.append(f'({lo},{hi:g}] {int(np.sum(m & (R["t_sa"] >= 0)))}/{int(m.sum())}')
        out.append(f'  {rname}, {pname}: ' + ', '.join(parts) + f'; more than one SA: {int(np.sum(rmask & (R["t_nsa"] > 1)))}')
    tfn2 = np.array([TF_NAME.get(int(x), 'none') if not np.isnan(x) else 'none' for x in R['t_sa_tf']])
    has2 = (R['t_sa'] >= 0) & (R['trk'] >= 0)
    de2 = R['t_sa_eta'] - R['trk_eta']
    E = {'bmtf at MB1': (tfn2 == 'bmtf', 'mb1'), 'omtf at MB1': (tfn2 == 'omtf', 'mb1'),
         'omtf at ME1/2': (tfn2 == 'omtf', 'me1'), 'omtf at ME2': (tfn2 == 'omtf', 'me2'),
         'emtf at ME2': (tfn2 == 'emtf', 'me2')}
    out.append('Step 4, truth-matched SA vs truth-matched track: |deta| and |dphi| quantiles 68%, 95%, 99%, max (N with value), '
               'by truth pT')
    sep = {}
    for name, (m0, sf) in E.items():
        dp2 = dphi(R['t_sa_phi'], R[f'trk_{sf}_phi'])
        sep[name] = (m0, de2, dp2)
        for lo, hi in [(2, 1e9)] + list(zip(PT_BINS[:-1], PT_BINS[1:])):
            m = m0 & has2 & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            ok = m & ~np.isnan(dp2)
            if ok.sum() == 0:
                out.append(f'  {name}, pT ({lo},{hi:g}]: N {int(m.sum())}, with value 0')
                continue
            qe = np.quantile(np.abs(de2[ok]), [0.68, 0.95, 0.99, 1.0])
            qp = np.quantile(np.abs(dp2[ok]), [0.68, 0.95, 0.99, 1.0])
            out.append(f'  {name}, pT ({lo},{hi:g}]: N {int(m.sum())}, with value {int(ok.sum())}; |deta| '
                       + ' '.join(f'{x:.3f}' for x in qe) + '; |dphi| ' + ' '.join(f'{x:.3f}' for x in qp))
    fig, axs = plt.subplots(2, 5, figsize=(22, 8))
    for k, (name, (m0, a1, a2)) in enumerate(sep.items()):
        for row, (vals, xl, bins) in enumerate([(a1, 'deta = eta(SA) - eta(track)', np.linspace(-0.2, 0.2, 41)),
                                                (a2, 'dphi = phi(SA) - phi(track at surface)', np.linspace(-0.2, 0.2, 41))]):
            ax = axs[row, k]
            for lo, hi in [(2, 10), (10, 50), (50, 1e9)]:
                m = m0 & has2 & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
                x = vals[m]; x = x[~np.isnan(x)]
                nu, no = int((x < bins[0]).sum()), int((x > bins[-1]).sum())
                ax.hist(np.clip(x, bins[0] + 1e-6, bins[-1] - 1e-6), bins=bins, histtype='step', lw=1.5,
                        label=f'pT ({lo},{hi:g}]: N={len(x)}, under {nu}, over {no}')
            ax.set_title(name, fontsize=10); ax.set_xlabel(xl); ax.set_ylabel('truth muons')
            ax.legend(fontsize=7)
    fig.suptitle(f'{label}. Truth-matched L1 SA (dR < {SA_TRUTH_DR} at its station) vs truth-matched HLT general track. '
                 f'CMSSW_20_1_0_pre5 PU200 D128. First and last bins hold under- and overflow. Not checked.', fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'deta_dphi_sa_track.png'), dpi=100)
    txt = '\n'.join(out)
    print(txt)
    open(os.path.join(outdir, 'summary.txt'), 'w').write(txt + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
