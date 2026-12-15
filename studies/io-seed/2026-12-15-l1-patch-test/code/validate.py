#!/usr/bin/env python3
"""l1-patch-test (muhlt, 15 Dec 2026). The rebuilt area must reproduce the earlier outputs exactly. NOT CHECKED.
  BsToMuMu 20 events: rel / fix / stored tracker muons and rel / fix tps stubs here == coll a / b / stored and a_tps / b_tps of
    studies/io-seed/2026-12-14-l1-fix-misses/out/<job>/<job>_tkmu.csv, _stubs.csv (event by event, row by row, in order).
  MinBias 20 events: rel / fix / stored == a / b / stored of studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/out/MinBias-f1-100
    (same file, first 20 events).
Columns compared: tk muons hwPt hwEta hwPhi hwQual hwZ0 hwD0 nMatches nStations stub_layers stub_types hwCharge;
stubs type etaRegion phiRegion depth tfLayer bx quality etaQuality coord1 coord2 eta1 eta2 id.
usage: validate.py <outdir>
"""
import sys
import pandas as pd

out = sys.argv[1]
M = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-misses/out'
V2 = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/out/MinBias-f1-100/MinBias-f1-100'
TKC = ['hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0', 'nMatches', 'nStations', 'stub_layers', 'stub_types', 'hwCharge']
STC = ['type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality', 'coord1', 'coord2', 'eta1', 'eta2', 'id']
ok_all = True


def cmp(new, old, cols, what):
    global ok_all
    evts = sorted(set(new.evt))
    nd = 0
    for e in evts:
        x = new[new.evt == e][cols].astype(str).reset_index(drop=True)
        y = old[old.evt == e][cols].astype(str).reset_index(drop=True)
        if not x.equals(y):
            nd += 1
    ok = nd == 0 and len(new) == len(old) and len(new) > 0
    ok_all &= ok
    print(f'{what}: {len(new)} vs {len(old)} rows, {len(evts)} events, events differing {nd} -> {"OK" if ok else "MISMATCH"}')


for j in ['lost', 'miss']:
    tn = pd.read_csv(f'{out}/{j}/{j}_tkmu.csv'); to = pd.read_csv(f'{M}/{j}/{j}_tkmu.csv')
    sn = pd.read_csv(f'{out}/{j}/{j}_stubs.csv'); so = pd.read_csv(f'{M}/{j}/{j}_stubs.csv')
    for cn, co in [('stored', 'stored'), ('rel', 'a'), ('fix', 'b')]:
        cmp(tn[tn['coll'] == cn], to[to['coll'] == co], TKC, f'BsToMuMu {j} tk muons {cn} == earlier {co}')
    for cn, co in [('rel_tps', 'a_tps'), ('fix_tps', 'b_tps')]:
        cmp(sn[sn['coll'] == cn], so[so['coll'] == co], STC, f'BsToMuMu {j} stubs {cn} == earlier {co}')
tn = pd.read_csv(f'{out}/minbias/minbias_tkmu.csv'); to = pd.read_csv(f'{V2}_tkmu.csv')
sn = pd.read_csv(f'{out}/minbias/minbias_stubs.csv'); so = pd.read_csv(f'{V2}_stubs.csv')
ev = sorted(set(sn.evt))  # all 20 events (some have no tk muon)
to = to[to.evt.isin(ev)]; so = so[so.evt.isin(ev)]
for cn, co in [('stored', 'stored'), ('rel', 'a'), ('fix', 'b')]:
    cmp(tn[tn['coll'] == cn], to[to['coll'] == co], TKC, f'MinBias tk muons {cn} == stub-test-v2 {co}')
for cn, co in [('rel_tps', 'a_tps'), ('fix_tps', 'b_tps')]:
    cmp(sn[sn['coll'] == cn], so[so['coll'] == co], STC, f'MinBias stubs {cn} == stub-test-v2 {co}')
print('ALL OK' if ok_all else 'NOT ALL OK')
