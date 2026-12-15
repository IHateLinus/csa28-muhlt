#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Choose the events to rerun (at most 20) and write the cmsRun inputs. NOT CHECKED.

Choice (for A. Yagil to confirm). All events of the "lost" group (10 muons, 9 events). Of the "miss2st" group, the 5 muons
in the first 100 events of the two stub-test-v2 files (00916ac8, 01be2cce; their stubs are already dumped there), plus 6 drawn
at random (numpy seed 20261214) from the miss2st muons in the 6 files of the lost group, not already chosen. Total 20 events.
The 2 muons that are in both groups (evt 166484, 103403) count once.
Input  out/selected.csv (select_muons.py). run and lumi are read from the probe v13 ntuple (tree probe/t, entry ie).
Output out/events_<job>.txt  (line: run:lumi:evt), out/inputs_<job>.txt (RAW paths), out/chosen.csv (muons studied).
usage: make_event_lists.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd, uproot

out = sys.argv[1]
RAW = ('/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValBsToMuMu_14TeV/GEN-SIM-DIGI-RAW/'
       'PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000/')
NT = '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/'
V2 = ['00916ac8-620f-4370-8ab7-ce7fa6aae2a3', '01be2cce-a64f-4fb8-b8a8-2afccad24c73']

s = pd.read_csv(os.path.join(out, 'selected.csv'))
assert (s['sample'] == 'BsToMuMu').all()
lost = s[s.group == 'lost']
miss = s[s.group == 'miss2st']
lost_keys = set(zip(lost.rawid, lost.evt))
m_v2 = miss[miss.rawid.isin(V2) & (miss.ie < 100)]
pool = miss[miss.rawid.isin(set(lost.rawid)) & ~pd.Series(list(zip(miss.rawid, miss.evt)), index=miss.index).isin(lost_keys)]
rng = np.random.default_rng(20261214)
m_rand = pool.loc[sorted(rng.choice(pool.index.values, 6, replace=False))]
chosen = pd.concat([lost, m_v2, m_rand])
chosen['why_chosen'] = ['lost'] * len(lost) + ['miss2st v2 file'] * len(m_v2) + ['miss2st random'] * len(m_rand)
# muons of the lost group that are also miss2st
both = set(zip(miss.rawid, miss.evt)) & lost_keys
chosen['also_miss2st'] = [int((r, e) in both) for r, e in zip(chosen.rawid, chosen.evt)]
ev = chosen[['rawid', 'ie', 'evt']].drop_duplicates()
print('events', len(ev), 'muons', len(chosen), 'pool for random', len(pool))
assert len(ev) <= 20
rl = {}
for rawid, g in ev.groupby('rawid'):
    a = uproot.open(NT + rawid + '.root')['probe/t'].arrays(['run', 'lumi', 'evt'], library='np')
    for ie, evt in zip(g.ie, g.evt):
        assert a['evt'][ie] == evt, (rawid, ie, evt)
        rl[(rawid, evt)] = (int(a['run'][ie]), int(a['lumi'][ie]))
chosen['run'] = [rl[(r, e)][0] for r, e in zip(chosen.rawid, chosen.evt)]
chosen['lumi'] = [rl[(r, e)][1] for r, e in zip(chosen.rawid, chosen.evt)]
chosen.to_csv(os.path.join(out, 'chosen.csv'), index=False)
jobs = {'lost': chosen[chosen.why_chosen == 'lost'], 'miss': chosen[chosen.why_chosen != 'lost']}
for j, c in jobs.items():
    e = c[['rawid', 'run', 'lumi', 'evt']].drop_duplicates()
    with open(os.path.join(out, f'events_{j}.txt'), 'w') as f:
        f.write(','.join(f'{r}:{l}:{v}' for r, l, v in zip(e.run, e.lumi, e.evt)) + '\n')
    with open(os.path.join(out, f'inputs_{j}.txt'), 'w') as f:
        f.write(','.join('file:' + RAW + r + '.root' for r in sorted(set(e.rawid))) + '\n')
    print(j, len(e), 'events in', len(set(e.rawid)), 'files')
print(chosen[['why_chosen', 'also_miss2st', 'rawid', 'ie', 'run', 'lumi', 'evt', 'itp', 'pt', 'eta', 'phi', 'nst_dt', 'dtseg_st']].to_string())
