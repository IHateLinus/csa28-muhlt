#!/usr/bin/env python3
"""Tables and plots from out/per_muon.csv.gz (build.py). Every number in the README comes from here.
Denominator: prompt muons (tp_pt > 2, |tp_eta| < 2.4, r < 1 cm) WITH an own general track (has_trk == 1), region by track
|eta| (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4), pT bin by track pT. Intervals: 68% Clopper-Pearson.
Exclusive cause classes for each muon, in this order (first that applies):
  in_cone        an L1 tracker muon within dR < 0.02 of the own track at the origin
  own_out        an L1 tracker muon whose L1 track is this muon exists, but outside 0.02 (cone too tight)
  other_near     no own L1 tracker muon; some other L1 tracker muon within dR < 0.1
  no_l1trk       no L1 track for this muon (tp_nl1trk == 0)
  no_mu_hits     L1 track, but no own sim hit in any DT or CSC station (the muon does not reach the muon system)
  one_station    L1 track, own sim hits in exactly 1 DT/CSC station
  two_plus       L1 track, own sim hits in >= 2 DT/CSC stations
usage: analyze.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

PTB = ['2-3', '3-5', '5-10', '10-20', '>20']
REGS = ['barrel', 'overlap', 'endcap']
STN = ['MB1', 'MB2', 'MB3', 'MB4', 'ME1', 'ME2', 'ME3', 'ME4']
CLS = ['in_cone', 'own_out', 'other_near', 'no_l1trk', 'no_mu_hits', 'one_station', 'two_plus']


def cp(k, n, cl=0.68):
    if n == 0:
        return np.nan, np.nan
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def classify(m):
    nst = m.tp_nst_dt + m.tp_nst_csc
    c = np.select([m.in_cone == 1, m.n_l1tk_own > 0, m.n_l1tk_01 > 0, m.tp_nl1trk == 0, nst == 0, nst == 1],
                  CLS[:6], default='two_plus')
    return c


def main():
    out = sys.argv[1]
    M = pd.read_csv(f'{out}/per_muon.csv.gz')
    E = pd.read_csv(f'{out}/events.csv.gz')
    lines = []
    P = lambda s: (print(s), lines.append(s))
    P(f'per_muon rows {len(M)}, with own track {int(M.has_trk.sum())}; events {len(E)}')
    m = M[M.has_trk == 1].copy()
    m['cls'] = classify(m)
    m['nst_sim'] = m.tp_nst_dt + m.tp_nst_csc
    m['nst_seg_own'] = sum((m[f'seg_own_{s}'] > 0).astype(int) for s in STN)
    m['segMB1'] = (m.seg_own_MB1 > 0).astype(int); m['segMB2'] = (m.seg_own_MB2 > 0).astype(int)
    # cross-check with lowpt-cuts-v1 seeding_eff (2 <= trk_pt < 10, ptbin 2-5 / 5-10)
    b = m[(m.trk_pt >= 2) & (m.trk_pt < 10) & (np.abs(m.trk_eta) < 2.4)]
    b = b.assign(pb=np.where(b.trk_pt < 5, '2-5', '5-10'))
    rep = b.groupby(['sample', 'region', 'pb']).agg(muons=('in_cone', 'size'), in_cone=('in_cone', 'sum')).reset_index()
    rep.to_csv(f'{out}/repro_seeding_eff.csv', index=False)
    P('Reproduction of lowpt-cuts-v1 seeding_eff.csv (2-5, 5-10 GeV):\n' + rep.to_string(index=False))

    # main table
    cond = {
        'in_cone_0.02': m.in_cone == 1,
        'any_l1tk_0.1': m.n_l1tk_01 > 0,
        'any_l1tk_0.3': m.n_l1tk_03 > 0,
        'own_l1tk_anydR': m.n_l1tk_own > 0,
        'L1_track': m.tp_nl1trk > 0,
        'sim_any_station': m.nst_sim >= 1,
        'sim_MB1': m.has_sim_dt1 == 1,
        'sim_MB2': m.has_sim_dt2 == 1,
        'sim_2plus_st': m.nst_sim >= 2,
        'seg_own_MB1': m.segMB1 == 1,
        'seg_own_MB2': m.segMB2 == 1,
        'seg_own_2plus_st': m.nst_seg_own >= 2,
        'l1sb_found': m.dr_l1sb < 0.1,
        'l1sa_found': m.dr_l1sa < 0.1,
    }
    rows = []
    for (s, r, p), g in m.groupby(['sample', 'region', 'ptbin']):
        if p not in PTB or r not in REGS:
            continue
        n = len(g)
        row = {'sample': s, 'region': r, 'ptbin': p, 'muons': n}
        for c, v in cond.items():
            k = int(v[g.index].sum()); lo, hi = cp(k, n)
            row[c] = k; row[f'{c}_lo68'] = round(lo, 4); row[f'{c}_hi68'] = round(hi, 4)
        for c in CLS:
            row[f'cls_{c}'] = int((g.cls == c).sum())
        rows.append(row)
    T = pd.DataFrame(rows)
    T['ptbin'] = pd.Categorical(T.ptbin, PTB); T['region'] = pd.Categorical(T.region, REGS)
    T = T.sort_values(['sample', 'region', 'ptbin'])
    T.to_csv(f'{out}/table_main.csv', index=False)
    short = ['sample', 'region', 'ptbin', 'muons'] + list(cond)
    P('\nMain table (counts; muons with own track):\n' + T[short].to_string(index=False))
    P('\nExclusive cause classes:\n' + T[['sample', 'region', 'ptbin', 'muons'] + [f'cls_{c}' for c in CLS]].to_string(index=False))

    # within no-l1tk classes: reco segments and L1 SA
    sub = m[m.cls.isin(['no_mu_hits', 'one_station', 'two_plus'])]
    t2 = sub.groupby(['sample', 'region', 'ptbin', 'cls']).agg(
        n=('tp', 'size'), seg_own_any=('nst_seg_own', lambda x: int((x >= 1).sum())),
        seg_own_2plus=('nst_seg_own', lambda x: int((x >= 2).sum())), l1sb_found=('dr_l1sb', lambda x: int((x < 0.1).sum())),
        own_l1trk_pt_med=('tp_l1trk_pt', 'median')).reset_index()
    t2.to_csv(f'{out}/table_missing_detail.csv', index=False)
    P('\nMuons with L1 track but no L1 tracker muon: reco own segments and L1 SA:\n' + t2.to_string(index=False))

    # sim stations distribution, barrel
    t3 = m[m.region == 'barrel'].groupby(['sample', 'ptbin', 'nst_sim']).size().unstack(fill_value=0)
    t3.to_csv(f'{out}/table_barrel_nst_sim.csv')
    P('\nBarrel: own sim-hit stations (DT+CSC) per muon:\n' + t3.to_string())

    # own l1tk dR when it exists
    own = m[m.n_l1tk_own > 0]
    P('\nOwn L1 tracker muon dR to own track (muons that have one): quantiles by region\n' +
      own.groupby('region').dr_l1tk_own.describe(percentiles=[.5, .9, .99]).to_string())
    # 12-per-event cap
    P(f'\nEvents with n_l1tk == 12 (GMT cap): {int((E.n_l1tk >= 12).sum())} of {len(E)}; max n_l1tk {int(E.n_l1tk.max())}')
    P('n_l1tk per event by sample (mean, max): ' + E.groupby('sample').n_l1tk.agg(['mean', 'max']).to_string())
    capped = m[(m.cls != 'in_cone') & (m.n_l1tk_event >= 12)]
    P(f'Missed muons in events at the cap: {len(capped)}')
    # stations of own l1tk (in-cone muons) barrel low pT
    P('\nl1tk_nst of the own L1 tracker muon, barrel, by pT bin:\n' +
      own[own.region == 'barrel'].groupby(['ptbin', 'own_l1tk_nst']).size().unstack(fill_value=0).to_string())
    P('\nl1tk_nst of the own L1 tracker muon, by region (own track pT > 5):\n' +
      own[own.trk_pt > 5].groupby(['region', 'own_l1tk_nst']).size().unstack(fill_value=0).to_string())
    # in-cone fraction vs track |eta| (0.1 bins), muons that reach >= 2 DT/CSC stations (own sim hits), track pT > 5
    h = m[(m.trk_pt > 5) & (m.nst_sim >= 2)].copy()
    h['etabin'] = (np.floor(np.abs(h.trk_eta) / 0.1) * 0.1).round(1)
    te = h.groupby(['sample', 'etabin']).agg(muons=('in_cone', 'size'), in_cone=('in_cone', 'sum')).reset_index()
    te[['lo68', 'hi68']] = [cp(k, n) for k, n in zip(te.in_cone, te.muons)]
    te.to_csv(f'{out}/table_incone_vs_eta.csv', index=False, float_format='%.4f')
    P('\nIn-cone fraction vs |track eta| (pT > 5, >= 2 stations with own sim hits):\n' +
      te.pivot(index='etabin', columns='sample', values='in_cone').fillna(0).astype(int).astype(str).add('/').add(
          te.pivot(index='etabin', columns='sample', values='muons').fillna(0).astype(int).astype(str)).to_string())
    open(f'{out}/summary.txt', 'w').write('\n'.join(lines) + '\n')
    plots(m, T, out)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    cc = {'SingleMuPt10': '#1f77b4', 'SingleMuPt100': '#ff7f0e', 'SingleMuPt1000': '#2ca02c', 'ZMM': '#d62728',
          'WToMuNu': '#9467bd', 'BsToMuMu': '#8c564b'}
    for i, (s, g) in enumerate(te.groupby('sample')):
        f = g.in_cone / g.muons
        ax.errorbar(g.etabin + 0.05 + (i - 2.5) * 0.008, f, yerr=[f - g.lo68, g.hi68 - f], marker='o', ms=3, ls='-',
                    color=cc.get(s, 'k'), label=f'{s} ({int(g.muons.sum())} muons)', capsize=2)
    for x in (0.83, 1.24):
        ax.axvline(x, color='k', ls=':', lw=1)
    ax.set_xlabel('own track |eta| (bins of 0.1; region edges 0.83, 1.24 dotted)')
    ax.set_ylabel('fraction with an L1 tracker muon within dR<0.02 (68% CP)')
    ax.set_xlim(0, 2.4); ax.set_ylim(-0.02, 1.05); ax.grid(alpha=0.3); ax.legend(fontsize=7)
    ax.set_title('PU200 D128 pre5, prompt muons, own track pT > 5 GeV, own sim hits in >= 2 DT/CSC stations. NOT CHECKED', fontsize=8)
    fig.tight_layout(); fig.savefig(f'{out}/incone_vs_eta.png', dpi=110); plt.close(fig)


def plots(m, T, out):
    col = {'barrel': '#1f77b4', 'overlap': '#ff7f0e', 'endcap': '#2ca02c'}
    # 1. fractions vs pT bin, BsToMuMu and SingleMuPt10 merged? no: one figure per sample
    for s in sorted(T['sample'].unique()):
        Ts = T[T['sample'] == s]
        fig, axs = plt.subplots(1, 4, figsize=(18, 4.5), sharey=True)
        for ax, c, ttl in zip(axs, ['in_cone_0.02', 'L1_track', 'sim_2plus_st', 'seg_own_2plus_st'],
                              ['L1 tracker muon within dR<0.02', 'L1 track of the muon exists',
                               'own sim hits in >=2 DT/CSC stations', 'own reco segments in >=2 stations']):
            for r in REGS:
                g = Ts[Ts.region == r]
                if not len(g):
                    continue
                x = [PTB.index(p) for p in g.ptbin]
                f = g[c] / g.muons
                ax.errorbar(x, f, yerr=[f - g[f'{c}_lo68'], g[f'{c}_hi68'] - f], marker='o', color=col[r], label=r, capsize=3)
                for xi, k, n in zip(x, g[c], g.muons):
                    ax.annotate(f'{k}/{n}', (xi, k / n), textcoords='offset points', xytext=(4, -10 if r == 'endcap' else 4),
                                fontsize=6, color=col[r])
            ax.set_xticks(range(len(PTB))); ax.set_xticklabels(PTB); ax.set_xlabel('own track pT bin [GeV] (last bin: all above 20)')
            ax.set_title(ttl, fontsize=9); ax.set_ylim(-0.02, 1.05); ax.grid(alpha=0.3)
        axs[0].set_ylabel('fraction of prompt muons with own track (68% CP)'); axs[0].legend(fontsize=8)
        fig.suptitle(f'{s}, PU200 D128 pre5, prompt muons (r<1 cm, pT>2, |eta|<2.4) with own general track; region by track |eta| '
                     '(barrel<0.83<overlap<1.24<endcap<2.4). NOT CHECKED', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/fractions_{s}.png', dpi=110); plt.close(fig)
    # 2. dR to nearest L1 tracker muon, low pT, per region, with under/overflow bins
    edges = np.concatenate([[0], np.logspace(-4, 0, 25)])
    for s in ['BsToMuMu', 'SingleMuPt10']:
        g0 = m[(m['sample'] == s)]
        if not len(g0):
            continue
        fig, axs = plt.subplots(1, 2, figsize=(13, 4.5))
        for ax, var, ttl in zip(axs, ['dr_l1tk_any', 'dr_l1tk_own'], ['nearest L1 tracker muon (any)', 'own L1 tracker muon (L1 track truth = this muon)']):
            for r in REGS:
                g = g0[(g0.region == r) & (g0.trk_pt < 10)]
                v = g[var].values; n = len(v)
                fin = np.isfinite(v)
                under = int((v[fin] < 1e-4).sum()); over = int((v[fin] >= 1).sum()); none = int((~fin).sum())
                h, _ = np.histogram(np.clip(v[fin], 0, 0.999), bins=edges)
                # bin 0 [0,1e-4) is the underflow of the log axis; add overflow and 'none' as two extra bins
                xs = np.arange(len(h) + 2)
                ax.step(xs, np.concatenate([h, [over, none]]), where='mid', color=col[r],
                        label=f'{r} (n={n}; <1e-4: {under}, >=1: {over}, none in event: {none})')
            lab = ['<1e-4'] + [f'{x:.0e}' if i % 4 == 0 else '' for i, x in enumerate(edges[1:-1])] + ['>=1', 'none']
            ax.set_xticks(np.arange(len(lab))); ax.set_xticklabels(lab, rotation=60, fontsize=7)
            k02 = np.searchsorted(edges, 0.02) - 0.5
            ax.axvline(k02, color='k', ls='--', lw=1); ax.text(k02, ax.get_ylim()[1] * 0.9, ' dR=0.02', fontsize=7)
            ax.set_xlabel(f'dR(own track, {ttl.split(" (")[0]})\nlog bins; first bin <1e-4 (underflow), last two: >=1 (overflow), none in event', fontsize=8); ax.set_title(ttl, fontsize=9)
            ax.set_ylabel('prompt muons'); ax.legend(fontsize=7)
        fig.suptitle(f'{s}, prompt muons with own track 2-10 GeV, by track region. NOT CHECKED', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/dr_l1tk_{s}.png', dpi=110); plt.close(fig)
    # 3. exclusive causes, stacked counts per pT bin, barrel and overlap and endcap, BsToMuMu
    ccol = dict(zip(CLS, ['#2ca02c', '#17becf', '#bcbd22', '#7f7f7f', '#8c564b', '#ff7f0e', '#d62728']))
    ccol['no_l1trk'] = '#9467bd'
    for s in ['BsToMuMu', 'SingleMuPt10']:
        Ts = T[T['sample'] == s]
        fig, axs = plt.subplots(1, 3, figsize=(16, 4.5))
        for ax, r in zip(axs, REGS):
            g = Ts[Ts.region == r]
            x = np.array([PTB.index(p) for p in g.ptbin]); bot = np.zeros(len(g))
            for c in CLS:
                v = g[f'cls_{c}'].values
                ax.bar(x, v, bottom=bot, color=ccol[c], label=c); bot += v
            for xi, n in zip(x, g.muons):
                ax.text(xi, n, str(n), ha='center', va='bottom', fontsize=7)
            ax.set_xticks(range(len(PTB))); ax.set_xticklabels(PTB); ax.set_title(r); ax.set_xlabel('own track pT bin [GeV]')
        axs[0].set_ylabel('prompt muons with own track'); axs[2].legend(fontsize=7)
        fig.suptitle(f'{s}: exclusive cause classes (order: in cone 0.02; own L1 tracker muon outside cone; other L1 tracker '
                     'muon within 0.1; no L1 track; no own DT/CSC sim hit; 1 station; >=2 stations). NOT CHECKED', fontsize=8)
        fig.tight_layout(); fig.savefig(f'{out}/causes_{s}.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
