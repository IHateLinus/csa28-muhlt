#!/usr/bin/env python3
"""Tables and plots for the seeded inside-out study after the barrel L1 fix (14 Dec 2026). NOT CHECKED.

Inputs: the outputs of extract_postfix.py (per_muon.csv, tracks.csv, per_event.csv) in <outdir>/signal and <outdir>/minbias,
and <outdir>/file_list.txt. usage: analyze_postfix.py <outdir>

Definitions (all from studies/io-match/2026-12-14-seeded-io and 2026-12-14-minbias-fakes, except cone, threshold, L1):
  outside-in                 track pT > PT_MIN and inside the windows of an l1sb prompt SA muon at its station (B).
  inside-out, <L1>           track pT > PT_MIN, within dR < A_DR of an L1 tracker muon of collection <L1> at the origin,
                             and >= 2 DT/CSC stations with a segment passing the provisional cuts.
  either, <L1>               outside-in or inside-out <L1>.   both, <L1>  outside-in and inside-out <L1>.
  prompt muon                truth muon of the signal interaction, pT > 2, |eta| < 2.4, production radius < 1 cm.
                             Found when its own track (tp_trk) passes. Binned in truth pT and truth |eta|.
  object (fake)              a track passing a step. MinBias: every track (no signal muon there). Signal samples: tracks
                             with trk_tp < 0 ('other'). Binned in track pT and track |eta|. Counted once per event.
Intervals: muon fractions 68% Clopper-Pearson. Objects per event: 68% bootstrap over events (16th-84th percentile of
2000 resamples, seed 1), the same resamples for released and fixed so the difference is paired. The pileup-reuse groups
of studies/io-match/2026-12-14-duplicates-pureuse are not used here (that study found the same intervals with them).
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

A_DR = 0.025   # A. Yagil 14 Dec 2026 about 16:24 PT: "Dr<0.025 cone." (was 0.02)
PT_MIN = 3.0   # A. Yagil 14 Dec 2026 16:30 PT "yes" to "Is the lower edge of the low-pT region 3 GeV?" (was 2)
CONE_TAG = {0.02: 'c020', 0.025: 'c025'}
L1 = {'l1tk': 'released L1', 'l1tkfix': 'fixed L1'}
PTE = [2, 3, 4, 5, 10, 40, 200, np.inf]
PTL = ['under 3', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
REG = [('barrel', 0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4), ('|eta|>2.4', 2.4, np.inf)]
COL = {'outside-in': '#1f77b4', 'inside-out, released L1': '#d62728', 'inside-out, fixed L1': '#2ca02c',
       'either': '#9467bd'}
NB = 2000


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    a = 0.32
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def flags(df, ptcol, cone, thr):
    """Step flags for rows of per_muon.csv (ptcol trk_pt) or tracks.csv (ptcol pt)."""
    c = CONE_TAG[cone]; p = (df[ptcol] > thr).values
    f = {'OI': p & (df.B.values == 1)}
    for l in L1:
        f[f'IO_{l}'] = p & (df[f'in_{l}_{c}'].values == 1) & (df.io.values == 1)
        f[f'either_{l}'] = f['OI'] | f[f'IO_{l}']
        f[f'both_{l}'] = f['OI'] & f[f'IO_{l}']
    return f


STEPS = ['OI', 'IO_l1tk', 'IO_l1tkfix', 'either_l1tk', 'either_l1tkfix', 'both_l1tk', 'both_l1tkfix']
SNAME = {'OI': 'outside-in', 'IO_l1tk': 'inside-out, released L1', 'IO_l1tkfix': 'inside-out, fixed L1',
         'either_l1tk': 'either, released L1', 'either_l1tkfix': 'either, fixed L1',
         'both_l1tk': 'both, released L1', 'both_l1tkfix': 'both, fixed L1'}


def muon_tables(M, P):
    f = flags(M, 'trk_pt', A_DR, PT_MIN)
    for s in STEPS:
        M[s] = f[s].astype(int)
    M['ptbin'] = pd.cut(M.tp_pt, PTE, right=False, labels=PTL).astype(str)
    M['gained_IO'] = ((M.IO_l1tkfix == 1) & (M.IO_l1tk == 0)).astype(int)
    M['lost_IO'] = ((M.IO_l1tkfix == 0) & (M.IO_l1tk == 1)).astype(int)
    M['gained_either'] = ((M.either_l1tkfix == 1) & (M.either_l1tk == 0)).astype(int)
    M['lost_either'] = ((M.either_l1tkfix == 0) & (M.either_l1tk == 1)).astype(int)
    rows = []
    groups = [('all', None), ('region', 'region'), ('ptbin', 'ptbin'), ('region x ptbin', ['region', 'ptbin'])]
    for smp in M['sample'].unique():
        m = M[M['sample'] == smp]
        for gname, g in groups:
            it = [('all', m)] if g is None else m.groupby(g, sort=False)
            for key, d in it:
                key = key if isinstance(key, str) else ' '.join(map(str, key if isinstance(key, tuple) else (key,)))
                r = {'sample': smp, 'split': gname, 'bin': key, 'muons': len(d), 'with_track': int((d.trk >= 0).sum())}
                for s in STEPS:
                    k = int(d[s].sum()); lo, hi = cp(k, len(d))
                    r[s] = k; r[f'{s}_frac'] = k / len(d) if len(d) else np.nan; r[f'{s}_lo68'] = lo; r[f'{s}_hi68'] = hi
                for x in ('gained_IO', 'lost_IO', 'gained_either', 'lost_either'):
                    r[x] = int(d[x].sum())
                rows.append(r)
    T = pd.DataFrame(rows)
    return M, T


def fmt_kn(r, s):
    n = r['muons']; k = r[s]
    if n == 0:
        return '-'
    return f'{k}/{n} {100 * k / n:.1f} [{100 * r[s + "_lo68"]:.1f},{100 * r[s + "_hi68"]:.1f}]'


def boot_idx(nev, seed=1):
    return np.random.default_rng(seed).integers(0, nev, (NB, nev))


def per_event(E, T, mask):
    key = ['file', 'ev']
    t = T[mask].groupby(key).size().rename('n')
    return E[key].merge(t.reset_index(), on=key, how='left').n.fillna(0).values


def object_tables(T, E, truth):
    """Objects per event per step and bin. truth 'any' (all tracks) or 'other' (trk_tp < 0)."""
    rows = []
    for smp in E['sample'].unique():
        e = E[E['sample'] == smp].reset_index(drop=True); t = T[T['sample'] == smp].reset_index(drop=True)
        idx = boot_idx(len(e))
        tm = (t.trk_tp < 0).values if truth == 'other' else np.ones(len(t), bool)
        f = flags(t, 'pt', A_DR, PT_MIN)
        f2 = flags(t, 'pt', A_DR, 2.0)   # for the 2-3 GeV bin: objects the 3 GeV threshold removes
        cuts = [('all', 'all', np.ones(len(t), bool))]
        cuts += [('ptbin', n, ((t.pt >= a) & (t.pt < b)).values) for n, a, b in zip(PTL, PTE[:-1], PTE[1:])]
        cuts += [('region', n, ((t.eta.abs() >= a) & (t.eta.abs() < b)).values) for n, a, b in REG]
        for kind, name, cm in cuts:
            ff = f2 if name == 'under 3' else f
            cnt = {s: per_event(e, t, tm & cm & ff[s]) for s in STEPS}
            for s in STEPS:
                n = cnt[s]; bm = n[idx].mean(axis=1)
                rows.append({'sample': smp, 'truth': truth, 'split': kind, 'bin': name, 'step': s, 'events': len(e),
                             'threshold_GeV': 2.0 if name == 'under 3' else PT_MIN, 'objects': int(n.sum()),
                             'mean': n.mean(), 'lo68': np.percentile(bm, 16), 'hi68': np.percentile(bm, 84)})
            for a_, b_ in (('IO_l1tkfix', 'IO_l1tk'), ('either_l1tkfix', 'either_l1tk')):
                d = cnt[a_] - cnt[b_]; bm = d[idx].mean(axis=1)
                g = ff[a_] & ~ff[b_]; l_ = ff[b_] & ~ff[a_]
                rows.append({'sample': smp, 'truth': truth, 'split': kind, 'bin': name, 'step': f'{a_} - {b_}',
                             'events': len(e), 'threshold_GeV': 2.0 if name == 'under 3' else PT_MIN,
                             'objects': int(d.sum()), 'mean': d.mean(), 'lo68': np.percentile(bm, 16),
                             'hi68': np.percentile(bm, 84), 'gained': int((tm & cm & g).sum()),
                             'lost': int((tm & cm & l_).sum())})
    return pd.DataFrame(rows)


def decomposition(M, T, E, P):
    """One change at a time on the same files: S0 pre-fix definition, S1 cone, S2 threshold, S3 fixed L1."""
    S = [('S0 released L1, cone 0.02, pT > 2', 'l1tk', 0.02, 2.0), ('S1 released L1, cone 0.025, pT > 2', 'l1tk', 0.025, 2.0),
         ('S2 released L1, cone 0.025, pT > 3', 'l1tk', 0.025, 3.0), ('S3 fixed L1, cone 0.025, pT > 3', 'l1tkfix', 0.025, 3.0)]
    rows = []
    for smp in E['sample'].unique():
        m = M[M['sample'] == smp]; t = T[T['sample'] == smp]; e = E[E['sample'] == smp].reset_index(drop=True)
        idx = boot_idx(len(e))
        tm = (t.trk_tp < 0).values if smp != 'MinBias' else np.ones(len(t), bool)
        for name, l, cone, thr in S:
            fm = flags(m, 'trk_pt', cone, thr); ft = flags(t, 'pt', cone, thr)
            r = {'sample': smp, 'step': name, 'muons': len(m), 'events': len(e)}
            for s, lab in (('OI', 'outside-in'), (f'IO_{l}', 'inside-out'), (f'either_{l}', 'either')):
                r[f'muons {lab}'] = int(fm[s].sum())
                n = per_event(e, t, tm & ft[s]); bm = n[idx].mean(axis=1)
                r[f'objects {lab}'] = int(n.sum()); r[f'objects/ev {lab}'] = n.mean()
                r[f'objects/ev {lab} lo68'] = np.percentile(bm, 16); r[f'objects/ev {lab} hi68'] = np.percentile(bm, 84)
            rows.append(r)
    D = pd.DataFrame(rows)
    return D


def title(smp, nfiles, nev, extra=''):
    return (f'{smp}, PU200 D128 CMSSW_20_1_0_pre5, probe v13, {nfiles} files, {nev} events. NOT CHECKED\n'
            f'L1 tracker muon cone dR < {A_DR}, track pT > {PT_MIN:g} GeV, outside-in = L1 SA windows (Path B), '
            f'inside-out = >= 2 stations. {extra}')


def colour_legend(ax, **kw):
    leg = ax.legend(**kw)
    for txt, h in zip(leg.get_texts(), leg.legend_handles):
        if hasattr(h, 'get_color'):
            c = h.get_color()
        elif hasattr(h, 'get_facecolor'):
            c = h.get_facecolor()
        else:
            c = None
        if c is not None:
            txt.set_color(c)
    return leg


def eff_plot(M, T, smp, nfiles, nev, out):
    series = [('OI', 'outside-in'), ('IO_l1tk', 'inside-out, released L1'), ('IO_l1tkfix', 'inside-out, fixed L1'),
              ('either_l1tkfix', 'either')]
    fig, axs = plt.subplots(2, 2, figsize=(15, 14), sharey=True)
    x = np.arange(len(PTL))
    for ax, reg in zip(axs.flat, ['all', 'barrel', 'overlap', 'endcap']):
        t = T[(T['sample'] == smp) & (T.split == ('ptbin' if reg == 'all' else 'region x ptbin'))]
        t = t.set_index('bin')
        keys = PTL if reg == 'all' else [f'{reg} {b}' for b in PTL]
        ns = [int(t.loc[k, 'muons']) if k in t.index else 0 for k in keys]
        for i, (s, lab) in enumerate(series):
            c = COL[lab]; xs = x + (i - 1.5) * 0.12
            ks = [int(t.loc[k, s]) if k in t.index else 0 for k in keys]
            fr = np.array([k / n if n else np.nan for k, n in zip(ks, ns)])
            lo = np.array([t.loc[k, f'{s}_lo68'] if k in t.index else np.nan for k in keys])
            hi = np.array([t.loc[k, f'{s}_hi68'] if k in t.index else np.nan for k in keys])
            ktot, ntot = sum(ks), sum(ns)
            lab2 = f'{lab}: {ktot}/{ntot}; under 3 GeV {ks[0]}/{ns[0]}; over 200 GeV {ks[-1]}/{ns[-1]}'
            ax.errorbar(xs, fr, yerr=[fr - lo, hi - fr], fmt='o', ms=5, color=c, label=lab2, capsize=2)
            for xi, k, n, fv in zip(xs, ks, ns, fr):
                if 0 < n < 10:
                    ax.text(xi, fv + 0.03, f'{k}/{n}', color=c, fontsize=6, ha='center', rotation=90, va='bottom')
        ax.axvline(0.5, color='k', ls=':', lw=0.8); ax.axvline(len(PTL) - 1.5, color='k', ls=':', lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels([(f'{l}\n(underflow, 2-3)' if l == 'under 3' else
                                               (f'{l}\n(overflow)' if l == 'over 200' else l)) + f'\nn={n}'
                                              for l, n in zip(PTL, ns)], fontsize=8)
        ax.set_ylim(-0.03, 1.12); ax.set_xlim(-0.6, len(PTL) - 0.4)
        ax.set_title(f'{reg}' + ('' if reg == 'all' else
                                 {'barrel': ' |eta| < 0.83', 'overlap': ' 0.83-1.24', 'endcap': ' 1.24-2.4'}[reg]), fontsize=9)
        ax.set_ylabel('fraction of prompt muons found (68% Clopper-Pearson)'); ax.set_xlabel('truth muon pT [GeV]')
        colour_legend(ax, fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.suptitle(title(smp, nfiles, nev, 'either = outside-in or inside-out fixed L1.\n'
                       'Prompt muons pT > 2, |eta| < 2.4, r < 1 cm. Points with n < 10 carry k/n. Dotted lines mark under/overflow bins.'),
                 fontsize=8)
    fig.tight_layout(); fig.savefig(f'{out}/eff_{smp}.png', dpi=110); plt.close(fig)


def obj_plot(O, smp, truth, nfiles, nev, out):
    series = [('OI', 'outside-in'), ('IO_l1tk', 'inside-out, released L1'), ('IO_l1tkfix', 'inside-out, fixed L1'),
              ('either_l1tkfix', 'either')]
    fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
    for ax, split, bins in ((axs[0], 'ptbin', PTL), (axs[1], 'region', [r[0] for r in REG])):
        x = np.arange(len(bins))
        for i, (s, lab) in enumerate(series):
            c = COL[lab]; xs = x + (i - 1.5) * 0.12
            o = O[(O['sample'] == smp) & (O.truth == truth) & (O.split == split) & (O.step == s)].set_index('bin').loc[bins]
            m = o['mean'].values
            ext = (f'; 2-3 GeV removed by threshold {int(o.loc["under 3", "objects"])}' if split == 'ptbin' else
                   f'; |eta| > 2.4 {int(o.loc["|eta|>2.4", "objects"])}')
            ax.errorbar(xs, m, yerr=[m - o.lo68.values, o.hi68.values - m], fmt='o', ms=5, color=c, capsize=2,
                        label=f'{lab}: {int(o.objects.sum() - (o.loc["under 3", "objects"] if split == "ptbin" else 0))} objects' + ext)
            if split == 'ptbin':
                ax.plot(xs[0], m[0], 'o', ms=9, mfc='white', color=c)
            for xi, mv, k in zip(xs, m, o.objects.values):
                if k < 10:
                    ax.annotate(f'{k}', (xi, mv), xytext=(3, 2), textcoords='offset points', color=c, fontsize=7, ha='left')
        ax.set_yscale('symlog', linthresh=1e-3); ax.set_ylim(0, None)
        ax.set_xticks(x)
        if split == 'ptbin':
            ax.set_xticklabels([f'{l}\n(underflow: removed\nby 3 GeV threshold, open)' if l == 'under 3' else
                                (f'{l}\n(overflow)' if l == 'over 200' else l) for l in bins], fontsize=7)
            ax.axvline(0.5, color='k', ls=':', lw=0.8); ax.axvline(len(bins) - 1.5, color='k', ls=':', lw=0.8)
            ax.set_xlabel('track pT [GeV]')
        else:
            ax.set_xticklabels(['barrel <0.83', 'overlap 0.83-1.24', 'endcap 1.24-2.4', '|eta|>2.4 (overflow)'], fontsize=8)
            ax.axvline(2.5, color='k', ls=':', lw=0.8); ax.set_xlabel('track |eta| (track pT > 3 GeV)')
        ax.set_ylabel('objects per event (68% bootstrap over events)')
        colour_legend(ax, fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.25), ncol=1)
    what = 'all tracks' if truth == 'any' else 'tracks not linked to a signal-interaction muon'
    fig.suptitle(title(smp, nfiles, nev, f'Objects = {what}. either = outside-in or inside-out fixed L1.\n'
                       'Numbers next to points with fewer than 10 objects are counts. Symlog axis, linear below 0.001.'), fontsize=8)
    fig.tight_layout(); fig.savefig(f'{out}/objects_{smp}_{truth}.png', dpi=110); plt.close(fig)


def paired_plot(T, out, nfiles):
    t = T[(T.split == 'region')]
    smps = list(T['sample'].unique())
    fig, ax = plt.subplots(figsize=(16, 6.5))
    lab_ = []; xg = 0
    for smp in smps:
        for reg in ('barrel', 'overlap', 'endcap'):
            r = t[(t['sample'] == smp) & (t.bin == reg)]
            if len(r) == 0:
                continue
            r = r.iloc[0]
            g, l_ = int(r.gained_IO), int(r.lost_IO)
            ax.bar(xg - 0.2, g, 0.4, color=COL['inside-out, fixed L1'], label='gained (found only with fixed L1)' if xg == 0 else None)
            ax.bar(xg + 0.2, l_, 0.4, color=COL['inside-out, released L1'], label='lost (found only with released L1)' if xg == 0 else None)
            ax.text(xg - 0.2, g, str(g), color=COL['inside-out, fixed L1'], ha='center', va='bottom', fontsize=7)
            ax.text(xg + 0.2, l_, str(l_), color=COL['inside-out, released L1'], ha='center', va='bottom', fontsize=7)
            lab_.append(f'{smp}\n{reg}\nn={int(r.muons)}'); xg += 1
    ax.set_xticks(range(len(lab_))); ax.set_xticklabels(lab_, fontsize=6, rotation=45, ha='right')
    ax.set_ylabel('prompt muons (inside-out, same events)')
    colour_legend(ax, fontsize=8)
    ax.set_title(f'Inside-out, fixed vs released L1 on the same events, signal samples, {nfiles} files. NOT CHECKED\n'
                 f'cone dR < {A_DR}, track pT > {PT_MIN:g} GeV, all truth pT > 2 (under/overflow pT included), |eta| < 2.4', fontsize=8)
    fig.tight_layout(); fig.savefig(f'{out}/paired_gained_lost.png', dpi=110); plt.close(fig)


def main():
    out = sys.argv[1]
    Ms = pd.read_csv(f'{out}/signal/per_muon.csv'); Ts = pd.read_csv(f'{out}/signal/tracks.csv'); Es = pd.read_csv(f'{out}/signal/per_event.csv')
    Tm = pd.read_csv(f'{out}/minbias/tracks.csv'); Em = pd.read_csv(f'{out}/minbias/per_event.csv')
    Mm = pd.read_csv(f'{out}/minbias/per_muon.csv') if os.path.getsize(f'{out}/minbias/per_muon.csv') > 1 else Ms.iloc[:0]
    T = pd.concat([Ts, Tm], ignore_index=True); E = pd.concat([Es, Em], ignore_index=True)
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep, flush=True)
    nf = E.groupby('sample').file.nunique(); ne = E.groupby('sample').size()
    P(f'Seeded inside-out after the barrel L1 fix. NOT CHECKED. cone dR < {A_DR}, track pT > {PT_MIN:g} GeV')
    P('Files and events per sample:'); P(pd.DataFrame({'files': nf, 'events': ne}).to_string())
    M, MT = muon_tables(Ms.copy(), P)
    M.to_csv(f'{out}/per_muon_flags.csv', index=False, float_format='%.6g')
    show = ['OI', 'IO_l1tk', 'IO_l1tkfix', 'either_l1tk', 'either_l1tkfix', 'both_l1tk', 'both_l1tkfix']
    order = {b: i for i, b in enumerate(['all', 'barrel', 'overlap', 'endcap'] + PTL +
                                        [f'{r} {b}' for r in ('barrel', 'overlap', 'endcap') for b in PTL])}
    smp_order = {x: i for i, x in enumerate(MT['sample'].unique())}
    MT = MT.sort_values(['sample', 'bin'], key=lambda c: c.map(smp_order) if c.name == 'sample' else c.map(order)).reset_index(drop=True)
    MT.to_csv(f'{out}/muons_found.csv', index=False, float_format='%.5g')
    for split in ('all', 'region', 'ptbin', 'region x ptbin'):
        t = MT[MT.split == split].copy()
        for s in show:
            t[SNAME[s]] = t.apply(lambda r: fmt_kn(r, s), axis=1)
        P(f'\nPrompt muons found, split {split}: k/n % [68% Clopper-Pearson %]. gained/lost = inside-out fixed vs released, same muons')
        P(t[['sample', 'bin', 'muons', 'with_track'] + [SNAME[s] for s in show] + ['gained_IO', 'lost_IO', 'gained_either', 'lost_either']]
          .to_string(index=False))
    O = pd.concat([object_tables(T, E, 'any'), object_tables(T, E, 'other')], ignore_index=True)
    O.to_csv(f'{out}/objects_per_event.csv', index=False, float_format='%.5g')
    fmt = lambda r: f'{r["mean"]:.4f} [{r.lo68:.4f},{r.hi68:.4f}] ({r.objects})'
    for smp, truth in [('MinBias', 'any')] + [(s, 'other') for s in Es['sample'].unique()]:
        o = O[(O['sample'] == smp) & (O.truth == truth)].copy()
        o['v'] = o.apply(fmt, axis=1)
        pv = o.pivot_table(index=['split', 'bin'], columns='step', values='v', aggfunc='first', sort=False)
        cols = ['OI', 'IO_l1tk', 'IO_l1tkfix', 'IO_l1tkfix - IO_l1tk', 'either_l1tk', 'either_l1tkfix', 'either_l1tkfix - either_l1tk']
        P(f'\nObjects per event, {smp} ({ne[smp]} events, {nf[smp]} files), truth={truth}: mean [68% bootstrap] (objects). '
          'Bin "under 3" = track pT 2-3 GeV counted at the old 2 GeV threshold, i.e. what the 3 GeV threshold removes.')
        P(pv[cols].to_string())
        g = o[o.step.str.contains(' - ')][['split', 'bin', 'step', 'gained', 'lost']]
        P('  paired objects gained (only fixed) / lost (only released):'); P(g.to_string(index=False))
    D = decomposition(pd.concat([Ms, Mm], ignore_index=True), T, E, P)
    D.to_csv(f'{out}/decomposition.csv', index=False, float_format='%.5g')
    P('\nOne change at a time on the same files (S0 = pre-fix definitions, S1 cone, S2 threshold, S3 fixed L1). '
      'objects: MinBias all tracks, signal samples other tracks')
    cols = ['sample', 'step', 'muons', 'muons outside-in', 'muons inside-out', 'muons either', 'events',
            'objects inside-out', 'objects either']
    P(D[cols].to_string(index=False))
    Dm = D[D['sample'] == 'MinBias'].copy()
    for lab in ('outside-in', 'inside-out', 'either'):
        Dm[f'{lab}/ev'] = Dm.apply(lambda r: f'{r[f"objects/ev {lab}"]:.4f} [{r[f"objects/ev {lab} lo68"]:.4f},'
                                             f'{r[f"objects/ev {lab} hi68"]:.4f}]', axis=1)
    P(Dm[['step', 'outside-in/ev', 'inside-out/ev', 'either/ev']].to_string(index=False))
    rep.close()
    for smp in Es['sample'].unique():
        eff_plot(M, MT, smp, nf[smp], ne[smp], out)
        obj_plot(O, smp, 'other', nf[smp], ne[smp], out)
    obj_plot(O, 'MinBias', 'any', nf['MinBias'], ne['MinBias'], out)
    paired_plot(MT, out, int(nf.drop('MinBias').sum()))
    print('ANALYZE END ok')


if __name__ == '__main__':
    main()
