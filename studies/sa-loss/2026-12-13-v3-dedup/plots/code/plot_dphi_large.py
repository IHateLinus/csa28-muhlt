# gmt-dedup plot 1, large-font version for slides (13 Dec 2026). Same data and counts as plot_dphi.py (copied, only the
# layout, fonts and labels change). Writes plots/dphi_pairs_large.png/.pdf and plots/csv/dphi_pairs_large.csv, and checks
# that this CSV equals plots/csv/dphi_pairs.csv.
# usage: python3 plot_dphi_large.py
# gmt-dedup plot 1: |dphi| (offline_coord1) between two stubs in one chamber, before the inter-track-finder cleaning.
# Inputs (study tables): tables/sp-<s>_pairs.csv from code/stub_pairs.py (same-chamber stub pairs between pre-clean candidates
#   of different track finders, labelled by truth: same = both candidates matched to one truth muon, different = matched to
#   different truth muons, other = at least one candidate matched to no prompt truth muon), and tables/collpairs-<s>.csv from
#   code/stub_coll_pairs.py (all pairs of distinct stubs in one chamber, bx 0, in l1tStubsGmt:tps).
# Output: plots/dphi_pairs.png/.pdf and plots/csv/dphi_pairs.csv (binned counts) and plots/csv/dphi_pairs_summary.csv.
# usage: python3 plot_dphi.py
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from common import SD, SAMPLES, COND, C1, C2, C3, GREY, TOLS, save
plt.rcParams.update({'font.size': 13, 'axes.titlesize': 14, 'axes.labelsize': 13, 'xtick.labelsize': 12, 'ytick.labelsize': 12})
EDGES = np.logspace(-6, np.log10(np.pi), 26)  # 1e-6 .. pi rad, log; |dphi| below 1e-6 (zero at the dump precision) is its own bin
LOWN = 5
COLS = [('KMTF-OMTF', [1], 'KMTF and OMTF, barrel stubs'),
        ('EMTF-OMTF', [0, 1], 'OMTF and EMTF++, all stubs')]
CATS = [('same', C1, 'o', 'one muon seen by two track finders'),
        ('other', C2, 's', 'one of the two SA candidates has no truth muon'),
        ('risk', C3, '^', 'two different stubs in one chamber')]
rows, summ = [], []
fig = plt.figure(figsize=(13, 9.6))
gs = GridSpec(3, 5, figure=fig, width_ratios=[1, 7, 0.6, 1, 7], wspace=0.08, hspace=0.55, top=0.82)
for i, (s, sname, nev, _) in enumerate(SAMPLES):
    P = pd.read_csv(f'{SD}/tables/sp-{s}_pairs.csv'); R = pd.read_csv(f'{SD}/tables/collpairs-{s}.csv')
    for jc, (pair, types, title) in enumerate(COLS):
        a0 = fig.add_subplot(gs[i, 3 * jc]); a1 = fig.add_subplot(gs[i, 3 * jc + 1], sharey=a0)
        p = P[P.pair == pair]
        data = {'same': p[p.truth == 'same'].dphi.abs().values, 'other': p[p.truth == 'other'].dphi.abs().values,
                'different': p[p.truth == 'different'].dphi.abs().values, 'risk': R[R.type.isin(types)].dphi.abs().values}
        txt = []
        for c, col, mk, lab in CATS:
            x = data[c]; n0 = int((x < 1e-6).sum()); h, _ = np.histogram(x[x >= 1e-6], EDGES)
            off = int((x > np.pi).sum())
            assert off == 0
            rows.append(dict(sample=sname, column=pair, category=c, lo=0, hi=1e-6, count=n0))
            rows += [dict(sample=sname, column=pair, category=c, lo=EDGES[k], hi=EDGES[k + 1], count=int(h[k])) for k in range(len(h))]
            dx = {'same': -0.25, 'other': 0, 'risk': 0.25}[c]
            if n0: a0.bar(dx, n0, width=0.22, color=col, alpha=0.85)
            else: a0.plot(dx, 0.7, marker='x', color=col, ms=6, ls='')
            a0.text(dx, max(n0, 0.7) * 1.25, str(n0), ha='center', va='bottom', fontsize=11, color='#191919')
            ctr = np.sqrt(EDGES[:-1] * EDGES[1:]); nz = h > 0
            a1.step(np.r_[EDGES[:-1], EDGES[-1]], np.r_[h, h[-1]], where='post', color=col, lw=1.6, label=f'{lab}, n={len(x)}')
            lo = nz & (h < LOWN)
            a1.plot(ctr[lo], h[lo], marker=mk, mfc='white', mec=col, ls='', ms=6)
            sm = dict(sample=sname, events=nev, column=pair, category=c, n=len(x), n_zero=n0,
                      n_le_0p001=int((x <= 0.001).sum()), n_le_0p03=int((x <= 0.03).sum()), max=float(x.max()) if len(x) else np.nan)
            summ.append(sm)
            txt.append(f"{c}: n={len(x)}, =0: {n0}, <=0.001: {sm['n_le_0p001']}, <=0.03: {sm['n_le_0p03']}")
        nd = len(data['different'])
        txt.append(f'different truth muons: n={nd}' + (' (none in this sample)' if nd == 0 else ''))
        summ.append(dict(sample=sname, events=nev, column=pair, category='different', n=nd, n_zero=int((data['different'] < 1e-6).sum()),
                         n_le_0p001=int((data['different'] <= 0.001).sum()), n_le_0p03=int((data['different'] <= 0.03).sum()), max=np.nan))
        for t, lab in TOLS:
            a1.axvline(t, color=GREY, ls='--' if t == 0.001 else ':', lw=1.2)
        a1.set_xscale('log'); a1.set_yscale('log'); a1.set_xlim(1e-6, np.pi); a1.set_ylim(0.5, 3000)
        a0.set_xlim(-0.45, 0.45); a0.set_xticks([])
        a0.set_xlabel('0', fontsize=12)
        plt.setp(a1.get_yticklabels(), visible=False)
        a0.set_ylabel('stub pairs')
        a1.set_xlabel('|dphi| between the two stubs [rad]')
        a1.set_title(f'{sname}, {nev} events. {title}', fontsize=13.5, loc='left')
        S0 = {d['category']: d for d in summ if d['sample'] == sname and d['column'] == pair}
        a1.text(0.02, 0.97, f"one muon: {S0['same']['n_zero']} of {S0['same']['n']} at 0\ndifferent stubs: {S0['risk']['n_le_0p001']} of {S0['risk']['n']} within 0.001",
                transform=a1.transAxes, va='top', fontsize=11.5, color='#191919', bbox=dict(fc='white', ec='#cccccc', alpha=0.9))
h, l = a1.get_legend_handles_labels()
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], color=c, lw=1.6) for _, c, _, _ in CATS] +
           [Line2D([], [], color=GREY, ls='--'), Line2D([], [], color=GREY, ls=':'),
            Line2D([], [], marker='o', mfc='white', mec='#191919', ls=''), Line2D([], [], marker='x', color='#191919', ls='')],
           [lab for _, _, _, lab in CATS] + ['tolerance 0.001 rad (recommended)', 'tolerance 0.03 rad',
                                            f'open marker, 1 to {LOWN - 1} pairs', 'x, no pairs at 0'],
           loc='upper center', ncol=4, fontsize=12, frameon=False, bbox_to_anchor=(0.5, 0.965))
fig.suptitle('Distance in phi between two stubs in one chamber, before the GMT cleans between track finders. Left bar of each panel, |dphi| below 1e-6 rad.\n'
             'CMSSW_20_1_0_pre5, PU200, D128, bypass with relevance at least 120 and barrel stub eta from z. Same chamber means same type, eta, phi and depth region.',
             fontsize=11.5, y=1.0)
save(fig, 'dphi_pairs_large')
pd.DataFrame(rows).to_csv(f'{SD}/plots/csv/dphi_pairs_large.csv', index=False)
print('dphi_pairs_large.csv equals dphi_pairs.csv:', open(f'{SD}/plots/csv/dphi_pairs_large.csv').read() == open(f'{SD}/plots/csv/dphi_pairs.csv').read())
S = pd.DataFrame(summ); print(S.to_string(index=False))
