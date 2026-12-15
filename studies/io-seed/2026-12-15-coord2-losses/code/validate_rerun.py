#!/usr/bin/env python3
"""coord2-losses: the verbose rerun's fix and c1 tracker muons must equal the part-3 dumps for the same 14 events. NOT CHECKED."""
import glob, pandas as pd
O = '/ceph/users/yagil/muhlt/l1test/coord2-losses'
A = '/ceph/users/yagil/muhlt/l1test/out-patch/all/BsToMuMu'
K = ['evt', 'coll', 'hwPt', 'hwEta', 'hwPhi', 'hwQual', 'nStations']
r = pd.read_csv(f'{O}/losses_tkmu.csv'); r = r[r['coll'].isin(['fix', 'c1'])]
ev = set(r.evt)
p = pd.concat([pd.read_csv(f) for f in glob.glob(f'{A}/*_tkmu.csv')])
p = p[p['coll'].isin(['fix', 'c1']) & p.evt.isin([165865, 307847, 225938, 227166, 283760, 232546, 232814, 50693, 196519, 239684, 230140, 305344, 5594, 36339])]
a = r[K].sort_values(K).reset_index(drop=True); b = p[K].sort_values(K).reset_index(drop=True)
print('rerun rows', len(a), 'part-3 rows', len(b), 'events in rerun', len(ev), 'identical', a.equals(b))
