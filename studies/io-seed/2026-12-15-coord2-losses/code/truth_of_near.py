#!/usr/bin/env python3
"""coord2-losses: add to out/near_tkmu.csv the truth match of each nearby tracker muon (mindr_tp, unmatched from part 3
tkmu_all) and whether the same tracker muon (job, evt, hwPt, hwEta, hwPhi) exists in the other variant. NOT CHECKED."""
import pandas as pd
k = pd.read_csv('/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test/tables-all/tkmu_all.csv.gz',
                usecols=['job', 'evt', 'coll', 'hwPt', 'hwEta', 'hwPhi', 'mindr_tp', 'unmatched'])
k['j8'] = k.job.str.split('/').str[1].str[:8]
n = pd.read_csv('out/near_tkmu.csv')
m = n.merge(k.drop(columns='job'), left_on=['job', 'evt', 'coll', 'hwPt', 'hwEta', 'hwPhi'],
            right_on=['j8', 'evt', 'coll', 'hwPt', 'hwEta', 'hwPhi'], how='left')
K = ['job', 'evt', 'hwPt', 'hwEta', 'hwPhi']
sets = {o: set(map(tuple, k[k['coll'] == o][['j8', 'evt', 'hwPt', 'hwEta', 'hwPhi']].values)) for o in ('fix', 'c1')}
m['in_other_variant'] = [tuple(r[K]) in sets['fix' if r['coll'] == 'c1' else 'c1'] for _, r in m.iterrows()]
pd.set_option('display.width', 250)
print(m[['job', 'evt', 'coll', 'dr', 'hwPt', 'hwQual', 'nStations', 'stub_layers', 'nMatches', 'mindr_tp', 'unmatched', 'in_other_variant']].to_string(index=False))
m.to_csv('out/near_tkmu_truth.csv', index=False)
