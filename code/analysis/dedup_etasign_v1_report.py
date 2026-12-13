#!/usr/bin/env python3
"""muhlt sa-loss v4-dedup-etasign (13 Dec 2026): report for dedup_etasign_v1.py. OFFLINE EMULATION, not a CMSSW run.

1. Pair table: every pair (removed KMTF SA + OMTF partner) with eta K, eta O, sign agreement, |deta|, the nearest
   denominator truth muon, which member is within dR 0.1 of it (R1-matched) and which holds its true track inside its
   windows. Categories: lost (pair of a muon lost by C under R1 with ME2-only, the 9 muons of v8), duplicate (both
   members within dR 0.1 of the same truth muon), other_k_only, other_o_only, other_neither, no_partner.
2. Choice of T for rules c and d on even event numbers (written first in RULES-written-first.md, 15:10 PT).
3. Per list, sample, region, rule (R1, R2), surface and event set (all, even, odd): found k/N with 68% Clopper-Pearson,
   lost and gained vs B and vs C (paired, same muons), duplicates left, unmatched SA per event (68% Garwood).
4. Every muon lost or gained vs B or vs C, by list.
5. Key plot.
usage: dedup_etasign_v1_report.py <data dir> <out dir>
"""
import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SAMPLES = ['singlemupt10', 'singlemupt100', 'zmm', 'ttbar', 'bstomumu']
SNAME = {'singlemupt10': 'SingleMuPt10', 'singlemupt100': 'SingleMuPt100', 'zmm': 'ZMM', 'ttbar': 'TTbar', 'bstomumu': 'BsToMuMu'}
SCOL = {'singlemupt10': '#257de0', 'singlemupt100': '#f47230', 'zmm': '#00b894', 'ttbar': '#6a4ce2', 'bstomumu': '#ec4647'}
SMARK = {'singlemupt10': 'o', 'singlemupt100': 's', 'zmm': '^', 'ttbar': 'D', 'bstomumu': 'v'}
TS = [round(0.05 * k, 2) for k in range(1, 13)]
REGS = ('barrel', 'overlap', 'endcap', 'all')


def cp(k, n, cl=0.68):
    a = (1 - cl) / 2
    lo = stats.beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi


def garwood(k, cl=0.68):
    a = (1 - cl) / 2
    return (stats.chi2.ppf(a, 2 * k) / 2 if k > 0 else 0.0), stats.chi2.ppf(1 - a, 2 * k + 2) / 2


def region(a):
    return np.select([a < 0.83, a < 1.24, a < 2.4], ['barrel', 'overlap', 'endcap'], '')


def main(dd, od):
    M = pd.concat([pd.read_csv(os.path.join(dd, s, 'muons.csv')) for s in SAMPLES], ignore_index=True)
    S = pd.concat([pd.read_csv(os.path.join(dd, s, 'sas.csv')) for s in SAMPLES], ignore_index=True)
    E = pd.concat([pd.read_csv(os.path.join(dd, s, 'events.csv')) for s in SAMPLES], ignore_index=True)
    P = pd.concat([pd.read_csv(os.path.join(dd, s, 'pairs.csv')) for s in SAMPLES if os.path.getsize(os.path.join(dd, s, 'pairs.csv')) > 0],
                  ignore_index=True)
    M = M.assign(region=region(M.tp_eta.abs()))
    D = M[(M.prompt == 1) & (M.tp_pt > 2) & (M.has_trk == 1) & (M.region != '')].copy()
    S = S.assign(region=np.where(S.eta.abs() < 0.83, 'barrel', np.where(S.eta.abs() < 1.24, 'overlap', 'endcap')))
    par = E.set_index(['sample', 'ievt']).parity
    S['parity'] = par.loc[list(zip(S['sample'], S.ievt))].values
    nev = {(s, ev): int(((E['sample'] == s) & ((E.parity == (0 if ev == 'even' else 1)) | (ev == 'all'))).sum())
           for s in SAMPLES for ev in ('all', 'even', 'odd')}
    out = []
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 5000); pd.set_option('display.max_columns', 60)

    # ---------- 1. pairs
    def lost_set(rule, sf, ln='dedup'):
        A = D[(D.list == 'byp') & (D.surf == sf)].set_index(['sample', 'ievt', 'tp'])
        B = D[(D.list == ln) & (D.surf == sf)].set_index(['sample', 'ievt', 'tp']).loc[A.index]
        return A[(A[f'{rule}_found'] == 1) & (B[f'{rule}_found'] == 0)]
    L9 = lost_set('r1', 'me2only')
    out.append(f'== muons lost by C vs B, R1, ME2-only: {len(L9)} (the muons of the question)')
    lostkey = {(s, ie, int(r.r1_sa)): (s, ie, tp) for (s, ie, tp), r in L9.iterrows()}
    P['pair_of_lost'] = [lostkey.get((s, ie, k), (None, None, None))[2] if (s, ie, k) in lostkey else -1
                         for s, ie, k in zip(P['sample'], P.ievt, P.k_idx)]
    for rule in ('r1', 'r2'):
        for sf in ('me2only', 'fallback'):
            Ls = lost_set(rule, sf)
            ks = set((s, ie, tp) for (s, ie, tp) in Ls.index)
            P[f'mu_lost_{rule}_{sf}'] = [int((s, ie, tp) in ks) for s, ie, tp in zip(P['sample'], P.ievt, P.mu_tp)]
    kin, oin = P.k_dr < 0.1, P.o_dr < 0.1
    P['category'] = np.select([P.o_idx < 0, P.pair_of_lost >= 0, kin & oin, kin & ~oin, ~kin & oin],
                              ['no_partner', 'lost', 'duplicate', 'other_k_only', 'other_o_only'], 'other_neither')
    P['sample'] = P['sample'].map(SNAME)
    P.to_csv(os.path.join(od, 'pairs_table.csv'), index=False, float_format='%.4f')
    out.append(f'== pairs (removed KMTF SA + OMTF partner nearest in |dphi|): {len(P)}; partner shared by two KMTF SA: {int(P.o_shared.sum())}; '
               f'partner |dphi| > 0.1: {int((P.dphi_pair > 0.1).sum())}')
    g = P.groupby('category')
    summ = pd.DataFrame({'n': g.size(), 'same_sign': g.same_sign.sum(),
                         'absdeta_q10': g.abs_deta.quantile(.1), 'absdeta_med': g.abs_deta.median(), 'absdeta_q90': g.abs_deta.quantile(.9),
                         'absdeta_min': g.abs_deta.min(), 'absdeta_max': g.abs_deta.max(),
                         'k_trk_in_fb': (P.k_trk_in_fallback == 1).groupby(P.category).sum(),
                         'o_trk_in_fb': (P.o_trk_in_fallback == 1).groupby(P.category).sum(),
                         'k_trk_in_me2': (P.k_trk_in_me2only == 1).groupby(P.category).sum(),
                         'o_trk_in_me2': (P.o_trk_in_me2only == 1).groupby(P.category).sum()})
    summ.to_csv(os.path.join(od, 'pairs_summary.csv'), float_format='%.4f')
    out += ['== pair categories (abs_deta = |eta K - eta O|; trk_in = the true track of the pair muon inside that member windows)',
            summ.to_string(float_format='%.3f'),
            '== same sign by category and sample', P.pivot_table(index='category', columns='sample', values='same_sign', aggfunc=['sum', 'size']).to_string()]
    cols = ['category', 'sample', 'run', 'lumi', 'evt', 'parity', 'mu_pt', 'mu_eta', 'k_eta', 'o_eta', 'same_sign', 'abs_deta', 'k_pt', 'o_pt',
            'k_qual', 'o_qual', 'dphi_pair', 'k_dr', 'o_dr', 'k_trk_in_me2only', 'o_trk_in_me2only', 'k_trk_in_fallback', 'o_trk_in_fallback',
            'mu_lost_r1_fallback', 'mu_lost_r2_me2only', 'mu_lost_r2_fallback']
    out += ['== lost pairs', P[P.category == 'lost'][cols].to_string(index=False, float_format='%.3f'),
            '== duplicate pairs', P[P.category == 'duplicate'][cols].to_string(index=False, float_format='%.3f'),
            '== other pairs', P[~P.category.isin(['lost', 'duplicate'])].sort_values('category')[cols].to_string(index=False, float_format='%.3f')]

    # ---------- 3. tables
    lists = ['byp', 'dedup', 'ra', 'rb'] + [f'rc_{t:.2f}' for t in TS] + [f'rd_{t:.2f}' for t in TS]
    rows, chg = [], []
    for sf in ('me2only', 'fallback'):
        for s in SAMPLES:
            A = D[(D['sample'] == s) & (D.list == 'byp') & (D.surf == sf)].set_index(['ievt', 'tp'])
            C = D[(D['sample'] == s) & (D.list == 'dedup') & (D.surf == sf)].set_index(['ievt', 'tp']).loc[A.index]
            for ln in lists:
                X = D[(D['sample'] == s) & (D.list == ln) & (D.surf == sf)].set_index(['ievt', 'tp']).loc[A.index]
                Ss = S[(S['sample'] == s) & (S.list == ln) & (S.surf == sf)]
                for ev in ('all', 'even', 'odd'):
                    me = (A.parity >= 0) if ev == 'all' else (A.parity == (0 if ev == 'even' else 1))
                    Se = Ss if ev == 'all' else Ss[Ss.parity == (0 if ev == 'even' else 1)]
                    for rg in REGS:
                        m = me & ((A.region == rg) if rg != 'all' else (A.region != ''))
                        Sr = Se if rg == 'all' else Se[Se.region == rg]
                        for r in ('r1', 'r2'):
                            fA, fC, fX = A[f'{r}_found'] == 1, C[f'{r}_found'] == 1, X[f'{r}_found'] == 1
                            n, k = int(m.sum()), int((fX & m).sum())
                            lo, hi = cp(k, n) if n else (np.nan, np.nan)
                            u = int((Sr[f'{r}_matched'] == 0).sum()); ulo, uhi = garwood(u); ne = nev[(s, ev)]
                            rows.append(dict(surf=sf, events=ev, sample=SNAME[s], list=ln, region=rg, rule=r, N=n, found=k,
                                             frac=k / n if n else np.nan, cp68_lo=lo, cp68_hi=hi,
                                             lost_vs_B=int((fA & ~fX & m).sum()), gained_vs_B=int((~fA & fX & m).sum()),
                                             lost_vs_C=int((fC & ~fX & m).sum()), gained_vs_C=int((~fC & fX & m).sum()),
                                             dup_left=int(((X[f'{r}_ntf'] >= 2) & m).sum()), n_sa=len(Sr), unmatched_sa=u,
                                             n_events=ne, unm_per_ev=u / ne, unm_lo68=ulo / ne, unm_hi68=uhi / ne))
                            if ev == 'all' and rg == 'all' and ln != 'byp':
                                for ref, fR in (('B', fA), ('C', fC)):
                                    if ref == 'C' and ln == 'dedup':
                                        continue
                                    for idx in A.index[(fR & ~fX) | (~fR & fX)]:
                                        aa, xx = A.loc[idx], X.loc[idx]
                                        chg.append(dict(surf=sf, list=ln, rule=r, vs=ref, change='lost' if fR.loc[idx] else 'gained',
                                                        sample=SNAME[s], region=aa.region, run=aa.run, lumi=aa.lumi, evt=aa.evt, parity=aa.parity,
                                                        tp_pt=aa.tp_pt, tp_eta=aa.tp_eta, tp_phi=aa.tp_phi,
                                                        B_r1_tf=aa.r1_tf, B_r1_sa_eta=aa.r1_sa_eta, list_r1_tf=xx.r1_tf, list_r1_sa_eta=xx.r1_sa_eta))
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(od, 'rules_table.csv'), index=False, float_format='%.4f')
    CH = pd.DataFrame(chg)
    CH.to_csv(os.path.join(od, 'rules_lost_gained_muons.csv'), index=False, float_format='%.4f')

    # ---------- 2. threshold choice on even events
    sel = (T.surf == 'fallback') & (T.region == 'all') & (T.rule == 'r1')
    scan = []
    for v in ('rc', 'rd'):
        for t in TS:
            for ev in ('even', 'odd'):
                x = T[sel & (T.events == ev) & (T.list == f'{v}_{t:.2f}')]
                scan.append(dict(rule=v, T=t, events=ev, lost_vs_B=int(x.lost_vs_B.sum()), dup_left=int(x.dup_left.sum()),
                                 gained_vs_C=int(x.gained_vs_C.sum()), lost_vs_C=int(x.lost_vs_C.sum()),
                                 fom=int(x.lost_vs_B.sum() + x.dup_left.sum())))
    for ln in ('byp', 'dedup', 'ra', 'rb'):
        for ev in ('even', 'odd'):
            x = T[sel & (T.events == ev) & (T.list == ln)]
            scan.append(dict(rule=ln, T=np.nan, events=ev, lost_vs_B=int(x.lost_vs_B.sum()), dup_left=int(x.dup_left.sum()),
                             gained_vs_C=int(x.gained_vs_C.sum()), lost_vs_C=int(x.lost_vs_C.sum()), fom=int(x.lost_vs_B.sum() + x.dup_left.sum())))
    SC = pd.DataFrame(scan)
    SC.to_csv(os.path.join(od, 'threshold_scan.csv'), index=False)
    best, tied = {}, {}
    for v in ('rc', 'rd'):
        x = SC[(SC.rule == v) & (SC.events == 'even')]
        mn = x.fom.min()
        best[v] = float(x.loc[x.fom == mn, "T"].max())
        tied[v] = ', '.join(f'{t:.2f}' for t in x.loc[x.fom == mn, 'T'])
    out += ['', '== threshold scan, fallback surface, R1, all samples, all regions; fom = lost vs B + duplicates left; T chosen on even events',
            SC.to_string(index=False), f'chosen T (even events, smallest fom, tie -> larger T): rc {best["rc"]:.2f}, rd {best["rd"]:.2f}']
    open(os.path.join(od, 'chosen_T.txt'), 'w').write(f'rc {best["rc"]:.2f}\nrd {best["rd"]:.2f}\n')

    key = ['byp', 'dedup', 'ra', 'rb', f'rc_{best["rc"]:.2f}', f'rd_{best["rd"]:.2f}']
    lab = {'byp': 'B no dedup', 'dedup': 'C dedup', 'ra': 'a: same sign -> keep K, drop O', 'rb': 'b: same sign -> keep both',
           f'rc_{best["rc"]:.2f}': f'c: same sign, |deta| > {best["rc"]:.2f} -> keep both',
           f'rd_{best["rd"]:.2f}': f'd: same sign, |deta| > {best["rd"]:.2f} -> keep K, drop O'}
    K = T[T.list.isin(key)]
    for sf in ('fallback', 'me2only'):
        for ev in ('all', 'odd'):
            for r in ('r1', 'r2'):
                x = K[(K.surf == sf) & (K.events == ev) & (K.rule == r) & (K.region == 'all')]
                pv = x.pivot_table(index='list', columns='sample', values=['lost_vs_B', 'gained_vs_C', 'lost_vs_C', 'dup_left', 'unm_per_ev']).loc[key]
                out += ['', f'== key lists, surface {sf}, events {ev}, rule {r}, all regions', pv.to_string(float_format='%.3f')]
    out += ['', '== key lists, per region, all events', K[(K.events == 'all') & (K.region != 'all')].to_string(index=False, float_format='%.3f')]
    CK = CH[CH.list.isin(key)]
    out += ['', '== every muon lost or gained vs B or vs C, key lists, all events', CK.to_string(index=False, float_format='%.3f')]

    # ---------- 5. plot: key lists, fallback surface, all events
    xl = ['B\nno dedup', 'C\ndedup', 'a\nsame sign:\nkeep K', 'b\nsame sign:\nkeep both',
          f'c\nsame sign,\n|deta|>{best["rc"]:.2f}:\nkeep both', f'd\nsame sign,\n|deta|>{best["rd"]:.2f}:\nkeep K']
    xp = np.arange(len(key))
    fig, axs = plt.subplots(2, 3, figsize=(17, 10))
    ymax = {}
    for ir, r in enumerate(('r1', 'r2')):
        for ic, (col, ylab) in enumerate((('gained_vs_C', 'truth muons found by the list, not by C'),
                                          ('lost_vs_C', 'truth muons found by C, not by the list'),
                                          ('dup_left', 'duplicates left\n(truth muons with SA from two track finders)'))):
            ax = axs[ir, ic]
            x = T[(T.surf == 'fallback') & (T.events == 'all') & (T.rule == r) & (T.region == 'all') & T.list.isin(key)]
            tot = x.groupby('list')[col].sum().loc[key].values
            xx = T[(T.surf == 'fallback') & (T.events == 'all') & (T.region == 'all') & T.list.isin(key)]
            ax.set_ylim(0, 1.15 * max(1, xx.groupby(['rule', 'list'])[col].sum().max()))
            ax.bar(xp, tot, width=0.6, color='#d9d9d9', edgecolor='none', label='all five samples', zorder=1)
            for k_, v in zip(xp, tot):
                ax.annotate(f'{int(v)}', (k_, v), xytext=(0, 3), textcoords='offset points', ha='center', fontsize=9, color='#222222')
            for j, s in enumerate(SAMPLES):
                y = x[x['sample'] == SNAME[s]].set_index('list')[col].loc[key].values
                ax.plot(xp + (j - 2) * 0.09, y, ls='none', marker=SMARK[s], ms=6, color=SCOL[s], mec='white', mew=0.8,
                        label=f'{SNAME[s]} ({nev[(s, "all")]} ev)', zorder=3)
            ax.axvspan(-0.45, 1.45, color='#f3f3f3', zorder=0)
            ax.set_xticks(xp); ax.set_xticklabels(xl, fontsize=8)
            ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
            ax.set_ylabel(ylab, fontsize=9)
            ax.set_title(('R1: nearest SA with dR < 0.1 to truth at its station holds the true track' if r == 'r1'
                          else 'R2: true track inside the windows of any SA'), fontsize=9)
    h, l_ = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l_, loc='upper center', bbox_to_anchor=(0.5, 0.905), ncol=6, fontsize=8, frameon=False)
    fig.suptitle('Dedup pair choice by the sign of eta(KMTF SA) against eta(OMTF partner). OFFLINE EMULATION, not a CMSSW run.\n'
                 'B = l1sb bypass (probe-v9), C = bypass + dedup 0.001 rad (probe-v10), shaded. Rules a-d act only on the KMTF SA the dedup removes '
                 'and their OMTF partner (nearest in |dphi|). T of c and d chosen on even event numbers.\n'
                 'CMSSW_20_1_0_pre5, PU200, D128. All events, all regions. Prompt truth muons (r < 1 cm), pT > 2 GeV, |eta| < 2.4, with a truth-matched HLT '
                 'general track. Windows |dphi| < 0.08, |deta| < 0.5 bmtf, 0.1 omtf, emtf;\nsurface MB1 (bmtf), ME2 (emtf), ME2 with MB1 fallback (omtf); '
                 'tracks pT > 2. Bars = sum of the five samples, markers = per sample. Not checked independently.\n'
                 f'c and d: T scanned 0.05-0.60, chosen on even events by the smallest (lost vs B + duplicates left), R1, ties to the larger T. '
                 f'T with the smallest value: c {tied["rc"]}, d {tied["rd"]}.', fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.87))
    fig.savefig(os.path.join(od, 'dedup_etasign_key.png'), dpi=110)
    plt.close(fig)
    open(os.path.join(od, 'tables.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out[:60]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
