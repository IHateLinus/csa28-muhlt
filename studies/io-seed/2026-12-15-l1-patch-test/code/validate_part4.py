#!/usr/bin/env python3
"""l1-patch-test part 4 validation: the fix and c1 tracker muons and tps stubs of the part-4 job must equal the part-3 dumps
row by row (same events, all columns). Also counts the rows of the new collections.
usage: validate_part4.py <part4 sample dir> <sample>"""
import sys, glob, os
import pandas as pd
d4, smp = sys.argv[1:3]
P3 = f'/ceph/users/yagil/muhlt/l1test/out-patch/all/{smp}'
bad = 0; nf = 0; rows = {}
for f in sorted(glob.glob(f'{d4}/*_tkmu.csv')):
    i = os.path.basename(f).replace('_tkmu.csv', '')
    for kind, colls in [('tkmu', ['fix', 'c1']), ('stubs', ['fix_tps', 'c1_tps'])]:
        a = pd.read_csv(f'{d4}/{i}_{kind}.csv', dtype=str)
        b = pd.read_csv(f'{P3}/{i}_{kind}.csv', dtype=str)
        ev = set(a.evt)
        b = b[b.evt.isin(ev)]
        for c in colls:
            x = a[a['coll'] == c].reset_index(drop=True); y = b[b['coll'] == c].reset_index(drop=True)
            same = len(x) == len(y) and x.equals(y[x.columns])
            if not same:
                bad += 1; print('DIFF', i, kind, c, len(x), len(y))
            rows[(kind, c)] = rows.get((kind, c), 0) + len(x)
        if kind == 'tkmu':
            for c in ['c1w', 'c1b', 'c1wb']:
                rows[(kind, c)] = rows.get((kind, c), 0) + int((a['coll'] == c).sum())
    nf += 1
print(f'{smp}: files {nf}, collections differing from part 3: {bad}')
for k, v in sorted(rows.items()):
    print(' rows', k, v)
print('VALIDATION', 'OK' if bad == 0 and nf > 0 else 'FAILED')
