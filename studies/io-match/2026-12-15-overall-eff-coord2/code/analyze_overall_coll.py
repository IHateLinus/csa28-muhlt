#!/usr/bin/env python3
"""15 Dec 2026 copy of 2026-12-14-overall-eff/code/analyze_overall.py: the inside-out L1 collection is the 2nd argument IOC
(default l1tkfix, as before). usage: analyze_overall_coll.py <run dir> [IOC]
Overall efficiency of outside-in, inside-out (fixed L1) and either, and why muons are missed (14 Dec 2026). NOT CHECKED.

Design and definitions: ../README.md (design note). Inputs: outputs of extract_overall.py in <outdir>/signal and
<outdir>/minbias. usage: analyze_overall.py <outdir>
Found flags are the definitions of studies/io-match/2026-12-14-seeded-io-postfix/code/analyze_postfix.py, flags(),
restricted to the fixed L1 (l1tkfix) and the 0.025 cone:
  outside-in             track pT > PT_MIN and B (inside the windows of an l1sb prompt SA at its station)
  inside-out (fixed L1)  track pT > PT_MIN and in_<IOC>_c025 and io (>= 2 stations with a passing segment)
  either                 outside-in or inside-out (fixed L1)
Denominator: every prompt truth muon of per_muon.csv (pT > 2, |eta| < 2.4, r < 1 cm; with or without a track).
Truth pT 2-3 is the underflow bin. Intervals: 68% Clopper-Pearson (muons), 68% bootstrap over events (objects).
Writes only into <outdir>. Deletes nothing.
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

PT_MIN = 3.0   # A. Yagil 14 Dec 2026 16:30 PT "yes" to "Is the lower edge of the low-pT region 3 GeV?"
WIN_DPHI = 0.08  # copied from code/analysis/sa_choice_v8.py (window in phi at the muon surface)
PTE = [2, 3, 4, 5, 10, 40, 200, np.inf]
PTL = ['under 3', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
ETAE = [0, 0.3, 0.6, 0.83, 1.0, 1.24, 1.5, 1.8, 2.1, 2.4]
REGS = ['barrel', 'overlap', 'endcap']
TREG = [('barrel', 0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4), ('|eta|>2.4', 2.4, np.inf)]
SAMPLES = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000']
STEPS = ['OI', 'IO', 'EI']
NAME = {'OI': 'outside-in', 'IO': 'inside-out (fixed L1)', 'EI': 'either'}
COL = {'OI': '#1f77b4', 'IO': '#2ca02c', 'EI': '#9467bd'}
NB = 2000
CAUSES = ['no general track', 'track pT <= 3 GeV', 'in cone, < 2 stations pass, reaches >= 2 in sim',
          'in cone, < 2 stations pass, reaches < 2 in sim', 'tracker muon outside cone',
          'no L1 muon of either kind, reaches >= 2 in sim', 'no L1 muon of either kind, reaches < 2 in sim',
          'no tracker muon, SA in reach, track not in windows', 'other']
CCOL = ['#7f7f7f', '#bcbd22', '#d62728', '#ff9896', '#ff7f0e', '#1f77b4', '#aec7e8', '#9467bd', '#000000']


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    a = 0.32
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def muon_flags(M):
    trk_ok = (M.trk >= 0) & (M.trk_pt > PT_MIN)
    M['trk_ok'] = trk_ok.astype(int)
    M['OI'] = (trk_ok & (M.B == 1)).astype(int)
    M['IO'] = (trk_ok & (M[f'in_{IOC}_c025'] == 1) & (M.io == 1)).astype(int)
    M['EI'] = ((M.OI == 1) | (M.IO == 1)).astype(int)
    M['ptbin'] = pd.cut(M.tp_pt, PTE, right=False, labels=PTL).astype(str)
    M['sim2'] = ((M.tp_nst_dt + M.tp_nst_csc) >= 2).astype(int)
    # reasons, computed independently for the two methods
    oi, io = [], []
    for r in M.itertuples():
        if r.trk < 0:
            t = 'no general track'
        elif not r.trk_pt > PT_MIN:
            t = 'track pT <= 3 GeV'
        else:
            t = None
        if r.OI == 1:
            oi.append('found')
        elif t:
            oi.append(t)
        elif r.sa_reach == 0:
            oi.append('no SA in reach')
        elif r.sa_surf == 0:
            oi.append('SA in reach, track has no surface position')
        elif r.sa_deta >= r.sa_win_deta:
            oi.append('SA in reach, outside eta window')
        elif r.sa_dphi >= WIN_DPHI:
            oi.append('SA in reach, outside phi window')
        else:
            oi.append('other')
        sim = 'reaches >= 2 in sim' if r.sim2 == 1 else 'reaches < 2 in sim'
        if r.IO == 1:
            io.append('found')
        elif t:
            io.append(t)
        elif getattr(r, f'in_{IOC}_c025') == 1:
            io.append(f'in cone, < 2 stations pass, {sim}')
        elif r.tkfix_linked > 0:
            io.append('tracker muon outside cone')
        elif r.tp_nl1trk == 0:
            io.append('no tracker muon, no L1 track')
        else:
            io.append('no tracker muon, L1 track present')
    M['oi_reason'] = oi
    M['io_reason'] = io
    cause = []
    for r in M.itertuples():
        if r.EI == 1:
            cause.append('found')
        elif r.oi_reason == 'no general track' or r.oi_reason == 'track pT <= 3 GeV':
            cause.append(r.oi_reason)
        elif r.io_reason.startswith('in cone'):
            cause.append(r.io_reason)
        elif r.io_reason == 'tracker muon outside cone':
            cause.append(r.io_reason)
        elif r.oi_reason == 'no SA in reach' and r.io_reason.startswith('no tracker muon'):
            cause.append('no L1 muon of either kind, ' + ('reaches >= 2 in sim' if r.sim2 == 1 else 'reaches < 2 in sim'))
        elif r.oi_reason.startswith('SA in reach') and r.io_reason.startswith('no tracker muon'):
            cause.append('no tracker muon, SA in reach, track not in windows')
        else:
            cause.append('other')
    M['cause'] = cause
    return M


def eff_table(M):
    rows = []
    for smp in SAMPLES:
        m = M[M['sample'] == smp]
        for reg in ['all'] + REGS:
            mr = m if reg == 'all' else m[m.region == reg]
            for pb in ['all > 3'] + PTL:
                d = mr[mr.tp_pt > PT_MIN] if pb == 'all > 3' else mr[mr.ptbin == pb]
                n = len(d)
                row = {'sample': smp, 'region': reg, 'ptbin': pb, 'muons': n, 'track_pt3': int(d.trk_ok.sum())}
                for s in STEPS + ['trk_ok']:
                    k = int(d[s].sum()); lo, hi = cp(k, n)
                    row[f'{s}_k'] = k; row[f'{s}_eff'] = k / n if n else np.nan; row[f'{s}_lo'] = lo; row[f'{s}_hi'] = hi
                rows.append(row)
    return pd.DataFrame(rows)


def eta_table(M):
    rows = []
    M = M[M.tp_pt > PT_MIN].copy()
    M['etabin'] = pd.cut(M.tp_eta.abs(), ETAE, right=False).astype(str)
    for smp in SAMPLES:
        m = M[M['sample'] == smp]
        for i in range(len(ETAE) - 1):
            d = m[(m.tp_eta.abs() >= ETAE[i]) & (m.tp_eta.abs() < ETAE[i + 1])]
            n = len(d); row = {'sample': smp, 'eta_lo': ETAE[i], 'eta_hi': ETAE[i + 1], 'muons': n}
            for s in STEPS + ['trk_ok']:
                k = int(d[s].sum()); lo, hi = cp(k, n)
                row[f'{s}_k'] = k; row[f'{s}_eff'] = k / n if n else np.nan; row[f'{s}_lo'] = lo; row[f'{s}_hi'] = hi
            rows.append(row)
    return pd.DataFrame(rows)


def oi_miss_table(M):
    rows = []
    for smp in SAMPLES:
        m = M[M['sample'] == smp]
        for reg in ['all'] + REGS:
            mr = m if reg == 'all' else m[m.region == reg]
            for pb in ['all > 3'] + PTL:
                d = mr[mr.tp_pt > PT_MIN] if pb == 'all > 3' else mr[mr.ptbin == pb]
                miss = d[d.OI == 0]
                rows.append({'sample': smp, 'region': reg, 'ptbin': pb, 'muons': len(d), 'outside_in_found': int(d.OI.sum()),
                             'outside_in_missed': len(miss), 'inside_out_recovers': int(miss.IO.sum()),
                             'neither': int((miss.IO == 0).sum())})
    return pd.DataFrame(rows)


def count_table(M, col, sel, levels):
    rows = []
    for smp in SAMPLES:
        m = M[(M['sample'] == smp) & sel(M)]
        for reg in ['all'] + REGS:
            mr = m if reg == 'all' else m[m.region == reg]
            for pb in ['all > 3'] + PTL:
                d = mr[mr.tp_pt > PT_MIN] if pb == 'all > 3' else mr[mr.ptbin == pb]
                row = {'sample': smp, 'region': reg, 'ptbin': pb, 'total': len(d)}
                vc = d[col].value_counts()
                for c in levels:
                    row[c] = int(vc.get(c, 0))
                extra = set(vc.index) - set(levels)
                assert not extra, extra
                rows.append(row)
    return pd.DataFrame(rows)


def bootstrap_objects(T, E):
    """T: MinBias tracks.csv, E: MinBias per_event.csv. Objects per event, by track region and track pT bin."""
    T = T.copy()
    T['OI'] = ((T.pt > PT_MIN) & (T.B == 1)).astype(int)
    T['IO'] = ((T.pt > PT_MIN) & (T[f'in_{IOC}_c025'] == 1) & (T.io == 1)).astype(int)
    T['EI'] = ((T.OI == 1) | (T.IO == 1)).astype(int)
    # under-3 bin: tracks of 2-3 GeV that would pass without the 3 GeV threshold (for information)
    T['OI2'] = ((T.pt > 2) & (T.pt <= PT_MIN) & (T.B == 1)).astype(int)
    T['IO2'] = ((T.pt > 2) & (T.pt <= PT_MIN) & (T[f'in_{IOC}_c025'] == 1) & (T.io == 1)).astype(int)
    T['EI2'] = ((T.OI2 == 1) | (T.IO2 == 1)).astype(int)
    T['ptbin'] = pd.cut(T.pt, PTE, right=False, labels=PTL).astype(str)
    ae = T.eta.abs()
    T['region'] = np.select([ae < 0.83, ae < 1.24, ae < 2.4], ['barrel', 'overlap', 'endcap'], '|eta|>2.4')
    ekey = list(zip(E.file, E.ev)); idx = {k: i for i, k in enumerate(ekey)}
    T['ei'] = [idx[(f, e)] for f, e in zip(T.file, T.ev)]
    nev = len(E)
    rng = np.random.default_rng(1)
    W = np.stack([np.bincount(rng.integers(0, nev, nev), minlength=nev) for _ in range(NB)])  # same resamples everywhere
    rows = []
    for reg in ['all', 'barrel', 'overlap', 'endcap', '|eta|>2.4']:
        tr = T if reg == 'all' else T[T.region == reg]
        for pb in ['all > 3'] + PTL:
            d = tr[tr.pt > PT_MIN] if pb == 'all > 3' else tr[tr.ptbin == pb]
            row = {'region': reg, 'ptbin': pb, 'events': nev}
            for s in STEPS:
                col = f'{s}2' if pb == 'under 3' else s
                per = np.bincount(d.ei.values, weights=d[col].values, minlength=nev)
                bs = W @ per / nev
                row[f'{s}_objects'] = int(per.sum()); row[f'{s}_mean'] = per.sum() / nev
                row[f'{s}_lo'] = np.percentile(bs, 16); row[f'{s}_hi'] = np.percentile(bs, 84)
            rows.append(row)
    return pd.DataFrame(rows)


def kn(ax, x, y, k, n, c, dy):
    ax.annotate(f'{k}/{n}', (x, y), xytext=(0, dy), textcoords='offset points', ha='center', fontsize=6, color=c)


def plot_pt(E, out, nfiles):
    for smp in SAMPLES:
        fig, axs = plt.subplots(1, 4, figsize=(18, 4.6), sharey=True)
        for ax, reg in zip(axs, ['all'] + REGS):
            d = E[(E['sample'] == smp) & (E.region == reg) & (E.ptbin != 'all > 3')].set_index('ptbin').loc[PTL]
            x = np.arange(len(PTL))
            for i, s in enumerate(STEPS):
                xs = x + (i - 1) * 0.12
                y = d[f'{s}_eff'].values
                ax.errorbar(xs, y, yerr=[y - d[f'{s}_lo'].values, d[f'{s}_hi'].values - y], fmt='o-', ms=4,
                            color=COL[s], label=NAME[s])
                for j in range(len(PTL)):
                    n, k = int(d.muons.iloc[j]), int(d[f'{s}_k'].iloc[j])
                    if n == 0:
                        continue
                    if n < 10 or j == 0 or j == len(PTL) - 1:
                        kn(ax, xs[j], y[j], k, n, COL[s], -10 - 8 * i)
            ax.set_xticks(x); ax.set_xticklabels([f'{p}\n(n={int(n)})' for p, n in zip(PTL, d.muons.values)], fontsize=7)
            ax.set_ylim(-0.15, 1.1); ax.set_xlim(-0.5, len(PTL) - 0.5); ax.grid(alpha=0.3)
            ax.set_title(f'{reg}' + (' (|eta| < 2.4)' if reg == 'all' else ''), fontsize=9)
            ax.set_xlabel('truth pT [GeV] (first bin underflow 2-3, last bin overflow > 200)', fontsize=8)
        axs[0].set_ylabel('fraction of all prompt truth muons found')
        axs[0].legend(fontsize=8, loc='lower right')
        fig.suptitle(f'{smp} probe v13 PU200 D128 ({nfiles[smp]} files). Prompt truth muons, |eta| < 2.4, r < 1 cm. '
                     f'Track pT > 3 GeV. k/n shown for under/overflow and n < 10. NOT CHECKED', fontsize=10)
        fig.tight_layout(); fig.savefig(f'{out}/eff_vs_pt_{smp}.png', dpi=110); plt.close(fig)


def plot_eta(ET, out, nfiles):
    fig, axs = plt.subplots(2, 4, figsize=(18, 8), sharey=True); axs = axs.ravel()
    for ax, smp in zip(axs, SAMPLES):
        d = ET[ET['sample'] == smp]
        xc = (d.eta_lo.values + d.eta_hi.values) / 2; xw = (d.eta_hi.values - d.eta_lo.values) / 2
        for i, s in enumerate(STEPS):
            y = d[f'{s}_eff'].values
            ax.errorbar(xc + (i - 1) * 0.02, y, xerr=xw, yerr=[y - d[f'{s}_lo'].values, d[f'{s}_hi'].values - y], fmt='o',
                        ms=3, color=COL[s], label=NAME[s])
            for j in range(len(d)):
                n = int(d.muons.iloc[j])
                if 0 < n < 10:
                    kn(ax, xc[j], y[j], int(d[f'{s}_k'].iloc[j]), n, COL[s], -10 - 8 * i)
        for b in (0.83, 1.24):
            ax.axvline(b, color='k', ls=':', lw=0.8)
        ax.set_title(f'{smp} ({nfiles[smp]} files, {int(d.muons.sum())} muons)', fontsize=9)
        ax.set_xlim(0, 2.5); ax.set_ylim(-0.15, 1.1); ax.grid(alpha=0.3)
        ax.text(2.42, 0.05, 'overflow\n|eta|>2.4:\n0 by\nselection', fontsize=6, color='k')
        ax.set_xlabel('truth |eta| (underflow none, overflow excluded by selection)', fontsize=8)
    axs[-1].axis('off'); axs[0].legend(fontsize=8, loc='lower left'); axs[0].set_ylabel('fraction found')
    fig.suptitle('Overall efficiency vs truth |eta|. probe v13 PU200 D128. Prompt truth muons, truth pT > 3 GeV, '
                 'r < 1 cm. Track pT > 3 GeV. NOT CHECKED', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/eff_vs_eta.png', dpi=110); plt.close(fig)


def plot_causes(C, out):
    fig, axs = plt.subplots(1, len(SAMPLES), figsize=(22, 6), sharey=False)
    for ax, smp in zip(axs, SAMPLES):
        labels, rows = [], []
        for reg in REGS:
            for pb in PTL:
                r = C[(C['sample'] == smp) & (C.region == reg) & (C.ptbin == pb)].iloc[0]
                labels.append(f'{reg} {pb}'); rows.append([r[c] for c in CAUSES])
        A = np.array(rows, float); y = np.arange(len(labels)); left = np.zeros(len(labels))
        for i, c in enumerate(CAUSES):
            ax.barh(y, A[:, i], left=left, color=CCOL[i], label=c); left += A[:, i]
        for yy, t in zip(y, left):
            ax.text(t, yy, f' {int(t)}', va='center', fontsize=6)
        ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=6); ax.invert_yaxis()
        ax.set_title(smp, fontsize=9); ax.set_xlabel('muons found by neither (count)', fontsize=8)
        ax.set_xlim(0, max(1, left.max()) * 1.25)
    axs[0].legend(fontsize=7, loc='upper left', bbox_to_anchor=(0, -0.12), ncol=3)
    fig.suptitle('Prompt truth muons found by neither outside-in nor inside-out (fixed L1), by cause. probe v13 PU200 D128. '
                 '|eta| < 2.4, r < 1 cm. Truth pT bins, "under 3" = 2-3 GeV underflow, "over 200" overflow. NOT CHECKED',
                 fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/causes_neither.png', dpi=110, bbox_inches='tight'); plt.close(fig)


def plot_bkg(B, out, nev):
    fig, axs = plt.subplots(1, 5, figsize=(22, 4.6), sharey=True)
    for ax, reg in zip(axs, ['all', 'barrel', 'overlap', 'endcap', '|eta|>2.4']):
        d = B[(B.region == reg) & (B.ptbin != 'all > 3')].set_index('ptbin').loc[PTL]
        x = np.arange(len(PTL))
        for i, s in enumerate(STEPS):
            y = d[f'{s}_mean'].values; xs = x + (i - 1) * 0.12
            ax.errorbar(xs, y, yerr=[y - d[f'{s}_lo'].values, d[f'{s}_hi'].values - y], fmt='o-' if True else 'o', ms=4,
                        color=COL[s], label=NAME[s])
            for j in (0, len(PTL) - 1):
                ax.annotate(f'{int(d[f"{s}_objects"].iloc[j])}', (xs[j], y[j]), xytext=(0, 6 + 8 * i),
                            textcoords='offset points', ha='center', fontsize=6, color=COL[s])
        ax.set_xticks(x); ax.set_xticklabels(PTL, fontsize=7); ax.set_yscale('symlog', linthresh=1e-3)
        ax.set_title(f'track {reg}', fontsize=9); ax.grid(alpha=0.3); ax.set_xlim(-0.5, len(PTL) - 0.5)
        ax.set_xlabel('track pT [GeV] (under 3 = 2-3 GeV tracks passing without the 3 GeV cut; over 200 overflow)',
                      fontsize=6)
    axs[0].set_ylabel('objects per event'); axs[0].legend(fontsize=8)
    fig.suptitle(f'MinBias probe v13 PU200 D128, {nev} events. Tracks passing, counted once per event, track pT > 3 GeV. '
                 f'68% bootstrap over events. Counts of under/overflow bins shown. NOT CHECKED', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/minbias_objects.png', dpi=110); plt.close(fig)


def main():
    global IOC
    out = sys.argv[1]
    IOC = sys.argv[2] if len(sys.argv) > 2 else 'l1tkfix'
    print('inside-out L1 collection:', IOC)
    M = pd.read_csv(f'{out}/signal/per_muon.csv')
    T = pd.read_csv(f'{out}/minbias/tracks.csv'); EV = pd.read_csv(f'{out}/minbias/per_event.csv')
    fl = pd.read_csv(f'{out}/file_list.txt', sep=' ', header=None, names=['sample', 'f'])
    nfiles = fl['sample'].value_counts().to_dict()
    M = muon_flags(M)
    M.to_csv(f'{out}/per_muon_overall.csv', index=False, float_format='%.6g')
    E = eff_table(M); E.to_csv(f'{out}/efficiency.csv', index=False, float_format='%.5g')
    ET = eta_table(M); ET.to_csv(f'{out}/efficiency_vs_eta.csv', index=False, float_format='%.5g')
    OM = oi_miss_table(M); OM.to_csv(f'{out}/outside_in_misses.csv', index=False)
    C = count_table(M, 'cause', lambda m: m.EI == 0, CAUSES); C.to_csv(f'{out}/causes_neither.csv', index=False)
    OIR = ['no general track', 'track pT <= 3 GeV', 'no SA in reach', 'SA in reach, track has no surface position',
           'SA in reach, outside eta window', 'SA in reach, outside phi window', 'other']
    R = count_table(M, 'oi_reason', lambda m: (m.OI == 0) & (m.IO == 1), OIR)
    R.to_csv(f'{out}/recovered_by_inside_out_oi_reason.csv', index=False)
    X = M[(M.EI == 0) & (M.tp_pt > PT_MIN)].groupby(['sample', 'oi_reason', 'io_reason']).size().rename('muons').reset_index()
    X.to_csv(f'{out}/neither_oi_x_io_reason.csv', index=False)
    B = bootstrap_objects(T, EV); B.to_csv(f'{out}/minbias_objects.csv', index=False, float_format='%.5g')
    # report
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    P('Files per sample:', nfiles, ' MinBias events:', len(EV))
    P('\nHeadline: all regions, truth pT > 3 GeV. k/n and 68% CP')
    h = E[(E.region == 'all') & (E.ptbin == 'all > 3')]
    for r in h.itertuples():
        P(f'  {r.sample:15s} n={r.muons:5d}  track>3 {r.trk_ok_k}/{r.muons}  outside-in {r.OI_k} ({r.OI_eff:.3f} '
          f'[{r.OI_lo:.3f},{r.OI_hi:.3f}])  inside-out {r.IO_k} ({r.IO_eff:.3f} [{r.IO_lo:.3f},{r.IO_hi:.3f}])  '
          f'either {r.EI_k} ({r.EI_eff:.3f} [{r.EI_lo:.3f},{r.EI_hi:.3f}])')
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 2000)
    P('\nEfficiency by region and truth pT bin (k/n)')
    t = E.copy()
    for s in ['trk_ok'] + STEPS:
        t[s] = t[f'{s}_k'].astype(str) + '/' + t.muons.astype(str)
    P(t[['sample', 'region', 'ptbin', 'trk_ok', 'OI', 'IO', 'EI']].rename(
        columns={'trk_ok': 'track>3', 'OI': 'outside-in', 'IO': 'inside-out', 'EI': 'either'}).to_string(index=False))
    P('\nOutside-in misses'); P(OM.to_string(index=False))
    P('\nCauses, muons found by neither'); P(C.to_string(index=False))
    P('\nWhy outside-in missed the muons inside-out recovers'); P(R.to_string(index=False))
    rr = M[(M.OI == 0) & (M.IO == 1) & (M.tp_pt > PT_MIN) & (M.sa_reach == 1)]
    P(f'\nRecovered with an SA in reach: {len(rr)}; SA pT >= 255 (saturated) {int((rr.sa_pt >= 255).sum())}; '
      f'SA pT/truth pT > 5: {int((rr.sa_pt / rr.tp_pt > 5).sum())}; < 0.2: {int((rr.sa_pt / rr.tp_pt < 0.2).sum())}')
    P('\nMuons found by neither (truth pT > 3), outside-in reason x inside-out reason'); P(X.to_string(index=False))
    P('\nMinBias objects per event (track pT, track region)')
    P(B.to_string(index=False, float_format=lambda v: f'{v:.4g}'))
    rep.close()
    plot_pt(E, out, nfiles); plot_eta(ET, out, nfiles); plot_causes(C, out); plot_bkg(B, out, len(EV))
    print('ANALYZE END ok')


if __name__ == '__main__':
    main()
