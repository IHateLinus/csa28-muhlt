#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Truth of the premuons that won the cleaning against a studied muon. NOT CHECKED.
A winner kept in cleanAll is a fixed L1 tracker muon in the output, so the probe v13 ntuple has the truth of its L1 track
(l1tkfix_tp_pdg from TTTrackAssociationMap, 0 when the L1 track has no truth match). Matched by phPt, phEta (|d| < 1e-3).
usage: winners_truth.py <outdir>   writes out/cleaning_winners_truth.csv
"""
import sys, os
import numpy as np, pandas as pd, uproot

out = sys.argv[1]
NT = '/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/'
cc = pd.read_csv(os.path.join(out, 'cleaning_competitors.csv'))
ch = pd.read_csv(os.path.join(out, 'chosen.csv')).rename(columns={'why_chosen': 'why'})
w = cc[(cc.coll == 'fix') & (cc.other_decision == 'kept')].merge(ch[['why', 'evt', 'itp', 'rawid', 'ie']], on=['why', 'evt', 'itp'])
res = []
for _, r in w.iterrows():
    a = uproot.open(NT + r.rawid + '.root')['probe/t'].arrays(['l1tkfix_pt', 'l1tkfix_eta', 'l1tkfix_tp', 'l1tkfix_tp_pdg', 'l1tkfix_nst'],
                                                             entry_start=int(r.ie), entry_stop=int(r.ie) + 1, library='np')
    pt, eta = np.asarray(a['l1tkfix_pt'][0]), np.asarray(a['l1tkfix_eta'][0])
    k = np.where((abs(pt - r.other_pt) < 1e-3) & (abs(eta - r.other_eta) < 1e-3))[0]
    if len(k) == 1:
        k = k[0]
        res.append(dict(evt=r.evt, itp=r.itp, winner_pt=r.other_pt, winner_eta=r.other_eta, winner_quality=r.other_quality,
                        own_quality=r.own_quality, l1trk_tp=int(a['l1tkfix_tp'][0][k]), l1trk_pdg=int(a['l1tkfix_tp_pdg'][0][k]),
                        nst=int(a['l1tkfix_nst'][0][k])))
    else:
        res.append(dict(evt=r.evt, itp=r.itp, winner_pt=r.other_pt, winner_eta=r.other_eta, note=f'{len(k)} matches in ntuple'))
df = pd.DataFrame(res)
df.to_csv(os.path.join(out, 'cleaning_winners_truth.csv'), index=False)
print(df.to_string())
