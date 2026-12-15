# probe-v13 pilot check 3b (14 Dec 2026): l1tkfix_* of the v13 ntuple against the patched collection (b) of the
# l1-barrel-stub-test (studies/io-seed/2026-12-14-l1-barrel-stub-test/out/SingleMuPt100/SingleMuPt100_tkmu.csv, coll b),
# same file 02de6b58, same events. Control: l1tk_* against coll 'stored' of the same csv (the released collection), so the
# comparison method itself is tested. Per event (run, lumi, evt), in collection order:
#   number of tracker muons equal; pt, eta, phi within 2e-5 (the csv is written with 5 decimals; ntuple holds phPt, phEta,
#   phPhi, the csv pt(), eta(), phi() of the candidate p4); hwQual == l1tk_qual; nStations == l1tk_nst.
# The csv charge column is the p4 charge, which is 0 for every row (checked below), so charge is not compared.
# usage: python3 compare_fix_csv.py <v13.root> <tkmu.csv> <out.txt>
import sys, csv
from collections import defaultdict
import uproot, numpy as np

t = uproot.open(sys.argv[1])['probe/t']
br = ['run', 'lumi', 'evt'] + [f'{p}_{v}' for p in ('l1tk', 'l1tkfix') for v in ('pt', 'eta', 'phi', 'qual', 'nst', 'q')]
d = t.arrays(br, library='np')
ev = {(int(d['run'][i]), int(d['lumi'][i]), int(d['evt'][i])): i for i in range(len(d['run']))}

rows = defaultdict(lambda: defaultdict(list))
charges = set()
for r in csv.DictReader(open(sys.argv[2])):
    key = (int(r['run']), int(r['lumi']), int(r['evt']))
    rows[r['coll']][key].append(r)
    charges.add(r['charge'])

lines = [f'ntuple {sys.argv[1]}: {len(ev)} events', f'csv {sys.argv[2]}: colls {sorted(rows)}, csv charge values {sorted(charges)}']
TOL = 2e-5
for coll, pre in (('stored', 'l1tk'), ('b', 'l1tkfix')):
    csvev = set(rows[coll])
    common = sorted(csvev & set(ev))
    nobj_ok = nobj = 0
    bad_n, bad = 0, defaultdict(int)
    maxd = defaultdict(float)
    for key in common:
        i = ev[key]
        rs = sorted(rows[coll][key], key=lambda r: int(r['idx']))
        n = len(d[f'{pre}_pt'][i])
        if n != len(rs):
            bad_n += 1
            continue
        for j, r in enumerate(rs):
            nobj += 1
            ok = True
            for v, c in (('pt', 'pt'), ('eta', 'eta'), ('phi', 'phi')):
                x = abs(float(d[f'{pre}_{v}'][i][j]) - float(r[c]))
                maxd[v] = max(maxd[v], x)
                if x > TOL:
                    bad[v] += 1; ok = False
            if int(d[f'{pre}_qual'][i][j]) != int(r['hwQual']):
                bad['qual'] += 1; ok = False
            if int(d[f'{pre}_nst'][i][j]) != int(r['nStations']):
                bad['nst'] += 1; ok = False
            nobj_ok += ok
    lines.append(f'{pre} vs csv coll {coll}: events csv {len(csvev)}, ntuple {len(ev)}, common {len(common)}; '
                 f'events with different count {bad_n}; objects compared {nobj}, all fields equal {nobj_ok}; '
                 f'failures by field {dict(bad)}; max |diff| {dict((k, float("%.2e" % v)) for k, v in maxd.items())}')
    lines.append(f'  total objects: ntuple {pre} {sum(len(d[f"{pre}_pt"][ev[k]]) for k in common)}, '
                 f'csv {coll} {sum(len(rows[coll][k]) for k in common)}')
open(sys.argv[3], 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
