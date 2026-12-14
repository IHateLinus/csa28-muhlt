#!/usr/bin/env python3
"""muhlt compare-ab v1, plots for a 16:9 slide deck (13 Dec 2026).

Redraws plots of compare_ab_v1_report.py at 1600x900 px with large fonts, from the saved tables only:
per_muon_<sample>.csv, per_object.csv and events.csv in the study folder. No number changes.
Definitions, bins and intervals are those of compare_ab_v1_report.py (eff_points(), cp(), garwood(), pT and |eta| edges,
found = column found_<path>, i.e. an object within dR < 0.05 at the vertex).
Names: A = "Release path", Brel = "Track-based, release L1 list", Bfix = "Track-based, chosen setup".

Usage: compare_ab_v1_deckplots.py <study dir> <output dir>
Never overwrites: stops if an output file exists already. Writes the plots and the data table behind each plot (csv).
"""
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.ticker
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compare_ab_v1 import SAMPLES, SNAME, DR_FOUND  # noqa: E402
from compare_ab_v1_report import eff_points, garwood, LOWN  # noqa: E402

PATHS = ['A', 'Brel', 'Bfix']
PNAME = {'A': 'Release path', 'Brel': 'Track-based, release L1 list', 'Bfix': 'Track-based, chosen setup'}
PCOL = {'A': '#000000', 'Brel': '#E69F00', 'Bfix': '#0072B2'}
PMARK = {'A': 'o', 'Brel': 's', 'Bfix': '^'}
PT_EDGES = [2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 100, 300]          # as in compare_ab_v1_report.py
ETA_EDGES = [0, 0.2, 0.4, 0.6, 0.83, 1.0, 1.24, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4]  # as in compare_ab_v1_report.py
RNAME = {'barrel': 'barrel |eta| < 0.83', 'overlap': 'overlap 0.83 < |eta| < 1.24', 'endcap': 'endcap 1.24 < |eta| < 2.4'}
COND = 'CMSSW_20_1_0_pre5 PU200 D128'
NOTCHK = os.environ.get('DECKPLOTS_STATUS', 'not checked')  # v2 run: status after the independent recomputation of 17:40
FS_LAB, FS_TICK, FS_LEG, FS_TITLE, FS_FOOT = 20, 16, 16, 18, 14
W, H, DPI = 16, 9, 100

plt.rcParams.update({'axes.labelsize': FS_LAB, 'xtick.labelsize': FS_TICK, 'ytick.labelsize': FS_TICK,
                     'legend.fontsize': FS_LEG, 'axes.titlesize': FS_TITLE})


def save(fig, out, name):
    p = os.path.join(out, name)
    if os.path.exists(p):
        raise SystemExit(f'{p} exists, not overwriting')
    fig.savefig(p, dpi=DPI)
    plt.close(fig)
    print('wrote', p, flush=True)


def save_csv(df, out, name):
    p = os.path.join(out, name)
    if os.path.exists(p):
        raise SystemExit(f'{p} exists, not overwriting')
    df.to_csv(p, index=False)
    print('wrote', p, flush=True)


def xpos(lo, hi, shift, logx):
    return np.sqrt(lo * hi) * (1 + shift) if logx else 0.5 * (lo + hi) + shift


def draw(ax, pts, p, shift, logx):
    """Points with 68% CP bars; open markers for n < LOWN; n == 0 bins skipped here (shaded by mark_empty)."""
    xs, ys = [], []
    for (lo, hi, n, k, e, l, h) in pts:
        if n == 0:
            continue
        x = xpos(lo, hi, shift, logx)
        ax.errorbar([x], [e], yerr=[[e - l], [h - e]], fmt=PMARK[p], color=PCOL[p],
                    mfc=PCOL[p] if n >= LOWN else 'white', mew=1.8, ms=10, lw=1.6, capsize=0, clip_on=False, zorder=5)
        xs.append(x); ys.append(e)
    ax.plot(xs, ys, color=PCOL[p], lw=1.0, zorder=4)


def mark_empty(ax, pts):
    """Grey hatch over bins with no denominator muon."""
    any_ = False
    for (lo, hi, n, *_r) in pts:
        if n == 0:
            ax.axvspan(lo, hi, facecolor='none', edgecolor='0.6', hatch='//', lw=0, zorder=1)
            any_ = True
    return any_


def legend_handles(extra_empty=True):
    hs = [Line2D([], [], color=PCOL[p], marker=PMARK[p], ms=11, lw=1.2, label=PNAME[p]) for p in PATHS]
    hs.append(Line2D([], [], color='0.3', marker='o', mfc='white', ms=11, lw=0, label=f'fewer than {LOWN} muons'))
    if extra_empty:
        hs.append(Patch(facecolor='none', edgecolor='0.6', hatch='//', label='no muons in bin'))
    return hs


def footer(fig, lines):
    fig.text(0.01, 0.012, '\n'.join(lines), fontsize=FS_FOOT, ha='left', va='bottom', linespacing=1.35)


def eff_pt(M, out):
    rows = []
    for rname in ('barrel', 'overlap', 'endcap'):
        fig, axs = plt.subplots(1, 3, figsize=(W, H), sharey=True)
        fig.subplots_adjust(left=0.065, right=0.975, top=0.83, bottom=0.25, wspace=0.11)
        for ax, s in zip(axs, ['zmm', 'ttbar', 'bstomumu']):
            d = M[s][M[s].region == rname]
            empty = False
            for i, p in enumerate(PATHS):
                pts = eff_points(d, 'pt', PT_EDGES, d[f'found_{p}'])
                empty |= mark_empty(ax, pts)
                draw(ax, pts, p, 0.04 * (i - 1), True)
                for (lo, hi, n, k, e, l, h) in pts:
                    rows.append(dict(sample=SNAME[s], region=rname, path=p, bin_lo=lo, bin_hi=hi, N=n, found=k,
                                     eff=e, lo68=l, hi68=h))
            ax.set_xscale('log'); ax.set_xlim(2, 300); ax.set_ylim(0, 1.05)
            ax.set_xticks([2, 5, 10, 20, 50, 100, 300]); ax.set_xticklabels(['2', '5', '10', '20', '50', '100', '300'])
            ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            ax.set_xlabel('truth muon pT [GeV]'); ax.grid(alpha=0.3)
            ax.set_title(f'{SNAME[s]}, {len(d)} muons', fontsize=FS_TITLE)
        axs[0].set_ylabel('efficiency')
        fig.legend(handles=legend_handles(), loc='upper center', ncol=3, bbox_to_anchor=(0.5, 0.995), frameon=False,
                   columnspacing=1.5, handletextpad=0.4)
        footer(fig, [f'Truth muons pT > 2 GeV, r < 1 cm, {RNAME[rname]}. {COND}. Found means an object within dR < 0.05 at the vertex.',
                     f'68% Clopper-Pearson. Open markers: bins with fewer than {LOWN} muons. Points at 0 are bins with no muon found.',
                     f'Samples ZMM, TTbar, BsToMuMu as labelled per panel. {NOTCHK.capitalize()}.'])
        save(fig, out, f'eff_pt_{rname}_deck.png')
    return pd.DataFrame(rows)


def eff_eta(M, out):
    rows = []
    fig, axs = plt.subplots(1, 3, figsize=(W, H), sharey=True)
    fig.subplots_adjust(left=0.065, right=0.975, top=0.83, bottom=0.25, wspace=0.11)
    for ax, s in zip(axs, ['singlemupt10', 'singlemupt100', 'zmm']):
        d = M[s].assign(aeta=M[s].eta.abs())
        for i, p in enumerate(PATHS):
            pts = eff_points(d, 'aeta', ETA_EDGES, d[f'found_{p}'])
            mark_empty(ax, pts)
            draw(ax, pts, p, 0.025 * (i - 1), False)
            for (lo, hi, n, k, e, l, h) in pts:
                rows.append(dict(sample=SNAME[s], path=p, bin_lo=lo, bin_hi=hi, N=n, found=k, eff=e, lo68=l, hi68=h))
        for x in (0.83, 1.24):
            ax.axvline(x, color='0.4', lw=1.4, ls='--', zorder=2)
        ax.set_xlim(0, 2.4); ax.set_ylim(0, 1.05); ax.set_xlabel('truth muon |eta|'); ax.grid(alpha=0.3)
        ax.set_title(f'{SNAME[s]}, {len(d)} muons', fontsize=FS_TITLE)
    axs[0].set_ylabel('efficiency')
    hs = legend_handles(extra_empty=False)
    hs.append(Line2D([], [], color='0.4', ls='--', lw=1.4, label='region edges 0.83, 1.24'))
    fig.legend(handles=hs, loc='upper center', ncol=3, bbox_to_anchor=(0.5, 0.995), frameon=False,
               columnspacing=1.5, handletextpad=0.4)
    footer(fig, [f'Truth muons pT > 2 GeV, r < 1 cm, |eta| < 2.4. {COND}. Found means an object within dR < 0.05 at the vertex.',
                 f'68% Clopper-Pearson. Open markers: bins with fewer than {LOWN} muons.',
                 f'Samples SingleMuPt10, SingleMuPt100, ZMM as labelled per panel. {NOTCHK.capitalize()}.'])
    save(fig, out, 'eff_eta_deck.png')
    return pd.DataFrame(rows)


def extras(O, NEV, out):
    nev = NEV['TTbar']
    PTB = [('2 to 5 GeV', 2, 5), ('5 to 10 GeV', 5, 10), ('above 10 GeV', 10, np.inf)]
    rows = []
    for p in PATHS:
        o = O[(O['sample'] == 'TTbar') & (O.path == p) & (O.subclass == 'extra')]
        assert (o.pt > 2).all()
        for lab, lo, hi in PTB:
            k = int(((o.pt >= lo) & (o.pt < hi)).sum())
            gl, gh = garwood(k)
            rows.append(dict(sample='TTbar', n_events=nev, path=p, obj_pt_bin=lab, pt_lo=lo, pt_hi=hi, count=k,
                             per_event=k / nev, lo68=gl / nev, hi68=gh / nev))
        rows.append(dict(sample='TTbar', n_events=nev, path=p, obj_pt_bin='all', pt_lo=2, pt_hi=np.inf, count=len(o),
                         per_event=len(o) / nev, lo68=garwood(len(o))[0] / nev, hi68=garwood(len(o))[1] / nev))
    X = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.08, right=0.975, top=0.93, bottom=0.25)
    w = 0.27
    for i, p in enumerate(PATHS):
        t = X[(X.path == p) & (X.obj_pt_bin != 'all')]
        xp = np.arange(len(PTB)) + (i - 1) * w
        ntot = int(X[(X.path == p) & (X.obj_pt_bin == 'all')]['count'].iloc[0])
        ax.bar(xp, t.per_event, w * 0.95, color=PCOL[p], alpha=0.85, label=f'{PNAME[p]}, {ntot} extras in total')
        ax.errorbar(xp, t.per_event, yerr=[t.per_event - t.lo68, t.hi68 - t.per_event], fmt='none', color='0.45', lw=1.8,
                    capsize=4)
        for xx, k, hi in zip(xp, t['count'], t.hi68):
            ax.text(xx, hi + 0.012, str(k), ha='center', va='bottom', fontsize=FS_LEG, fontweight='bold')
    ax.set_xticks(np.arange(len(PTB))); ax.set_xticklabels([f'object pT {b[0]}' for b in PTB], fontsize=FS_LAB)
    ax.set_ylabel('extra objects per event'); ax.set_ylim(0, 1.0); ax.grid(axis='y', alpha=0.3)
    ax.set_title(f'TTbar, {nev} events', fontsize=FS_TITLE)
    ax.legend(loc='upper right', frameon=False, handletextpad=0.4)  # upper right of the axes holds no data
    footer(fig, [f'Extra: an object of the path (pT > 2 GeV, any |eta|) with no truth muon (tp_*, any pT, any r) within dR 0.05. {COND}.',
                 'Numbers on bars: counts. Bars 68% Garwood (Poisson) intervals. Truth muons are from the signal interaction only,',
                 f'so muons from pileup count as extras for both paths. Bins: 2 <= pT < 5, 5 <= pT < 10, pT >= 10 GeV. {NOTCHK.capitalize()}.'])
    save(fig, out, 'extras_ttbar_deck.png')
    return X


def drplot(M, out):
    bins = np.linspace(0, 0.3, 61)
    allm = pd.concat([M[s] for s in SAMPLES], ignore_index=True)
    rows, handles = [], []
    fig, ax = plt.subplots(figsize=(W, H))
    fig.subplots_adjust(left=0.08, right=0.975, top=0.93, bottom=0.25)
    for p in PATHS:
        v = allm[f'mindr_{p}'].values
        none = int(np.isnan(v).sum()); x = v[~np.isnan(v)]; over = int((x >= 0.3).sum())
        h, _ = np.histogram(np.clip(x, 0, 0.29999), bins=bins)
        ax.stairs(h, bins, color=PCOL[p], lw=2.2)
        # markers at bin centres of non-empty bins, offset per path, so coinciding lines stay visible
        cen = 0.5 * (bins[:-1] + bins[1:]) + 0.0012 * (PATHS.index(p) - 1)
        nz = h > 0
        ax.plot(cen[nz], h[nz], ls='none', marker=PMARK[p], color=PCOL[p], ms=10, mfc=PCOL[p], zorder=5)
        handles.append(Line2D([], [], color=PCOL[p], marker=PMARK[p], ms=10, lw=2.2,
                              label=f'{PNAME[p]}, no object {none}, at 0.3 or above {over}'))
        for lo, hi, c in zip(bins[:-1], bins[1:], h):
            rows.append(dict(path=p, bin_lo=lo, bin_hi=hi, count=int(c), last_bin_includes_overflow=hi == bins[-1]))
        rows.append(dict(path=p, bin_lo=np.nan, bin_hi=np.nan, count=none, last_bin_includes_overflow=False))
        rows[-1]['note'] = 'no object of this path in the event'
        k = int((x < DR_FOUND).sum())
        rows.append(dict(path=p, bin_lo=0, bin_hi=DR_FOUND, count=k, last_bin_includes_overflow=False,
                         note='found (dR < 0.05)'))
    ax.axvline(DR_FOUND, color='red', ls='--', lw=2)
    handles.append(Line2D([], [], color='red', ls='--', lw=2, label='found cut dR < 0.05'))
    ax.set_yscale('log'); ax.set_xlim(0, 0.3); ax.set_ylim(0.5, 1e4)
    ax.set_xlabel('minimum dR(truth muon, nearest object) at the vertex'); ax.set_ylabel('truth muons per 0.005')
    ns = ', '.join(f'{SNAME[s]} {len(M[s])}' for s in SAMPLES)
    ax.set_title(f'All five samples summed, {len(allm)} truth muons', fontsize=FS_TITLE)
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.55, 1.0), frameon=False, handletextpad=0.4)
    footer(fig, [f'Truth muons pT > 2 GeV, r < 1 cm, |eta| < 2.4. {COND}.', f'Muons per sample: {ns}.',
                 'The last bin holds every muon with minimum dR 0.3 or above. Muons with no object of the path in the event are not drawn.',
                 f'Plain counts, no intervals, so no Clopper-Pearson and no open markers here. {NOTCHK.capitalize()}.'])
    save(fig, out, 'dr_deck.png')
    return pd.DataFrame(rows)


def main(od, out):
    os.makedirs(out, exist_ok=True)
    M = {s: pd.read_csv(os.path.join(od, f'per_muon_{s}.csv')) for s in SAMPLES}
    O = pd.read_csv(os.path.join(od, 'per_object.csv'))
    NEV = pd.read_csv(os.path.join(od, 'events.csv')).set_index('sample')['n_events'].to_dict()
    assert max(float(m.pt.max()) for m in M.values()) < PT_EDGES[-1]
    save_csv(eff_pt(M, out), out, 'eff_pt_deck.csv')
    save_csv(eff_eta(M, out), out, 'eff_eta_deck.csv')
    save_csv(extras(O, NEV, out), out, 'extras_ttbar_deck.csv')
    save_csv(drplot(M, out), out, 'dr_deck.csv')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
