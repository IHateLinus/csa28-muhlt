#!/usr/bin/env python3
"""Tables and plots from the minbias_fakes.py outputs (out/minbias, out/signal). Means per event with a 68% interval
from a bootstrap over events (16th-84th percentile of 2000 resamples, seed 1). usage: analyze.py <outdir>"""
import sys, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

STEPS = ['B', 'IOa', 'IOb', 'IOab']
PTB = [('2-5', 2, 5), ('5-10', 5, 10), ('10-20', 10, 20), ('>20', 20, np.inf)]
REG = [('barrel', 0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4), ('|eta|>2.4', 2.4, np.inf)]
NAME = {'B': 'outside-in', 'IOa': 'inside-out\nL1 tracker muon seed', 'IOb': 'outside-in\n+ 2 segment stations', 'IOab': 'either inside-out'}
COL = {'B': '#1f77b4', 'IOa': '#d62728', 'IOb': '#2ca02c', 'IOab': '#9467bd'}
RNG = np.random.default_rng(1)


def boot(x, n=2000):
    x = np.asarray(x, float)
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    idx = RNG.integers(0, len(x), (n, len(x)))
    m = x[idx].mean(axis=1)
    return x.mean(), np.percentile(m, 16), np.percentile(m, 84)


def per_event_counts(T, E, mask, step):
    """Number of tracks per event passing `step` and `mask`, for every event in E (zeros kept)."""
    key = ['sample', 'file', 'ev']
    t = T[mask & (T[step] == 1)].groupby(key).size().rename('n')
    return E[key].merge(t.reset_index(), on=key, how='left').n.fillna(0).values


def table(T, E, truth):
    rows = []
    for smp in E['sample'].unique():
        e = E[E['sample'] == smp]; t = T[T['sample'] == smp]
        tm = (t.trk_tp < 0) if truth == 'other' else np.ones(len(t), bool)
        cuts = [('all', 'all', np.ones(len(t), bool))]
        cuts += [('pt', n, (t.pt >= a) & (t.pt < b)) for n, a, b in PTB]
        cuts += [('region', n, (t.eta.abs() >= a) & (t.eta.abs() < b)) for n, a, b in REG]
        for kind, name, cm in cuts:
            for st in STEPS:
                n = per_event_counts(t, e, tm & cm, st)
                m, l, h = boot(n)
                rows.append({'sample': smp, 'truth': truth, 'split': kind, 'bin': name, 'step': st, 'events': len(e),
                             'objects': int(n.sum()), 'mean': m, 'lo68': l, 'hi68': h})
    return pd.DataFrame(rows)


def hist_uo(ax, x, edges, label, color, ls='-'):
    """Histogram with an underflow and an overflow bin drawn as extra bins of the same width, counts in the label."""
    x = np.asarray(x, float); lo, hi = edges[0], edges[-1]
    u, o = int((x < lo).sum()), int((x >= hi).sum())
    w0, w1 = edges[1] - edges[0], edges[-1] - edges[-2]
    xb = np.concatenate([[lo - w0], edges, [hi + w1]])
    h = np.concatenate([[u], np.histogram(x[(x >= lo) & (x < hi)], edges)[0], [o]])
    ax.stairs(h, xb, color=color, ls=ls, lw=1.6, label=f'{label}: N={len(x)}, underflow {u}, overflow {o}')
    return xb


def main():
    out = sys.argv[1]
    Tm = pd.read_csv(f'{out}/minbias/passing_tracks.csv'); Em = pd.read_csv(f'{out}/minbias/per_event_seeds.csv')
    Ts = pd.read_csv(f'{out}/signal/passing_tracks.csv'); Es = pd.read_csv(f'{out}/signal/per_event_seeds.csv')
    T = pd.concat([Tm, Ts], ignore_index=True); E = pd.concat([Em, Es], ignore_index=True)
    tab = pd.concat([table(T, E, 'any'), table(T, E, 'other')], ignore_index=True)
    tab.to_csv(f'{out}/objects_per_event.csv', index=False, float_format='%.4g')
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    fmt = lambda r: f'{r["mean"]:.3f} [{r.lo68:.3f},{r.hi68:.3f}] ({r.objects})'
    for truth in ('any', 'other'):
        for split in ('all', 'pt', 'region'):
            t = tab[(tab.truth == truth) & (tab.split == split)].copy()
            t['v'] = t.apply(fmt, axis=1)
            pv = t.pivot_table(index=['sample', 'events', 'bin'], columns='step', values='v', aggfunc='first', sort=False)[STEPS]
            P(f'\nObjects per event, truth={truth} (any = all tracks, other = trk_tp < 0), split={split}: '
              f'mean [68% bootstrap] (objects)')
            P(pv.to_string())
    # seeds per event
    srows = []
    for smp in E['sample'].unique():
        e = E[E['sample'] == smp]
        for c in ('n_l1tk', 'n_l1tk_mu', 'n_l1sb_prompt', 'cands_a', 'cands_b', 'tracks', 'n_tp'):
            m, l, h = boot(e[c]); srows.append({'sample': smp, 'events': len(e), 'quantity': c, 'total': int(e[c].sum()),
                                                'mean': m, 'lo68': l, 'hi68': h})
    S = pd.DataFrame(srows); S.to_csv(f'{out}/seeds_per_event.csv', index=False, float_format='%.4g')
    S['v'] = S.apply(lambda r: f'{r["mean"]:.3f} [{r.lo68:.3f},{r.hi68:.3f}] ({r.total})', axis=1)
    P('\nSeeds and candidates per event: mean [68%] (total). n_l1tk_mu = L1 tracker muons whose L1 track TP is |pdg| 13')
    P(S.pivot_table(index=['sample', 'events'], columns='quantity', values='v', aggfunc='first').to_string())
    # truth of passing tracks in MinBias
    P('\nMinBias passing tracks by truth link (trk_tp >= 0: signal-interaction muon; < 0: not linked to one)')
    for st in STEPS:
        t = Tm[Tm[st] == 1]
        P(f'  {st}: {len(t)} tracks, linked to a signal-interaction muon {(t.trk_tp >= 0).sum()}, not linked {(t.trk_tp < 0).sum()}')
    tA = Tm[Tm.IOa == 1]
    pd_ = tA.seedA_pdg.abs().value_counts().rename_axis('abs_pdg').reset_index(name='IOa_tracks')
    pd_.to_csv(f'{out}/minbias_IOa_seed_pdg.csv', index=False)
    P('  IOa tracks by |pdgId| of the nearest L1 tracker muon\'s L1-track TP (0 = no TP):'); P(pd_.to_string(index=False))
    Pm = pd.read_csv(f'{out}/minbias/truth_muons.csv')
    P(f'\nMinBias signal-interaction truth muons (tp_, pT > 0.5): {len(Pm)}; pT > 2: {(Pm.tp_pt > 2).sum()}')
    P(Pm[Pm.tp_pt > 2].round(3).to_string(index=False))
    Pm[Pm.tp_pt > 2].to_csv(f'{out}/minbias_truth_muons_pt2.csv', index=False, float_format='%.5g')
    # comparison table, totals
    c = tab[(tab.split == 'all')]
    c = c[((c['sample'] == 'MinBias')) | (c.truth == 'other')].copy()
    c['label'] = c['sample'] + np.where(c['sample'] == 'MinBias', ' ' + c.truth, ' other')
    c['v'] = c.apply(fmt, axis=1)
    cmp_ = c.pivot_table(index=['label', 'events'], columns='step', values='v', aggfunc='first', sort=False)[STEPS]
    P('\nComparison, objects per event (all pT > 2, |eta| any): MinBias any / other vs signal-sample other tracks')
    P(cmp_.to_string())
    c.to_csv(f'{out}/comparison_totals.csv', index=False, float_format='%.4g')
    rep.close()
    plots(Tm, Em, tab, out)


def plots(Tm, Em, tab, out):
    nev = len(Em); sel = f'MinBias PU200, {nev} events, CMSSW_20_1_0_pre5 D128, tracks pT > 2 GeV, all truth'
    # 1. objects per event
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, st in enumerate(STEPS):
        n = per_event_counts(Tm, Em, np.ones(len(Tm), bool), st)
        hist_uo(ax, n, np.arange(0, 6), f'{NAME[st]} mean'.replace(chr(10),' ')+f' {n.mean():.3f}', COL[st], '--' if st == 'IOab' else '-')
    ax.set_xlabel('objects per event (bins 0..5; first bin underflow < 0, last bin overflow >= 5)'); ax.set_ylabel('events')
    ax.set_yscale('log'); ax.set_title(sel, fontsize=9); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f'{out}/objects_per_event_minbias.png', dpi=120); plt.close(fig)
    # 2. pT and |eta| of passing tracks
    fig, axs = plt.subplots(1, 2, figsize=(13, 5))
    for st in STEPS:
        t = Tm[Tm[st] == 1]
        hist_uo(axs[0], t.pt, np.arange(2, 32, 2), NAME[st].replace(chr(10),' '), COL[st], '--' if st == 'IOab' else '-')
        hist_uo(axs[1], t.eta.abs(), np.arange(0, 2.6, 0.1), NAME[st].replace(chr(10),' '), COL[st], '--' if st == 'IOab' else '-')
    for x in (0.83, 1.24, 2.4):
        axs[1].axvline(x, color='#ff7f0e', ls=':', lw=1)
    axs[0].set_xlabel('track pT [GeV] (underflow < 2, overflow >= 30)'); axs[1].set_xlabel('track |eta| (overflow >= 2.5; dotted 0.83, 1.24, 2.4)')
    for a in axs:
        a.set_ylabel('passing tracks'); a.set_title(sel, fontsize=8); a.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(f'{out}/passing_tracks_pt_eta_minbias.png', dpi=120); plt.close(fig)
    # 3. MinBias vs signal, objects per event per step (points with 68% bars)
    fig, ax = plt.subplots(figsize=(9, 5))
    c = tab[(tab.split == 'all')]
    series = [('MinBias', 'any', '#000000'), ('MinBias', 'other', '#8c564b'), ('SingleMuPt10', 'other', '#1f77b4'),
              ('SingleMuPt100', 'other', '#ff7f0e'), ('ZMM', 'other', '#2ca02c'), ('BsToMuMu', 'other', '#d62728')]
    for i, (smp, tr, col) in enumerate(series):
        r = c[(c['sample'] == smp) & (c.truth == tr)].set_index('step').loc[STEPS]
        x = np.arange(4) + (i - 2.5) * 0.1
        ax.errorbar(x, r['mean'], yerr=[r['mean'] - r.lo68, r.hi68 - r['mean']], fmt='o', color=col,
                    label=f'{smp} {tr} tracks ({int(r.events.iloc[0])} ev)')
    ax.set_xticks(range(4)); ax.set_xticklabels([NAME[x] for x in STEPS], fontsize=8); ax.set_ylabel('objects per event (68% bootstrap)')
    ax.set_title('PU200 D128 pre5, tracks pT > 2 GeV. other = not linked to a signal-interaction muon', fontsize=9)
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f'{out}/minbias_vs_signal.png', dpi=120); plt.close(fig)


if __name__ == '__main__':
    main()
