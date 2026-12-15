#!/usr/bin/env python3
"""Plots for the issues deck v6 (15 Dec 2026) from the checked l1-patch-test part 3 tables
(studies/io-seed/2026-12-15-l1-patch-test/tables-all/truth_muons_all.csv, checked by blind recompute 09:04).
Fraction of prompt BsToMuMu truth muons found by an L1 tracker muon (dR < 0.025) against truth pT, barrel and overlap,
released L1, fixed L1 (stub eta from z and k), fixed L1 + coord2 scale. Under/overflow bins shown. 68% Clopper-Pearson bars.
usage: make_plots.py <outdir>"""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]
t = pd.read_csv('/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/tables-all/truth_muons_all.csv')
t = t[(t['sample'] == 'BsToMuMu') & (t.prompt == 1)]
E = np.array([2, 3, 4, 5, 6, 8, 10, 15, 20.])
V = [('rel_found', 'released L1', '#7f7f7f', 'o'), ('fix_found', 'fixed L1, stub eta from z and slope', '#14213D', 's'), ('c1_found', 'fixed L1 + coord2 scale', '#C2410C', '^')]
def cp(k, n):
    lo = np.where(k > 0, beta.ppf(0.16, k, n - k + 1), 0.); hi = np.where(k < n, beta.ppf(0.84, k + 1, n - k), 1.)
    return lo, hi
fig, axs = plt.subplots(1, 2, figsize=(13, 5.6), sharey=True)
txt = []
for ax, (rg, lab) in zip(axs, [('barrel', 'barrel |eta| < 0.83'), ('overlap', 'overlap 0.83 < |eta| < 1.24')]):
    s = t[t.region == rg]
    idx = np.digitize(s.pt.values, E)  # 0 = under, len(E) = over
    x = np.arange(len(E) + 1)
    n = np.bincount(idx, minlength=len(E) + 1)
    for j, (c, name, col, mk) in enumerate(V):
        k = np.bincount(idx, weights=s[c].values, minlength=len(E) + 1)
        f = np.where(n > 0, k / np.maximum(n, 1), np.nan); lo, hi = cp(k, n)
        ax.errorbar(x + (j - 1) * 0.12, f, yerr=[f - lo, hi - f], fmt=mk, color=col, label=name, capsize=2, ms=7)
        txt.append(f'{rg} {c} k=' + ' '.join(str(int(a)) for a in k))
    txt.append(f'{rg} n=' + ' '.join(str(int(a)) for a in n))
    for xi, ni in zip(x, n): ax.text(xi, 1.03, str(int(ni)), ha='center', fontsize=11, color='#4A5568')
    ax.set_xticks(x); ax.set_xticklabels([f'<{E[0]:g}'] + [f'{a:g}-{b:g}' for a, b in zip(E[:-1], E[1:])] + [f'>={E[-1]:g}'], fontsize=11)
    ax.set_xlabel('truth muon pT [GeV], first bin under, last bin over', fontsize=12)
    ax.set_title(f'{lab}   (numbers = muons per bin)', fontsize=13); ax.set_ylim(0, 1.09); ax.grid(alpha=0.3)
axs[0].set_ylabel('fraction found by an L1 tracker muon', fontsize=12)
axs[0].legend(loc='center right', fontsize=12)
fig.suptitle('RelValBsToMuMu, PU200, D128, CMSSW_20_1_0_pre5, 5087 events. Prompt truth muons (r < 1 cm), found = L1 tracker muon within dR < 0.025', fontsize=11)
for a in axs: a.tick_params(labelsize=11)
fig.tight_layout(); fig.savefig(f'{out}/tkmu_eff_vs_pt_barrel_overlap.png', dpi=130)
open(f'{out}/plotted_numbers.txt', 'w').write('\n'.join(txt) + '\n')
print('\n'.join(txt))
