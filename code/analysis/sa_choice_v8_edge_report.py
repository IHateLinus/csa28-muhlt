#!/usr/bin/env python3
"""muhlt sa-match v8-choice, item 2b (13 Dec 2026): edge protection of the duplicate removal, OFFLINE EMULATION on the
ntuples (A. Yagil 13 Dec 14:47 PT, "extend a bit the cut beyond the edge for dups?").

Lists (built in sa_choice_v8.py): B = byp (no dedup, probe-v9), C = dedup (probe-v10, CMSSW run), eswap_X (dedup, but KMTF SA
with |eta(SA)| > X kept and its OMTF partner removed), ekeep_X (KMTF SA with |eta(SA)| > X kept, OMTF partner kept).
Per X, sample, truth region and rule (R1, R2): truth muons lost vs B, gained vs B, duplicates left (truth muons with SA
from two track finders), and unmatched SA per event (all SA of the list, by SA |eta| region and in total).
Selection as sa_choice_v8_report.py. usage: sa_choice_v8_edge_report.py <data dir> <out dir>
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
REG = [('barrel', 0.0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4)]
XS = [0.5, 0.6, 0.65, 0.7, 0.75, 0.8]
FOOT = ('OFFLINE EMULATION on the probe-v9/v10 ntuples, not a CMSSW run. CMSSW_20_1_0_pre5, PU200, D128. Prompt truth muons (r < 1 cm), '
        'pT > 2 GeV, |eta| < 2.4, with a truth-matched HLT general track.\nWindows |dphi| < 0.08, |deta| < 0.5 bmtf, 0.1 omtf, emtf at MB1 '
        '(bmtf), ME2 (omtf, emtf); tracks pT > 2. Not checked independently.')


def garwood(k, cl=0.68):
    a = (1 - cl) / 2
    return (stats.chi2.ppf(a, 2 * k) / 2 if k > 0 else 0.0), stats.chi2.ppf(1 - a, 2 * k + 2) / 2


def main(dd, od):
    M = pd.concat([pd.read_csv(os.path.join(dd, s, 'muons.csv')) for s in SAMPLES], ignore_index=True)
    S = pd.concat([pd.read_csv(os.path.join(dd, s, 'sas.csv')) for s in SAMPLES], ignore_index=True)
    E = pd.concat([pd.read_csv(os.path.join(dd, s, 'events.csv')) for s in SAMPLES], ignore_index=True)
    P = pd.concat([pd.read_csv(os.path.join(dd, s, 'pairs.csv')) for s in SAMPLES], ignore_index=True)
    nev = E.groupby('sample').size().to_dict()
    M = M[M.surf == 'me2only']; S = S[S.surf == 'me2only']
    a = M.tp_eta.abs()
    M = M.assign(region=np.select([a < 0.83, a < 1.24, a < 2.4], ['barrel', 'overlap', 'endcap'], ''))
    D = M[(M.prompt == 1) & (M.tp_pt > 2) & (M.has_trk == 1) & (M.region != '')]
    sa_a = S.eta.abs()
    S = S.assign(region=np.where(sa_a < 0.83, 'barrel', np.where(sa_a < 1.24, 'overlap', 'endcap')))
    out = []
    # removed KMTF SA eta
    out.append('KMTF SA removed by the dedup (probe-v9 l1sb minus probe-v10 l1sb, prompt): |eta(SA)| quantiles 0/10/50/90/100% and count above each X')
    for s in SAMPLES:
        e = P[P['sample'] == s].kmtf_eta.abs()
        out.append(f'  {SNAME[s]}: n {len(e)}, ' + ' '.join(f'{v:.3f}' for v in e.quantile([0, .1, .5, .9, 1])) + '; above X: '
                   + ', '.join(f'{x} {int((e > x).sum())}' for x in XS))
    lists = ['byp'] + [f'eswap_{x:.2f}' for x in XS] + [f'ekeep_{x:.2f}' for x in XS] + ['dedup']
    # consistency: SA counts
    nb = S[S.list == 'byp'].groupby('sample').size(); nc = S[S.list == 'dedup'].groupby('sample').size()
    for x in XS:
        nk = S[S.list == f'ekeep_{x:.2f}'].groupby('sample').size()
        nrem = P.assign(k=P.kmtf_eta.abs() > x).groupby('sample').k.sum()
        ok = all(nk[s] == nc[s] + nrem[s] for s in SAMPLES)
        out.append(f'check X={x}: SA in ekeep = SA in dedup + removed KMTF with |eta| > X for every sample: {ok}')
    rows, lostrows = [], []
    for s in SAMPLES:
        A = D[(D['sample'] == s) & (D.list == 'byp')].set_index(['ievt', 'tp'])
        for ln in lists:
            B = D[(D['sample'] == s) & (D.list == ln)].set_index(['ievt', 'tp']).loc[A.index]
            for rg in ('barrel', 'overlap', 'endcap', 'all'):
                m = (A.region == rg) if rg != 'all' else (A.region != '')
                for r in ('r1', 'r2'):
                    fA, fB = A[f'{r}_found'] == 1, B[f'{r}_found'] == 1
                    d = dict(sample=SNAME[s], list=ln, region=rg, rule=r, N=int(m.sum()), found=int((fB & m).sum()),
                             lost=int((fA & ~fB & m).sum()), gained=int((~fA & fB & m).sum()),
                             dup_left=int(((B[f'{r}_ntf'] >= 2) & m).sum()))
                    Ss = S[(S['sample'] == s) & (S.list == ln)]
                    if rg != 'all':
                        Ss = Ss[Ss.region == rg]
                    u = int((Ss[f'{r}_matched'] == 0).sum()); lo, hi = garwood(u)
                    d.update(n_sa=len(Ss), unmatched=u, unm_per_ev=u / nev[s], unm_lo68=lo / nev[s], unm_hi68=hi / nev[s])
                    rows.append(d)
                    if rg == 'all':
                        for idx in A.index[(fA & ~fB & m) | (~fA & fB & m)]:
                            aa, bb = A.loc[idx], B.loc[idx]
                            lostrows.append(dict(list=ln, rule=r, change='lost' if aa[f'{r}_found'] == 1 else 'gained', sample=SNAME[s],
                                                 region=aa.region, run=aa.run, lumi=aa.lumi, evt=aa.evt, tp_pt=aa.tp_pt, tp_eta=aa.tp_eta,
                                                 tp_phi=aa.tp_phi, B_r1_tf=aa.r1_tf, B_r1_sa_eta=aa.r1_sa_eta, list_r1_tf=bb.r1_tf,
                                                 list_r1_sa_eta=bb.r1_sa_eta, B_r2_fams=aa.r2_fams, list_r2_fams=bb.r2_fams))
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(od, 'item2b_edge_scan.csv'), index=False, float_format='%.4f')
    L = pd.DataFrame(lostrows)
    L.to_csv(os.path.join(od, 'item2b_edge_lost_gained_muons.csv'), index=False, float_format='%.4f')
    # plots: one per variant
    xl = ['B\nno dedup'] + [f'{x:g}' for x in XS] + ['C\ndedup']
    xp = np.arange(len(xl))
    for var, fname, ttl in (('eswap', 'item2b_edge_scan_swap.png', 'eswap: KMTF SA with |eta(SA)| > X kept, its OMTF partner removed'),
                            ('ekeep', 'item2b_edge_scan_keep.png', 'ekeep: KMTF SA with |eta(SA)| > X kept, OMTF partner kept')):
        seq = ['byp'] + [f'{var}_{x:.2f}' for x in XS] + ['dedup']
        fig, axs = plt.subplots(2, 3, figsize=(17, 9.5))
        for ir, r in enumerate(('r1', 'r2')):
            for ic, (col, ylab) in enumerate((('lost', 'truth muons lost vs B (all regions)'),
                                              ('dup_left', 'duplicates left (truth muons with SA\nfrom two track finders, all regions)'),
                                              ('unm_per_ev', 'unmatched SA per event (all SA, 68% Garwood)'))):
                ax = axs[ir, ic]
                for s in SAMPLES:
                    t = T[(T['sample'] == SNAME[s]) & (T.region == 'all') & (T.rule == r)].set_index('list').loc[seq]
                    y = t[col].values.astype(float)
                    if col == 'unm_per_ev':
                        ax.errorbar(xp, y, yerr=[y - t.unm_lo68.values, t.unm_hi68.values - y], color=SCOL[s], marker='o', ms=6, lw=1.5, capsize=2,
                                    label=f'{SNAME[s]} ({nev[s]} ev)')
                    else:
                        ax.plot(xp, y, color=SCOL[s], marker='o', ms=6, lw=1.5, label=f'{SNAME[s]} ({nev[s]} ev)')
                        for xi, yy in enumerate(y):
                            if col == 'lost' and yy > 0:
                                ax.annotate(f'{int(yy)}', (xp[xi], yy), xytext=(3, 3), textcoords='offset points', fontsize=7, color='#333333')
                ax.axvspan(-0.4, 0.4, color='#eeeeee', zorder=0); ax.axvspan(len(xl) - 1.4, len(xl) - 0.6, color='#eeeeee', zorder=0)
                ax.set_xticks(xp); ax.set_xticklabels(xl, fontsize=8); ax.set_xlabel('X = |eta(SA)| above which KMTF SA are kept (not to scale)', fontsize=8)
                ax.set_ylim(bottom=0); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
                ax.set_ylabel(ylab, fontsize=8)
                ax.set_title(('R1: SA with dR < 0.1 to truth at its station' if r == 'r1' else 'R2: true track inside the windows of any SA')
                             + ('\nunmatched = no truth muon within dR 0.1' if (col == 'unm_per_ev' and r == 'r1') else
                                '\nunmatched = no true track inside its windows' if col == 'unm_per_ev' else ''), fontsize=9)
        axs[0, 0].legend(fontsize=7)
        fig.suptitle(f'Item 2b. Edge protection of the duplicate removal. {ttl}.\nReference points (grey): B = bypass, no dedup (probe-v9); '
                     'C = bypass + dedup 0.001 rad (probe-v10, CMSSW run). Lost = found by B, not by the list.\n' + FOOT, fontsize=9)
        fig.tight_layout(rect=(0, 0, 1, 0.9))
        fig.savefig(os.path.join(od, fname), dpi=110)
        plt.close(fig)
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 5000)
    out += ['', '== totals over regions (region all)', T[T.region == 'all'].to_string(index=False, float_format='%.3f'),
            '', '== per region', T[T.region != 'all'].to_string(index=False, float_format='%.3f'),
            '', '== every truth muon lost or gained vs B, per list (region all)', L.to_string(index=False, float_format='%.3f')]
    open(os.path.join(od, 'item2b_edge_tables.txt'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
