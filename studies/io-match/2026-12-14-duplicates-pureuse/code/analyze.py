#!/usr/bin/env python3
"""Tables and plots for questions A and B (14 Dec 2026). Reads only out/dup_near_muons/*.csv, out/pileup_reuse/*.csv and,
for the MinBias objects, studies/io-match/2026-12-14-minbias-fakes/out/minbias/{passing_tracks,per_event_seeded_io_one}.csv.
Intervals. Fractions: Wilson score 68% interval. Means per muon or per event: bootstrap 16-84%, 2000 resamples, seed 1
(over events for A; for B both over events and over clusters of events linked by shared pileup tracks).
usage: analyze.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
MBF = os.path.join(R, 'studies/io-match/2026-12-14-minbias-fakes/out/minbias')
PATHS = ('outside_in', 'inside_out', 'either')
DRS = ('0.1', '0.3')
SAMPLES = ['SingleMuPt10', 'SingleMuPt100', 'ZMM', 'BsToMuMu']
COL = {'SingleMuPt10': '#1f77b4', 'SingleMuPt100': '#d62728', 'ZMM': '#2ca02c', 'BsToMuMu': '#9467bd', 'MinBias': '#ff7f0e',
       'MinBias-MinBias': '#ff7f0e', 'signal-signal': '#1f77b4', 'MinBias-signal': '#2ca02c'}
PTB = [2, 5, 10, 15, 30, 80, 1e4]
PTL = ['2-5', '5-10', '10-15', '15-30', '30-80', '>=80']
SEL_A = 'prompt muons pT>2, |eta|<2.4, r<1 cm, own track pT>2; probe-v11b pilot, PU200 D128'


def wilson(k, n, z=1.0):
    if n == 0:
        return np.nan, np.nan
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def boot_mean(vals, groups, n=2000, seed=1):
    """mean of vals, 16-84% bootstrap over groups (resample groups, sum vals / count of entries)."""
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({'v': vals, 'g': groups}).groupby('g').v.agg(['sum', 'size'])
    s, c = df['sum'].values, df['size'].values
    if len(s) == 0:
        return np.nan, np.nan, np.nan
    idx = rng.integers(0, len(s), size=(n, len(s)))
    m = s[idx].sum(1) / c[idx].sum(1)
    return s.sum() / c.sum(), np.percentile(m, 16), np.percentile(m, 84)


def part_a(out, rep):
    def P(*x):
        print(*x); print(*x, file=rep)
    M = pd.read_csv(f'{out}/dup_near_muons/per_muon.csv')
    T = pd.read_csv(f'{out}/dup_near_muons/accepted_other_tracks.csv')
    M['ptbin'] = pd.cut(M.tp_pt, PTB, right=False, labels=PTL).astype(str)
    W = M[M.own_trk == 1].copy()
    P('QUESTION A. Accepted other tracks next to a real prompt muon. NOT CHECKED, candidate.')
    P(f'Selection: {SEL_A}.')
    P('Muons without own track pT>2 (left out): ' + ', '.join(f'{s} {int((M[M["sample"] == s].own_trk == 0).sum())}/{int((M["sample"] == s).sum())}' for s in SAMPLES))
    rows = []
    for split in ('all', 'region', 'ptbin'):
        it = (W.groupby(['sample', split]) if split != 'all'
              else [((k, 'all'), v) for k, v in W.groupby('sample')])
        for (smp, b), g in it:
            ev = g['sample'] + ':' + g.ev.astype(str)
            for p in PATHS:
                for d in DRS:
                    n = g[f'n_{p}_{d}'].values
                    k = int((n > 0).sum()); N = len(g); lo, hi = wilson(k, N)
                    m, mlo, mhi = boot_mean(n, ev.values)
                    ga = g[g[f'own_{p}'] == 1]; na = ga[f'n_{p}_{d}'].values
                    ka = int((na > 0).sum()); loa, hia = wilson(ka, len(ga))
                    rows.append({'sample': smp, 'split': split, 'bin': b, 'path': p, 'dR': float(d), 'muons': N,
                                 'muons_with_ge1_other': k, 'frac': k / N if N else np.nan, 'frac_lo68': lo, 'frac_hi68': hi,
                                 'other_tracks': int(n.sum()), 'other_unmatched': int(g[f'n_{p}_{d}_unmatched'].sum()),
                                 'other_tp': int(g[f'n_{p}_{d}_tp'].sum()), 'mean_per_muon': m, 'mean_lo68': mlo, 'mean_hi68': mhi,
                                 'muons_own_accepted': len(ga), 'own_accepted_with_ge1_other': ka,
                                 'frac_own_acc': ka / len(ga) if len(ga) else np.nan, 'frac_own_acc_lo68': loa,
                                 'frac_own_acc_hi68': hia})
    A = pd.DataFrame(rows)
    A.to_csv(f'{out}/a_muons_with_other_tracks.csv', index=False, float_format='%.4g')
    show = A.copy()
    show['muons with >=1 other'] = show.apply(lambda r: f'{r.muons_with_ge1_other}/{r.muons} = {r.frac:.3f} [{r.frac_lo68:.3f},{r.frac_hi68:.3f}]', axis=1)
    show['others (unm+tp)'] = show.apply(lambda r: f'{r.other_tracks} ({r.other_unmatched}+{r.other_tp})', axis=1)
    show['own accepted: with >=1 other'] = show.apply(lambda r: f'{r.own_accepted_with_ge1_other}/{r.muons_own_accepted}', axis=1)
    for split in ('all', 'region', 'ptbin'):
        P(f'\nPer muon, split={split}: muons with >= 1 accepted other track within dR of the own track; '
          'others = total accepted other tracks (trk_tp<0 + other tp); own accepted = muons whose own track the same path accepts')
        s = show[show.split == split]
        P(s.pivot_table(index=['sample', 'bin', 'path'], columns='dR', values=['muons with >=1 other', 'others (unm+tp)',
                                                                                'own accepted: with >=1 other'],
                        aggfunc='first').to_string())
    # fraction of accepted other tracks (trk_tp<0) that sit near a real prompt muon
    rows = []
    for smp, g in T.groupby('sample'):
        for p in PATHS:
            gg = g if p == 'either' else g[g[p] == 1]
            N = len(gg)
            for d in (0.1, 0.3):
                k = int((gg.dr_nearest_mu < d).sum()); lo, hi = wilson(k, N)
                rows.append({'sample': smp, 'path': p, 'dR': d, 'accepted_other_tracks': N, 'near_prompt_muon': k,
                             'frac': k / N if N else np.nan, 'lo68': lo, 'hi68': hi,
                             'events_without_prompt_muon_track': int(gg.dr_nearest_mu.isna().sum())})
    F = pd.DataFrame(rows); F.to_csv(f'{out}/a_other_tracks_near_muon_fraction.csv', index=False, float_format='%.4g')
    P('\nAccepted other tracks (trk_tp < 0, pT > 2, the seeded_io definition) per sample and path: how many sit within dR of '
      'the own track of a real prompt muon. Wilson 68%.')
    F['txt'] = F.apply(lambda r: f'{r.near_prompt_muon}/{r.accepted_other_tracks} = {r.frac:.3f} [{r.lo68:.3f},{r.hi68:.3f}]', axis=1)
    P(F.pivot_table(index=['sample', 'path'], columns='dR', values='txt', aggfunc='first').to_string())

    # plot 1: fraction of muons with >=1 accepted other track vs pT bin, per path, dR < 0.1 and 0.3
    fig, ax = plt.subplots(2, 3, figsize=(15, 8.5), sharey='row')
    x = np.arange(len(PTL))
    for r_, d in enumerate(DRS):
        for c_, p in enumerate(PATHS):
            a = ax[r_, c_]
            for i, smp in enumerate(SAMPLES):
                s = A[(A['sample'] == smp) & (A.split == 'ptbin') & (A.path == p) & (A.dR == float(d))].set_index('bin').reindex(PTL)
                y = s.frac.values; ok = s.muons.fillna(0).values > 0
                xx = x + (i - 1.5) * 0.08
                a.errorbar(xx[ok], y[ok], yerr=[y[ok] - s.frac_lo68.values[ok], s.frac_hi68.values[ok] - y[ok]], fmt='o',
                           color=COL[smp], label=f'{smp} ({int(s.muons.sum())} mu)')
                for xi, n in zip(xx, s.muons.fillna(0).values):
                    if n < 10:
                        a.annotate('n<10' if n > 0 else 'none', (xi, 0), fontsize=6, color=COL[smp], rotation=90)
            a.set_xticks(x); a.set_xticklabels(PTL); a.set_xlabel('truth muon pT bin [GeV] (last bin holds all >= 80)')
            a.set_title(f'{p}, other track within dR<{d}', fontsize=10)
            if c_ == 0:
                a.set_ylabel('fraction of muons with >=1 accepted other track')
            a.grid(alpha=.3)
    ax[0, 0].legend(fontsize=8)
    fig.suptitle(f'Accepted second tracks next to real muons. {SEL_A}. Wilson 68%. NOT CHECKED', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/a_frac_muons_with_other_vs_pt.png', dpi=110); plt.close(fig)

    # plot 2: dR of accepted other tracks (trk_tp<0, either path) to the nearest prompt-muon own track, with overflow
    fig, a = plt.subplots(figsize=(8, 5.5))
    edges = np.arange(0, 0.52, 0.02)
    for smp in SAMPLES:
        g = T[T['sample'] == smp]; v = g.dr_nearest_mu.values
        nan = int(np.isnan(v).sum()); v = v[~np.isnan(v)]
        h, _ = np.histogram(np.clip(v, 0, 0.5 + 0.01), bins=np.append(edges, 0.54))
        a.step(np.append(edges, 0.54)[:-1], h, where='post', color=COL[smp],
               label=f'{smp}: {len(g)} tracks, overflow (>=0.5) {int((v >= 0.5).sum())}, no muon track in event {nan}, underflow 0')
    a.axvspan(0.5, 0.54, fill=False, hatch='//', edgecolor='k', lw=0)
    a.text(0.505, a.get_ylim()[1] * 0.9, 'overflow', fontsize=8)
    a.set_yscale('log'); a.set_xlabel('dR(accepted other track, nearest prompt-muon own track) at the origin')
    a.set_ylabel('tracks / 0.02'); a.legend(fontsize=7)
    a.set_title('Accepted other tracks (trk_tp<0, pT>2, outside-in or inside-out), signal pilot PU200. NOT CHECKED', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/a_dr_other_to_muon.png', dpi=110); plt.close(fig)


def part_b(out, rep):
    def P(*x):
        print(*x); print(*x, file=rep)
    d = f'{out}/pileup_reuse'
    E = pd.read_csv(f'{d}/events.csv'); EP = pd.read_csv(f'{d}/event_pairs.csv'); T = pd.read_csv(f'{d}/track_dup.csv')
    P('\n\nQUESTION B. Pileup reuse. NOT CHECKED, candidate.')
    P(open(f'{d}/pileup_reuse_summary.txt').read())
    # events linked
    rows = []
    for smp, g in E.groupby('sample'):
        mb = smp == 'MinBias'
        same = EP[(EP.samples == ('MinBias-MinBias' if mb else 'signal-signal'))]
        if not mb:
            same = same[(same.sample1 == smp) & (same.sample2 == smp)]
        linked_same = set(same.gev1) | set(same.gev2)
        anyp = EP[(EP.gev1.isin(g.gev)) | (EP.gev2.isin(g.gev))]
        linked_any = (set(anyp.gev1) | set(anyp.gev2)) & set(g.gev)
        rows.append({'sample': smp, 'events': len(g), 'events_sharing_with_same_sample': len(linked_same & set(g.gev)),
                     'events_sharing_with_any_of_2435': len(linked_any)})
    L = pd.DataFrame(rows); L.to_csv(f'{out}/b_events_linked.csv', index=False)
    P('Events that share >= 1 identical track with another event, within the same sample and among all 2435 events')
    P(L.to_string(index=False))
    # the two 27.64 GeV tracks
    P('\nThe two outside-in MinBias tracks at 27.64 GeV (README of minbias-fakes):')
    P(T[(T.pt > 27.6) & (T.pt < 27.7) & ((T.eta + 1.396).abs() < 0.002)].to_string(index=False))
    # MinBias passing objects (minbias-fakes) duplicated?
    PT = pd.read_csv(f'{MBF}/passing_tracks.csv')
    J = PT.merge(T[['file', 'ev', 'trk', 'n_other_ev_mb', 'n_other_ev_any']], on=['file', 'ev', 'trk'], how='left')
    assert J.n_other_ev_mb.notna().all()
    rows = []
    for c in ('B', 'IOa', 'IOb', 'IOab'):
        g = J[J[c] == 1]
        rows.append({'step': c, 'objects': len(g), 'with_twin_in_other_MinBias_event': int((g.n_other_ev_mb > 0).sum()),
                     'with_twin_in_any_other_event': int((g.n_other_ev_any > 0).sum())})
    J.to_csv(f'{out}/b_minbias_passing_tracks_dup.csv', index=False, float_format='%.5g')
    D = pd.DataFrame(rows); D.to_csv(f'{out}/b_minbias_passing_dup.csv', index=False)
    P('\nMinBias passing objects of studies/io-match/2026-12-14-minbias-fakes (B = outside-in, IOa = inside-out by L1 tracker '
      'muon) that have an identical track in another event')
    P(D.to_string(index=False))
    # bootstrap over events vs over linked clusters (MinBias, links within MinBias)
    ev = pd.read_csv(f'{MBF}/per_event_seeded_io_one.csv')
    Em = E[E['sample'] == 'MinBias'][['file', 'ev', 'gev']]
    ev = ev.merge(Em, on=['file', 'ev'], how='left'); assert ev.gev.notna().all() and len(ev) == 500
    par = {g: g for g in Em.gev}
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in EP[EP.samples == 'MinBias-MinBias'][['gev1', 'gev2']].values:
        par[find(a)] = find(b)
    ev['cluster'] = ev.gev.map(find)
    nclu = ev.cluster.nunique(); sizes = ev.groupby('cluster').size()
    P(f'\nMinBias events grouped by shared tracks (within MinBias): {nclu} clusters for 500 events; '
      f'cluster sizes: {sizes.value_counts().sort_index().to_dict()}')
    rows = []
    for c in ('B', 'IOa', 'IOb', 'IOab'):
        m, lo, hi = boot_mean(ev[c].values, ev.gev.values)
        m2, lo2, hi2 = boot_mean(ev[c].values, ev.cluster.values)
        rows.append({'step': c, 'objects': int(ev[c].sum()), 'mean': m, 'event_boot_lo68': lo, 'event_boot_hi68': hi,
                     'cluster_boot_lo68': lo2, 'cluster_boot_hi68': hi2})
    BB = pd.DataFrame(rows); BB.to_csv(f'{out}/b_minbias_bootstrap_event_vs_cluster.csv', index=False, float_format='%.4g')
    P('MinBias objects per event (trk_tp<0), 68% bootstrap over events and over linked clusters (links only within the 500 '
      'MinBias events)'); P(BB.round(4).to_string(index=False))

    # plot 3: shared identical tracks per event pair, with overflow
    fig, a = plt.subplots(1, 2, figsize=(14, 5.5))
    edges = np.arange(0, 310, 10)
    for smp in ('MinBias-MinBias', 'signal-signal', 'MinBias-signal'):
        v = EP[EP.samples == smp].shared.values
        h, _ = np.histogram(np.clip(v, 0, 305), bins=np.append(edges, 320))
        a[0].step(np.append(edges, 320)[:-1], h, where='post', color=COL[smp],
                  label=f'{smp}: {len(v)} event pairs with >=1, overflow (>=300) {int((v >= 300).sum())}')
    a[0].axvspan(300, 320, fill=False, hatch='//', edgecolor='k', lw=0); a[0].text(301, 1, 'overflow', fontsize=8)
    a[0].set_yscale('log'); a[0].set_xlabel('identical tracks (pT>2) shared by an event pair'); a[0].set_ylabel('event pairs / 10')
    a[0].legend(fontsize=8)
    a[0].set_title('Event pairs sharing >=1 identical track (|dlnpT|,|deta|,|dphi|<0.001, same q, |ddz|<0.01 cm)', fontsize=9)
    # plot 4: per-event fraction of its tracks that have a twin in another event of the same sample / any of the 2435
    edges = np.linspace(0, 1, 21)
    for smp in ['MinBias'] + SAMPLES:
        g = T[T['sample'] == smp]
        col = 'n_other_ev_mb' if smp == 'MinBias' else 'n_other_ev_sig'
        f = g.groupby(['file', 'ev'])[col].apply(lambda x: (x > 0).mean()).values
        lab = 'twin in another MinBias event' if smp == 'MinBias' else 'twin in another signal event'
        h, _ = np.histogram(f, bins=edges)
        a[1].step(np.append(edges[:-1], 1.0), np.append(h, h[-1]), where='post', color=COL[smp],
                  label=f'{smp} ({len(f)} ev), {lab}; under/overflow 0/0')
    a[1].set_yscale('log'); a[1].set_xlabel('fraction of the event\'s tracks (pT>2) with an identical track in another event')
    a[1].set_ylabel('events / 0.05'); a[1].legend(fontsize=7)
    a[1].set_title('Per event, PU200 D128 pre5 probe-v11b (MinBias 5 files, signal 4 pilot files)', fontsize=9)
    fig.suptitle('Pileup reuse between events. NOT CHECKED', fontsize=10)
    fig.tight_layout(); fig.savefig(f'{out}/b_pileup_reuse.png', dpi=110); plt.close(fig)


def main():
    out = sys.argv[1]
    rep = open(f'{out}/summary.txt', 'w')
    part_a(out, rep); part_b(out, rep)
    rep.close(); print('RUN END ok')


if __name__ == '__main__':
    main()
