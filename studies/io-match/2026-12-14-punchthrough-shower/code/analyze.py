#!/usr/bin/env python3
"""Rechit counts near the track: real low-pT muons against punch-through hadrons and decays in flight (14 Dec 2026).

Input: <outdir>/candidates.csv.gz from build.py. Selected = npass >= 2 (inside-out selection, see build.py).
Populations (plain names in plots):
  real muons               cls 'real' in BsToMuMu, Upsilon1S, EtaBToJpsiJpsi
  punch-through hadrons    cls 'hadron' in Pions, MinBias (seed L1-track truth pion/kaon/proton; contains late decays)
  decays in flight         cls 'dif_main' or 'mu_other' in Pions, MinBias (includes pileup muons)
  counted only: real muons of the background samples, no truth / other pdg, and non-real classes of the signal samples.
Measures (per track, sums over crossed DT/CSC stations):
  S5, S10, S20 (nrh5/10/20 summed), Sz10 (DT theta, |y| < 10 cm), Sall (whole chambers), far = S20 - S5,
  ratio = S20 / max(S5, 1), max20 = largest station nrh20, inner20 = nrh20 of the innermost crossed station number
  (DT and CSC of that number summed), mean20 = S20 / crossed stations, nseg = segments in the 50 cm window (segment proxy).
Cuts: direction (keep low or keep high) and thresholds at real-muon target efficiencies are set on even events (evt % 2 == 0),
efficiencies and rejections quoted on odd events, 68% Clopper-Pearson intervals.
usage: analyze.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

SIG = ('BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi'); BKG = ('Pions', 'MinBias')
ST = ['MB1', 'MB2', 'MB3', 'MB4', 'ME1', 'ME2', 'ME3', 'ME4']
REG = ['barrel', 'overlap', 'endcap']
REGT = {'barrel': '|eta|<0.83', 'overlap': '0.83-1.24', 'endcap': '1.24-2.4'}
PTB = ['2-3', '3-4', '4-5', '5-10']          # 2-3 = underflow of the 3-10 GeV region
POP = ['real muons', 'punch-through hadrons', 'decays in flight']
COL = {'real muons': '#257de0', 'punch-through hadrons': '#f47230', 'decays in flight': '#00a888'}
SEL = 'track in L1 tk-muon cone dR<0.025 (fixed L1), >=2 stations pass provisional cuts'
TARGETS = (0.99, 0.95, 0.90, 0.80)
MEAS = ['S5', 'S10', 'S20', 'Sz10', 'Sall', 'far', 'ratio', 'max20', 'inner20', 'mean20', 'nseg']
MLAB = {'S5': 'rechits within 5 cm, summed over stations', 'S10': 'rechits within 10 cm, summed',
        'S20': 'rechits within 20 cm, summed', 'Sz10': 'DT theta rechits within 10 cm, summed',
        'Sall': 'all rechits of crossed chambers, summed', 'far': 'rechits 5-20 cm from the track, summed',
        'ratio': 'rechits within 20 cm / within 5 cm', 'max20': 'largest station count within 20 cm',
        'inner20': 'innermost crossed station, rechits within 20 cm', 'mean20': 'rechits within 20 cm per crossed station',
        'nseg': 'segments in the 50 cm window, summed'}


def cp(k, n, cl=0.68):
    if n == 0:
        return np.nan, np.nan, np.nan
    a = (1 - cl) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return k / n, lo, hi


def prepare(T):
    T = T.copy()
    T['ptbin'] = pd.cut(T.pt, [2, 3, 4, 5, 10, 1e9], right=False, labels=['2-3', '3-4', '4-5', '5-10', '>10']).astype(str)
    for c in ('n5', 'n10', 'n20', 'nz10', 'nrh'):
        T[f'sum_{c}'] = T[[f'{c}_{s}' for s in ST]].sum(axis=1, min_count=1).fillna(0)
    T['S5'], T['S10'], T['S20'], T['Sz10'], T['Sall'] = T.sum_n5, T.sum_n10, T.sum_n20, T.sum_nz10, T.sum_nrh
    T['far'] = T.S20 - T.S5
    T['ratio'] = T.S20 / np.maximum(T.S5, 1)
    T['max20'] = T[[f'n20_{s}' for s in ST]].max(axis=1).fillna(0)
    inner = np.full(len(T), np.nan)
    for i in (4, 3, 2, 1):
        v = T[[f'n20_MB{i}', f'n20_ME{i}']].sum(axis=1, min_count=1).values
        inner = np.where(np.isfinite(v), v, inner)
    T['inner20'] = np.nan_to_num(inner)
    T['mean20'] = T.S20 / np.maximum(T.ncross, 1)
    T['nseg'] = T[[f'nseg_{s}' for s in ST]].sum(axis=1)
    sig = T['sample'].isin(SIG); bkg = T['sample'].isin(BKG)
    T['pop'] = ''
    T.loc[sig & (T.cls == 'real'), 'pop'] = 'real muons'
    T.loc[bkg & (T.cls == 'hadron'), 'pop'] = 'punch-through hadrons'
    T.loc[bkg & T.cls.isin(['dif_main', 'mu_other']), 'pop'] = 'decays in flight'
    return T


def hist_uo(ax, x, lo, hi, nb, label, color, integer=True):
    x = np.asarray(x, float)
    if integer:
        step = 3 if hi - lo > 45 else 1      # 3-count bins for the wide summed measures
        edges = np.arange(lo, hi + 1, step) - 0.5
    else:
        edges = np.linspace(lo, hi, nb + 1)
    w = edges[1] - edges[0]
    u, o = int((x < edges[0]).sum()), int((x >= edges[-1]).sum())
    xb = np.concatenate([[edges[0] - w], edges, [edges[-1] + w]])
    h = np.histogram(np.clip(x, edges[0] - w / 2, edges[-1] + w / 2), xb)[0].astype(float)
    if len(x):
        h = h / len(x)
    ax.stairs(h, xb, color=color, lw=1.6, label=f'{label} N={len(x)} under {u} over {o}')
    for e in (edges[0], edges[-1]):
        ax.axvline(e, ls=':', c='k', lw=0.6)
    return u, o


def legend_colored(ax, fs=6.5):
    lg = ax.legend(fontsize=fs, frameon=False, loc='upper right')
    for t, l in zip(lg.get_texts(), lg.get_lines()):
        t.set_color(l.get_color())


RANGE = {'S5': (0, 40), 'S10': (0, 60), 'S20': (0, 90), 'Sz10': (0, 30), 'Sall': (0, 200), 'far': (0, 60),
         'ratio': (1, 5), 'max20': (0, 40), 'inner20': (0, 40), 'mean20': (0, 25), 'nseg': (0, 30)}
INTM = {'S5', 'S10', 'S20', 'Sz10', 'far', 'max20', 'inner20', 'nseg'}


def plot_measure(S, m, out):
    fig, axs = plt.subplots(3, 4, figsize=(17, 11), sharex=True)
    lo, hi = RANGE[m]
    for i, r in enumerate(REG):
        for j, b in enumerate(PTB):
            ax = axs[i, j]
            for p in POP:
                x = S[(S.region == r) & (S.ptbin == b) & (S['pop'] == p)][m]
                if m in INTM:
                    hist_uo(ax, x, lo, hi, 0, p, COL[p])
                else:
                    hist_uo(ax, x, lo, hi, 30, p, COL[p], integer=False)
            ax.set_title(f'{r} {REGT[r]}, track pT {b} GeV' + (' (underflow of 3-10)' if b == '2-3' else ''), fontsize=9)
            legend_colored(ax)
            if i == 2:
                ax.set_xlabel(MLAB[m] + '  (outer bins: under/overflow)', fontsize=8)
            if j == 0:
                ax.set_ylabel('fraction of candidates', fontsize=8)
    fig.suptitle(f'NOT CHECKED. {MLAB[m]}. Selected: {SEL}.\nReal muons: BsToMuMu+Upsilon1S+EtaB, background: SinglePi+MinBias, '
                 'PU200, CMSSW_20_1_0_pre5, probe v13. Normalised to unit area.', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(f'{out}/dist_{m}.png', dpi=110); plt.close(fig)


def plot_stations(S, c, b, out):
    fig, axs = plt.subplots(2, 4, figsize=(17, 8))
    hi = {'n5': 20, 'n10': 30, 'n20': 40, 'nz10': 20, 'nrh': 80}[c]
    sub = S[S.ptbin.isin(['3-4', '4-5', '5-10'])] if b == '3-10' else S[S.ptbin == b]
    for k, s in enumerate(ST):
        ax = axs[k // 4, k % 4]
        if c == 'nz10' and s.startswith('ME'):
            ax.text(0.5, 0.5, 'no theta count for CSC', ha='center', transform=ax.transAxes); ax.set_title(s); continue
        for p in POP:
            x = sub[(sub['pop'] == p)][f'{c}_{s}'].dropna()
            hist_uo(ax, x, 0, hi, 0, p, COL[p])
        ax.set_title(f'{s}, tracks crossing it, pT {b} GeV, all regions', fontsize=9)
        legend_colored(ax)
        ax.set_xlabel(f'{c} rechits in {s} (outer bins: under/overflow)', fontsize=8)
    fig.suptitle(f'NOT CHECKED. Per-station rechit count {c}. Selected: {SEL}. All regions pooled (eta spectra differ).\n'
                 'Real muons: BsToMuMu+Upsilon1S+EtaB, background: SinglePi+MinBias, PU200, probe v13. Unit area.', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(f'{out}/stations_{c}_pt{b}.png', dpi=105); plt.close(fig)


def plot_spectra(S, out):
    fig, axs = plt.subplots(2, 3, figsize=(16, 8))
    for i, r in enumerate(REG):
        for p in POP:
            x = S[(S.region == r) & (S['pop'] == p)]
            hist_uo(axs[0, i], x.pt, 2, 10, 16, p, COL[p], integer=False)
            hist_uo(axs[1, i], x.eta.abs(), 0, 2.4, 24, p, COL[p], integer=False)
        axs[0, i].set_title(f'{r} {REGT[r]}: track pT (GeV), 2-3 shown as underflow region', fontsize=9)
        axs[1, i].set_title(f'{r}: track |eta|', fontsize=9)
        legend_colored(axs[0, i]); legend_colored(axs[1, i])
    fig.suptitle(f'NOT CHECKED. Spectra of the compared populations. Selected: {SEL}. Unit area.', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(f'{out}/spectra.png', dpi=105); plt.close(fig)


def working_points(S, rep):
    rows = []
    groups = [(r, b) for r in REG for b in ('3-4', '4-5', '5-10', '3-10')]
    for r, b in groups:
        pb = ['3-4', '4-5', '5-10'] if b == '3-10' else [b]
        g = S[(S.region == r) & S.ptbin.isin(pb)]
        sig = g[g['pop'] == 'real muons']; had = g[g['pop'] == 'punch-through hadrons']; dif = g[g['pop'] == 'decays in flight']
        bk = g[g['sample'].isin(BKG)]
        hx = g[g['pop_x'] == 'hadrons in signal samples']
        se, so = sig[sig.parity == 'even'], sig[sig.parity == 'odd']
        he = had[had.parity == 'even']
        for m in MEAS:
            if len(se) < 5 or len(he) < 3:
                continue
            keep_low = np.median(he[m]) >= np.median(se[m])
            for t in TARGETS:
                xs = np.sort(se[m].values)
                if keep_low:   # keep m <= c; smallest c with even eff >= t
                    c = xs[int(np.ceil(t * len(xs))) - 1]
                    f = lambda d: d[m] <= c
                else:
                    c = xs[len(xs) - int(np.ceil(t * len(xs)))]
                    f = lambda d: d[m] >= c
                row = {'region': r, 'ptbin': b, 'measure': m, 'keep': 'low' if keep_low else 'high', 'target': t, 'cut': c,
                       'sig_even_k': int(f(se).sum()), 'sig_even_n': len(se),
                       'had_even_rej_k': int((~f(he)).sum()), 'had_even_n': len(he)}
                for nm, d in (('sig', so), ('had', had[had.parity == 'odd']), ('dif', dif[dif.parity == 'odd']),
                              ('bkgall', bk[bk.parity == 'odd']), ('hadx', hx[hx.parity == 'odd'])):
                    k = int(f(d).sum()) if nm == 'sig' else int((~f(d)).sum())
                    e, l_, h_ = cp(k, len(d))
                    row.update({f'{nm}_odd_k': k, f'{nm}_odd_n': len(d), f'{nm}_odd': e, f'{nm}_odd_lo': l_, f'{nm}_odd_hi': h_})
                rows.append(row)
    W = pd.DataFrame(rows)
    W['had_even_rej'] = W.had_even_rej_k / W.had_even_n
    return W


def plot_roc(S, W, best, out, tag=''):
    fig, axs = plt.subplots(3, 4, figsize=(17, 11))
    cols = ['#257de0', '#f47230', '#00a888', '#e24d8b', '#008a17']
    for i, r in enumerate(REG):
        for j, b in enumerate(('3-4', '4-5', '5-10', '3-10')):
            ax = axs[i, j]
            pb = ['3-4', '4-5', '5-10'] if b == '3-10' else [b]
            g = S[(S.region == r) & S.ptbin.isin(pb) & (S.parity == 'odd')]
            sg = g[g['pop'] == 'real muons']; hd = g[g['pop'] == 'punch-through hadrons']
            ax.set_title(f'{r} {REGT[r]}, pT {b} GeV, odd events: real {len(sg)}, hadrons {len(hd)}', fontsize=9)
            for c_, m in zip(cols, best):
                w = W[(W.region == r) & (W.ptbin == b) & (W.measure == m)]
                if len(sg) == 0 or len(hd) == 0 or len(w) == 0:
                    continue
                keep_low = w.keep.iloc[0] == 'low'
                th = np.unique(np.concatenate([sg[m].values, hd[m].values]))
                eff = [((sg[m] <= t) if keep_low else (sg[m] >= t)).mean() for t in th]
                rej = [(~((hd[m] <= t) if keep_low else (hd[m] >= t))).mean() for t in th]
                ax.step(eff, rej, where='post', color=c_, lw=1.2, label=f'{m} ({"keep low" if keep_low else "keep high"})')
                ax.errorbar(w.sig_odd, w.had_odd, xerr=[w.sig_odd - w.sig_odd_lo, w.sig_odd_hi - w.sig_odd],
                            yerr=[w.had_odd - w.had_odd_lo, w.had_odd_hi - w.had_odd], fmt='o', ms=4, color=c_, lw=0.8)
            ax.set_xlim(0.5, 1.01); ax.set_ylim(-0.01, 1.01); ax.grid(alpha=0.3)
            ax.set_xlabel('real-muon efficiency (odd)', fontsize=8); ax.set_ylabel('punch-through hadrons removed (odd)', fontsize=8)
            legend_colored(ax, 7)
    fig.suptitle(f'NOT CHECKED. Real-muon efficiency against punch-through hadron rejection. Selected: {SEL}'
                 + ('; in addition >= 3 passing stations' if tag else '') + '.\n'
                 'Lines: odd-event scan. Points: cuts set on even events at real-muon efficiency 0.99/0.95/0.90/0.80, '
                 'measured on odd events, 68% Clopper-Pearson bars.', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(f'{out}/roc_odd{tag}.png', dpi=110); plt.close(fig)


def main():
    out = sys.argv[1]; pl = f'{out}/plots'; os.makedirs(pl, exist_ok=True)
    T = prepare(pd.read_csv(f'{out}/candidates.csv.gz'))
    S = T[T.npass >= 2].copy()
    S.to_csv(f'{out}/selected.csv.gz', index=False, float_format='%.5g')
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    ev = pd.read_csv(f'{out}/events.csv')
    P('Events per sample:'); P(ev.groupby('sample').size().to_string())
    P('\nSelected candidates per sample, truth class, region, pT bin (2-3 = underflow, >10 = overflow):')
    c = S.groupby(['sample', 'cls', 'region', 'ptbin']).size().unstack('ptbin', fill_value=0)
    c.to_csv(f'{out}/counts_selected.csv'); P(c.to_string())
    P('\nCompared populations (selected), region x pT bin:')
    c2 = S[S['pop'] != ''].groupby(['pop', 'region', 'ptbin']).size().unstack('ptbin', fill_value=0)
    c2.to_csv(f'{out}/counts_populations.csv'); P(c2.to_string())
    P('\nMedians of the measures, region x pT bin x population (selected, all events):')
    md = S[S['pop'] != ''].groupby(['region', 'ptbin', 'pop'])[MEAS].median()
    md.to_csv(f'{out}/medians.csv', float_format='%.3g'); P(md.round(2).to_string())
    P('\nMean track pT and |eta| per region and population (spectra differ inside a bin?), pT 3-10:')
    sp = S[(S['pop'] != '') & S.ptbin.isin(['3-4', '4-5', '5-10'])].assign(aeta=lambda d: d.eta.abs()).groupby(
        ['region', 'pop'])[['pt', 'aeta']].agg(['count', 'mean', 'median'])
    P(sp.round(2).to_string())
    plot_spectra(S, pl)
    for m in MEAS:
        plot_measure(S, m, pl)
    for cc in ('n5', 'n10', 'n20', 'nz10'):
        for b in ('3-4', '4-5', '5-10', '3-10'):
            plot_stations(S, cc, b, pl)
    P('\nLike-for-like in eta: endcap, pT 3-10 GeV, medians (and counts) per |eta| bin and population')
    E = S[(S.region == 'endcap') & S.ptbin.isin(['3-4', '4-5', '5-10']) & (S['pop'] != '')].copy()
    E['etabin'] = pd.cut(E.eta.abs(), [1.24, 1.6, 2.0, 2.4]).astype(str)
    me = E.groupby(['etabin', 'pop']).agg(n=('S20', 'size'), S20=('S20', 'median'), S10=('S10', 'median'), Sall=('Sall', 'median'),
                                          ratio=('ratio', 'median'), ncross=('ncross', 'median'), npass=('npass', 'median'))
    me.to_csv(f'{out}/medians_endcap_etabins.csv', float_format='%.3g'); P(me.round(2).to_string())
    P('\nSame number of passing stations: endcap, pT 3-10 GeV, medians per npass and population')
    mn = E.groupby(['npass', 'pop']).agg(n=('S20', 'size'), S20=('S20', 'median'), S10=('S10', 'median'), S5=('S5', 'median'),
                                         ratio=('ratio', 'median'), mean20=('mean20', 'median'), eta=('eta', lambda x: np.median(np.abs(x))))
    mn.to_csv(f'{out}/medians_endcap_npass.csv', float_format='%.3g'); P(mn.round(2).to_string())
    P('\nPer-station fraction of crossing tracks with 0 rechits within 20 cm, pT 3-10 GeV, all regions (k/n):')
    G = S[S.ptbin.isin(['3-4', '4-5', '5-10']) & (S['pop'] != '')]
    for p in POP:
        g = G[G['pop'] == p]
        P(f'  {p:22s} ' + '  '.join(f"{s} {int((g[f'n20_{s}'] == 0).sum())}/{int(g[f'n20_{s}'].notna().sum())}" for s in ST))
    # cross-check population: pileup hadrons in the signal samples (same seed-truth label)
    S['pop_x'] = np.where(S['sample'].isin(SIG) & (S.cls == 'hadron'), 'hadrons in signal samples', '')
    W = working_points(S, rep)
    W.to_csv(f'{out}/working_points.csv', index=False, float_format='%.4g')
    # in addition to the station count: same study on candidates with >= 3 passing stations (lowpt-cuts-v1 reference cut)
    W3 = working_points(S[S.npass >= 3], rep)
    W3.to_csv(f'{out}/working_points_npass3.csv', index=False, float_format='%.4g')
    P('\nIn addition to >= 3 passing stations. Endcap: ranking on even events (cut at even real-muon eff >= 0.95), then odd results')
    e3 = W3[(W3.region == 'endcap') & (W3.ptbin == '3-10') & (W3.target == 0.95)].sort_values('had_even_rej', ascending=False)
    P(e3[['measure', 'keep', 'cut', 'sig_even_k', 'sig_even_n', 'had_even_rej_k', 'had_even_n', 'had_even_rej']].to_string(index=False))
    for _, w in W3[(W3.region == 'endcap') & W3.measure.isin(list(e3.measure.head(3)))].iterrows():
        s = f"npass>=3 {w.region:7s} {w.ptbin:5s} {w.measure:7s} keep {w.keep:4s} cut {w.cut:6.3g} target {w.target:.2f}: "
        for nm in ('sig', 'had', 'dif', 'bkgall', 'hadx'):
            if w[f'{nm}_odd_n'] > 0:
                s += f"{nm} {int(w[f'{nm}_odd_k'])}/{int(w[f'{nm}_odd_n'])}={w[f'{nm}_odd']:.2f} [{w[f'{nm}_odd_lo']:.2f},{w[f'{nm}_odd_hi']:.2f}]  "
            else:
                s += f"{nm} 0/0  "
        P(s)
    plot_roc(S[S.npass >= 3], W3, list(e3.measure.head(4)), pl, tag='_npass3')
    # best measures: chosen on EVEN events, endcap 3-10 pooled, hadron rejection at even real-muon eff target 0.95
    e = W[(W.region == 'endcap') & (W.ptbin == '3-10') & (W.target == 0.95)].sort_values('had_even_rej', ascending=False)
    P('\nRanking (even events, endcap 3-10 GeV, cut at even real-muon efficiency >= 0.95): hadron rejection on even')
    P(e[['measure', 'keep', 'cut', 'sig_even_k', 'sig_even_n', 'had_even_rej_k', 'had_even_n', 'had_even_rej']].to_string(index=False))
    best = list(e.measure.head(4))
    if 'S20' not in best:
        best.append('S20')
    P('\nBest measures (even ranking):', best)
    P('\nOdd-event results for the best measures: sig = real-muon efficiency, had = hadrons removed, dif = decays in flight '
      'removed, bkgall = all selected background-sample candidates removed, hadx = hadrons (pileup) in the signal samples removed, cross-check; k/n and 68% CP interval')
    for _, w in W[W.measure.isin(best)].iterrows():
        s = f"{w.region:7s} {w.ptbin:5s} {w.measure:7s} keep {w.keep:4s} cut {w.cut:6.3g} target {w.target:.2f}: "
        for nm in ('sig', 'had', 'dif', 'bkgall', 'hadx'):
            if w[f'{nm}_odd_n'] > 0:
                s += f"{nm} {int(w[f'{nm}_odd_k'])}/{int(w[f'{nm}_odd_n'])}={w[f'{nm}_odd']:.2f} [{w[f'{nm}_odd_lo']:.2f},{w[f'{nm}_odd_hi']:.2f}]  "
            else:
                s += f"{nm} 0/0  "
        P(s)
    plot_roc(S, W, best, pl)
    rep.close()
    print('ANALYZE END')


if __name__ == '__main__':
    main()
