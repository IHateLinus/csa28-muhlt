#!/usr/bin/env python3
"""l1-patch-test (muhlt, 15 Dec 2026): found prompt muons and unmatched L1 tracker muons per variant. NOT CHECKED.

Variants (coll in the dumps):
  rel  released L1
  fix  fixed L1 (barrel tps stub eta from z and k)        <- the reference for every delta
  c1   fixed L1 + coord2 scale (barrel tps stub coord2 in the propagated coord2 unit)
  c2   fixed L1 + ties keep first (cleaning: equal quality treated as duplicate, first kept)
  c3   fixed L1 + k unwrap (no 16-bit wrap of the DT theta slope k before eta2)
  c4   fixed L1 + all three
Truth. Probe v13 ntuple tracking particles (tp_), the same as the signal-samples study (build.py):
  BsToMuMu from studies/io-seed/2026-12-14-l1-fix-signal-samples/out/truth.csv.gz (all tps of the 20 events),
  MinBias from the probe v13 ntuple of the same file (/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV/).
  Prompt = production radius < 1 cm. Barrel = |tp_eta| < 0.83.
Found. An L1 tracker muon (phEta, phPhi) within dR < 0.025 of the truth direction (tp_eta, tp_phi).
Unmatched. An L1 tracker muon with no tp (any pT, any eta) within dR < 0.025. Region by |phEta|: barrel < 0.83,
  overlap 0.83-1.24, endcap >= 1.24.
Same tk muon in two variants: same (event, hwPt, hwEta, hwPhi).
usage: analyze.py <outdir>   (reads <outdir>/{lost,miss,minbias}/<job>_tkmu.csv, writes <outdir>/../tables, ../plots)
"""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import beta

out = sys.argv[1]
base = os.path.dirname(os.path.abspath(out.rstrip('/')))
TAB, PLT = os.path.join(base, 'tables'), os.path.join(base, 'plots')
SIG = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-signal-samples/out/truth.csv.gz'
MIS = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses/out/chosen.csv'
MBN = '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV/001505d3-c952-49ad-821a-d7f30aced04c.root'
V = ['rel', 'fix', 'c1', 'c2', 'c3', 'c4']
NAME = {'rel': 'released L1', 'fix': 'fixed L1', 'c1': 'fixed L1 + coord2 scale', 'c2': 'fixed L1 + ties keep first',
        'c3': 'fixed L1 + k unwrap', 'c4': 'fixed L1 + all three'}
DR = 0.025


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return lo, hi


def region(eta):
    a = abs(eta)
    return 'barrel' if a < 0.83 else ('overlap' if a < 1.24 else 'endcap')


# ---------------- inputs
tk = pd.concat([pd.read_csv(f'{out}/{j}/{j}_tkmu.csv', dtype={'stub_layers': str, 'stub_types': str}).assign(job=j) for j in ['lost', 'miss', 'minbias']], ignore_index=True)
tk = tk[tk['coll'].isin(V)].copy()
tk['sample'] = np.where(tk.job == 'minbias', 'MinBias', 'BsToMuMu')
tr = pd.read_csv(SIG)
tr = tr[tr['sample'] == 'BsToMuMu']
bev = sorted(set(pd.concat([pd.read_csv(f'{out}/{j}/{j}_stubs.csv') for j in ['lost', 'miss']]).evt))
tr = tr[tr.evt.isin(bev)].copy()
assert tr.groupby('evt').file.nunique().max() == 1
tr['sample'] = 'BsToMuMu'
import uproot
a = uproot.open(MBN)['probe/t'].arrays(['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'], library='np')
mev = set(pd.read_csv(f'{out}/minbias/minbias_stubs.csv').evt)  # all 20 events, some have no tk muon
rows = []
for ie, e in enumerate(a['evt']):
    if int(e) in mev:
        for i in range(len(a['tp_pt'][ie])):
            rows.append(dict(sample='MinBias', evt=int(e), itp=i, pt=a['tp_pt'][ie][i], eta=a['tp_eta'][ie][i], phi=a['tp_phi'][ie][i],
                             prompt=int(np.hypot(a['tp_vx'][ie][i], a['tp_vy'][ie][i]) < 1.0)))
tr = pd.concat([tr, pd.DataFrame(rows)], ignore_index=True)
nev = {'BsToMuMu': len(bev), 'MinBias': len(mev)}
log = open(f'{TAB}/analyze_log.txt', 'w')


def say(*x):
    s = ' '.join(str(y) for y in x)
    print(s); log.write(s + '\n')


say('events', nev, 'MinBias events with probe entry', len(set(a['evt']) & mev), 'truth rows', tr.groupby('sample').size().to_dict())

# ---------------- found per truth muon
for v in V:
    tr[f'{v}_found'] = 0
    tr[f'{v}_nst'] = np.nan
tk['mindr_tp'] = np.inf
for (s, e), g in tk.groupby(['sample', 'evt']):
    t = tr[(tr['sample'] == s) & (tr.evt == e)]
    if len(t):
        d = np.hypot(t.eta.values[:, None] - g.phEta.values[None, :], dphi(t.phi.values[:, None], g.phPhi.values[None, :]))
        tk.loc[g.index, 'mindr_tp'] = d.min(axis=0)
        for v in V:
            m = (g['coll'] == v).values
            if m.any():
                dv = np.where(m[None, :], d, np.inf)
                f = dv.min(axis=1) < DR
                tr.loc[t.index, f'{v}_found'] = f.astype(int)
                j = dv.argmin(axis=1)
                tr.loc[t.index, f'{v}_nst'] = np.where(f, g.nStations.values[j], np.nan)
tk['unmatched'] = (tk.mindr_tp >= DR).astype(int)
tk['region'] = [region(x) for x in tk.phEta]

# check: released and fixed found flags equal the signal-samples study for the BsToMuMu muons
b = tr[tr['sample'] == 'BsToMuMu']
sig = pd.read_csv(SIG)
sig = sig[(sig['sample'] == 'BsToMuMu') & sig.evt.isin(bev)].set_index(['evt', 'itp'])
bb = b.set_index(['evt', 'itp'])
for v in ['rel', 'fix']:
    nd = int((bb[f'{v}_found'] != sig.loc[bb.index, f'{v}_found']).sum())
    say(f'check {v}_found here vs signal-samples study on {len(bb)} BsToMuMu tps: differing {nd}')

# ---------------- found table
sel = {'BsToMuMu prompt barrel 3<pT<=5': (tr['sample'] == 'BsToMuMu') & (tr.prompt == 1) & (tr.eta.abs() < 0.83) & (tr.pt > 3) & (tr.pt <= 5),
       'BsToMuMu prompt barrel all pT': (tr['sample'] == 'BsToMuMu') & (tr.prompt == 1) & (tr.eta.abs() < 0.83),
       'BsToMuMu prompt all eta all pT': (tr['sample'] == 'BsToMuMu') & (tr.prompt == 1),
       'BsToMuMu prompt all eta pT>2': (tr['sample'] == 'BsToMuMu') & (tr.prompt == 1) & (tr.pt > 2),
       'MinBias prompt all eta pT>2': (tr['sample'] == 'MinBias') & (tr.prompt == 1) & (tr.pt > 2)}
R = []
for sname, m in sel.items():
    t = tr[m]
    n = len(t)
    for v in V:
        k = int(t[f'{v}_found'].sum())
        lo, hi = cp(k, n) if n else (np.nan, np.nan)
        gain = int(((t[f'{v}_found'] == 1) & (t['fix_found'] == 0)).sum())
        lost = int(((t[f'{v}_found'] == 0) & (t['fix_found'] == 1)).sum())
        R.append(dict(selection=sname, variant=NAME[v], coll=v, k=k, n=n, frac=k / n if n else np.nan, cp68_lo=lo, cp68_hi=hi,
                      delta_vs_fixed=k - int(t['fix_found'].sum()), gained_vs_fixed=gain, lost_vs_fixed=lost))
F = pd.DataFrame(R)
F.to_csv(f'{TAB}/found.csv', index=False, float_format='%.4f')

# the studied muons of the misses study (10 lost, 13 miss2st)
ch = pd.read_csv(MIS).drop(columns=['rel_found'])
ch = ch.merge(tr[tr['sample'] == 'BsToMuMu'][['evt', 'itp'] + [f'{v}_found' for v in V] + [f'{v}_nst' for v in V]], on=['evt', 'itp'], how='left')
ch.to_csv(f'{TAB}/studied_muons_per_variant.csv', index=False)
S = []
for gname, g in [('lost (found by released, not fixed)', ch[ch.group == 'lost']), ('miss2st (prompt barrel 3-5 GeV, >=2 sim DT st)', ch[(ch.group == 'miss2st') | (ch.also_miss2st == 1)])]:
    g = g.drop_duplicates(['evt', 'itp'])
    for v in V:
        S.append(dict(group=gname, variant=NAME[v], coll=v, k=int(g[f'{v}_found'].sum()), n=len(g)))
pd.DataFrame(S).to_csv(f'{TAB}/studied_muons_found.csv', index=False)

# ---------------- unmatched table
U = []
for s in ['BsToMuMu', 'MinBias']:
    for v in V:
        x = tk[(tk['sample'] == s) & (tk['coll'] == v)]
        u = x[x.unmatched == 1]
        r = dict(sample=s, variant=NAME[v], coll=v, n_events=nev[s], n_tkmu=len(x), unmatched=len(u),
                 per_event=len(u) / nev[s])
        for rg in ['barrel', 'overlap', 'endcap']:
            r[f'unmatched_{rg}'] = int((u.region == rg).sum())
        r['unmatched_pt_gt5'] = int((u.pt > 5).sum())
        U.append(r)
U = pd.DataFrame(U)
for s in ['BsToMuMu', 'MinBias']:
    ref = U[(U['sample'] == s) & (U['coll'] == 'fix')].iloc[0]
    for c in ['unmatched', 'unmatched_barrel', 'unmatched_overlap', 'unmatched_endcap', 'unmatched_pt_gt5']:
        U.loc[U['sample'] == s, f'd_{c}'] = U.loc[U['sample'] == s, c] - ref[c]
U.to_csv(f'{TAB}/unmatched.csv', index=False, float_format='%.4f')

# ---------------- tk muon by tk muon changes vs fixed
K = ['sample', 'evt', 'hwPt', 'hwEta', 'hwPhi']
C = []
fx = tk[tk['coll'] == 'fix']
for v in V:
    if v == 'fix':
        continue
    x = tk[tk['coll'] == v]
    mg = fx.merge(x, on=K, how='outer', suffixes=('_fix', '_var'), indicator=True)
    for _, r in mg[mg._merge != 'both'].iterrows():
        w = '_fix' if r._merge == 'left_only' else '_var'
        C.append(dict(variant=NAME[v], coll=v, change='only in fixed L1' if w == '_fix' else 'only in variant', sample=r['sample'],
                      evt=r.evt, pt=r['pt' + w], phEta=r['phEta' + w], phPhi=r['phPhi' + w], hwQual=r['hwQual' + w],
                      nStations=r['nStations' + w], stub_layers=r['stub_layers' + w], region=r['region' + w],
                      unmatched=r['unmatched' + w], mindr_tp=r['mindr_tp' + w]))
    same = mg[mg._merge == 'both']
    d = same[(same.hwQual_fix != same.hwQual_var) | (same.stub_layers_fix.astype(str) != same.stub_layers_var.astype(str))]
    for _, r in d.iterrows():
        C.append(dict(variant=NAME[v], coll=v, change='same track, stubs or quality differ', sample=r['sample'], evt=r.evt,
                      pt=r.pt_fix, phEta=r.phEta_fix, phPhi=r.phPhi_fix, hwQual=f'{r.hwQual_fix}->{r.hwQual_var}',
                      nStations=f'{r.nStations_fix}->{r.nStations_var}', stub_layers=f'{r.stub_layers_fix}->{r.stub_layers_var}',
                      region=r.region_fix, unmatched=r.unmatched_fix, mindr_tp=r.mindr_tp_fix))
C = pd.DataFrame(C)
C.to_csv(f'{TAB}/tkmu_changes_vs_fixed.csv', index=False, float_format='%.4f')

# truth muons whose found flag differs from fixed in any variant
fc = [f'{v}_found' for v in V]
pm = tr[(tr.prompt == 1) & (tr[fc].ne(tr['fix_found'], axis=0).any(axis=1))]
pm[['sample', 'evt', 'itp', 'pt', 'eta', 'phi', 'prompt'] + fc + [f'{v}_nst' for v in V]].to_csv(f'{TAB}/truth_muon_changes.csv', index=False, float_format='%.4f')

# all truth muons with any found flag, per variant (for re-checks)
tr[['sample', 'evt', 'itp', 'pt', 'eta', 'phi', 'prompt'] + fc + [f'{v}_nst' for v in V]].to_csv(f'{TAB}/truth_muons_all.csv', index=False, float_format='%.5f')
tk.to_csv(f'{TAB}/tkmu_all.csv', index=False, float_format='%.5f')

say('\nFOUND'); say(F[['selection', 'coll', 'k', 'n', 'delta_vs_fixed', 'gained_vs_fixed', 'lost_vs_fixed']].to_string(index=False))
say('\nSTUDIED'); say(pd.DataFrame(S)[['group', 'coll', 'k', 'n']].to_string(index=False))
say('\nUNMATCHED'); say(U[['sample', 'coll', 'n_tkmu', 'unmatched', 'd_unmatched', 'unmatched_barrel', 'unmatched_overlap', 'unmatched_endcap', 'unmatched_pt_gt5']].to_string(index=False))
say('\nTRUTH MUON CHANGES'); say(pm[['sample', 'evt', 'itp', 'pt', 'eta'] + fc].to_string(index=False))
say('\nTKMU CHANGES (counts; full list in tables/tkmu_changes_vs_fixed.csv)'); say(C.groupby(['sample', 'coll', 'change', 'unmatched']).size().to_string())
say('\nTKMU CHANGES, fixed-L1 variants only'); say(C[C['coll'] != 'rel'].to_string(index=False))

# ---------------- plot: truth pT of found prompt barrel BsToMuMu muons per variant, with under/overflow
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
cols = {'rel': '#7f7f7f', 'fix': '#000000', 'c1': '#1f77b4', 'c2': '#d62728', 'c3': '#2ca02c', 'c4': '#9467bd'}
edges = np.arange(2, 10.01, 1.0)
lo_e, hi_e = edges[0], edges[-1]
t = tr[sel['BsToMuMu prompt barrel all pT']]
fig, ax = plt.subplots(figsize=(9, 5.4))
xs = np.arange(len(edges) + 1)  # underflow, bins, overflow


def h3(p):
    p = np.asarray(p)
    uf, of = int((p < lo_e).sum()), int((p >= hi_e).sum())
    h = np.histogram(p[(p >= lo_e) & (p < hi_e)], edges)[0]
    return np.concatenate([[uf], h, [of]]), uf, of


ya, ufa, ofa = h3(t.pt.values)
ax.bar(xs, ya, width=0.92, color='#dddddd', edgecolor='#999999', label=f'all such truth muons  ({int(ya.sum())}, under {ufa}, over {ofa})')
bw = 0.92 / len(V)
for i, v in enumerate(V):
    y, uf, of = h3(t[t[f'{v}_found'] == 1].pt.values)
    ax.bar(xs - 0.46 + bw * (i + 0.5), y, width=bw, color=cols[v], label=f'{NAME[v]}  ({int(y.sum())}, under {uf}, over {of})')
    ax.text(0.01, 0.97 - 0.05 * i, f'under {uf}', transform=ax.transAxes, color=cols[v], fontsize=8, va='top')
    ax.text(0.99, 0.97 - 0.05 * i, f'over {of}', transform=ax.transAxes, color=cols[v], fontsize=8, va='top', ha='right')
ax.set_ylim(0, max(ya) * 1.9)
ax.set_xticks(xs); ax.set_xticklabels([f'<{lo_e:g}'] + [f'{e:g}-{e + 1:g}' for e in edges[:-1]] + [f'>={hi_e:g}'], fontsize=8)
ax.set_xlabel('truth muon pT [GeV]  (first bin underflow, last bin overflow)')
ax.set_ylabel('prompt truth muons')
ax.set_title(f'Found BsToMuMu prompt barrel muons (|eta|<0.83, r_prod<1 cm, L1 tk muon dR<0.025), {nev["BsToMuMu"]} chosen events\n'
             f'all such muons n={len(t)} (events picked for fixed-L1 misses, not an efficiency). NOT CHECKED', fontsize=9)
ax.legend(fontsize=8, loc='upper center')
fig.tight_layout()
fig.savefig(f'{PLT}/found_prompt_barrel_pt_per_variant.png', dpi=130)
fig.savefig(f'{PLT}/found_prompt_barrel_pt_per_variant.pdf')
say('plot written')
