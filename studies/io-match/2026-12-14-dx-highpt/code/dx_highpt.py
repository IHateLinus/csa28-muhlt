#!/usr/bin/env python3
"""dx operating point from muons with track pT above 10 or 15 GeV, at maximum efficiency (14 Dec 2026).

A. Yagil 14 Dec 2026 about 11:5x PT: "we define the dx operating point for muons w pT>10 (or maybe 15)GeV. here we need max
eff. the lower pT we will do with tighter (additional) cut(s) against fakes".
Same ntuples and loader as ../2026-12-14-y-conditions. DT and CSC stations only (GE1/1, GE2/1 removed, GEM not counted).
Per station, flat |dx| cut = quantile Q of the muon track's best own |dx|, even events, 4 samples pooled, track pT > PTMIN.
Q = 0.995 and 1.0 (largest value) [choice: "max eff"]. dy cut as in v2: 99.5% of |dy| of the best own segment passing
the dx cut and measuring y, from the same pT > PTMIN muons. Test on odd events: muon efficiency (>= 2 DT/CSC stations)
in track-pT bins, and other tracks (trk_tp < 0, pT > 2) with >= 2 stations.
usage: dx_highpt.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../2026-12-14-y-conditions/code'))
import y_conditions as v1
NAME = {(1, 1): 'DT1', (1, 2): 'DT2', (1, 3): 'DT3', (1, 4): 'DT4', (2, 1): 'CSC1', (2, 2): 'CSC2', (2, 3): 'CSC3', (2, 4): 'CSC4'}
PTB = [2, 5, 8, 10, 15, 20, 30, 50, 80, 120, 1000]


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    S, M, O = zip(*[v1.load(*x.split('=', 1)) for x in sys.argv[2:]])
    s = pd.concat(S, ignore_index=True); m = pd.concat(M, ignore_index=True); o = pd.concat(O, ignore_index=True)
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    key = ['sample', 'ev', 'trk', 'det', 'st']
    own = s[(s.cls == 1) & s.own]
    best = own.loc[own.groupby(key).dx.idxmin()]
    P('Muon tracks (best own segment rows) with track pT in [9,11] by sample, even events (SingleMuPt10 sits at the 10 GeV edge):')
    P('  ' + ', '.join(f'{k} {((g.trk_pt>9)&(g.trk_pt<11)&(g.evt%2==0)).sum()}' for k, g in best.groupby('sample')))
    cuts, rows, effrows = [], [], []
    odd_m = m[m.evt % 2 == 1].copy(); odd_o = o[o.evt % 2 == 1]
    trk_odd = s[(s.cls == 0) & (s.evt % 2 == 1) & (s.trk_pt > 2)][['sample', 'ev', 'trk']].drop_duplicates()
    for ptmin in (10, 15):
        ev = best[(best.evt % 2 == 0) & (best.trk_pt > ptmin)]
        for q in (0.995, 1.0):
            C = {k: float(np.quantile(g.dx, q)) for k, g in ev.groupby(['det', 'st'])}
            N = {k: len(g) for k, g in ev.groupby(['det', 'st'])}
            pdx = s.dx < np.array([C[(d, t)] for d, t in zip(s.det, s.st)]) + (1e-6 if q == 1 else 0)
            e = own[(own.evt % 2 == 0) & (own.trk_pt > ptmin) & own.measy & pdx.loc[own.index]]
            bb = e.loc[e.groupby(key).dx.idxmin()]
            DY = {k: float(np.quantile(g.dy, 0.995)) for k, g in bb.groupby(['det', 'st'])}
            pdy = (~s.measy) | (s.dy < np.array([DY.get((d, t), np.inf) for d, t in zip(s.det, s.st)]))
            tag = f'pT>{ptmin} q={q:g}'
            for k in C:
                cuts.append({'tag': tag, 'station': NAME[k], 'muons_even': N[k], 'dx_cut': C[k], 'dy_cut': DY.get(k, np.nan)})
            P(f'\n{tag}: dx cuts ' + ', '.join(f'{NAME[k]} {C[k]:.2f}' for k in C) + ' cm')
            P(f'{"":{len(tag)}}  dy cuts ' + ', '.join(f'{NAME[k]} {DY[k]:.1f}' for k in DY) + ' cm (DT4 none)')
            P(f'{"":{len(tag)}}  even-event muons per station ' + ', '.join(f'{NAME[k]} {N[k]}' for k in N))
            for vn, sel in ((f'{tag} dx', pdx), (f'{tag} dx+dy', pdx & pdy)):
                nst = s[sel][key].drop_duplicates().groupby(['sample', 'ev', 'trk']).size().rename('nst').reset_index()
                mm = odd_m.merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
                tt = trk_odd.merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
                for smp in sorted(m['sample'].unique()):
                    a = mm[mm['sample'] == smp]
                    rows.append({'variant': vn, 'sample': smp, 'muons': len(a), 'mu_pass': int((a.nst >= 2).sum()),
                                 'muons_pt_gt': int((a.trk_pt > ptmin).sum()), 'mu_pass_pt_gt': int(((a.nst >= 2) & (a.trk_pt > ptmin)).sum()),
                                 'other_tracks': int(odd_o[odd_o['sample'] == smp].n.sum()),
                                 'oth_pass': int((tt[tt['sample'] == smp].nst >= 2).sum())})
                mm['bin'] = pd.cut(mm.trk_pt, PTB)
                for b, g in mm.groupby('bin', observed=False):
                    effrows.append({'variant': vn, 'pt_lo': b.left, 'pt_hi': b.right, 'muons': len(g), 'mu_pass': int((g.nst >= 2).sum())})
    pd.DataFrame(cuts).to_csv(f'{out}/cuts.csv', index=False, float_format='%.4g')
    R = pd.DataFrame(rows); R.to_csv(f'{out}/eff_other_odd.csv', index=False)
    E = pd.DataFrame(effrows); E.to_csv(f'{out}/eff_vs_pt_odd.csv', index=False)
    P('\nOdd events, >= 2 DT/CSC stations')
    P(R.to_string(index=False))
    rep.close()
    from scipy.stats import beta
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    for ax, suf in zip(axs, (' dx', ' dx+dy')):
        for i, vn in enumerate([v for v in E.variant.unique() if v.endswith(suf)]):
            g = E[E.variant == vn]; k, n = g.mu_pass.values, g.muons.values
            x = np.sqrt(g.pt_lo.values * np.minimum(g.pt_hi.values, 200)); ok = n > 0
            eff = np.where(ok, k / np.maximum(n, 1), np.nan)
            lo = np.where(ok & (k > 0), beta.ppf(0.16, k, n - k + 1), 0); hi = np.where(ok & (k < n), beta.ppf(0.84, k + 1, n - k), 1)
            ax.errorbar(x * (1 + 0.03 * i), eff, yerr=[eff - lo, hi - eff], fmt='o', ms=4, capsize=2, label=vn)
        ax.set_xscale('log'); ax.set_xlabel('track pT [GeV] (last bin 120-1000)'); ax.set_ylabel('muon efficiency, >= 2 DT/CSC stations')
        ax.set_ylim(0, 1.02); ax.axvline(10, c='grey', ls=':'); ax.axvline(15, c='grey', ls=':'); ax.legend(fontsize=7)
    fig.suptitle('Odd events, prompt muons with track pT > 2, 4 samples pooled, PU200 D128. Cuts from even-event muons above 10 or 15 GeV. '
                 'Error bars 68% Clopper-Pearson', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/eff_vs_pt.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
