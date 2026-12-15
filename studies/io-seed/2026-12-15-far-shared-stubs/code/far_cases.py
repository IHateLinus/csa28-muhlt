#!/usr/bin/env python3
"""far-shared-stubs (15 Dec 2026, A. Yagil "do all", item 1). For the 4 "far" coord2 losses (evts 227166, 232814, 239684, 5594):
(1) recompute every stub address from the c1/fix stub dumps (MuonStub::address, DataFormats/L1TMuonPhase2/interface/MuonStub.h 79-87)
    and look for two different stubs with the same address in one event, layer and collection;
(2) print, from the parsed verbose TPS log of the coord2-losses study, the propagated coord1/coord2 of the winning track and of the
    lost muon's track at the shared stub.
Inputs (read only): /ceph/users/yagil/muhlt/l1test/coord2-losses/losses_stubs.csv, losses_tkmu.csv, parsed/losses_matches.csv
usage: far_cases.py > out/far_cases.txt"""
import csv
from collections import defaultdict
B = '/ceph/users/yagil/muhlt/l1test/coord2-losses'


def addr(r):
    e, p, i = int(r['etaRegion']), int(r['phiRegion']), int(r['id'])
    a = i | (p << 2)
    return a | (e << 8) if e >= 0 else a | ((((-e) ^ 0xf) + 1) << 8)


st = list(csv.DictReader(open(f'{B}/losses_stubs.csv')))
d = defaultdict(set)
for r in st:
    d[(r['evt'], r['coll'], r['tfLayer'], addr(r))].add((r['etaRegion'], r['phiRegion'], r['id'], r['type']))
print(f'stubs {len(st)}, (event, collection, layer, address) groups {len(d)}, groups with two different stubs: {sum(len(v) > 1 for v in d.values())}')
CASES = {'227166': ('2.71875', '3.84375', [3596]), '232814': ('3.875', '3.84375', [3856]),
         '239684': ('2.125', '3.25', [544, 548]), '5594': ('5.5625', '5.1875', [3628, 3460])}
for r in st:
    if r['evt'] in CASES and r['coll'] == 'c1_tps' and addr(r) in CASES[r['evt']][2]:
        print(f"evt {r['evt']} shared stub address {addr(r)}: layer {r['tfLayer']} wheel/ring {r['etaRegion']} sector {r['phiRegion']} id {r['id']} "
              f"coord1 {r['coord1']} (global phi {float(r['offline_coord1']):.3f}) coord2 {r['coord2']}")
for r in csv.DictReader(open(f'{B}/parsed/losses_matches.csv')):
    if r['evt'] in CASES and r['coll'] == 'c1' and r['c1_m'] == '1' and r['trk_pt'] in CASES[r['evt']][:2]:
        who = 'winner' if r['trk_pt'] == CASES[r['evt']][0] else 'lost muon'
        print(f"evt {r['evt']} {who:9s} track pt {r['trk_pt']} q {r['trk_q']} phi at vertex {float(r['trk_phi']):+.3f} layer {r['layer']}: "
              f"propagated coord1 {r['prop_c1']} stub coord1 {r['st_c1']} (|d| {r['c1_d']}, sigma {r['sig_c1']}), "
              f"propagated coord2 {r['prop_c2']} stub coord2 {r['st_c2']} matched {r['c2_m']}, quality {r['gq']}")
