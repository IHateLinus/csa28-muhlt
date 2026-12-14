#!/usr/bin/env python3
"""First cut-based low-pT selection against fakes, inside-out candidates seeded by L1 tracker muons (14 Dec 2026). NOT CHECKED.

Input: out/candidates.csv.gz, out/events.csv, out/prompt_muons_seeding.csv from code/build.py (definitions there).
Real (efficiency): BsToMuMu candidates of class real. Background: every MinBias candidate, counted per MinBias event.
Bins: region by track |eta| (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4), track pT 2-5 and 5-10 GeV.
Cuts are set on EVEN events (evt % 2 == 0) and evaluated on ODD events, separately in each of the 6 bins (so cuts may depend on
pT and region). Cut grid [choice, listed in the README]:
  P  best-segment |pull x| < P counted per passing station        P in inf, 6, 4, 3, 2   (NaN pull fails a finite P)
  k  number of passing stations with |pull x| < P >= k           k in 0, 1, 2, 3, 4
  o  outermost passing station number >= o                       o in 0, 2, 3, 4
  n  l1tk_nst of the seed >= n                                   n in 1, 2, 3
  D  largest best-segment |dx| over passing stations < D (cm)    D in inf, 20, 10, 5
  h  smallest best-segment hit count over passing stations >= h  h in 0, 5, 6
Even events: efficiency and background per event of every grid point, Pareto front. Operating points: for each target even
efficiency (0.99 0.95 0.90 0.85 0.80 0.70 0.60) the grid point with the lowest even background reaching it (ties: higher even
efficiency, then fewer active cuts). Odd events: efficiency with 68% Clopper-Pearson, background per event with 68% bootstrap
over odd MinBias events (2000 resamples, seed 1). Cross-checks on odd events: real efficiency in SingleMuPt10 and ZMM,
background per event from non-real candidates in BsToMuMu (pileup of a signal sample).
usage: analyze.py <outdir>
"""
import sys, os, itertools
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

ST = ['MB1', 'MB2', 'MB3', 'MB4', 'ME1', 'ME2', 'ME3', 'ME4']
REGS = ['barrel', 'overlap', 'endcap']; PTB = ['2-5', '5-10']
GRID = dict(P=[np.inf, 6, 4, 3, 2], k=[0, 1, 2, 3, 4], o=[0, 2, 3, 4], n=[1, 2, 3], D=[np.inf, 20, 10, 5], h=[0, 5, 6])
TARGETS = [0.99, 0.95, 0.90, 0.85, 0.80, 0.70, 0.60]
COND = 'CMSSW_20_1_0_pre5, PU200, D128, probe-v11b'
TAG = 'NOT CHECKED'
CREAL, CBKG = 'C0', 'C3'


def cp(k, n, cl=0.6827):
    if n == 0:
        return np.nan, np.nan
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def boot(per_event, nb=2000, seed=1):
    r = np.random.default_rng(seed); x = np.asarray(per_event, float)
    if len(x) == 0:
        return np.nan, np.nan
    m = x[r.integers(0, len(x), (nb, len(x)))].mean(axis=1)
    return np.percentile(m, 16), np.percentile(m, 84)


def derived(T):
    for P in GRID['P']:
        c = np.zeros(len(T), int)
        for s in ST:
            c += ((T[f'pass_{s}'] == 1) & (T[f'apx_{s}'] < P)).astype(int).values
        T[f'nP_{P:g}'] = c
    dx = T[[f'dx_{s}' for s in ST]].values; nh = T[[f'nhit_{s}' for s in ST]].values
    ap = T[[f'apx_{s}' for s in ST]].values; dy = T[[f'dy_{s}' for s in ST]].values
    T['max_dx'] = np.where(T.npass > 0, np.nanmax(np.where(np.isnan(dx), -1, dx), axis=1), np.nan)
    T['min_nhit'] = np.where(T.npass > 0, np.nanmin(np.where(np.isnan(nh), 99, nh), axis=1), np.nan)
    T['max_apx'] = np.where(np.isfinite(ap).any(axis=1), np.nanmax(np.where(np.isnan(ap), -1, ap), axis=1), np.nan)
    T['max_dy'] = np.where(np.isfinite(dy).any(axis=1), np.nanmax(np.where(np.isnan(dy), -1, dy), axis=1), np.nan)
    T['abseta'] = T.eta.abs()
    return T


def passmask(T, c):
    P, k, o, n, D, h = c
    m = (T[f'nP_{P:g}'].values >= k) & (T.outer.values >= o) & (T.l1tk_nst.values >= n)
    if np.isfinite(D):
        m &= np.nan_to_num(T.max_dx.values, nan=0.0) < D   # no passing station: no dx to cut on
    if h > 0:
        m &= np.nan_to_num(T.min_nhit.values, nan=99) >= h
    return m


def label(c):
    P, k, o, n, D, h = c
    s = []
    if k > 0:
        s.append(f'>={k} st' + (f' |pull x|<{P:g}' if np.isfinite(P) else ''))
    if o > 0:
        s.append(f'outer>={o}')
    if n > 1:
        s.append(f'L1 nst>={n}')
    if np.isfinite(D):
        s.append(f'|dx|<{D:g}')
    if h > 0:
        s.append(f'hits>={h}')
    return ', '.join(s) if s else 'no cut'


def nactive(c):
    P, k, o, n, D, h = c
    return int(k > 0) + int(k > 0 and np.isfinite(P)) + int(o > 0) + int(n > 1) + int(np.isfinite(D)) + int(h > 0)


def per_event_counts(B, mask, evts):
    c = pd.Series(0, index=evts)
    hit = B[mask].groupby(['file', 'evt']).size()
    c.loc[hit.index] = hit.values
    return c.values


def hist_uo(ax, x, bins, lab, color):
    x = np.asarray(x, float); nnan = int(np.isnan(x).sum()); x = x[~np.isnan(x)]
    lo, hi = bins[0], bins[-1]; w = bins[1] - bins[0]
    u, o = int((x < lo).sum()), int((x >= hi).sum())
    xb = np.concatenate([[lo - w], bins, [hi + w]])
    h = np.histogram(np.clip(x, lo - w / 2, hi + w / 2), xb)[0].astype(float)
    if h.sum() > 0:
        h /= h.sum()
    ax.stairs(h, xb, color=color, lw=1.5, label=f'{lab} N={len(x)}, under {u}, over {o}' + (f', no value {nnan}' if nnan else ''))
    for e in (lo, hi):
        ax.axvline(e, ls=':', c='k', lw=0.6)


def main():
    out = sys.argv[1]; pdir = f'{out}/plots'; os.makedirs(pdir, exist_ok=True)
    T = derived(pd.read_csv(f'{out}/candidates.csv.gz'))
    E = pd.read_csv(f'{out}/events.csv'); E['parity'] = np.where(E.evt % 2 == 0, 'even', 'odd')
    M = pd.read_csv(f'{out}/prompt_muons_seeding.csv')
    rep = open(f'{out}/summary.txt', 'w')
    def Pr(*x):
        print(*x); print(*x, file=rep)
    Pr(f'Low-pT cut-based selection, inside-out seeded by L1 tracker muons. {COND}. {TAG}, candidate.')
    Pr('\nEvents per sample and parity [M] (events.csv)')
    Pr(E.groupby(['sample', 'parity']).size().unstack().to_string())
    Pr('\nCandidates per sample, class, region, pT bin [M] (candidates.csv.gz), all events')
    Pr(T.groupby(['sample', 'cls', 'region', 'ptbin']).size().unstack(['ptbin']).fillna(0).astype(int).to_string())
    # seeding efficiency
    M['ptbin'] = np.where(M.pt < 5, '2-5', '5-10')
    rows = []
    for (smp, reg, pb), g in M.groupby(['sample', 'region', 'ptbin']):
        k, n = int(g.candidate.sum()), len(g); lo, hi = cp(k, n)
        rows.append(dict(sample=smp, region=reg, ptbin=pb, muons=n, in_cone=k, frac=k / n, lo68=lo, hi68=hi))
    Sd = pd.DataFrame(rows); Sd.to_csv(f'{out}/seeding_eff.csv', index=False, float_format='%.4f')
    Pr('\nSeeding [M]: prompt muons with own track 2-10 GeV, |eta|<2.4, whose track is a candidate (L1 tracker muon cone), all events')
    Pr(Sd.round(3).to_string(index=False))
    nanp = {s: int(((T[f'pass_{s}'] == 1) & T[f'apx_{s}'].isna()).sum()) for s in ST}
    Pr(f'\nPassing stations with no stored pull x (fail any finite pull cut): {nanp}')

    real = T[(T['sample'] == 'BsToMuMu') & (T.cls == 'real')]
    bkg = T[T['sample'] == 'MinBias']
    grid = list(itertools.product(*GRID.values()))
    Pr(f'\nCut grid: {len(grid)} points ' + ', '.join(f'{k}={v}' for k, v in GRID.items()))
    allg, ops = [], []
    xchk = {'SingleMuPt10': T[(T['sample'] == 'SingleMuPt10') & (T.cls == 'real')], 'ZMM': T[(T['sample'] == 'ZMM') & (T.cls == 'real')]}
    bsb = T[(T['sample'] == 'BsToMuMu') & (T.cls != 'real')]
    for reg in REGS:
        for pb in PTB:
            sel = lambda D, par: D[(D.region == reg) & (D.ptbin == pb) & (D.parity == par)]
            re_, ro_ = sel(real, 'even'), sel(real, 'odd'); be_, bo_ = sel(bkg, 'even'), sel(bkg, 'odd')
            ne = int((E[(E['sample'] == 'MinBias')].parity == 'even').sum()); no = int((E[(E['sample'] == 'MinBias')].parity == 'odd').sum())
            evo = pd.MultiIndex.from_frame(E[(E['sample'] == 'MinBias') & (E.parity == 'odd')][['file', 'evt']])
            G = []
            for c in grid:
                ke = int(passmask(re_, c).sum()) if len(re_) else 0
                be = int(passmask(be_, c).sum()) if len(be_) else 0
                G.append(dict(region=reg, ptbin=pb, cut=label(c), P=c[0], k=c[1], o=c[2], n=c[3], D=c[4], h=c[5], nact=nactive(c),
                              real_even=len(re_), real_even_pass=ke, eff_even=ke / len(re_) if len(re_) else np.nan,
                              bkg_even_pass=be, bkg_per_ev_even=be / ne))
            G = pd.DataFrame(G)
            # Pareto front on even events (no other point has >= eff and <= bkg with one strict)
            Gs = G.sort_values(['bkg_per_ev_even', 'eff_even', 'nact'], ascending=[True, False, True])
            best = -1; front = []
            for i, r in Gs.iterrows():
                if r.eff_even > best:
                    front.append(i); best = r.eff_even
            G['front'] = G.index.isin(front)
            allg.append(G)
            chosen = [('no cut', (np.inf, 0, 0, 1, np.inf, 0), 'reference'), ('>=2 st', (np.inf, 2, 0, 1, np.inf, 0), 'reference')]
            for t in TARGETS:
                q = G[G.eff_even >= t - 1e-9].sort_values(['bkg_per_ev_even', 'eff_even', 'nact'], ascending=[True, False, True])
                if len(q):
                    r = q.iloc[0]
                    chosen.append((f'eff_even>={t:.2f}', (r.P, int(r.k), int(r.o), int(r.n), r.D, int(r.h)), 'grid'))
            for i in front:
                r = G.loc[i]
                chosen.append(('front', (r.P, int(r.k), int(r.o), int(r.n), r.D, int(r.h)), 'front'))
            seen = set()
            for nm, c, kind in chosen:
                key = (nm if kind != 'front' else 'front', c)
                if key in seen:
                    continue
                seen.add(key)
                ko, n_ = int(passmask(ro_, c).sum()) if len(ro_) else 0, len(ro_)
                lo, hi = cp(ko, n_)
                cnt = per_event_counts(bo_, passmask(bo_, c), evo) if len(bo_) else np.zeros(no)
                blo, bhi = boot(cnt)
                ke = int(passmask(re_, c).sum()) if len(re_) else 0
                be = int(passmask(be_, c).sum()) if len(be_) else 0
                row = dict(region=reg, ptbin=pb, point=nm, kind=kind, cut=label(c), P=c[0], k=c[1], o=c[2], n=c[3], D=c[4], h=c[5],
                           real_even=len(re_), real_even_pass=ke, bkg_even_pass=be, minbias_even_events=ne,
                           real_odd=n_, real_odd_pass=ko, eff_odd=ko / n_ if n_ else np.nan, eff_lo68=lo, eff_hi68=hi,
                           minbias_odd_events=no, bkg_odd_pass=int(cnt.sum()), bkg_per_ev_odd=cnt.mean(), bkg_lo68=blo, bkg_hi68=bhi)
                for smp, X in xchk.items():
                    xo = X[(X.region == reg) & (X.ptbin == pb) & (X.parity == 'odd')]
                    row[f'{smp}_real_odd'] = len(xo); row[f'{smp}_real_odd_pass'] = int(passmask(xo, c).sum()) if len(xo) else 0
                bs = bsb[(bsb.region == reg) & (bsb.ptbin == pb) & (bsb.parity == 'odd')]
                nbs = int((E[E['sample'] == 'BsToMuMu'].parity == 'odd').sum())
                row['BsToMuMu_nonreal_odd_pass'] = int(passmask(bs, c).sum()) if len(bs) else 0
                row['BsToMuMu_odd_events'] = nbs
                ops.append(row)
    G = pd.concat(allg, ignore_index=True); G.to_csv(f'{out}/grid_even.csv.gz', index=False, float_format='%.5g')
    O = pd.DataFrame(ops); O.to_csv(f'{out}/points_odd.csv', index=False, float_format='%.5g')
    Pr('\nOperating points: cuts set on EVEN events, evaluated on ODD events [M]. eff = BsToMuMu real candidates passing / real candidates;')
    Pr('bkg = MinBias candidates passing per odd MinBias event, 68% bootstrap. Cross-checks: SingleMuPt10, ZMM real passing/total (odd),')
    Pr('BsToMuMu non-real candidates passing (odd events). Efficiency is relative to candidates (track already in the L1 tracker muon cone).')
    for (reg, pb), g in O[O.kind != 'front'].groupby(['region', 'ptbin'], sort=False):
        Pr(f'\n== {reg}, track pT {pb} GeV. even: real {g.real_even.iloc[0]}, MinBias events {g.minbias_even_events.iloc[0]}; '
           f'odd: real {g.real_odd.iloc[0]}, MinBias events {g.minbias_odd_events.iloc[0]}')
        for r in g.itertuples():
            Pr(f'  {r.point:16s} {r.cut:45s} even {r.real_even_pass}/{r.real_even} bkg {r.bkg_even_pass} | ODD eff {r.real_odd_pass}/{r.real_odd}'
               f' = {r.eff_odd:.3f} [{r.eff_lo68:.3f},{r.eff_hi68:.3f}]  bkg/ev {r.bkg_per_ev_odd:.4f} [{r.bkg_lo68:.4f},{r.bkg_hi68:.4f}]'
               f' ({r.bkg_odd_pass})  | SMu10 {r.SingleMuPt10_real_odd_pass}/{r.SingleMuPt10_real_odd} ZMM {r.ZMM_real_odd_pass}/{r.ZMM_real_odd}'
               f' Bs-nonreal {r.BsToMuMu_nonreal_odd_pass}/{r.BsToMuMu_odd_events}ev')
    # barrel detail
    Pr('\nBarrel real candidates (BsToMuMu, all events): pT bin x l1tk_nst x npass [M]')
    b = real[real.region == 'barrel']
    Pr(b.groupby(['ptbin', 'l1tk_nst', 'npass']).size().to_string())
    Pr('Barrel MinBias candidates (all events): ' + b.shape[0].__str__() + ' real; MinBias ' + str((bkg.region == 'barrel').sum()))
    Pr(bkg[bkg.region == 'barrel'].groupby(['ptbin', 'l1tk_nst', 'npass']).size().to_string())
    rep.close()

    # ---- curves, odd events
    fig, axs = plt.subplots(2, 3, figsize=(18, 10), squeeze=False)
    for i, pb in enumerate(PTB):
        for j, reg in enumerate(REGS):
            ax = axs[i, j]; g = O[(O.region == reg) & (O.ptbin == pb)]
            ge = G[(G.region == reg) & (G.ptbin == pb) & G.front].sort_values('bkg_per_ev_even')
            ax.step(ge.bkg_per_ev_even.clip(lower=1e-3), ge.eff_even, where='post', color='C2', lw=1, label='Pareto front, even events (cuts set here)')
            f = g[g.kind == 'front'].sort_values('bkg_per_ev_odd')
            ax.errorbar(f.bkg_per_ev_odd.clip(lower=1e-3), f.eff_odd, xerr=[f.bkg_per_ev_odd - f.bkg_lo68, f.bkg_hi68 - f.bkg_per_ev_odd],
                        yerr=[f.eff_odd - f.eff_lo68, f.eff_hi68 - f.eff_odd], fmt='o', ms=3, color='C0', alpha=0.6,
                        label='same cuts, odd events')
            for r in g[g.kind != 'front'].itertuples():
                col = 'k' if r.kind == 'reference' else 'C1'
                ax.errorbar(max(r.bkg_per_ev_odd, 1e-3), r.eff_odd, xerr=[[r.bkg_per_ev_odd - r.bkg_lo68], [r.bkg_hi68 - r.bkg_per_ev_odd]],
                            yerr=[[r.eff_odd - r.eff_lo68], [r.eff_hi68 - r.eff_odd]], fmt='s', ms=6, color=col, mfc='none')
                ax.annotate(f'{r.point}: {r.cut}', (max(r.bkg_per_ev_odd, 1e-3), r.eff_odd), fontsize=6, xytext=(4, -3),
                            textcoords='offset points', color=col)
            ax.set_xscale('log'); ax.set_xlim(5e-4, 1.5); ax.set_ylim(-0.02, 1.05)
            ax.axvline(1e-3, ls=':', c='k', lw=0.6)
            n_ = g.real_odd.iloc[0] if len(g) else 0
            ax.set_title(f'{reg}, track pT {pb} GeV. odd: {n_} real, {g.minbias_odd_events.iloc[0] if len(g) else 0} MinBias ev. {TAG}', fontsize=9)
            ax.set_xlabel('MinBias candidates passing per event (0 drawn at 1e-3)'); ax.set_ylabel('real-muon efficiency (BsToMuMu)')
            ax.grid(alpha=0.3); ax.legend(fontsize=7, loc='lower right')
    fig.suptitle('Inside-out candidates seeded by L1 tracker muons (track in dR<0.02 cone, |eta|<2.4). Cuts chosen on even events per bin, '
                 f'shown on odd events.\nBlack: references (no cut, >=2 stations). Orange: lowest even background at a target even efficiency. '
                 f'Bars 68% (Clopper-Pearson, bootstrap). {COND}. {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{pdir}/eff_vs_bkg_odd.png', dpi=110); plt.close(fig)

    # ---- per-variable distributions, real (BsToMuMu) vs MinBias, all events
    V = [('npass', np.arange(-0.5, 6.5, 1), 'passing DT/CSC stations'), ('inner', np.arange(-0.5, 5.5, 1), 'innermost passing station (0 none)'),
         ('outer', np.arange(-0.5, 5.5, 1), 'outermost passing station (0 none)'), ('l1tk_nst', np.arange(-0.5, 6.5, 1), 'L1 tracker muon stations (l1tk_nst)'),
         ('l1tk_qual', np.arange(-0.5, 16.5, 1), 'L1 tracker muon quality (l1tk_qual)'), ('max_apx', np.linspace(0, 10, 41), 'largest best-segment |pull x| over passing stations'),
         ('max_dx', np.linspace(0, 40, 41), 'largest best-segment |dx| over passing stations [cm]'), ('max_dy', np.linspace(0, 60, 31), 'largest best-segment |dy| (y measured) [cm]'),
         ('min_nhit', np.arange(-0.5, 13.5, 1), 'smallest best-segment hit count over passing stations'), ('nseg_window', np.arange(-0.5, 40.5, 1), 'segments in the 50 cm window, all stations'),
         ('pt', np.linspace(2, 10, 33), 'track pT [GeV]'), ('abseta', np.linspace(0, 2.4, 25), 'track |eta|'), ('dr_l1tk', np.linspace(0, 0.02, 21), 'dR to the seed')]
    for v, bins, xl in V:
        fig, axs = plt.subplots(2, 3, figsize=(18, 9), squeeze=False)
        for i, pb in enumerate(PTB):
            for j, reg in enumerate(REGS):
                ax = axs[i, j]
                hist_uo(ax, real[(real.region == reg) & (real.ptbin == pb)][v], bins, 'real (BsToMuMu prompt)', CREAL)
                hist_uo(ax, bkg[(bkg.region == reg) & (bkg.ptbin == pb)][v], bins, 'background (MinBias, all)', CBKG)
                ax.set_yscale('log'); ax.set_xlabel(xl); ax.set_ylabel('fraction of candidates')
                ax.set_title(f'{reg}, track pT {pb} GeV, all events. {TAG}', fontsize=9); ax.legend(fontsize=7)
        fig.suptitle(f'{xl}. Candidates: track 2-10 GeV, |eta|<2.4, in dR<0.02 of an L1 tracker muon; stations pass the provisional '
                     f'flat 99.5% |dx|,|dy| cuts.\nUnit area, first/last bin = under/overflow. {COND}. {TAG}', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{pdir}/var_{v}.png', dpi=100); plt.close(fig)
    # per-station best-segment variables
    SV = [('dx', np.linspace(0, 40, 41), '|dx| [cm]'), ('apx', np.linspace(0, 10, 41), '|pull x|'), ('dy', np.linspace(0, 60, 31), '|dy| [cm]'),
          ('nhit', np.arange(-0.5, 13.5, 1), 'hits'), ('nseg', np.arange(-0.5, 15.5, 1), 'segments in window')]
    for pb in PTB:
        fig, axs = plt.subplots(8, 5, figsize=(24, 30), squeeze=False)
        for i, s in enumerate(ST):
            for j, (v, bins, xl) in enumerate(SV):
                ax = axs[i, j]; col = f'{v}_{s}'
                if v == 'nseg':
                    rr = real[(real.ptbin == pb) & (real[col] > 0)][col]; bb = bkg[(bkg.ptbin == pb) & (bkg[col] > 0)][col]
                else:
                    rr = real[(real.ptbin == pb) & (real[f'pass_{s}'] == 1)][col]; bb = bkg[(bkg.ptbin == pb) & (bkg[f'pass_{s}'] == 1)][col]
                hist_uo(ax, rr, bins, 'real', CREAL); hist_uo(ax, bb, bins, 'MinBias', CBKG)
                ax.set_yscale('log'); ax.set_xlabel(f'{s} best passing segment {xl}' if v != 'nseg' else f'{s} {xl} (stations with >=1)')
                ax.set_title(f'{s}, pT {pb} GeV, all regions, all events. {TAG}', fontsize=8); ax.legend(fontsize=6)
        fig.suptitle(f'Per station, candidates track pT {pb} GeV (dR<0.02 L1 tracker muon cone). Real BsToMuMu prompt vs MinBias.\n'
                     f'Unit area, first/last bin = under/overflow. {COND}. {TAG}', fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(f'{pdir}/stations_pt{pb}.png', dpi=80); plt.close(fig)
    print('ANALYZE END')


if __name__ == '__main__':
    main()
