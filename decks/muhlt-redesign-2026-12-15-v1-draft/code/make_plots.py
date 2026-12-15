"""Plots and plotted numbers for the deck muhlt-redesign-2026-12-15-v1-draft. Reads saved tables only, runs no reconstruction.
usage: OMP_NUM_THREADS=1 nice -n 19 python3 make_plots.py   (writes ../assets/*.png and ../assets/plotted_numbers.txt)
Inputs (all under studies/):
  io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv   prompt truth muons
  io-match/2026-12-15-unseeded-io/out/run-20261215-1204/minbias/{tracks,per_event}.csv            MinBias tracks with a muon signal
  timing/2026-12-15-muon-localreco/out/{bs300,ttbar300}-r{1,2}/timing.json                         FastTimerService
Definitions (copied from the study READMEs, nothing new is chosen here):
  denominator      prompt truth muon, |eta| < 2.4, truth pT > 3 GeV (2 to 3 GeV shown as underflow, outside every total)
  matching, L1 seeded     column IO  (track pT > 3, in the 0.025 cone of an L1 tracker muon, >= 2 stations pass)
  matching, all tracks    trk_pt > 3 and io == 1 (>= 2 stations pass, no L1 condition)
  outside-in              column OI (track in the windows of an L1 standalone muon)
  L1 seeded union         column EI = OI or IO
Error bars: 68% Clopper-Pearson intervals. MinBias bands: 68% Poisson interval on the object count, objects taken as independent.
"""
import json, os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import beta, chi2
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.abspath(os.path.join(H, '../../../studies')); A = os.path.join(H, '../assets')
out = open(os.path.join(A, 'plotted_numbers.txt'), 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.write(s + '\n')
def cp(k, n):
    if n == 0: return np.nan, np.nan, np.nan
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.0; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.0
    return k / n, lo, hi
BLUE, ORANGE, GREY, DARK = '#1F5FAF', '#C2410C', '#7A8494', '#14213D'
plt.rcParams.update({'font.size': 14, 'axes.spines.top': False, 'axes.spines.right': False})

# ---------------------------------------------------------------- signal
m = pd.read_csv(f'{S}/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv')
m['U'] = ((m.trk_pt > 3) & (m.io == 1)).astype(int)          # matching on all tracks, no L1
m['UO'] = ((m.U == 1) | (m.OI == 1)).astype(int)
hi = m[m.tp_pt > 3]
P('== SIGNAL, prompt truth muons, |eta| < 2.4, pT > 3 GeV. k of n')
P('sample n track>3 OI IOseeded union_seeded(EI) IO_alltracks IO_alltracks_or_OI | all-tracks vs seeded union: gained lost')
for s, g in hi.groupby('sample', sort=False):
    P(s, len(g), int((g.trk_pt > 3).sum()), g.OI.sum(), g.IO.sum(), g.EI.sum(), g.U.sum(), g.UO.sum(), '|',
      int(((g.U == 1) & (g.EI == 0)).sum()), int(((g.U == 0) & (g.EI == 1)).sum()))
P('check, IO seeded must be a subset of all tracks:', int(((m.IO == 1) & (m.U == 0)).sum()), 'muons violate it')
bs = m[m['sample'] == 'BsToMuMu']
edges = [2, 3, 4, 5, 10, 40, 200]; labs = ['2-3\nunderflow', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200\noverflow']
def binof(pt): return np.where(pt > 200, 6, np.digitize(pt, edges) - 1)
fig, axs = plt.subplots(1, 3, figsize=(17, 6.2), sharey=True)
P('== BsToMuMu efficiency by region and truth pT bin: k/n for seeded union, matching all tracks, track > 3')
for ax, reg in zip(axs, ['barrel', 'overlap', 'endcap']):
    g = bs[bs.region == reg]; b = binof(g.tp_pt.values)
    for col, lab, c, mk, dx in [('trk_pt3', 'global track above 3 GeV exists (ceiling)', GREY, '_', 0), ('EI', 'same matching with L1, outside-in or inside-out', BLUE, 's', -0.12), ('U', 'no L1, every track matched to segments', ORANGE, 'o', 0.12)]:
        v = (g.trk_pt > 3).astype(int).values if col == 'trk_pt3' else g[col].values
        xs, ys, el, eh, txt = [], [], [], [], []
        for i in range(7):
            n = int((b == i).sum()); k = int(v[b == i].sum())
            if n == 0: continue
            e, lo, h = cp(k, n); xs.append(i + dx); ys.append(e); el.append(e - lo); eh.append(h - e); txt.append(f'{labs[i].split(chr(10))[0]} {k}/{n}')
        if col == 'trk_pt3': ax.plot(xs, ys, color=c, lw=0, marker='_', ms=22, mew=2.5, label=lab)
        else: ax.errorbar(xs, ys, yerr=[el, eh], color=c, marker=mk, ms=8, lw=0, elinewidth=1.6, capsize=3, label=lab)
        P(reg, col, ' | '.join(txt))
    nb = [int((b == i).sum()) for i in range(7)]
    for i in range(7): ax.text(i, -0.085, f'n={nb[i]}', ha='center', fontsize=10.5, color=GREY)
    ax.axvspan(-0.5, 0.5, color='0.93', zorder=0); ax.axvspan(5.5, 6.5, color='0.93', zorder=0)
    ax.set_xticks(range(7)); ax.set_xticklabels(labs, fontsize=11.5); ax.set_xlim(-0.5, 6.5); ax.set_ylim(-0.12, 1.08)
    ax.set_title({'barrel': 'barrel, |η| < 0.83', 'overlap': 'overlap, 0.83 < |η| < 1.24', 'endcap': 'endcap, 1.24 < |η| < 2.4'}[reg], fontsize=15)
    ax.set_xlabel('truth muon pT [GeV]'); ax.grid(axis='y', alpha=0.3)
axs[0].set_ylabel('fraction of prompt muons found'); axs[0].legend(loc='center right', fontsize=11.5, frameon=True)
fig.suptitle('Prompt muons from RelValBsToMuMu, PU200, D128, CMSSW_20_1_0_pre5, 45 files. Found = the muon\'s own global track above 3 GeV passes.\n'
             'Bars are 68% Clopper-Pearson intervals. Grey bins are the underflow (2 to 3 GeV) and overflow, outside all totals. Muons below 2 GeV are not shown.\nNot checked, except the with L1 total of 5864 and its barrel 3 to 4 GeV point', fontsize=12.5)
fig.tight_layout(); fig.savefig(f'{A}/eff_vs_pt_bs.png', dpi=110); plt.close(fig)
P('== BsToMuMu by region, pT > 3: n, seeded union, no-L1 matching, gained, lost')
for r, g in bs[bs.tp_pt > 3].groupby('region'):
    P(r, len(g), g.EI.sum(), g.U.sum(), int(((g.U == 1) & (g.EI == 0)).sum()), int(((g.U == 0) & (g.EI == 1)).sum()))
g = bs[(bs.region == 'barrel') & (bs.tp_pt > 3) & (bs.tp_pt <= 4)]; ns = g.tp_nst_dt + g.tp_nst_csc
P('== BsToMuMu barrel 3-4 GeV by sim stations reached (tp_nst_dt + tp_nst_csc): n, seeded union, no-L1 matching')
for lab, sel in [('0 stations', ns == 0), ('1 station', ns == 1), ('>= 2 stations', ns >= 2)]:
    P(lab, int(sel.sum()), int(g.EI[sel].sum()), int(g.U[sel].sum()))
P('reachable (>= 2 stations) misses of the seeded union, by cause:', dict(g[(ns >= 2) & (g.EI == 0)].cause.value_counts()))
P('of these, found by no-L1 matching, by cause:', dict(g[(ns >= 2) & (g.EI == 0) & (g.U == 1)].cause.value_counts()))
P('region edges used in the panel titles are the study region labels; counts by region column')

# ---------------------------------------------------------------- MinBias
T = pd.read_csv(f'{S}/io-match/2026-12-15-unseeded-io/out/run-20261215-1204/minbias/tracks.csv')
E = pd.read_csv(f'{S}/io-match/2026-12-15-unseeded-io/out/run-20261215-1204/minbias/per_event.csv'); N = len(E)
T['key'] = T.file + ':' + T.ev.astype(str)
thr = [3, 4, 5, 7, 10, 15, 20, 30]
kinds = [('all tracks, no L1', lambda t: t.io == 1, ORANGE, 'o'), ('same matching with an L1 tracker muon in the cone', lambda t: (t.io == 1) & (t.in_l1tkc1_c025 == 1), BLUE, 's')]
P(f'== MINBIAS, {N} events (PU200 crossings), 55 files. Objects = global tracks above the threshold with >= 2 stations passing')
P('thr kind objects per_event events_with_>=1 fraction | objects with >=3 stations | barrel |eta|<0.83')
fig, ax = plt.subplots(figsize=(10.5, 6.2)); res = {}
for name, f, c, mk in kinds:
    ys, lo, hi_ = [], [], []
    for x in thr:
        t = T[(T.pt > x) & f(T)]; k = len(t); ne = t.key.nunique()
        res[(name, x)] = (k, ne)
        P(x, name, k, round(k / N, 4), ne, round(ne / N, 4), '|', int((t.nst >= 3).sum()), '|', int((t.eta.abs() < 0.83).sum()))
        ys.append(max(k, 0.2) / N); lo.append((chi2.ppf(0.16, 2 * k) / 2 if k else 0) / N); hi_.append(chi2.ppf(0.84, 2 * (k + 1)) / 2 / N)
    ax.errorbar(thr, ys, yerr=[np.clip(np.array(ys) - lo, 0, None), np.array(hi_) - ys], color=c, marker=mk, ms=8, lw=1.5, capsize=3, label=name)
    for x, y in zip(thr, ys):
        k = res[(name, x)][0]
        if 'cone' in name and k == res[('all tracks, no L1', x)][0]: continue   # equal counts, one label
        ax.annotate(str(k), (x, y), textcoords='offset points', xytext=(0, (18 if k < 10 else 10) if 'no L1' in name else -18), ha='center', fontsize=11, color=c)
ax.set_yscale('log'); ax.set_xscale('log'); ax.set_xticks(thr); ax.set_xticklabels([str(x) for x in thr]); ax.minorticks_off()
ax.set_xlabel('track pT above [GeV]. Cumulative. Above 30 GeV there are 0 objects, drawn at the axis floor'); ax.set_ylabel('objects per MinBias event'); ax.grid(alpha=0.3, which='both')
ax.set_ylim(3e-5, 3); ax.legend(loc='lower left', fontsize=12.5)
ax.set_title(f'RelValMinBias, PU200, D128, CMSSW_20_1_0_pre5, {N} events. Object = global track with segments\npassing in at least 2 stations. Numbers on the points are object counts, one number where the curves coincide.\n'
             'Bars are 68% Poisson intervals. Not counted, 18095 tracks of 2 to 3 GeV that also pass. Not checked', fontsize=11.5)
fig.tight_layout(); fig.savefig(f'{A}/minbias_objects.png', dpi=110); plt.close(fig)
P('tracks below 3 GeV with >= 2 stations (stored, not counted in any number):', int(((T.pt <= 3) & (T.io == 1)).sum()))
P('truth-linked (trk_tp >= 0) among all-track objects above 3 GeV:', int(((T.pt > 3) & (T.io == 1) & (T.trk_tp >= 0)).sum()), '(README: truth list incomplete, origin not usable)')
t3 = T[(T.pt > 3) & (T.io == 1)]
P('all-track objects above 3 GeV by number of stations passing:', dict(t3.nst.value_counts().sort_index()))
P('all-track objects above 3 GeV by region: barrel', int((t3.eta.abs() < 0.83).sum()), 'overlap', int(((t3.eta.abs() >= 0.83) & (t3.eta.abs() < 1.24)).sum()),
  'endcap', int(((t3.eta.abs() >= 1.24) & (t3.eta.abs() < 2.4)).sum()), '|eta|>2.4', int((t3.eta.abs() >= 2.4).sum()))
ae = t3.eta.abs()
P('all-track objects above 3 GeV with 1.6 < |eta| < 2.4:', int(((ae >= 1.6) & (ae < 2.4)).sum()), 'of', len(t3))
P('tracks above 3 GeV in all events:', int(E.tracks_pt3.sum()), ' share passing:', round(len(t3) / E.tracks_pt3.sum(), 4))
P('events with 2 or more all-track objects above 3 GeV:', int((t3.groupby('key').size() >= 2).sum()))
P('L1 tracker muons (fixed, bend fix) per MinBias event: mean', round(E.n_l1tkc1.mean(), 2), ' events with at least one:', int((E.n_l1tkc1 > 0).sum()), 'of', N)
C = pd.read_csv(f'{S}/io-match/2026-12-14-seeded-io-postfix/out/cuts-for-recompute/cuts.csv')
for tb, lab in [('lo', 'track pT below 15 GeV'), ('hi', 'track pT above 15 GeV')]:
    c = C[C.table == tb]; dy = c.dy_cut_cm[np.isfinite(c.dy_cut_cm)]
    P(f'station windows, {lab}: dx {c.dx_cut_cm.min():.1f} to {c.dx_cut_cm.max():.1f} cm, dy {dy.min():.1f} to {dy.max():.1f} cm (one station has no dy cut)')
j = json.load(open(f'{S}/timing/2026-12-15-muon-localreco/out/sa-pilot2-bs20/timing.json'))
P('release standalone muon, 20 event pilot (sa-pilot2-bs20), cpu ms per event:', ' '.join(f"{x['label']} {x['time_thread'] / x['events']:.1f}" for x in j['modules'] if x['label'] in ('ancientMuonSeed', 'standAloneMuons')))
u = t3  # like for like with the efficiency baseline
P('MinBias objects above 3 GeV: outside-in', int(((T.pt > 3) & (T.B == 1)).sum()), ' with L1, outside-in or inside-out', int(((T.pt > 3) & ((T.B == 1) | ((T.io == 1) & (T.in_l1tkc1_c025 == 1)))).sum()), ' no L1 matching or outside-in', int(((T.pt > 3) & ((T.B == 1) | (T.io == 1))).sum()))
P('all-track objects above 3 GeV with |eta| < 2.4:', int((ae < 2.4).sum()))
P('general tracks per MinBias event: pT > 2 mean', round(E.tracks_pt2.mean(), 1), ' pT > 3 mean', round(E.tracks_pt3.mean(), 1))

# ---------------------------------------------------------------- timing
mods = ['hltGemSegments', 'hltCscSegments', 'hltCsc2DRecHits', 'hltGemRecHits', 'hltDt4DSegments', 'hltRpcRecHits', 'hltDt1DRecHits']
nice_ = {'hltGemSegments': 'GEM segments', 'hltCscSegments': 'CSC segments', 'hltCsc2DRecHits': 'CSC rechits', 'hltGemRecHits': 'GEM rechits',
         'hltDt4DSegments': 'DT segments', 'hltRpcRecHits': 'RPC rechits', 'hltDt1DRecHits': 'DT rechits'}
tm = {}
P('== TIMING, FastTimerService, cpu ms per event (time_thread / events), 300 events per job, 1 thread, AMD EPYC 7763')
for tag in ['bs300-r1', 'bs300-r2', 'ttbar300-r1', 'ttbar300-r2']:
    j = json.load(open(f'{S}/timing/2026-12-15-muon-localreco/out/{tag}/timing.json'))
    d = {x['label']: x['time_thread'] / x['events'] for x in j['modules'] if x['label'] in mods}; tm[tag] = d
    P(tag, ' '.join(f'{nice_[k]} {d[k]:.2f}' for k in mods), f'| sum {sum(d.values()):.2f}', f"| events {j['total']['events']}")
fig, ax = plt.subplots(figsize=(11, 6.2)); y = np.arange(len(mods) + 1)[::-1]
for smp, c, off in [('bs300', BLUE, 0.2), ('ttbar300', ORANGE, -0.2)]:
    a = np.array([[tm[f'{smp}-r{r}'][k] for k in mods] + [sum(tm[f'{smp}-r{r}'].values())] for r in (1, 2)])
    mean = a.mean(axis=0); ax.barh(y + off, mean, height=0.38, color=c, label={'bs300': 'BsToMuMu, 300 events', 'ttbar300': 'TTbar (pre4 sample), 300 events'}[smp])
    ax.errorbar(mean, y + off, xerr=[mean - a.min(axis=0), a.max(axis=0) - mean], fmt='none', ecolor=DARK, capsize=3, lw=1.4)
    for yy, v in zip(y + off, mean): ax.text(a.max(axis=0)[list(y + off).index(yy)] + 0.5, yy, f'{v:.1f}', va='center', fontsize=11.5)
    P(smp, 'mean of the 2 passes', ' '.join(f'{v:.2f}' for v in mean))
ax.axvline(30, color=DARK, ls='--', lw=1.5); ax.text(30.4, 6.9, '30 ms, the whole muon budget\n(a thumb number)', fontsize=12, va='center')
ax.set_yticks(y); ax.set_yticklabels([nice_[k] for k in mods] + ['sum of the 7 modules']); ax.set_xlim(0, 50); ax.set_xlabel('CPU time per event [ms], 1 thread'); ax.grid(axis='x', alpha=0.3)
ax.legend(loc='center right', fontsize=12.5)
ax.set_title('Muon local reconstruction, the 7 modules of the HLT_75e33 menu unchanged.\nPU200, D128, CMSSW_20_1_0_pre5, '
             'AMD EPYC 7763, 1 thread, input simulated digis (no unpacking).\nBar = mean of 2 passes over the same 300 events, whisker = the 2 passes. Not checked', fontsize=11.5)
fig.tight_layout(); fig.savefig(f'{A}/localreco_timing.png', dpi=110); plt.close(fig)
out.close()
