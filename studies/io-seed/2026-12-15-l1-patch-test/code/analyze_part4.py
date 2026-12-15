#!/usr/bin/env python3
"""l1-patch-test part 4 (15 Dec 2026): variants fix, c1, c1w, c1b, c1wb. Copy of analyze_all.py; the reference variant REF
(fix or c1) is the 4th argument and replaces the fixed L1 in every "vs fixed" column. NOT CHECKED.
Same definitions as analyze.py:
  Truth = probe v13 ntuple tp_ of the same files. Prompt = production radius < 1 cm.
  Region by |tp_eta| for truth, |phEta| for tk muons. barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4 (truth above 2.4 dropped
  from found tables).
  Found = L1 tk muon (phEta, phPhi) within dR < 0.025 of the truth direction. Unmatched = tk muon with no tp within dR < 0.025.
  Same tk muon in two variants = same (sample, file, event, hwPt, hwEta, hwPhi).
Sign test = two-sided binomial on gained vs lost (paired, vs fixed L1).
usage: analyze_part4.py <outdir unused> <tabdir> <plotdir> <REF: fix|c1>"""
import sys
import numpy as np, pandas as pd, uproot
from scipy.stats import beta, binomtest

out, TAB, PLT, REF = sys.argv[1:5]
PROBE = '/ceph/users/yagil/muhlt/probe-v13-prod-v1'
SIG = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-signal-samples/out/truth.csv.gz'
# part 3: every file of out-patch/all/<sample>/, BsToMuMu file index = position in the signal-samples study file list
import glob, os
ALL = '/ceph/users/yagil/muhlt/l1test/out-patch/part4'
SIGF = [l.split()[1] for l in open('/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-signal-samples/out/files_used.txt') if l.startswith('BsToMuMu ')]
SIGI = {os.path.basename(f).replace('.root', ''): i for i, f in enumerate(SIGF)}
JOBS = {}
for smp, ds in [('BsToMuMu', 'RelValBsToMuMu_14TeV'), ('MinBias', 'RelValMinBias_14TeV')]:
    for f in sorted(glob.glob(f'{ALL}/{smp}/*_tkmu.csv')):
        i = os.path.basename(f).replace('_tkmu.csv', '')
        JOBS[f'{smp}/{i}'] = (smp, f'{ds}/{i}.root', SIGI[i] if smp == 'BsToMuMu' else None)
V = ['fix', 'c1', 'c1w', 'c1b', 'c1wb']
NAME = {'fix': 'fixed L1', 'c1': 'fixed L1 + coord2 scale', 'c1w': 'c1 + barrel coord2 window cap x2',
        'c1b': 'c1 + keep both on ties', 'c1wb': 'c1 + window x2 + keep both'}
DR = 0.025
log = open(f'{TAB}/analyze_log.txt', 'w')


def say(*x):
    s = ' '.join(str(y) for y in x)
    print(s); log.write(s + '\n')


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    return (beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.), (beta.ppf(0.84, k + 1, n - k) if k < n else 1.)


def region(a):
    a = abs(a)
    return 'barrel' if a < 0.83 else ('overlap' if a < 1.24 else ('endcap' if a < 2.4 else 'beyond2.4'))


def sign_p(g, l):
    return binomtest(g, g + l, 0.5).pvalue if g + l else 1.0


tk, tr, nev = [], [], {}
for tag, (smp, f, ifile) in JOBS.items():
    t = pd.read_csv(f'{ALL}/{tag}_tkmu.csv', dtype={'stub_layers': str, 'stub_types': str})
    t = t[t['coll'].isin(V)].assign(sample=smp, job=tag)
    tk.append(t)
    ev = set(pd.read_csv(f'{ALL}/{tag}_stubs.csv').evt)
    nev[tag] = len(ev)
    a = uproot.open(f'{PROBE}/{f}')['probe/t'].arrays(['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'], library='np')
    seen = set()
    for ie, e in enumerate(a['evt']):
        if int(e) in ev:
            seen.add(int(e))
            for i in range(len(a['tp_pt'][ie])):
                tr.append(dict(sample=smp, job=tag, file=ifile, evt=int(e), itp=i, pt=float(a['tp_pt'][ie][i]), eta=float(a['tp_eta'][ie][i]),
                               phi=float(a['tp_phi'][ie][i]), prompt=int(np.hypot(a['tp_vx'][ie][i], a['tp_vy'][ie][i]) < 1.0)))
    say(f'{tag}: events {len(ev)}, with probe entry {len(seen)}')
    assert seen == ev
tk = pd.concat(tk, ignore_index=True)
tr = pd.DataFrame(tr)
NEV = {smp: sum(n for t, n in nev.items() if t.startswith(smp + '/')) for smp in ['BsToMuMu', 'MinBias']}
say('events', NEV, 'files', {smp: sum(t.startswith(smp + '/') for t in nev) for smp in ['BsToMuMu', 'MinBias']})

for v in V:
    tr[f'{v}_found'] = 0
tk['mindr_tp'] = np.inf
for (j, e), g in tk.groupby(['job', 'evt']):
    t = tr[(tr.job == j) & (tr.evt == e)]
    if not len(t):
        continue
    d = np.hypot(t.eta.values[:, None] - g.phEta.values[None, :], dphi(t.phi.values[:, None], g.phPhi.values[None, :]))
    tk.loc[g.index, 'mindr_tp'] = d.min(axis=0)
    for v in V:
        m = (g['coll'] == v).values
        if m.any():
            tr.loc[t.index, f'{v}_found'] = (np.where(m[None, :], d, np.inf).min(axis=1) < DR).astype(int)
tk['unmatched'] = (tk.mindr_tp >= DR).astype(int)
tk['region'] = [region(x) for x in tk.phEta]
tr['region'] = [region(x) for x in tr.eta]

# cross-check with the signal-samples study (same probe ntuples) for BsToMuMu
sig = pd.read_csv(SIG)
sig = sig[(sig['sample'] == 'BsToMuMu') & sig.file.isin(sorted(set(j[2] for j in JOBS.values() if j[2] is not None)))].set_index(['file', 'evt', 'itp'])
b = tr[tr['sample'] == 'BsToMuMu'].set_index(['file', 'evt', 'itp'])
b.index = b.index.set_levels(b.index.levels[0].astype(int), level=0)
common = b.index.intersection(sig.index)
for v in ['fix']:
    say(f'check {v}_found vs signal-samples study, {len(common)} of {len(b)} BsToMuMu tps in common: differing',
        int((b.loc[common, f'{v}_found'] != sig.loc[common, f'{v}_found']).sum()))

# ---------------- found tables
PB = [(2, 3), (3, 4), (4, 5), (3, 5), (5, 10), (10, 1e9), (2, 1e9), (0, 1e9)]
R = []
for smp in ['BsToMuMu', 'MinBias']:
    for rg in ['barrel', 'overlap', 'endcap', 'all |eta|<2.4']:
        for lo, hi in PB:
            m = (tr['sample'] == smp) & (tr.prompt == 1) & (tr.pt > lo) & (tr.pt <= hi)
            m &= (tr.region == rg) if rg != 'all |eta|<2.4' else (tr.eta.abs() < 2.4)
            t = tr[m]
            n = len(t)
            if n == 0:
                continue
            kf = int(t[f'{REF}_found'].sum())
            for v in V:
                k = int(t[f'{v}_found'].sum())
                g = int(((t[f'{v}_found'] == 1) & (t[f'{REF}_found'] == 0)).sum())
                l = int(((t[f'{v}_found'] == 0) & (t[f'{REF}_found'] == 1)).sum())
                c = cp(k, n)
                R.append(dict(sample=smp, region=rg, pt_lo=lo, pt_hi=hi if hi < 1e8 else np.inf, variant=NAME[v], coll=v, k=k, n=n,
                              frac=k / n, cp68_lo=c[0], cp68_hi=c[1], delta_vs_fixed=k - kf, gained=g, lost=l, sign_p=sign_p(g, l)))
F = pd.DataFrame(R)
F.to_csv(f'{TAB}/found.csv', index=False, float_format='%.4f')

# ---------------- unmatched tables, paired vs fixed
K = ['job', 'evt', 'hwPt', 'hwEta', 'hwPhi']
U, C = [], []
fx = tk[tk['coll'] == REF]
for smp in ['BsToMuMu', 'MinBias']:
    for v in V:
        x = tk[(tk['sample'] == smp) & (tk['coll'] == v)]
        fu = fx[(fx['sample'] == smp) & (fx.unmatched == 1)]
        xu = x[x.unmatched == 1]
        mg = fu[K + ['region']].merge(xu[K + ['region']], on=K, how='outer', indicator=True, suffixes=('_f', '_v'))
        for rg in ['barrel', 'overlap', 'endcap', 'beyond2.4', 'all']:
            sel = (lambda d, s: d[s] == rg) if rg != 'all' else (lambda d, s: d[s] == d[s])
            new = mg[(mg._merge == 'right_only')]; gone = mg[(mg._merge == 'left_only')]
            nn = int(sel(new, 'region_v').sum()); ng = int(sel(gone, 'region_f').sum())
            nu = int((xu.region == rg).sum()) if rg != 'all' else len(xu)
            U.append(dict(sample=smp, region=rg, variant=NAME[v], coll=v, n_events=NEV[smp], unmatched=nu, per_event=nu / NEV[smp],
                          delta_vs_fixed=nu - (int((fu.region == rg).sum()) if rg != 'all' else len(fu)),
                          new_vs_fixed=nn, gone_vs_fixed=ng, sign_p=sign_p(nn, ng),
                          unmatched_pt_gt5=int(((xu.pt > 5) & ((xu.region == rg) if rg != 'all' else True)).sum())))
        if v != REF:
            mm = fx[fx['sample'] == smp].merge(x, on=K, how='outer', suffixes=('_fix', '_var'), indicator=True)
            for _, r in mm[mm._merge != 'both'].iterrows():
                w = '_fix' if r._merge == 'left_only' else '_var'
                C.append(dict(variant=NAME[v], coll=v, change='only in fixed L1' if w == '_fix' else 'only in variant', sample=smp,
                              job=r.job, evt=r.evt, pt=r['pt' + w], phEta=r['phEta' + w], phPhi=r['phPhi' + w], hwQual=r['hwQual' + w],
                              nStations=r['nStations' + w], stub_layers=r['stub_layers' + w], region=r['region' + w],
                              unmatched=r['unmatched' + w], mindr_tp=r['mindr_tp' + w]))
U = pd.DataFrame(U)
U.to_csv(f'{TAB}/unmatched.csv', index=False, float_format='%.4f')
C = pd.DataFrame(C)
C.to_csv(f'{TAB}/tkmu_changes_vs_fixed.csv', index=False, float_format='%.4f')
fc = [f'{v}_found' for v in V]
tr[(tr.prompt == 1) & tr[fc].ne(tr[f'{REF}_found'], axis=0).any(axis=1)].to_csv(f'{TAB}/truth_muon_changes.csv', index=False, float_format='%.4f')
# ---------------- gained muons vs outside-in and the union (A. Yagil 15 Dec 08:21 "check if the added ones have been found by outside-in")
# Join with overall-eff run-20261215-0607 per_muon_overall.csv on (file name, evt, tp_index). OI, IO, EI as there.
# FIXME: a gained muon with OI == 0 and EI == 0 is counted as new to the union. The inside-out track pT, station and segment cuts
# are NOT reapplied with the new L1, so this is an upper bound on the union gain.
OV = '/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff/out/run-20261215-0607/per_muon_overall.csv'
ov = pd.read_csv(OV, usecols=['sample', 'file', 'evt', 'tp_index', 'trk_ok', 'OI', 'IO', 'EI', 'oi_reason', 'io_reason'])
ov = ov[ov['sample'] == 'BsToMuMu'].assign(fname=lambda d: d.file.str.replace('.root', '', regex=False))
b = tr[(tr['sample'] == 'BsToMuMu') & (tr.prompt == 1)].copy()
b['fname'] = b.job.str.split('/').str[1]
b = b.merge(ov.drop(columns=['sample', 'file']), left_on=['fname', 'evt', 'itp'], right_on=['fname', 'evt', 'tp_index'], how='left')
say(f'\nUNION CHECK: prompt BsToMuMu truth {len(b)}, joined to overall-eff {int(b.OI.notna().sum())} (the rest are outside its truth set, e.g. pT <= 3 or |eta| > 2.4)')
UR = []
for v in V:
    if v == REF:
        continue
    g = b[(b[f'{v}_found'] == 1) & (b[f'{REF}_found'] == 0)]
    for rg in ['barrel', 'overlap', 'endcap', 'all']:
        gg = g if rg == 'all' else g[g.region == rg]
        UR.append(dict(variant=NAME[v], coll=v, region=rg, gained=len(gg), in_overall_eff=int(gg.OI.notna().sum()),
                       found_by_outside_in=int((gg.OI == 1).sum()), new_to_union_upper=int(((gg.OI == 0) & (gg.EI == 0)).sum())))
    g.to_csv(f'{TAB}/gained_vs_outside_in_{v}.csv', index=False, float_format='%.4f')
UR = pd.DataFrame(UR)
UR.to_csv(f'{TAB}/gained_vs_outside_in.csv', index=False)
say(UR.to_string(index=False))
# ---------------- the c1 losses of part 3 (fix found, c1 not), how many each variant recovers
P3C = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/tables-all/truth_muon_changes.csv'
p3 = pd.read_csv(P3C)
p3 = p3[(p3['sample'] == 'BsToMuMu') & (p3.prompt == 1) & (p3.fix_found == 1) & (p3.c1_found == 0) & (p3.pt > 2) & (p3.eta.abs() < 2.4)]
p3 = p3[['job', 'evt', 'itp', 'pt', 'eta']]
lm = p3.merge(tr, on=['job', 'evt', 'itp'], how='left', suffixes=('', '_p4'))
say(f'\nPART-3 c1 LOSSES: {len(p3)} muons, joined {int(lm.fix_found.notna().sum())}')
say(lm[['job', 'evt', 'itp', 'pt', 'eta'] + [f'{v}_found' for v in V]].to_string(index=False))
say('recovered (found) per variant: ' + ', '.join(f'{v} {int(lm[f"{v}_found"].sum())}' for v in V))
lm.to_csv(f'{TAB}/part3_c1_losses_per_variant.csv', index=False, float_format='%.4f')
tr.to_csv(f'{TAB}/truth_muons_all.csv', index=False, float_format='%.5f')
tk.to_csv(f'{TAB}/tkmu_all.csv', index=False, float_format='%.5f')

pd.set_option('display.width', 250)
say('\nFOUND prompt BsToMuMu (k, n, gained/lost vs fixed, sign p)')
for rg in ['barrel', 'overlap', 'endcap', 'all |eta|<2.4']:
    f = F[(F['sample'] == 'BsToMuMu') & (F.region == rg)].copy()
    f['cell'] = f.apply(lambda r: f'{r.k}/{r.n}' + ('' if r.coll == REF else f' +{r.gained}-{r.lost} p{r.sign_p:.2g}'), axis=1)
    f['bin'] = f.pt_lo.astype(str) + '-' + f.pt_hi.astype(str)
    say(f'-- {rg}'); say(f.pivot_table(index='bin', columns='coll', values='cell', aggfunc='first', sort=False)[V].to_string())
say('\nFOUND prompt MinBias'); say(F[F['sample'] == 'MinBias'][['region', 'pt_lo', 'pt_hi', 'coll', 'k', 'n', 'gained', 'lost']].to_string(index=False))
say('\nUNMATCHED'); say(U[['sample', 'region', 'coll', 'unmatched', 'per_event', 'delta_vs_fixed', 'new_vs_fixed', 'gone_vs_fixed', 'sign_p', 'unmatched_pt_gt5']].to_string(index=False))
say('\nTKMU CHANGES vs fixed, counts'); say(C.groupby(['sample', 'coll', 'change', 'region', 'unmatched']).size().to_string() if len(C) else 'none')

# ---------------- plot: found prompt barrel BsToMuMu per truth pT bin, grouped bars, with under/overflow
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
cols = {'fix': '#000000', 'c1': '#1f77b4', 'c1w': '#ff7f0e', 'c1b': '#d62728', 'c1wb': '#9467bd'}
edges = np.array([2, 3, 4, 5, 6, 8, 10, 15, 20.])
lo_e, hi_e = edges[0], edges[-1]
t = tr[(tr['sample'] == 'BsToMuMu') & (tr.prompt == 1) & (tr.region == 'barrel')]
xs = np.arange(len(edges) + 1)


def h3(p):
    p = np.asarray(p)
    uf, of = int((p < lo_e).sum()), int((p >= hi_e).sum())
    return np.concatenate([[uf], np.histogram(p[(p >= lo_e) & (p < hi_e)], edges)[0], [of]]), uf, of


fig, ax = plt.subplots(figsize=(10, 5.8))
ya, ufa, ofa = h3(t.pt.values)
ax.bar(xs, ya, width=0.92, color='#e4e4e4', edgecolor='#999999', label=f'all such truth muons  ({int(ya.sum())}, under {ufa}, over {ofa})')
bw = 0.92 / len(V)
for i, v in enumerate(V):
    y, uf, of = h3(t[t[f'{v}_found'] == 1].pt.values)
    ax.bar(xs - 0.46 + bw * (i + 0.5), y, width=bw, color=cols[v], label=f'{NAME[v]}  ({int(y.sum())}, under {uf}, over {of})')
    ax.text(0.01, 0.97 - 0.045 * i, f'under {uf}', transform=ax.transAxes, color=cols[v], fontsize=8, va='top')
    ax.text(0.99, 0.97 - 0.045 * i, f'over {of}', transform=ax.transAxes, color=cols[v], fontsize=8, va='top', ha='right')
ax.set_ylim(0, max(ya) * 1.75)
ax.set_xticks(xs)
ax.set_xticklabels([f'<{lo_e:g}'] + [f'{a:g}-{b:g}' for a, b in zip(edges[:-1], edges[1:])] + [f'>={hi_e:g}'], fontsize=8)
ax.set_xlabel('truth muon pT [GeV]  (first bin underflow, last bin overflow)')
ax.set_ylabel('prompt truth muons')
ax.set_title(f'Found BsToMuMu prompt barrel muons (|eta|<0.83, r_prod<1 cm, L1 tk muon dR<0.025), all copied files, '
             f'{NEV["BsToMuMu"]} events\nper variant, part 4 variants. NOT CHECKED', fontsize=9)
ax.legend(fontsize=8, loc='upper center')
fig.tight_layout()
fig.savefig(f'{PLT}/found_prompt_barrel_pt_per_variant_part4.png', dpi=130)
fig.savefig(f'{PLT}/found_prompt_barrel_pt_per_variant_part4.pdf')
say('plot written')
