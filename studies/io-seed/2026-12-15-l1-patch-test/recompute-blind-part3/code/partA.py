#!/usr/bin/env python3
"""Independent check, Part A. Reads only the blind input folder and the truth probe files (6 branches)."""
import os, glob, sys
import numpy as np, pandas as pd, uproot
from scipy.stats import binomtest

IN = '/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/l1'
TRUTH = {'BsToMuMu': '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV',
         'MinBias': '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV'}
OUT = '/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/check/out'
VARS = ['P', 'R', 'K', 'M', 'T', 'W']
DR = 0.025

def sp(g, l):
    n = g + l
    return 1.0 if n == 0 else binomtest(int(g), int(n), 0.5).pvalue

def region(aeta):
    return np.where(aeta < 0.83, 'barrel', np.where(aeta < 1.24, 'overlap', np.where(aeta < 2.4, 'endcap', 'out')))

checks = []
truth_rows = []   # per truth muon (all, no cuts), with found flags
mu_rows = []      # per tracker muon, with unmatched flag (all truth) and (|eta|<2.4 truth)
for sample in ['BsToMuMu', 'MinBias']:
    files = sorted(glob.glob(f'{IN}/{sample}/*_tkmu.csv'))
    nev_tot = 0
    for fn in files:
        fid = os.path.basename(fn)[:-len('_tkmu.csv')]
        mu = pd.read_csv(fn)
        ev = pd.read_csv(f'{IN}/{sample}/{fid}_events.csv')
        evset = set(ev.evt.tolist())
        if len(evset) != len(ev): checks.append(f'DUP events in list {sample} {fid}')
        bad = set(mu.evt) - evset
        if bad: checks.append(f'tkmu evt not in list {sample} {fid}: {len(bad)}')
        badc = set(mu.coll) - set(VARS)
        if badc: checks.append(f'unknown coll {badc} in {fid}')
        t = uproot.open(f'{TRUTH[sample]}/{fid}.root')['probe/t'].arrays(
            ['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'], library='ak')
        tev = np.asarray(t['evt']).astype(np.int64)
        sel = np.isin(tev, list(evset))
        # each listed event exactly one entry
        u, c = np.unique(tev[sel], return_counts=True)
        if len(u) != len(evset) or (c != 1).any():
            checks.append(f'TRUTH entry count problem {sample} {fid}: listed {len(evset)} found {len(u)} max mult {c.max() if len(c) else 0}')
        nev_tot += len(evset)
        tt = t[sel]
        import awkward as ak
        cnt = ak.num(tt['tp_pt'])
        T = pd.DataFrame({'evt': np.repeat(np.asarray(tt['evt']).astype(np.int64), np.asarray(cnt)),
                          'pt': ak.to_numpy(ak.flatten(tt['tp_pt'])).astype(float),
                          'eta': ak.to_numpy(ak.flatten(tt['tp_eta'])).astype(float),
                          'phi': ak.to_numpy(ak.flatten(tt['tp_phi'])).astype(float),
                          'vx': ak.to_numpy(ak.flatten(tt['tp_vx'])).astype(float),
                          'vy': ak.to_numpy(ak.flatten(tt['tp_vy'])).astype(float)})
        T['idx'] = T.groupby('evt').cumcount()
        T['sample'] = sample; T['file'] = fid
        # match per event
        tg = {e: g for e, g in T.groupby('evt')}
        found = {v: np.zeros(len(T), bool) for v in VARS}
        unm_all = np.ones(len(mu), bool); unm_eta = np.ones(len(mu), bool)
        Tpos = {e: g.index.values for e, g in T.groupby('evt')}
        for e, mg in mu.groupby('evt'):
            if e not in tg: continue
            g = tg[e]
            dphi = mg.phPhi.values[:, None] - g.phi.values[None, :]
            dphi = (dphi + np.pi) % (2 * np.pi) - np.pi
            deta = mg.phEta.values[:, None] - g.eta.values[None, :]
            m = np.hypot(deta, dphi) < DR   # [mu, truth]
            unm_all[mg.index.values] = ~m.any(axis=1)
            unm_eta[mg.index.values] = ~(m & (np.abs(g.eta.values) < 2.4)[None, :]).any(axis=1)
            colls = mg.coll.values
            for v in VARS:
                rows = colls == v
                if rows.any():
                    found[v][Tpos[e]] |= m[rows].any(axis=0)
        for v in VARS: T['f_' + v] = found[v]
        truth_rows.append(T)
        mu = mu.copy(); mu['sample'] = sample; mu['file'] = fid
        mu['unm'] = unm_all; mu['unm_eta24'] = unm_eta
        mu_rows.append(mu)
    checks.append(f'{sample}: {len(files)} files, {nev_tot} listed events')

T = pd.concat(truth_rows, ignore_index=True)
MU = pd.concat(mu_rows, ignore_index=True)
T.to_csv(f'{OUT}/truth_found.csv', index=False)
MU.to_csv(f'{OUT}/tkmu_unmatched.csv', index=False)

# duplicates of key within one variant
key = ['sample', 'file', 'evt', 'hwPt', 'hwEta', 'hwPhi']
d = MU.duplicated(key + ['coll'], keep=False).sum()
checks.append(f'tracker muons sharing (file,evt,hwPt,hwEta,hwPhi) within the same variant: {d}')
checks.append('tkmu per variant and sample:\n' + MU.groupby(['sample', 'coll']).size().unstack().to_string())

lines = []
# ---- 1 and 2
S = T[(T['sample'] == 'BsToMuMu') & (np.hypot(T.vx, T.vy) < 1) & (np.abs(T.eta) < 2.4) & (T.pt > 2)].copy()
S['reg'] = region(np.abs(S.eta))
bins = [(2, 3), (3, 4), (4, 5), (5, 10), (10, np.inf), (2, np.inf)]
bl = ['(2,3]', '(3,4]', '(4,5]', '(5,10]', '(10,inf)', 'all>2']
t1 = []; t2 = []
for reg in ['barrel', 'overlap', 'endcap', 'all']:
    for (lo, hi), lab in zip(bins, bl):
        c = S[(S.pt > lo) & (S.pt <= hi)]
        if reg != 'all': c = c[c.reg == reg]
        row = {'region': reg, 'pt': lab, 'n': len(c)}
        for v in VARS: row[v] = int(c['f_' + v].sum())
        t1.append(row)
        for v in VARS:
            if v == 'R': continue
            g = int((c['f_' + v] & ~c.f_R).sum()); l = int((~c['f_' + v] & c.f_R).sum())
            t2.append({'region': reg, 'pt': lab, 'variant': v, 'n': len(c), 'found_R': int(c.f_R.sum()),
                       'found_v': int(c['f_' + v].sum()), 'gained': g, 'lost': l, 'p': sp(g, l)})
t1 = pd.DataFrame(t1); t2 = pd.DataFrame(t2)
t1.to_csv(f'{OUT}/table1_found.csv', index=False); t2.to_csv(f'{OUT}/table2_gain_loss.csv', index=False)

# ---- 3
def t3(unmcol):
    rows = []
    for sample in ['BsToMuMu', 'MinBias']:
        M = MU[MU['sample'] == sample]
        for reg in ['all', 'barrel']:
            Mr = M if reg == 'all' else M[np.abs(M.phEta) < 0.83]
            row = {'sample': sample, 'region': reg}
            for v in VARS: row['unm_' + v] = int(Mr[(Mr.coll == v) & Mr[unmcol]].shape[0])
            rows.append(row)
    out = []
    for sample in ['BsToMuMu', 'MinBias']:
        M = MU[MU['sample'] == sample]
        Rkeys = set(map(tuple, M[M.coll == 'R'][key].values))
        for v in VARS:
            if v == 'R': continue
            Vkeys = set(map(tuple, M[M.coll == v][key].values))
            for reg in ['all', 'barrel']:
                Mr = M if reg == 'all' else M[np.abs(M.phEta) < 0.83]
                Vu = Mr[(Mr.coll == v) & Mr[unmcol]]; Ru = Mr[(Mr.coll == 'R') & Mr[unmcol]]
                new = int(sum(k not in Rkeys for k in map(tuple, Vu[key].values)))
                gone = int(sum(k not in Vkeys for k in map(tuple, Ru[key].values)))
                out.append({'sample': sample, 'region': reg, 'variant': v, 'unm_R': len(Ru), 'unm_v': len(Vu),
                            'new': new, 'gone': gone, 'p': sp(new, gone)})
    return pd.DataFrame(rows), pd.DataFrame(out)
t3a, t3b = t3('unm'); t3a.to_csv(f'{OUT}/table3_unmatched.csv', index=False); t3b.to_csv(f'{OUT}/table3_new_gone.csv', index=False)
t3a2, t3b2 = t3('unm_eta24')
t3a2.to_csv(f'{OUT}/table3_unmatched_truthEta24.csv', index=False); t3b2.to_csv(f'{OUT}/table3_new_gone_truthEta24.csv', index=False)

pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
fmt = lambda df: df.to_string(index=False, float_format=lambda x: f'{x:.3g}')
with open(f'{OUT}/partA.txt', 'w') as f:
    f.write('CHECKS\n' + '\n'.join(checks) + '\n\n')
    f.write('TABLE 1 found counts (k), n = prompt BsToMuMu truth muons\n' + fmt(t1) + '\n\n')
    f.write('TABLE 2 gained/lost vs R\n' + fmt(t2) + '\n\n')
    f.write('TABLE 3a unmatched tracker muons (truth of any pT, origin, eta)\n' + fmt(t3a) + '\n\n')
    f.write('TABLE 3b new/gone vs R\n' + fmt(t3b) + '\n\n')
    f.write('TABLE 3a-alt unmatched, truth restricted to |eta|<2.4\n' + fmt(t3a2) + '\n\n')
    f.write('TABLE 3b-alt\n' + fmt(t3b2) + '\n')
print(open(f'{OUT}/partA.txt').read())
