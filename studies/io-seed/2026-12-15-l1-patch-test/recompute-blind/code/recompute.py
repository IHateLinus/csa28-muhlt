#!/usr/bin/env python3
"""Blind recompute of found/gained/lost and unmatched counts. Own code, 15 Dec 2026."""
import os, math, sys
import numpy as np, pandas as pd, uproot

D = os.path.expanduser('~/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/recompute-blind')
INP, OUT = D + '/input', D + '/out'
JOBS = {
 'BsToMuMu-f1-100': '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root',
 'BsToMuMu-f2-100': '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/01be2cce-a64f-4fb8-b8a8-2afccad24c73.root',
 'MinBias-f1-100':  '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV/001505d3-c952-49ad-821a-d7f30aced04c.root',
}
VARS = ['P', 'R', 'K', 'M', 'T', 'W']
DR = 0.025

def signp(a, b):
    n = a + b
    if n == 0: return 1.0
    k = min(a, b)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, p)

def region(aeta):
    return np.where(aeta < 0.83, 'barrel', np.where(aeta < 1.24, 'overlap', np.where(aeta <= 2.4, 'endcap', 'out')))

def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi

truth_rows, tk_all = [], []
print('=== checks: events and ntuple entries ===')
for job, path in JOBS.items():
    ev = pd.read_csv(f'{INP}/{job}_events.csv')['evt'].to_numpy()
    tk = pd.read_csv(f'{INP}/{job}_tkmu.csv', dtype={'stub_layers': str, 'stub_types': str})
    tk['job'] = job
    print(f'{job}: events listed {len(ev)} unique {len(np.unique(ev))}; tkmu rows {len(tk)}; colls {tk.coll.value_counts().to_dict()}')
    notin = set(tk.evt) - set(ev)
    print(f'  tkmu evts not in event list: {len(notin)}')
    t = uproot.open(path)['probe/t'].arrays(['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'], library='ak')
    tevt = np.asarray(t['evt'])
    cnt = {e: int((tevt == e).sum()) for e in ev}
    bad = {e: c for e, c in cnt.items() if c != 1}
    print(f'  ntuple entries total {len(tevt)}; listed events with count != 1: {bad if bad else "none"}')
    for i in np.where(np.isin(tevt, ev))[0]:
        for j in range(len(t['tp_pt'][i])):
            truth_rows.append(dict(job=job, evt=int(tevt[i]), tidx=j, pt=float(t['tp_pt'][i][j]), eta=float(t['tp_eta'][i][j]),
                                   phi=float(t['tp_phi'][i][j]), vx=float(t['tp_vx'][i][j]), vy=float(t['tp_vy'][i][j])))
    tk_all.append(tk)
tr = pd.DataFrame(truth_rows)
tk = pd.concat(tk_all, ignore_index=True)
tk = tk[tk.coll.isin(VARS)].reset_index(drop=True)
tr['rxy'] = np.hypot(tr.vx, tr.vy)
tr['prompt'] = tr.rxy < 1.0
tr['region'] = region(tr.eta.abs().to_numpy())
tk['region'] = region(tk.phEta.abs().to_numpy())
print('truth muons per job (all, before cuts):', tr.groupby('job').size().to_dict())

# found per truth muon per variant
for v in VARS:
    tr['f_' + v] = False
tk['matched'] = False
tkg = {k: g for k, g in tk.groupby(['job', 'evt'])}
for (job, evt), g in tr.groupby(['job', 'evt']):
    m = tkg.get((job, evt))
    if m is None: continue
    deta = g.eta.to_numpy()[:, None] - m.phEta.to_numpy()[None, :]
    dp = dphi(g.phi.to_numpy()[:, None], m.phPhi.to_numpy()[None, :])
    close = np.hypot(deta, dp) < DR
    tk.loc[m.index[close.any(axis=0)], 'matched'] = True   # any truth, any pt/eta/origin
    for v in VARS:
        sel = (m.coll == v).to_numpy()
        tr.loc[g.index, 'f_' + v] = close[:, sel].any(axis=1)
tr.to_csv(f'{OUT}/truth_found.csv', index=False)
tk.to_csv(f'{OUT}/tkmu_matched.csv', index=False)

# ---- 1 and 2
bs = tr[tr.job.str.startswith('BsToMuMu') & tr.prompt & (tr.eta.abs() <= 2.4)]
print(f'\nprompt BsToMuMu truth muons with |eta|<=2.4: {len(bs)} (of {int(tr.job.str.startswith("BsToMuMu").sum())} total truth)')
ae = bs.eta.abs()
rows = [
 ('barrel 2<pT<=3', (bs.region == 'barrel') & (bs.pt > 2) & (bs.pt <= 3)),
 ('barrel 3<pT<=4', (bs.region == 'barrel') & (bs.pt > 3) & (bs.pt <= 4)),
 ('barrel 4<pT<=5', (bs.region == 'barrel') & (bs.pt > 4) & (bs.pt <= 5)),
 ('barrel 5<pT<=10', (bs.region == 'barrel') & (bs.pt > 5) & (bs.pt <= 10)),
 ('barrel pT>10', (bs.region == 'barrel') & (bs.pt > 10)),
 ('barrel all pT', bs.region == 'barrel'),
 ('overlap all pT', bs.region == 'overlap'),
 ('endcap all pT', bs.region == 'endcap'),
 ('|eta|<=2.4 3<pT<=5', (bs.pt > 3) & (bs.pt <= 5)),
 ('|eta|<=2.4 all pT', ae <= 2.4),
]
t1, t2, lists = [], [], []
for name, sel in rows:
    s = bs[sel]
    r = dict(row=name, n=len(s))
    for v in VARS: r[v] = int(s['f_' + v].sum())
    t1.append(r)
    for v in VARS:
        if v == 'R': continue
        gmask = s['f_' + v] & ~s['f_R']; lmask = ~s['f_' + v] & s['f_R']
        g, l = int(gmask.sum()), int(lmask.sum())
        t2.append(dict(row=name, variant=v, gained=g, lost=l, p=round(signp(g, l), 4)))
        if name == '|eta|<=2.4 all pT':
            for kind, mk in (('gained', gmask), ('lost', lmask)):
                for _, x in s[mk].iterrows():
                    lists.append(dict(variant=v, kind=kind, job=x.job, evt=x.evt, tidx=x.tidx, pt=round(x.pt, 3), eta=round(x.eta, 3), region=x.region))
t1 = pd.DataFrame(t1); t2 = pd.DataFrame(t2); lists = pd.DataFrame(lists)
t1.to_csv(f'{OUT}/t1_found.csv', index=False); t2.to_csv(f'{OUT}/t2_gained_lost.csv', index=False); lists.to_csv(f'{OUT}/t2_lists.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
print('\n=== Table 1: found k per variant out of n ==='); print(t1.to_string(index=False))
print('\n=== Table 2: gained/lost vs R ==='); print(t2.pivot(index='row', columns='variant', values=['gained', 'lost', 'p']).reindex([r[0] for r in rows]).to_string())
print('\n=== Lists of gained/lost (all |eta|<=2.4 all pT; every row-specific one is a subset) ==='); print(lists.to_string(index=False) if len(lists) else 'none')

# ---- 3
tk['sample'] = np.where(tk.job.str.startswith('BsToMuMu'), 'BsToMuMu', 'MinBias')
tk['key'] = list(zip(tk.job, tk.evt, tk.hwPt, tk.hwEta, tk.hwPhi))
um = tk[~tk.matched]
t3 = []
for smp in ['BsToMuMu', 'MinBias']:
    for reg in ['all', 'barrel', 'overlap', 'endcap', 'out']:
        u = um[um['sample'] == smp]
        if reg != 'all': u = u[u.region == reg]
        r = dict(sample=smp, region=reg)
        for v in VARS: r[v] = int((u.coll == v).sum())
        t3.append(r)
t3 = pd.DataFrame(t3); t3.to_csv(f'{OUT}/t3_unmatched.csv', index=False)
print('\n=== Table 3a: unmatched tracker muons per variant (region by |phEta|; out = |phEta|>2.4) ==='); print(t3.to_string(index=False))
keys = {v: set(tk[tk.coll == v].key) for v in VARS}
t3b = []
for smp in ['BsToMuMu', 'MinBias']:
    for reg in ['all', 'barrel', 'overlap', 'endcap']:
        u = um[um['sample'] == smp]
        if reg != 'all': u = u[u.region == reg]
        uR = u[u.coll == 'R']
        for v in VARS:
            if v == 'R': continue
            uv = u[u.coll == v]
            new = int((~uv.key.isin(keys['R'])).sum()); gone = int((~uR.key.isin(keys[v])).sum())
            t3b.append(dict(sample=smp, region=reg, variant=v, new=new, gone=gone, p=round(signp(new, gone), 4)))
t3b = pd.DataFrame(t3b); t3b.to_csv(f'{OUT}/t3_new_gone.csv', index=False)
print('\n=== Table 3b: unmatched new/gone vs R ==='); print(t3b.to_string(index=False))

# ---- 4 oddities
print('\n=== checks / oddities ===')
dup = tk[tk.duplicated(['job', 'evt', 'coll', 'hwPt', 'hwEta', 'hwPhi'], keep=False)]
print('duplicate (job,evt,coll,hwPt,hwEta,hwPhi) rows:', len(dup), dup.groupby(['job', 'coll']).size().to_dict())
dupi = tk[tk.duplicated(['job', 'evt', 'coll', 'idx'], keep=False)]
print('duplicate (job,evt,coll,idx) rows:', len(dupi))
# same key -> same phEta/phPhi across variants?
cons = tk.groupby('key').agg(ne=('phEta', 'nunique'), np_=('phPhi', 'nunique'), nm=('matched', 'nunique'))
print('keys with >1 distinct phEta:', int((cons['ne'] > 1).sum()), ' >1 phPhi:', int((cons['np_'] > 1).sum()), ' mixed matched flag:', int((cons['nm'] > 1).sum()))
# events with no tkmu in one variant only
for job in JOBS:
    ev = pd.read_csv(f'{INP}/{job}_events.csv')['evt']
    has = {v: set(tk[(tk.job == job) & (tk.coll == v)].evt) for v in VARS}
    allv = pd.DataFrame({v: ev.isin(has[v]) for v in VARS})
    nonone = (~allv.any(axis=1)).sum()
    print(f'{job}: events with no tkmu in any variant {int(nonone)}; per variant events w/o tkmu', {v: int((~allv[v]).sum()) for v in VARS})
    odd = allv[(~allv).any(axis=1) & allv.any(axis=1)]
    for i, rr in odd.iterrows():
        print(f'   evt {ev[i]}: missing in', [v for v in VARS if not rr[v]])
print('tkmu counts per variant per job:'); print(tk.groupby(['job', 'coll']).size().unstack().to_string())
# tkmu identical across variants?
for v in VARS:
    if v == 'R': continue
    print(f'{v}: keys in {v} not in R {len(keys[v]-keys["R"])}, in R not in {v} {len(keys["R"]-keys[v])}, common {len(keys[v]&keys["R"])}')
print('truth with |eta|>2.4 dropped (BsToMuMu prompt):', int((tr.job.str.startswith('BsToMuMu') & tr.prompt & (tr.eta.abs() > 2.4)).sum()))
print('truth pT exactly on an edge (2,3,4,5,10):', int(tr.pt.isin([2, 3, 4, 5, 10]).sum()), '; |eta| on edge:', int(tr.eta.abs().isin([0.83, 1.24, 2.4]).sum()))
print('nonprompt BsToMuMu truth (|eta|<=2.4):', int((tr.job.str.startswith('BsToMuMu') & ~tr.prompt & (tr.eta.abs() <= 2.4)).sum()))
print('NaN in phEta/phPhi:', int(tk.phEta.isna().sum()), int(tk.phPhi.isna().sum()))
print('prompt BsToMuMu truth (|eta|<=2.4) with pT<=2:', int((bs.pt <= 2).sum()), ' found by any variant:', int(bs[bs.pt <= 2][['f_' + v for v in VARS]].any(axis=1).sum()))
print('prompt BsToMuMu truth (|eta|<=2.4) pT range: %.3f to %.3f' % (bs.pt.min(), bs.pt.max()))
# found-count consistency: one tkmu matched to >1 truth?
nm = []
for (job, evt), g in tk[tk.job.str.startswith('BsToMuMu')].groupby(['job', 'evt']):
    t = tr[(tr.job == job) & (tr.evt == evt)]
    if len(t) == 0: continue
    d = np.hypot(g.phEta.to_numpy()[:, None] - t.eta.to_numpy()[None, :], dphi(g.phPhi.to_numpy()[:, None], t.phi.to_numpy()[None, :]))
    nm.append(int(((d < DR).sum(axis=1) > 1).sum()))
print('BsToMuMu tkmu (all variants) within dR<0.025 of >1 truth muon:', sum(nm))
print('truth muons in same event closer than 0.05 to each other (BsToMuMu, prompt, |eta|<=2.4):', end=' ')
c = 0
for (job, evt), g in bs.groupby(['job', 'evt']):
    e, p = g.eta.to_numpy(), g.phi.to_numpy()
    d = np.hypot(e[:, None] - e[None, :], dphi(p[:, None], p[None, :]))
    c += int(((d < 0.05).sum() - len(e)) // 2)
print(c)
print('unmatched new/gone key consistency: R-unmatched keys whose twin in another variant is matched ->', int((cons['nm'] > 1).sum()))
