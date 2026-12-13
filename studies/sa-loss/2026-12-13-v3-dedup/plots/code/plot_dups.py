# gmt-dedup plot 2: duplicates, efficiency and unmatched SA muons, option off (r120bz) vs on (r120bzd1, interStubDPhiMax 0.001).
# r120bzd30 and r120bzd30e are identical to r120bzd1 row by row (logs/dup_types.txt), r120bzoff to r120bz (logs/equal_check.txt).
# Inputs (study tables from code/eff_dedup.py): tables/dedup-<tag>_truth.csv, tables/dedup-<tag>_unmatched.csv, tables/dedup-<tag>.csv.
# Definitions as code/eff_dedup.py: prompt truth muon (r_vtx<1 cm, pT>2, |eta|<2.4) with a station position; found if an SA muon
#   is within dR<0.1 of its sim-hit position at ME2 or MB2 (else ME1 or MB1); duplicate = found by >= 2 SA muons.
#   Unmatched SA muon = no signal-muon TP station position within dR<0.3.
# Intervals: Clopper-Pearson 68.3 % for fractions, Garwood 68.3 % for counts.
# Output: plots/dups_unmatched.png/.pdf, plots/csv/dups_unmatched.csv.  usage: python3 plot_dups.py
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import beta, chi2
from common import SD, SAMPLES, COND, C1, GREY, save
V = [('r120bz', 'option off (release stub comparison, r120bz)', GREY, 'o'), ('r120bzd1', 'option on, interStubDPhiMax 0.001 rad (r120bzd1)', C1, 'D')]
REG = ['barrel', 'overlap', 'endcap']; TF = [('BMTF', [0]), ('OMTF', [1, 2]), ('EMTF', [3, 4]), ('all', [0, 1, 2, 3, 4])]
def cp(k, n, cl=0.683):
    a = (1 - cl) / 2
    return (beta.ppf(a, k, n - k + 1) if k > 0 else 0.), (beta.ppf(1 - a, k + 1, n - k) if k < n else 1.)
def garwood(k, cl=0.683):
    a = (1 - cl) / 2
    return (chi2.ppf(a, 2 * k) / 2 if k > 0 else 0.), chi2.ppf(1 - a, 2 * k + 2) / 2
rows = []
fig, ax = plt.subplots(3, 3, figsize=(13, 10.5))
for j, (s, sname, nev, tag) in enumerate(SAMPLES):
    T = pd.read_csv(f'{SD}/tables/dedup-{tag}_truth.csv'); T = T[T.hasref]
    U = pd.read_csv(f'{SD}/tables/dedup-{tag}_unmatched.csv')
    A = pd.read_csv(f'{SD}/tables/dedup-{tag}.csv', dtype={'stub_layers': str}); A = A[A.coll != '_event_']
    for iv, (c, lab, col, mk) in enumerate(V):
        dx = -0.12 if iv == 0 else 0.12
        for ir, reg in enumerate(REG):
            d = T[T.reg == reg]; N = len(d); f = int((d['n_' + c] > 0).sum()); dup = int((d['n_' + c] >= 2).sum())
            lost = int(((d['n_r120bz'] > 0) & (d['n_' + c] == 0)).sum()); gained = int(((d['n_r120bz'] == 0) & (d['n_' + c] > 0)).sum())
            rows.append(dict(sample=sname, events=nev, coll=c, quantity='duplicates', group=reg, k=dup, n=f, value=dup / f if f else np.nan,
                             lo=cp(dup, f)[0], hi=cp(dup, f)[1], lost_vs_r120bz=lost, gained_vs_r120bz=gained))
            rows.append(dict(sample=sname, events=nev, coll=c, quantity='efficiency', group=reg, k=f, n=N, value=f / N if N else np.nan,
                             lo=cp(f, N)[0], hi=cp(f, N)[1], lost_vs_r120bz=lost, gained_vs_r120bz=gained))
            for q, k, n, a in [('duplicates', dup, f, ax[0, j]), ('efficiency', f, N, ax[1, j])]:
                v = k / n; lo, hi = cp(k, n)
                a.errorbar(ir + dx, v, yerr=[[v - lo], [hi - v]], color=col, marker=mk, ms=6, capsize=2, ls='', label=lab if ir == 0 else None)
                a.text(ir + dx, hi + (0.012 if q == 'duplicates' else 0.006), f'{k}/{n}', ha='center', va='bottom', fontsize=6.5, rotation=90)
            if c != 'r120bz':
                ax[1, j].text(ir, 0.04, f'lost {lost}, gained {gained}', ha='center', fontsize=7, color='#191919')
        for it, (nm, tfs) in enumerate(TF):
            k = int(U[(U.coll == c) & U.tf.isin(tfs)].shape[0]); ntot = int(A[(A.coll == c) & A.tf.isin(tfs)].shape[0])
            v = k / nev; lo, hi = [x / nev for x in garwood(k)]
            rows.append(dict(sample=sname, events=nev, coll=c, quantity='unmatched_per_event', group=nm, k=k, n=nev, value=v, lo=lo, hi=hi,
                             lost_vs_r120bz=np.nan, gained_vs_r120bz=np.nan, sa_total=ntot))
            ax[2, j].errorbar(it + dx, v, yerr=[[v - lo], [hi - v]], color=col, marker=mk, ms=6, capsize=2, ls='')
            ax[2, j].text(it + dx, hi + 0.006, f'{k} of {ntot} SA', ha='center', va='bottom', fontsize=6.5, rotation=90)
    ax[0, j].set_title(f'{sname}, {nev} events', fontsize=9, loc='left')
    for i, (a, yl, ylim) in enumerate([(ax[0, j], 'found muons with >= 2 SA muons / found', (0, 0.5)),
                                       (ax[1, j], 'efficiency: found / prompt truth muons', (0, 1.12)),
                                       (ax[2, j], 'unmatched SA muons per event', (0, 0.4))]):
        a.set_xticks(range(3 if i < 2 else 4)); a.set_xticklabels(REG if i < 2 else [t[0] for t in TF])
        a.set_ylim(*ylim); a.set_xlim(-0.5, (2 if i < 2 else 3) + 0.5)
        if j == 0: a.set_ylabel(yl)
    ax[1, j].axhline(1, color='#bbbbbb', lw=0.8)
    ax[2, j].set_xlabel('SA muon track finder')
ax[0, 0].legend(fontsize=7.5, loc='upper left', frameon=False)
fig.suptitle('Duplicates, efficiency and unmatched SA muons with the inter-track-finder stub-position cleaning off and on\n' + COND +
             '.\nPrompt truth muons r_vtx<1 cm, pT>2 GeV, |eta|<2.4; barrel |eta|<0.83, overlap 0.83-1.24, endcap 1.24-2.4. Found = SA within dR<0.1 of the sim-hit position at ME2/MB2.'
             '\nUnmatched SA = no signal-muon station position within dR<0.3. Error bars 68 % (Clopper-Pearson, Garwood). Labels k/n. Tolerances 0.03 and 0.03 with eta/z cuts give the same output as 0.001.',
             fontsize=8.5, y=1.02)
fig.tight_layout()
save(fig, 'dups_unmatched')
R = pd.DataFrame(rows); R.to_csv(f'{SD}/plots/csv/dups_unmatched.csv', index=False)
print(R[['sample', 'coll', 'quantity', 'group', 'k', 'n', 'lost_vs_r120bz', 'gained_vs_r120bz', 'sa_total']].to_string(index=False))
