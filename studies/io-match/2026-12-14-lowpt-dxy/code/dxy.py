#!/usr/bin/env python3
"""Track impact parameter for low-pT inside-out candidates seeded by L1 tracker muons (14 Dec 2026). NOT CHECKED.

Request: A. Yagil 14 Dec 2026, approved ~15:08 PT "do all as suggested". Question: does the track |dxy| separate prompt
low-pT muons from the MinBias candidates that reach the outer muon stations (outer >= 3)? Decays in flight are background
(~13:38 PT, "I would NOT add them as signal").

Input  candidates.csv.gz of studies/io-match/2026-12-14-lowpt-cuts-v1 (one row per candidate, track pT 2-10 GeV, read only).
Join   trk_dxy, trk_dz, trk_nhits (plus trk_pt, trk_phi, trk_tp for checks and truth) from the probe-v11b ntuples by
       (file, ev = entry index, trk = track index). The join asserts |trk_pt - pt| < 1e-3 GeV for every row.
dxy    reco::TrackBase::dxy() = (-vx*py + vy*px)/pt, w.r.t. (0,0,0) (MuhltProbeNtuple.cc:577, TrackBase.h:608). dz likewise
       w.r.t. (0,0,0) (TrackBase.h:622). No beam spot, no vertex, no dxy error in the ntuple.
Groups real   cls == 'real' (prompt signal muon track, r < 1 cm) in BsToMuMu, SingleMuPt10, ZMM, each sample apart.
       MinBias all candidates (all background), split (a) by outermost passing station: outer <= 2 (0, 1, 2) and outer >= 3
       (3, 4); (b) by the truth pdg of the seed L1 track: |pdg| == 13 (muon) and |pdg| in (211, 321, 2212) (hadron).
       pdg 0 and |pdg| == 11 are counted but not plotted.
Regions endcap (|eta| 1.24-2.4) and barrel+overlap (|eta| < 1.24), pT 2-5 and 5-10 GeV (track).
Truth diagnostics (labelled truth): dz - z_sig, z_sig = median tp_vz of the prompt signal TPs (r < 1 cm) of the event;
       own TP production radius and mother id for candidates whose track is matched to a signal TP.
Scan   |dxy| < c, alone and on top of npass >= 2. c set on even events at BsToMuMu real efficiency targets (smallest c
       with even efficiency >= target), shown on odd events. Efficiency 68% Clopper-Pearson, background per MinBias event
       68% bootstrap (2000, seed 1). No operating point is chosen.
usage: dxy.py <cuts_v1_out_dir> <out_dir>
"""
import sys, os
import numpy as np, pandas as pd, uproot, awkward as ak
from scipy.stats import beta
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P = '/ceph/users/yagil/muhlt/probe-v11b-pilot'
MB = '/ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV'
COND = 'CMSSW_20_1_0_pre5, PU200, D128, probe-v11b'
TAG = 'NOT CHECKED'
REGS = [('endcap', ['endcap'], '|eta| 1.24-2.4'), ('barrel+overlap', ['barrel', 'overlap'], '|eta| < 1.24')]
PTB = ['2-5', '5-10']
TARGETS = [0.99, 0.95, 0.90, 0.80]
CUTS = np.round(np.concatenate([np.arange(0.001, 0.02, 0.001), np.arange(0.02, 0.1, 0.005), np.arange(0.1, 1.01, 0.05)]), 4)
HAD = (211, 321, 2212)
COL = {'BsToMuMu real': 'C0', 'SingleMuPt10 real': 'C1', 'ZMM real': 'C2', 'MinBias outer<=2': 'C3', 'MinBias outer>=3': 'C4',
       'MinBias seed mu': 'C5', 'MinBias seed hadron': 'C6', 'BsToMuMu other': 'C7'}


def path(sample, fname):
    return f'{MB}/{fname}' if sample == 'MinBias' else f'{P}/{fname}'


def cp(k, n, cl=0.6827):
    if n == 0:
        return np.nan, np.nan
    a = (1 - cl) / 2
    return (0.0 if k == 0 else beta.ppf(a, k, n - k + 1)), (1.0 if k == n else beta.ppf(1 - a, k + 1, n - k))


def boot(x, nb=2000, seed=1):
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.nan, np.nan
    m = x[np.random.default_rng(seed).integers(0, len(x), (nb, len(x)))].mean(axis=1)
    return np.percentile(m, 16), np.percentile(m, 84)


def join(C):
    out = []
    for (sample, fname), g in C.groupby(['sample', 'file']):
        a = uproot.open(path(sample, fname))['probe/t'].arrays(
            ['trk_pt', 'trk_phi', 'trk_dxy', 'trk_dz', 'trk_nhits', 'trk_tp', 'tp_vx', 'tp_vy', 'tp_vz', 'tp_motherId', 'tp_phi'])
        g = g.copy()
        cols = {k: [] for k in ['pt_nt', 'phi', 'dxy', 'dz', 'nhits', 'tp_r', 'tp_vz', 'tp_mother', 'dxy_true', 'z_sig', 'n_sig']}
        for ev, trk in zip(g.ev.values, g.trk.values):
            e = a[int(ev)]; k = int(trk)
            cols['pt_nt'].append(float(e.trk_pt[k])); cols['phi'].append(float(e.trk_phi[k]))
            cols['dxy'].append(float(e.trk_dxy[k])); cols['dz'].append(float(e.trk_dz[k])); cols['nhits'].append(int(e.trk_nhits[k]))
            vx, vy, vz = np.asarray(e.tp_vx), np.asarray(e.tp_vy), np.asarray(e.tp_vz)
            pr = np.hypot(vx, vy) < 1
            cols['z_sig'].append(float(np.median(vz[pr])) if pr.any() else np.nan); cols['n_sig'].append(int(pr.sum()))
            t = int(e.trk_tp[k])
            if t >= 0:
                cols['tp_r'].append(float(np.hypot(vx[t], vy[t]))); cols['tp_vz'].append(float(vz[t]))
                cols['tp_mother'].append(int(e.tp_motherId[t]))
                ph = float(e.tp_phi[t]); cols['dxy_true'].append(float(-vx[t] * np.sin(ph) + vy[t] * np.cos(ph)))  # straight line
            else:
                for c in ['tp_r', 'tp_vz', 'dxy_true']:
                    cols[c].append(np.nan)
                cols['tp_mother'].append(0)
        for c, v in cols.items():
            g[c] = v
        out.append(g)
    J = pd.concat(out).sort_index()
    bad = (J.pt_nt - J.pt).abs() > 1e-3 * np.maximum(1, J.pt)
    assert not bad.any(), f'join mismatch in {int(bad.sum())} rows'
    J['adxy'] = J.dxy.abs()
    J['dz_sig'] = J.dz - J.z_sig
    return J


def groups(J, regs, pb):
    S = J[J.region.isin(regs) & (J.ptbin == pb)]
    M = S[S['sample'] == 'MinBias']
    ap = M.l1tk_tp_pdg.abs()
    return {'BsToMuMu real': S[(S['sample'] == 'BsToMuMu') & (S.cls == 'real')],
            'SingleMuPt10 real': S[(S['sample'] == 'SingleMuPt10') & (S.cls == 'real')],
            'ZMM real': S[(S['sample'] == 'ZMM') & (S.cls == 'real')],
            'MinBias outer<=2': M[M.outer.isin([0, 1, 2])], 'MinBias outer>=3': M[M.outer.isin([3, 4])],
            'MinBias seed mu': M[ap == 13], 'MinBias seed hadron': M[ap.isin(HAD)],
            'BsToMuMu other': S[(S['sample'] == 'BsToMuMu') & (S.cls == 'other')]}


def hist_uo(ax, x, lo, hi, nb, lab, color, logx=False):
    x = np.asarray(x, float); nnan = int(np.isnan(x).sum()); x = x[~np.isnan(x)]
    v = np.log10(np.maximum(x, 1e-9)) if logx else x
    w = (hi - lo) / nb; bins = np.linspace(lo, hi, nb + 1)
    u, o = int((v < lo).sum()), int((v >= hi).sum())
    xb = np.concatenate([[lo - w], bins, [hi + w]])
    h = np.histogram(np.clip(v, lo - w / 2, hi + w / 2), xb)[0].astype(float)
    if h.sum() > 0:
        h /= h.sum()
    ax.stairs(h, xb, color=color, lw=1.5, label=f'{lab} N={len(x)}, under {u}, over {o}' + (f', no value {nnan}' if nnan else ''))
    for e in (lo, hi):
        ax.axvline(e, ls=':', c='k', lw=0.6)


def dist_plot(J, var, names, fname, xlab, lo, hi, nb, logx, title, out='.', absval=True):
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    for i, (rn, regs, rl) in enumerate(REGS):
        for j, pb in enumerate(PTB):
            ax = axs[i, j]; G = groups(J, regs, pb)
            for n in names:
                x = G[n][var].values
                hist_uo(ax, np.abs(x) if absval else x, lo, hi, nb, n, COL[n], logx)
            ax.set_title(f'{rn} ({rl}), track pT {pb} GeV, inside-out candidates seeded by L1 tk muon', fontsize=9)
            ax.set_xlabel(xlab + ('  (first and last bins: under/overflow)')); ax.set_ylabel('fraction of candidates')
            ax.legend(fontsize=7, loc='upper left')
    fig.suptitle(f'{title}\n{COND}. Unit area per series. {TAG}', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/plots/{fname}', dpi=110); plt.close(fig)


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(f'{out}/plots', exist_ok=True)
    rep = open(f'{out}/summary.txt', 'w')

    def Pr(*x):
        s = ' '.join(str(y) for y in x); print(s); rep.write(s + '\n'); rep.flush()

    C = pd.read_csv(f'{src}/candidates.csv.gz')
    J = join(C)
    keep = ['sample', 'file', 'ev', 'evt', 'parity', 'trk', 'cls', 'pt', 'eta', 'phi', 'region', 'ptbin', 'npass', 'inner', 'outer',
            'l1tk_pt', 'l1tk_nst', 'l1tk_tp_pdg', 'dxy', 'dz', 'nhits', 'z_sig', 'n_sig', 'dz_sig', 'tp_r', 'tp_vz', 'tp_mother', 'dxy_true']
    J[keep].to_csv(f'{out}/candidates_dxy.csv.gz', index=False)
    Pr(f'Joined {len(J)} candidates of {len(C)} [M]; trk_pt from the ntuple equals pt of the table in every row. {TAG}')
    Pr('dxy, dz w.r.t. (0,0,0): reco::TrackBase::dxy()/dz() (MuhltProbeNtuple.cc:577-578). Units cm.\n')

    # ---- beam spot ----
    Pr('== Beam spot [M] ==')
    Pr('Truth production point of prompt signal TPs (r < 1 cm), per sample: median and mean vx, vy (cm), N')
    for lab, f in [('SingleMuPt10', f'{P}/singlemupt10_numEvent500.root'), ('ZMM', f'{P}/zmm_numEvent500.root'),
                   ('BsToMuMu', f'{P}/bstomumu_numEvent500.root')]:
        a = uproot.open(f)['probe/t'].arrays(['tp_vx', 'tp_vy', 'tp_motherId'])
        vx, vy = ak.flatten(a.tp_vx).to_numpy(), ak.flatten(a.tp_vy).to_numpy(); p = np.hypot(vx, vy) < 1
        Pr(f'  {lab}: N={p.sum()} median vx {np.median(vx[p]) * 1e4:.1f} um, vy {np.median(vy[p]) * 1e4:.1f} um; '
           f'mean vx {vx[p].mean() * 1e4:.1f}, vy {vy[p].mean() * 1e4:.1f} um; std vx {vx[p].std() * 1e4:.1f}, vy {vy[p].std() * 1e4:.1f} um')
    Pr('Fit dxy = -x0 sin(phi) + y0 cos(phi) on real candidates with |dxy| < 0.05 cm (least squares, unweighted):')
    fig, axs = plt.subplots(1, 3, figsize=(17, 5))
    for ax, lab in zip(axs, ['SingleMuPt10', 'ZMM', 'BsToMuMu']):
        R = J[(J['sample'] == lab) & (J.cls == 'real')]
        m = R.adxy < 0.05
        A = np.c_[-np.sin(R.phi[m]), np.cos(R.phi[m])]
        (x0, y0), *_ = np.linalg.lstsq(A, R.dxy[m], rcond=None)
        res = R.dxy[m] - A @ np.array([x0, y0]); se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * res.var())
        Pr(f'  {lab}: N={m.sum()} (of {len(R)}), x0 = {x0 * 1e4:.1f} +- {se[0] * 1e4:.1f} um, y0 = {y0 * 1e4:.1f} +- {se[1] * 1e4:.1f} um')
        ax.scatter(R.phi, np.clip(R.dxy, -0.05, 0.05) * 1e4, s=4, color=COL[f'{lab} real'], alpha=0.5, label=f'{lab} real candidates N={len(R)}')
        eb = np.linspace(-np.pi, np.pi, 13); c = 0.5 * (eb[1:] + eb[:-1]); mu, er = [], []
        for lo, hi in zip(eb[:-1], eb[1:]):
            s = R.dxy[m & (R.phi >= lo) & (R.phi < hi)]
            mu.append(s.mean() * 1e4 if len(s) else np.nan); er.append(s.std() / np.sqrt(len(s)) * 1e4 if len(s) > 1 else np.nan)
        ax.errorbar(c, mu, yerr=er, fmt='o', color='k', label='mean in phi bin (|dxy| < 500 um), error = std/sqrt(N)')
        ph = np.linspace(-np.pi, np.pi, 200); ax.plot(ph, (-x0 * np.sin(ph) + y0 * np.cos(ph)) * 1e4, color='k', lw=1, label=f'fit x0={x0 * 1e4:.1f}, y0={y0 * 1e4:.1f} um')
        ax.axhline(0, lw=0.5, c='k'); ax.set_ylim(-520, 520)
        ax.set_xlabel('track phi'); ax.set_ylabel('dxy w.r.t. (0,0) [um], clipped at +-500 (off-scale shown at the edge)')
        ax.set_title(f'{lab}, real candidates, track pT 2-10 GeV, |eta| < 2.4', fontsize=9); ax.legend(fontsize=7)
    fig.suptitle(f'Beam spot check: dxy vs phi of real prompt muon candidates. {COND}. {TAG}', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/plots/dxy_vs_phi_real.png', dpi=110); plt.close(fig)

    # ---- main table ----
    Pr('\n== |dxy| per group [M], all events (even + odd). Fractions with 68% Clopper-Pearson ==')
    rows = []
    for rn, regs, rl in REGS:
        for pb in PTB:
            G = groups(J, regs, pb)
            for n, D in G.items():
                x = D.adxy.values; N = len(x)
                r = {'region': rn, 'ptbin': pb, 'group': n, 'N': N,
                     'median_um': np.median(x) * 1e4 if N else np.nan,
                     'q68_um': np.quantile(x, 0.68) * 1e4 if N else np.nan, 'q90_um': np.quantile(x, 0.90) * 1e4 if N else np.nan}
                for c in (0.01, 0.02, 0.05, 0.1):
                    k = int((x > c).sum()); lo, hi = cp(k, N)
                    r[f'n_gt_{c:g}'] = k; r[f'f_gt_{c:g}'] = k / N if N else np.nan; r[f'f_gt_{c:g}_lo'] = lo; r[f'f_gt_{c:g}_hi'] = hi
                rows.append(r)
    T = pd.DataFrame(rows); T.to_csv(f'{out}/dxy_table.csv', index=False)
    for (rn, pb), g in T.groupby(['region', 'ptbin'], sort=False):
        Pr(f'\n{rn}, pT {pb} GeV')
        Pr(f'  {"group":22s} {"N":>5s} {"med um":>7s} {"q68":>6s} {"q90":>6s}   frac |dxy| > 100 um        > 200 um          > 500 um')
        for _, r in g.iterrows():
            s = f'  {r.group:22s} {r.N:5d} {r.median_um:7.0f} {r.q68_um:6.0f} {r.q90_um:6.0f}'
            for c in (0.01, 0.02, 0.05):
                s += f'   {int(r[f"n_gt_{c:g}"]):4d} {r[f"f_gt_{c:g}"]:.2f} [{r[f"f_gt_{c:g}_lo"]:.2f},{r[f"f_gt_{c:g}_hi"]:.2f}]'
            Pr(s)
    M = J[J['sample'] == 'MinBias']
    Pr('\nMinBias seed truth pdg counts (all bins):', M.l1tk_tp_pdg.abs().value_counts().to_dict())

    # ---- truth diagnostics ----
    Pr('\n== Truth diagnostics (truth, not available online) ==')
    for lab in ['BsToMuMu', 'SingleMuPt10', 'ZMM']:
        R = J[(J['sample'] == lab) & (J.cls == 'real')]
        Pr(f'  {lab} real: N={len(R)}, own TP production radius r median {np.median(R.tp_r) * 1e4:.0f} um, q90 {np.quantile(R.tp_r, 0.9) * 1e4:.0f} um; '
           f'straight-line truth |dxy| median {np.median(R.dxy_true.abs()) * 1e4:.0f} um; reco-truth dxy std (|dxy|<0.1) '
           f'{(R.dxy - R.dxy_true)[R.adxy < 0.1].std() * 1e4:.0f} um; mothers {R.tp_mother.abs().value_counts().head(6).to_dict()}')
    Pr(f'  MinBias candidates whose track is matched to a MinBias signal-event muon TP: {M.tp_r.notna().sum()} of {len(M)}')
    if M.tp_r.notna().any():
        X = M[M.tp_r.notna()]
        Pr('    outer, tp_r (cm), mother, |dxy| (um):')
        for _, r in X.iterrows():
            Pr(f'    {r.region} {r.ptbin} outer {r.outer} r={r.tp_r:.3f} mother {r.tp_mother} |dxy|={r.adxy * 1e4:.0f} seed pdg {r.l1tk_tp_pdg}')
    Pr('  dz - z_sig (z_sig = median vz of the prompt signal TPs of the event), |.| median and fraction > 0.1 cm:')
    for rn, regs, rl in REGS:
        for pb in PTB:
            G = groups(J, regs, pb)
            for n in ['BsToMuMu real', 'SingleMuPt10 real', 'ZMM real', 'BsToMuMu other', 'MinBias outer>=3']:
                x = G[n].dz_sig.abs().dropna().values; N = len(x)
                if N:
                    k = int((x > 0.1).sum()); lo, hi = cp(k, N)
                    Pr(f'    {rn} {pb} {n:20s} N={N:4d} (of {len(G[n])}) median {np.median(x):.3f} cm, > 0.1 cm {k}/{N} = {k / N:.2f} [{lo:.2f},{hi:.2f}]')

    # ---- plots ----
    reals = ['BsToMuMu real', 'SingleMuPt10 real', 'ZMM real']
    dist_plot(J, 'dxy', reals + ['MinBias outer<=2', 'MinBias outer>=3'], 'dxy_log_outer.png', 'log10(|dxy| / cm), dxy w.r.t. (0,0,0)',
              -4, 0, 32, True, '|dxy|: real prompt-signal muons and MinBias candidates by outermost passing station', out=out)
    dist_plot(J, 'dxy', reals + ['MinBias seed mu', 'MinBias seed hadron'], 'dxy_log_seedpdg.png', 'log10(|dxy| / cm), dxy w.r.t. (0,0,0)',
              -4, 0, 32, True, '|dxy|: real prompt-signal muons and MinBias candidates by truth pdg of the seed L1 track', out=out)
    dist_plot(J, 'dxy', reals + ['MinBias outer<=2', 'MinBias outer>=3'], 'dxy_lin_outer.png', '|dxy| [cm], dxy w.r.t. (0,0,0)',
              0, 0.05, 25, False, '|dxy| linear, 20 um bins: real muons and MinBias candidates by outermost passing station', out=out)
    dist_plot(J, 'dz_sig', reals + ['BsToMuMu other', 'MinBias outer>=3'], 'dz_sig_truth.png', '|dz - z_sig| [cm], z_sig from truth (TRUTH diagnostic)',
              0, 1.0, 25, False, 'TRUTH diagnostic: |dz - z of the signal vertex from truth|; MinBias only in events with a prompt signal TP', out=out)
    dist_plot(J, 'nhits', reals + ['MinBias outer<=2', 'MinBias outer>=3'], 'nhits_outer.png', 'track valid hits',
              0, 30, 30, False, 'Track valid hits: real muons and MinBias candidates by outermost passing station', out=out, absval=False)

    # ---- efficiency vs background ----
    E = pd.read_csv(f'{src}/events.csv'); E['parity'] = np.where(E.evt % 2 == 0, 'even', 'odd')
    Pr('\n== |dxy| < c, alone and on top of >= 2 passing stations. c set on even BsToMuMu real, shown on odd [M] ==')
    Pr('eff = passing / all real candidates of the bin (odd). bkg = MinBias candidates passing per odd MinBias event (68% bootstrap).')
    for par in ('even', 'odd'):
        Pr(f'  events {par}:', E[E.parity == par].groupby('sample').size().to_dict())
    evo = pd.MultiIndex.from_frame(E[(E['sample'] == 'MinBias') & (E.parity == 'odd')][['file', 'evt']])
    pts, curves = [], []

    def perev(B):
        c = pd.Series(0, index=evo); h = B.groupby(['file', 'evt']).size(); c.loc[h.index] = h.values; return c.values

    for rn, regs, rl in REGS:
        for pb in PTB:
            S = J[J.region.isin(regs) & (J.ptbin == pb)]
            for base in ('none', '>=2 st'):
                Sb = S if base == 'none' else S[S.npass >= 2]
                allreal = {lab: S[(S['sample'] == lab) & (S.cls == 'real')] for lab in ['BsToMuMu', 'SingleMuPt10', 'ZMM']}
                be = allreal['BsToMuMu'][allreal['BsToMuMu'].parity == 'even']
                Bsel = Sb[(Sb['sample'] == 'BsToMuMu') & (Sb.cls == 'real')]
                Mo = Sb[(Sb['sample'] == 'MinBias') & (Sb.parity == 'odd')]
                Mo_all = S[(S['sample'] == 'MinBias') & (S.parity == 'odd')]

                def evalc(c, setby):
                    r = {'region': rn, 'ptbin': pb, 'base': base, 'cut_cm': c, 'set_by': setby}
                    for lab, R in allreal.items():
                        Ro = R[R.parity == 'odd']; k = int(((Ro.npass >= (2 if base != 'none' else 0)) & (Ro.adxy < c)).sum())
                        lo, hi = cp(k, len(Ro)); r[f'{lab}_k'] = k; r[f'{lab}_n'] = len(Ro); r[f'{lab}_eff'] = k / len(Ro) if len(Ro) else np.nan
                        r[f'{lab}_lo'] = lo; r[f'{lab}_hi'] = hi
                    for nm, B in [('bkg', Mo), ('bkg_outer3', Mo[Mo.outer.isin([3, 4])]), ('bkg_seedmu', Mo[Mo.l1tk_tp_pdg.abs() == 13])]:
                        pe = perev(B[B.adxy < c]); lo, hi = boot(pe)
                        r[f'{nm}_n'] = int(pe.sum()); r[f'{nm}_per_ev'] = pe.mean(); r[f'{nm}_lo'] = lo; r[f'{nm}_hi'] = hi
                    return r
                pts.append(evalc(np.inf, 'reference (no dxy cut)'))
                ne = len(be)
                for t in TARGETS:
                    ok = [c for c in CUTS if ne and ((be.npass >= (2 if base != 'none' else 0)) & (be.adxy < c)).sum() / ne >= t]
                    if ok:
                        c = min(ok); ke = int(((be.npass >= (2 if base != 'none' else 0)) & (be.adxy < c)).sum())
                        pts.append(evalc(c, f'even BsToMuMu eff >= {t} ({ke}/{ne})'))
                for c in CUTS:
                    curves.append(evalc(c, 'scan'))
    Pt = pd.DataFrame(pts); Pt.to_csv(f'{out}/points_odd.csv', index=False)
    Cv = pd.DataFrame(curves); Cv.to_csv(f'{out}/scan_odd.csv', index=False)
    for (rn, pb), g in Pt.groupby(['region', 'ptbin'], sort=False):
        Pr(f'\n{rn}, pT {pb} GeV, odd events')
        for _, r in g.iterrows():
            cut = 'none' if not np.isfinite(r.cut_cm) else f'{r.cut_cm * 1e4:.0f} um'
            Pr(f'  base {r.base:7s} |dxy|<{cut:8s} [{r.set_by}]  BsToMuMu {r.BsToMuMu_k}/{r.BsToMuMu_n} = {r.BsToMuMu_eff:.2f} '
               f'[{r.BsToMuMu_lo:.2f},{r.BsToMuMu_hi:.2f}]  bkg {r.bkg_per_ev:.3f} [{r.bkg_lo:.3f},{r.bkg_hi:.3f}] ({r.bkg_n})  '
               f'bkg outer>=3 {r.bkg_outer3_per_ev:.3f} ({r.bkg_outer3_n})  bkg seed mu {r.bkg_seedmu_n}  '
               f'SingleMuPt10 {r.SingleMuPt10_k}/{r.SingleMuPt10_n}  ZMM {r.ZMM_k}/{r.ZMM_n}')

    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    for i, (rn, regs, rl) in enumerate(REGS):
        for j, pb in enumerate(PTB):
            ax = axs[i, j]
            for base, col in (('none', 'C0'), ('>=2 st', 'C3')):
                g = Cv[(Cv.region == rn) & (Cv.ptbin == pb) & (Cv.base == base)]
                ax.plot(g.bkg_per_ev.clip(lower=1e-3), g.BsToMuMu_eff, '-', color=col, lw=1, label=f'|dxy| < c scan, base {base}, odd')
                q = Pt[(Pt.region == rn) & (Pt.ptbin == pb) & (Pt.base == base)]
                for _, r in q.iterrows():
                    mk = 's' if not np.isfinite(r.cut_cm) else 'o'
                    ax.errorbar(max(r.bkg_per_ev, 1e-3), r.BsToMuMu_eff, xerr=[[max(r.bkg_per_ev, 1e-3) - max(r.bkg_lo, 1e-3)], [max(r.bkg_hi, 1e-3) - max(r.bkg_per_ev, 1e-3)]],
                                yerr=[[r.BsToMuMu_eff - r.BsToMuMu_lo], [r.BsToMuMu_hi - r.BsToMuMu_eff]], fmt=mk, color=col, mfc='none', ms=6)
                    ax.annotate('no dxy cut' if not np.isfinite(r.cut_cm) else f'{r.cut_cm * 1e4:.0f} um', (max(r.bkg_per_ev, 1e-3), r.BsToMuMu_eff),
                                xytext=(4, -10), textcoords='offset points', fontsize=7, color=col)
            ax.set_xscale('log'); ax.set_xlim(8e-4, 5); ax.set_ylim(0, 1.05)
            ax.set_xlabel('MinBias candidates passing per odd event (points at 0 drawn at 1e-3)'); ax.set_ylabel('BsToMuMu real efficiency (odd)')
            nbs = int(((J['sample'] == 'BsToMuMu') & (J.cls == 'real') & J.region.isin(regs) & (J.ptbin == pb) & (J.parity == 'odd')).sum())
            ax.set_title(f'{rn} ({rl}), pT {pb} GeV, odd: {nbs} BsToMuMu real, 250 MinBias events', fontsize=9); ax.legend(fontsize=7, loc='lower right')
    fig.suptitle(f'|dxy| < c alone and on top of >= 2 passing stations. Circles: c set on even events at BsToMuMu efficiency 0.99/0.95/0.90/0.80. '
                 f'Bars 68%.\n{COND}. {TAG}', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/plots/eff_vs_bkg_dxy_odd.png', dpi=110); plt.close(fig)
    Pr('\nDONE')


if __name__ == '__main__':
    main()
