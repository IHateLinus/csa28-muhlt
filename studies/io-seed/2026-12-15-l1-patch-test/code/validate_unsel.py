#!/usr/bin/env python3
"""l1-patch-test, unselected run. Released, fixed and stored tk muons and released and fixed tps stubs of the rebuilt area
must equal the stub-test-v2 dumps (a, b, stored, a_tps, b_tps) of the same 100 events, event by event and row by row. NOT CHECKED.
usage: validate_unsel.py <outdir>   (reads <outdir>/<tag>/<tag>_{tkmu,stubs}.csv)"""
import sys
import pandas as pd

out = sys.argv[1]
V2 = '/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/out'
TKC = ['hwPt', 'hwEta', 'hwPhi', 'hwQual', 'hwZ0', 'hwD0', 'nMatches', 'nStations', 'stub_layers', 'stub_types', 'hwCharge']
STC = ['type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality', 'coord1', 'coord2', 'eta1', 'eta2', 'id']
ok_all = True


def cmp(new, old, cols, what, evts):
    global ok_all
    nd = 0
    for e in evts:
        x = new[new.evt == e][cols].astype(str).reset_index(drop=True)
        y = old[old.evt == e][cols].astype(str).reset_index(drop=True)
        nd += int(not x.equals(y))
    ok = nd == 0 and len(new) == len(old) and len(new) > 0
    ok_all &= ok
    print(f'{what}: {len(new)} vs {len(old)} rows, {len(evts)} events, events differing {nd} -> {"OK" if ok else "MISMATCH"}')


for t in ['BsToMuMu-f1-100', 'BsToMuMu-f2-100', 'MinBias-f1-100']:
    d = {'dtype': {'stub_layers': str, 'stub_types': str}}
    tn = pd.read_csv(f'{out}/{t}/{t}_tkmu.csv', **d); to = pd.read_csv(f'{V2}/{t}/{t}_tkmu.csv', **d)
    sn = pd.read_csv(f'{out}/{t}/{t}_stubs.csv'); so = pd.read_csv(f'{V2}/{t}/{t}_stubs.csv')
    ev = sorted(set(sn.evt))
    print(f'{t}: events here {len(ev)}, in stub-test-v2 stubs {so.evt.nunique()}, same set {set(ev) == set(so.evt)}')
    ok_all &= set(ev) == set(so.evt)
    for cn, co in [('stored', 'stored'), ('rel', 'a'), ('fix', 'b')]:
        cmp(tn[tn['coll'] == cn], to[to['coll'] == co], TKC, f'{t} tk muons {cn} == v2 {co}', ev)
    for cn, co in [('rel_tps', 'a_tps'), ('fix_tps', 'b_tps')]:
        cmp(sn[sn['coll'] == cn], so[so['coll'] == co], STC, f'{t} stubs {cn} == v2 {co}', ev)
print('ALL OK' if ok_all else 'NOT ALL OK')
