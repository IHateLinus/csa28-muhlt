#!/usr/bin/env python3
"""Plots from the saved tables of scan_pd.py (curves.csv.gz, working_points.csv, totals_wp.csv). NOT CHECKED.
usage: plots_pd.py <run dir>
"""
import sys, os, textwrap
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_pd as SP   # noqa: E402

FST = {'W2': ('k', 'o', 'window, >= 2 st'), 'P2': ('C4', '^', 'pull, >= 2 st'), 'P3': ('C1', 'v', 'pull, >= 3 st'),
       'WP2': ('C2', 's', 'window(99.5%) and pull, >= 2 st'), 'C2': ('C0', 'D', 'window(99.5%), >= 2 st, chi2/ndf'),
       'P1': ('C6', 'x', 'pull, >= 1 st')}
TAG = 'probe-v13-prod-v1, PU200. Cuts derived on even events (7 signal samples), counted on odd events. NOT CHECKED'


def sup(fig, text, **kw):
    """figure title wrapped to the figure width, so that the selection is never cut off"""
    fig.suptitle('\n'.join(textwrap.wrap(text.replace('\n', ' '), int(fig.get_figwidth() * 11))), **kw)


def panel(ax, C, cell, smp, mode, fams, title):
    for fam in fams:
        col, mk, lab = FST[fam]
        g = C[(C.family == fam) & (C['mode'] == mode) & (C.cell == cell) & (C['sample'] == smp)].sort_values('q')
        if not len(g):
            continue
        ax.errorbar(g.mb_per_event, g.eff_odd, xerr=[g.mb_per_event - g.mb_lo, g.mb_hi - g.mb_per_event],
                    yerr=[g.eff_odd - g.eff_lo, g.eff_hi - g.eff_odd], color=col, marker=mk, ms=3, lw=1, capsize=1.5,
                    label=lab)
    r = C[(C.family == 'W2') & (C['mode'] == mode) & (C.cell == cell) & (C['sample'] == smp) & (C.q == SP.Q0)].iloc[0]
    ax.plot(r.mb_per_event, r.eff_odd, '*', ms=17, mfc='none', mec='r', mew=1.5,
            label=f'bins x region (ptbinned): {int(r.k_odd)}/{int(r.n_odd)}, {int(r.mb_objects)} objects')
    ax.set_xscale('symlog', linthresh=1e-3); ax.set_xlim(-2e-4, 5)
    ax.set_xlabel(f'MinBias objects per event ({int(r.mb_events)} odd events, track cell)', fontsize=8)
    ax.set_ylabel(f'{smp} efficiency (odd, truth cell)', fontsize=8)
    ax.set_title(f'{title}  [{smp}, n={int(r.n_odd)}]', fontsize=9); ax.grid(alpha=.3); ax.legend(fontsize=6.5, loc='lower right')


def main():
    run = sys.argv[1]; d = f'{run}/ana'
    C = pd.read_csv(f'{d}/curves.csv.gz')
    fams = ['W2', 'P2', 'P3', 'WP2', 'C2']
    for mode in ('unseeded', 'seeded'):
        fig, axs = plt.subplots(4, 4, figsize=(24, 22))
        for ax, c in zip(axs.flat, SP.CELLS + ['all>3']):
            b = c.split('|')[0]
            smp = 'BsToMuMu' if c == 'all>3' else SP.REFS[b]
            panel(ax, C, c, smp, mode, fams, ('total, track pT > 3, all regions, one common q in every cell' if c == 'all>3'
                                              else f'pT {b} GeV, {c.split("|")[1]}'))
        sup(fig, f'Inside-out matching without L1 seed ({mode}): signal efficiency vs MinBias objects per event, per track-pT bin x '
                     f'region. Each point = one quantile q (0.5 ... 0.999) of the true-muon distribution per station. Regions by |eta|: '
                     f'barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.\nError bars 68%: Clopper-Pearson (efficiency), bootstrap over '
                     f'events (objects). x axis linear below 1e-3, log above; 0 objects plotted at 0. Truth: prompt muons pT > 3, '
                     f'|eta| < 2.4, r < 1 cm. {TAG}', fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(f'{d}/curves_{mode}.png', dpi=90); plt.close(fig)
    # high-pT cells, all relevant samples
    fig, axs = plt.subplots(2, 3, figsize=(20, 11))
    smps = {'10-200': ['BsToMuMu', 'ZMM', 'WToMuNu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZpToMM_m6000'],
            '>200': ['SingleMuPt1000', 'ZpToMM_m6000']}
    for i, b in enumerate(['10-200', '>200']):
        for j, r in enumerate(['barrel', 'overlap', 'endcap']):
            ax = axs[i, j]; c = f'{b}|{r}'
            for k, smp in enumerate(smps[b]):
                for fam, ls in (('W2', '-'), ('P2', '--')):
                    g = C[(C.family == fam) & (C['mode'] == 'unseeded') & (C.cell == c) & (C['sample'] == smp)].sort_values('q')
                    if g.n_odd.max() == 0:
                        continue
                    ax.errorbar(g.mb_per_event, g.eff_odd, yerr=[g.eff_odd - g.eff_lo, g.eff_hi - g.eff_odd], color=f'C{k}', ls=ls,
                                marker='o' if fam == 'W2' else '^', ms=3, lw=1, capsize=1.5,
                                label=f'{smp} (n={int(g.n_odd.iloc[0])}) {"window" if fam == "W2" else "pull"}')
                rr = C[(C.family == 'W2') & (C['mode'] == 'unseeded') & (C.cell == c) & (C['sample'] == smp) & (C.q == SP.Q0)]
                if len(rr) and rr.n_odd.iloc[0] > 0:
                    ax.plot(rr.mb_per_event, rr.eff_odd, '*', ms=14, mfc='none', mec=f'C{k}')
            ax.set_xscale('symlog', linthresh=1e-3); ax.set_xlim(-2e-4, 0.1); ax.grid(alpha=.3)
            ax.set_title(f'pT {b} GeV, {r}. star = bins x region', fontsize=9); ax.legend(fontsize=6)
            ax.set_xlabel('MinBias objects per event (2750 odd events)'); ax.set_ylabel('efficiency (odd)')
    sup(fig, f'High-pT cells, unseeded, solid = window (W2), dashed = pull (P2). {TAG}', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{d}/curves_highpt_samples.png', dpi=90); plt.close(fig)
    # totals at per-cell working points
    T = pd.read_csv(f'{d}/totals_wp.csv')
    fig, axs = plt.subplots(1, 2, figsize=(16, 6))
    for ax, mode in zip(axs, ('unseeded', 'seeded')):
        for fam in ['W2', 'P2', 'P3', 'WP2', 'C2']:
            col, mk, lab = FST[fam]
            g = T[(T['mode'] == mode) & (T.family == fam) & (T['sample'] == 'BsToMuMu')].sort_values('f')
            ax.errorbar(g.mb_per_event, g.eff_odd, xerr=[g.mb_per_event - g.mb_lo, g.mb_hi - g.mb_per_event],
                        yerr=[g.eff_odd - g.eff_lo, g.eff_hi - g.eff_odd], color=col, marker=mk, lw=1, capsize=2, label=lab)
        r = C[(C.family == 'W2') & (C['mode'] == mode) & (C.cell == 'all>3') & (C['sample'] == 'BsToMuMu') & (C.q == SP.Q0)].iloc[0]
        ax.plot(r.mb_per_event, r.eff_odd, '*', ms=17, mfc='none', mec='r', mew=1.5,
                label=f'bins x region: {int(r.k_odd)}/{int(r.n_odd)}, {int(r.mb_objects)} objects ({r.mb_per_event:.3f}/event)')
        ax.set_xlabel('MinBias objects per event, track pT > 3, all regions (2750 odd events)')
        ax.set_ylabel('BsToMuMu efficiency, truth pT > 3 (odd)'); ax.grid(alpha=.3); ax.legend(fontsize=7)
        ax.set_title(f'{mode}: per-cell working points at f = 0.95, 0.98, 0.99, 1 of the bins x region even efficiency', fontsize=9)
    sup(fig, f'Totals. Points of one family from left to right: f = 0.95, 0.98, 0.99, 1.00. A cell that cannot reach its target '
                 f'takes q = 0.999 (working_points.csv, reached = 0). {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{d}/totals.png', dpi=100); plt.close(fig)
    print('PLOTS END ok')


if __name__ == '__main__':
    main()
