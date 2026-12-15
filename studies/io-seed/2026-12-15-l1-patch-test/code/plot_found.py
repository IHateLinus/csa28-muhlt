#!/usr/bin/env python3
"""l1-patch-test: redraw the found-muon plots from the saved tables (no grey, every series in its own colour,
denominator n in the bin labels, under/overflow counts in each series' colour). NOT CHECKED.
usage: plot_found.py   (run in the study folder)"""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

V = ['rel', 'fix', 'c1', 'c2', 'c3', 'c4']
NAME = {'rel': 'released L1', 'fix': 'fixed L1', 'c1': 'fixed L1 + coord2 scale', 'c2': 'fixed L1 + ties keep first',
        'c3': 'fixed L1 + k unwrap', 'c4': 'fixed L1 + all three'}
COL = {'rel': '#ff7f0e', 'fix': '#000000', 'c1': '#1f77b4', 'c2': '#d62728', 'c3': '#2ca02c', 'c4': '#9467bd'}


def draw(t, edges, title, fname):
    lo_e, hi_e = edges[0], edges[-1]
    xs = np.arange(len(edges) + 1)

    def h3(p):
        p = np.asarray(p)
        uf, of = int((p < lo_e).sum()), int((p >= hi_e).sum())
        return np.concatenate([[uf], np.histogram(p[(p >= lo_e) & (p < hi_e)], edges)[0], [of]]), uf, of

    na, ufa, ofa = h3(t.pt.values)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    bw = 0.9 / len(V)
    ymax = 1
    for i, v in enumerate(V):
        y, uf, of = h3(t[t[f'{v}_found'] == 1].pt.values)
        ymax = max(ymax, y.max())
        ax.bar(xs - 0.45 + bw * (i + 0.5), y, width=bw, color=COL[v], label=f'{NAME[v]}  ({int(y.sum())}/{len(t)}, under {uf}, over {of})')
        ax.text(0.01, 0.97 - 0.045 * i, f'under {uf}', transform=ax.transAxes, color=COL[v], fontsize=8, va='top')
        ax.text(0.99, 0.97 - 0.045 * i, f'over {of}', transform=ax.transAxes, color=COL[v], fontsize=8, va='top', ha='right')
    labels = [f'<{lo_e:g}'] + [f'{a:g}-{b:g}' for a, b in zip(edges[:-1], edges[1:])] + [f'>={hi_e:g}']
    ax.set_xticks(xs)
    ax.set_xticklabels([f'{l}\nn={int(n)}' for l, n in zip(labels, na)], fontsize=8)
    ax.set_ylim(0, ymax * 1.9)
    ax.set_xlabel(f'truth muon pT [GeV]  (first bin underflow, last bin overflow; n = all such truth muons in the bin, total {len(t)}, under {ufa}, over {ofa})', fontsize=9)
    ax.set_ylabel('found prompt truth muons')
    ax.set_title(title, fontsize=9)
    ax.legend(fontsize=8, loc='upper center')
    fig.tight_layout()
    fig.savefig(fname + '.png', dpi=130)
    fig.savefig(fname + '.pdf')
    plt.close(fig)


t1 = pd.read_csv('tables/truth_muons_all.csv')
t1 = t1[(t1['sample'] == 'BsToMuMu') & (t1.prompt == 1) & (t1.eta.abs() < 0.83)]
draw(t1, np.arange(2, 10.01, 1.0),
     f'Found BsToMuMu prompt barrel muons (|eta|<0.83, r_prod<1 cm, L1 tk muon dR<0.025), 20 chosen events\n'
     f'all such muons n={len(t1)} (events picked for fixed-L1 misses, not an efficiency). NOT CHECKED',
     'plots/found_prompt_barrel_pt_per_variant')
t2 = pd.read_csv('tables-unselected/truth_muons_all.csv')
t2 = t2[(t2['sample'] == 'BsToMuMu') & (t2.prompt == 1) & (t2.region == 'barrel')]
draw(t2, np.array([2, 3, 4, 5, 6, 8, 10, 15, 20.]),
     'Found BsToMuMu prompt barrel muons (|eta|<0.83, r_prod<1 cm, L1 tk muon dR<0.025), unselected 200 events '
     '(stub-test-v2 f1+f2)\nper variant, all against the fixed L1. NOT CHECKED',
     'plots/found_prompt_barrel_pt_per_variant_unselected')
print('plots written')
