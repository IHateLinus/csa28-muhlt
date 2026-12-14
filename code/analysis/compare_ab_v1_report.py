#!/usr/bin/env python3
"""muhlt compare-ab v1 report (13 Dec 2026): tables and plots from per_muon_<sample>.csv and per_object.csv written by
compare_ab_v1.py build. Definitions are in compare_ab_v1.py.
Intervals: 68% Clopper-Pearson for efficiencies (cp() imported from sa_choice_v8_report.py); 68% Garwood (exact Poisson)
for objects per event. Bins with fewer than 10 denominator muons are drawn with open markers.
Turn-on: found (dR < 0.05) and the reco pT of the nearest object > threshold (l3_pt for A, track pT for B).
"""
import os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sa_choice_v8_report import cp
from compare_ab_v1 import SAMPLES, SNAME, REG, DR_FOUND

PATHS = ['A', 'Brel', 'Bfix']
PNAME = {'A': 'Path A (release hltPhase2L3Muons)', 'Brel': 'Path B (release L1 list l1sa)',
         'Bfix': 'Path B (chosen setup, carries L1 fixes)'}
PCOL = {'A': '#000000', 'Brel': '#E69F00', 'Bfix': '#0072B2'}
PMARK = {'A': 'o', 'Brel': 's', 'Bfix': '^'}
COND = 'CMSSW_20_1_0_pre5, PU200, D128'
DEN = 'truth muons pT > 2 GeV, r < 1 cm'
RNAME = {'barrel': 'barrel |eta| < 0.83', 'overlap': 'overlap 0.83 < |eta| < 1.24', 'endcap': 'endcap 1.24 < |eta| < 2.4',
         'all': '|eta| < 2.4'}
LOWN = 10
NC = 'Found: object within dR < 0.05 at the vertex. 68% Clopper-Pearson. Open markers: bins with < 10 muons. Not checked.'


def garwood(k, cl=0.68):
    a = (1 - cl) / 2
    lo = stats.chi2.ppf(a, 2 * k) / 2 if k > 0 else 0.0
    hi = stats.chi2.ppf(1 - a, 2 * k + 2) / 2
    return lo, hi


def load_muons(od):
    return {s: pd.read_csv(os.path.join(od, f'per_muon_{s}.csv')) for s in SAMPLES}


def eff_points(df, var, edges, col):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (df[var] >= lo) & (df[var] < hi)
        n = int(m.sum())
        if n == 0:
            out.append((lo, hi, 0, 0, np.nan, np.nan, np.nan))
            continue
        k = int(col[m].sum())
        e, l, h = cp(k, n)
        out.append((lo, hi, n, k, e, l, h))
    return out


def draw(ax, pts, p, ls='-', label=None, shift=0.0, logx=False):
    for i, (lo, hi, n, k, e, l, h) in enumerate(pts):
        if n == 0:
            continue
        x = np.sqrt(lo * hi) * (1 + shift) if logx else 0.5 * (lo + hi) + shift
        filled = n >= LOWN
        ax.errorbar([x], [e], yerr=[[e - l], [h - e]], fmt=PMARK[p], color=PCOL[p], mfc=PCOL[p] if filled else 'white',
                    ms=5, lw=1, ls='none', label=label if i == next(j for j, q in enumerate(pts) if q[2] > 0) else None)
    xs = [np.sqrt(q[0] * q[1]) * (1 + shift) if logx else 0.5 * (q[0] + q[1]) + shift for q in pts if q[2] > 0]
    ys = [q[4] for q in pts if q[2] > 0]
    ax.plot(xs, ys, color=PCOL[p], ls=ls, lw=0.8)


def report(od):
    M = load_muons(od)
    O = pd.read_csv(os.path.join(od, 'per_object.csv'))
    NEV = pd.read_csv(os.path.join(od, 'events.csv')).set_index('sample')['n_events'].to_dict()
    allm = pd.concat(M.values(), ignore_index=True)
    ptmax = float(allm.pt.max())
    # coarse bins (second report pass, about 17:19 PT): the first binning left most ZMM and TTbar bins with < 10 muons
    EDG = [2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 100, 300]
    assert ptmax < EDG[-1], ptmax
    PT_EDGES = EDG
    ETA_EDGES = [0, 0.2, 0.4, 0.6, 0.83, 1.0, 1.24, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4]
    lines = []
    # ---------------- efficiency table ----------------
    erows = []
    for s in SAMPLES:
        df = M[s]
        groups = [('all', np.ones(len(df), bool))]
        if s == 'ttbar':
            groups += [(g, (df.mother_group == g).values) for g in ('WZtau', 'bc', 'other')]
        for gname, gm in groups:
            for rname in ['all'] + [r[0] for r in REG]:
                m = gm & ((df.region == rname).values if rname != 'all' else np.ones(len(df), bool))
                n = int(m.sum())
                cols = [('A', 'dR', df.found_A), ('Brel', 'dR', df.found_Brel), ('Bfix', 'dR', df.found_Bfix),
                        ('Brel', 'truth link', df.foundlink_Brel), ('Bfix', 'truth link', df.foundlink_Bfix),
                        ('Brel_me2only', 'dR', df.found_Brel_me2only), ('B ceiling', 'track pT > 2', df.ceiling)]
                for p, rule, c in cols:
                    k = int(c[m].sum())
                    e, l, h = cp(k, n)
                    erows.append(dict(sample=SNAME[s], mother_group=gname, region=rname, path=p, rule=rule, N=n, found=k,
                                      eff=e, lo68=l, hi68=h, binning='integrated', bin_lo=np.nan, bin_hi=np.nan))
                # turn-on integrated over truth pT
                for thr in (5, 10, 20):
                    for p in PATHS:
                        k = int(((df[f'recopt_{p}'] > thr) & (df[f'found_{p}'] == 1))[m].sum())
                        e, l, h = cp(k, n)
                        erows.append(dict(sample=SNAME[s], mother_group=gname, region=rname, path=p,
                                          rule=f'dR, reco pT > {thr}', N=n, found=k, eff=e, lo68=l, hi68=h,
                                          binning='integrated', bin_lo=np.nan, bin_hi=np.nan))
        for rname in [r[0] for r in REG]:
            dr_ = df[df.region == rname]
            for p in PATHS:
                for (lo, hi, n, k, e, l, h) in eff_points(dr_, 'pt', PT_EDGES, dr_[f'found_{p}']):
                    erows.append(dict(sample=SNAME[s], mother_group='all', region=rname, path=p, rule='dR', N=n, found=k,
                                      eff=e, lo68=l, hi68=h, binning='truth pT', bin_lo=lo, bin_hi=hi))
                for thr in (5, 10, 20):
                    c = ((dr_[f'recopt_{p}'] > thr) & (dr_[f'found_{p}'] == 1)).astype(int)
                    for (lo, hi, n, k, e, l, h) in eff_points(dr_, 'pt', PT_EDGES, c):
                        erows.append(dict(sample=SNAME[s], mother_group='all', region=rname, path=p,
                                          rule=f'dR, reco pT > {thr}', N=n, found=k, eff=e, lo68=l, hi68=h,
                                          binning='truth pT', bin_lo=lo, bin_hi=hi))
        df2 = df.assign(aeta=df.eta.abs())
        for p in PATHS:
            for (lo, hi, n, k, e, l, h) in eff_points(df2, 'aeta', ETA_EDGES, df2[f'found_{p}']):
                erows.append(dict(sample=SNAME[s], mother_group='all', region='all', path=p, rule='dR', N=n, found=k,
                                  eff=e, lo68=l, hi68=h, binning='truth |eta|', bin_lo=lo, bin_hi=hi))
    E = pd.DataFrame(erows)
    E.to_csv(os.path.join(od, 'efficiency.csv'), index=False)
    # ---------------- one path only ----------------
    orow = []
    for s in SAMPLES:
        df = M[s]
        for rname in [r[0] for r in REG] + ['all']:
            d = df if rname == 'all' else df[df.region == rname]
            for b in ('Brel', 'Bfix'):
                orow.append(dict(sample=SNAME[s], region=rname, B=b, N=len(d), both=int(((d.found_A == 1) & (d[f'found_{b}'] == 1)).sum()),
                                 A_only=int(((d.found_A == 1) & (d[f'found_{b}'] == 0)).sum()),
                                 B_only=int(((d.found_A == 0) & (d[f'found_{b}'] == 1)).sum()),
                                 neither=int(((d.found_A == 0) & (d[f'found_{b}'] == 0)).sum())))
    pd.DataFrame(orow).to_csv(os.path.join(od, 'one_path_only.csv'), index=False)
    # ---------------- dR distributions ----------------
    drrows = []
    fig, axs = plt.subplots(1, 5, figsize=(26, 5.2), sharey=True)
    bins = np.linspace(0, 0.3, 61)
    for ax, s in zip(axs, SAMPLES):
        df = M[s]
        for p in PATHS:
            v = df[f'mindr_{p}'].values
            none = int(np.isnan(v).sum()); x = v[~np.isnan(v)]; over = int((x >= 0.3).sum())
            ax.hist(np.clip(x, 0, 0.29999), bins=bins, histtype='step', lw=1.6, color=PCOL[p],
                    label=f'{PNAME[p]}: N={len(df)}, last bin incl. >=0.3: {over}, no object: {none}')
            c = lambda lo, hi: int(((x >= lo) & (x < hi)).sum())
            drrows.append(dict(sample=SNAME[s], path=p, N=len(df), no_object=none, lt0p02=c(0, 0.02), d0p02_0p05=c(0.02, 0.05),
                               d0p05_0p1=c(0.05, 0.1), d0p1_0p2=c(0.1, 0.2), d0p2_0p3=c(0.2, 0.3), ge0p3=over))
        ax.axvline(DR_FOUND, color='red', ls='--', lw=1)
        ax.set_yscale('log'); ax.set_xlim(0, 0.3); ax.set_ylim(0.5, 3e4)
        ax.set_xlabel('minimum dR(truth muon, object) at the vertex'); ax.set_ylabel('truth muons per 0.005')
        ax.set_title(f'{SNAME[s]}, {DEN}, |eta| < 2.4', fontsize=9)
        ax.legend(fontsize=6.5, loc='upper right')
    fig.suptitle(f'Minimum dR from each denominator truth muon to the nearest object of each path. {COND}. '
                 f'Red line: found cut 0.05. Last bin holds overflow. Not checked.', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(od, 'dr_distributions.png'), dpi=100); plt.close(fig)
    pd.DataFrame(drrows).to_csv(os.path.join(od, 'dr_table.csv'), index=False)
    # ---------------- eff vs pT per region ----------------
    for rname in [r[0] for r in REG]:
        fig, axs = plt.subplots(1, 5, figsize=(26, 5.2), sharey=True, sharex=True)
        for ax, s in zip(axs, SAMPLES):
            d = M[s][M[s].region == rname]
            for i, p in enumerate(PATHS):
                draw(ax, eff_points(d, 'pt', PT_EDGES, d[f'found_{p}']), p, label=f'{PNAME[p]}, found {int(d[f"found_{p}"].sum())}/{len(d)}',
                     shift=0.03 * (i - 1), logx=True)
            for i, p in enumerate(('Brel', 'Bfix')):
                draw(ax, eff_points(d, 'pt', PT_EDGES, d[f'foundlink_{p}']), p, ls=':', shift=0.03 * (2 * i - 1) + 0.015,
                     label=f'{PNAME[p]}, by truth link (dotted), {int(d[f"foundlink_{p}"].sum())}/{len(d)}', logx=True)
            ax.set_xscale('log'); ax.set_xlim(PT_EDGES[0], PT_EDGES[-1]); ax.set_ylim(0, 1.05)
            ax.set_xlabel('truth muon pT [GeV]'); ax.set_ylabel('efficiency')
            ax.set_title(f'{SNAME[s]}, {DEN}, {RNAME[rname]}', fontsize=9); ax.grid(alpha=0.3)
            ax.legend(fontsize=6, loc='lower right')
        fig.suptitle(f'Efficiency against truth pT, {RNAME[rname]}. {COND}. {NC} Dotted: Path B found by the track '
                     f'truth link.', fontsize=9.5)
        fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(od, f'eff_vs_pt_{rname}.png'), dpi=100); plt.close(fig)
    # ---------------- eff vs eta ----------------
    fig, axs = plt.subplots(1, 5, figsize=(26, 5.2), sharey=True, sharex=True)
    for ax, s in zip(axs, SAMPLES):
        d = M[s].assign(aeta=M[s].eta.abs())
        for i, p in enumerate(PATHS):
            draw(ax, eff_points(d, 'aeta', ETA_EDGES, d[f'found_{p}']), p, shift=0.012 * (i - 1),
                 label=f'{PNAME[p]}, found {int(d[f"found_{p}"].sum())}/{len(d)}')
        for x in (0.83, 1.24):
            ax.axvline(x, color='grey', lw=0.7, ls='--')
        ax.set_xlim(0, 2.4); ax.set_ylim(0, 1.05); ax.set_xlabel('truth muon |eta|'); ax.set_ylabel('efficiency')
        ax.set_title(f'{SNAME[s]}, {DEN}, |eta| < 2.4 (all pT > 2)', fontsize=9); ax.grid(alpha=0.3)
        ax.legend(fontsize=6.5, loc='lower left')
    fig.suptitle(f'Efficiency against truth |eta|. {COND}. {NC}', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(od, 'eff_vs_eta.png'), dpi=100); plt.close(fig)
    # ---------------- turn-on ----------------
    for thr in (5, 10, 20):
        fig, axs = plt.subplots(5, 3, figsize=(17, 22), sharex=True, sharey=True)
        for row, s in enumerate(SAMPLES):
            for col, rname in enumerate([r[0] for r in REG]):
                ax = axs[row, col]
                d = M[s][M[s].region == rname]
                for i, p in enumerate(PATHS):
                    c = ((d[f'recopt_{p}'] > thr) & (d[f'found_{p}'] == 1)).astype(int)
                    draw(ax, eff_points(d, 'pt', PT_EDGES, c), p, shift=0.03 * (i - 1), logx=True,
                         label=f'{PNAME[p]}: {int(c.sum())}/{len(d)}')
                ax.axvline(thr, color='red', ls='--', lw=0.8)
                ax.set_xscale('log'); ax.set_xlim(PT_EDGES[0], PT_EDGES[-1]); ax.set_ylim(0, 1.05); ax.grid(alpha=0.3)
                ax.set_title(f'{SNAME[s]}, {DEN}, {RNAME[rname]}', fontsize=9)
                ax.set_xlabel('truth muon pT [GeV]'); ax.set_ylabel(f'eff. (found, reco pT > {thr} GeV)')
                ax.legend(fontsize=6.5, loc='upper left')
        fig.suptitle(f'Turn-on, reco pT > {thr} GeV (l3_pt for A, track pT for B, nearest object within dR < 0.05). '
                     f'{COND}. 68% Clopper-Pearson, open markers < 10 muons. Not checked.', fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(os.path.join(od, f'turnon_{thr}.png'), dpi=90); plt.close(fig)
    # ---------------- extras ----------------
    xrows = []
    SUBS = ['prompt in denominator', 'prompt outside denominator (pT<2 or |eta|>2.4)', 'bc mother, r<1cm', 'r>=1cm',
            'duplicate', 'extra']
    for s in SAMPLES:
        nev = NEV[SNAME[s]]
        for p in ('A', 'Brel', 'Bfix', 'Brel_me2only'):
            o = O[(O['sample'] == SNAME[s]) & (O.path == p)]
            for sub in SUBS + ['all objects']:
                k = len(o) if sub == 'all objects' else int((o.subclass == sub).sum())
                lo, hi = garwood(k)
                xrows.append(dict(sample=SNAME[s], n_events=nev, path=p, row=sub, count=k, per_event=k / nev,
                                  lo68=lo / nev, hi68=hi / nev))
    X = pd.DataFrame(xrows); X.to_csv(os.path.join(od, 'extras.csv'), index=False)
    fig, ax = plt.subplots(figsize=(13, 5.5))
    TT = X[X['sample'] == 'TTbar']
    w = 0.27
    for i, p in enumerate(PATHS):
        t = TT[TT.path == p].set_index('row').loc[SUBS]
        xpos = np.arange(len(SUBS)) + (i - 1) * w
        ax.bar(xpos, t.per_event, w, color=PCOL[p], alpha=0.85, label=f'{PNAME[p]}, all objects {int(TT[(TT.path == p) & (TT.row == "all objects")]["count"].iloc[0])}')
        ax.errorbar(xpos, t.per_event, yerr=[t.per_event - t.lo68, t.hi68 - t.per_event], fmt='none', color='grey', lw=1)
        for xx, (k, v) in zip(xpos, zip(t['count'], t.per_event)):
            ax.text(xx, max(v, 1.2e-3), str(k), ha='center', va='bottom', fontsize=7)
    ax.set_xticks(np.arange(len(SUBS)))
    ax.set_xticklabels(['matched prompt\n(in denominator)', 'matched prompt\n(pT<2 or |eta|>2.4)', 'matched\nb/c mother, r<1cm',
                        'matched\nr >= 1 cm', 'duplicate', 'extra\n(no truth muon\nwithin dR 0.05)'], fontsize=8)
    ax.set_ylabel('objects per event'); ax.set_yscale('log'); ax.set_ylim(1e-3, 30)
    ax.legend(fontsize=8)
    ax.set_title(f'TTbar, {NEV["TTbar"]} events, all objects of each path (any pT, any eta). {COND}. Numbers on bars: counts. '
                 f'68% Garwood intervals.\nTruth: signal-interaction muons only (tp_*), pileup muons are not in tp_* and count as '
                 f'extras for both paths. MinBias not available yet. Not checked.', fontsize=8.5)
    fig.tight_layout(); fig.savefig(os.path.join(od, 'extras_ttbar.png'), dpi=110); plt.close(fig)
    print('report done', flush=True)
