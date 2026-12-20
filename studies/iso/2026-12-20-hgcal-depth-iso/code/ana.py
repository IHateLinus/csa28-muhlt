"""HGCAL depth isolation, distributions and a 99% cut (20 Dec 2026). NOT CHECKED.
Muons of out/muons.csv with pT > 24 GeV and 1.5 < |eta| < 2.4 (HGCAL in front of the muon). Signal: prompt muons (gen 1) of ZMM, WToMuNu
and TTbar. Background: TTbar muons from hadron decays (gen 0). Variables: ET sum in each depth over the muon pT (relative, as our track
isolation and the release calorimeter isolations).
Cut A, one cut per depth: each depth cut at the signal quantile 1 - 0.01/4 on even events (so at most 1% of signal fails in all).
Cut B, the plain sum of the four depths at the signal 99% quantile on even events. Both measured on odd events.
Also with our track isolation (< 0.25) applied first, which the path does anyway.
usage: ana.py > ../out/ana.txt, plots in ../out/"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import beta
OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
D = ['em1', 'em2', 'had1', 'had2']
NAME = {'em1': 'EM front (CE-E 1-10)', 'em2': 'EM back (CE-E 11+)', 'had1': 'hadronic 1 (CE-H 1-12)', 'had2': 'hadronic 2 (CE-H 13+)', 'sum': 'sum of 4 depths'}
d = pd.read_csv(f'{OUT}/muons.csv')
d = d[(d.pt > 24) & (d.eta.abs() > 1.5) & (d.eta.abs() < 2.4)].copy()
for k in D + ['sum']:
    d['r_' + k] = d[k] / d.pt
sig = d[d.gen == 1]; bkg = d[(d['sample'] == 'TTbar') & (d.gen == 0)]


def cp(k, n):
    if n == 0:
        return '-'
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k} of {n}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


print('Muons pT > 24 GeV, 1.5 < |eta| < 2.4. Signal prompt:', {s: int((sig['sample'] == s).sum()) for s in ('ZMM', 'WToMuNu', 'TTbar')},
      '| background TTbar hadron decays:', len(bkg))
print('\n| variable | signal median | signal 99% | signal 99.75% | background median | background above signal 99% |')
print('|---|---|---|---|---|---|')
for k in D + ['sum']:
    s, b = sig['r_' + k], bkg['r_' + k]
    q99 = s.quantile(0.99)
    print(f'| {NAME[k]} / pT | {s.median():.3f} | {q99:.3f} | {s.quantile(0.9975):.3f} | {b.median():.3f} | {(b > q99).sum()} of {len(b)} |')

# plots: one panel per variable, signal and background normalised, overflow bin shown
fig, ax = plt.subplots(1, 5, figsize=(30, 6.5))
for a, k in zip(ax, D + ['sum']):
    hi = 1.0 if k != 'sum' else 2.0
    bins = np.linspace(0, hi, 26); bins = np.append(bins, hi * 1.08)
    for lab, x, col in (('prompt muons (ZMM, W, ttbar)', sig['r_' + k], 'C0'), ('ttbar muons from hadron decays', bkg['r_' + k], 'C3')):
        v = np.clip(x, 0, hi * 1.04)
        hh, _ = np.histogram(v, bins)
        a.stairs(hh / max(len(x), 1), bins, color=col, lw=2.5, label=f'{lab}, N {len(x)}')
    a.axvline(hi, color='k', ls=':', lw=1); a.text(hi * 1.01, a.get_ylim()[1] * 0.5, 'overflow', rotation=90, fontsize=16)
    a.set_yscale('log'); a.set_xlabel(f'{NAME[k]} ET / muon pT', fontsize=20); a.set_ylabel('fraction of muons', fontsize=20)
    a.tick_params(labelsize=16)
ax[0].legend(fontsize=15, loc='upper right')
fig.suptitle('Muons pT > 24 GeV, 1.5 < |eta| < 2.4, PU200, CMSSW_20_1_0_pre5, cone 0.3, no veto, TOPCLUS hadronic 2 from CE-H layer 13', fontsize=20)
fig.tight_layout(); fig.savefig(f'{OUT}/depth_iso.png', dpi=80)

# cuts on even events, measured on odd events
ev, od = d[d.odd == 0], d[d.odd == 1]
se, so, bo = ev[ev.gen == 1], od[od.gen == 1], od[(od['sample'] == 'TTbar') & (od.gen == 0)]
ball = bkg
cutA = {k: se['r_' + k].quantile(1 - 0.01 / 4) for k in D}
cutB = se['r_sum'].quantile(0.99)
passA = lambda x: np.all([x['r_' + k] <= cutA[k] for k in D], axis=0)
passB = lambda x: x['r_sum'] <= cutB
print('\nCuts from even events (signal N %d): A one cut per depth %s | B sum %.3f' % (len(se), {k: round(v, 3) for k, v in cutA.items()}, cutB))
print('\n| cut | prompt muons kept, odd events | ttbar hadron-decay muons kept, odd | same, all events | after track iso < 0.25: prompt kept, odd | hadron-decay kept, all |')
print('|---|---|---|---|---|---|')
for lab, f in (('A, one cut per depth', passA), ('B, sum of the four depths', passB), ('none', lambda x: np.ones(len(x), bool))):
    t = lambda x: x[x.trkiso < 0.25]
    print(f'| {lab} | {cp(int(f(so).sum()), len(so))} | {cp(int(f(bo).sum()), len(bo))} | {cp(int(f(ball).sum()), len(ball))} | '
          f'{cp(int(f(t(so)).sum()), len(t(so)))} | {cp(int(f(t(ball)).sum()), len(t(ball)))} |')
print('\nprompt muons failing cut A, odd events (sample, pT, eta, the four relative sums, track iso):')
fa = so[~passA(so)]
print(fa[['sample', 'pt', 'eta'] + ['r_' + k for k in D] + ['trkiso']].round(3).to_string(index=False))
# cross-check that A and B are different selections
print('\nodd prompt muons: fail A', int((~passA(so)).sum()), 'fail B', int((~passB(so)).sum()), 'fail both', int(((~passA(so)) & (~passB(so))).sum()))
print('all hadron-decay muons: pass A', int(passA(ball).sum()), 'pass B', int(passB(ball).sum()), 'of', len(ball))
