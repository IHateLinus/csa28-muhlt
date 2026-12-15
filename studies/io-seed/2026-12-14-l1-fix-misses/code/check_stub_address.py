#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Are GMT stub addresses unique within a layer? Are there duplicate stubs? NOT CHECKED.
The cleaning (TPSAlgorithm::cleanMuon, TPSAlgorithm.cc lines 721-771) compares premuons by stub address per layer
(PreTrackMatchedMuon::addStub sets stubIDk = stub->address() for tfLayer k). MuonStub::address() = id | phiRegion << 2 |
etaRegion << 8 (DataFormats/L1TMuonPhase2/interface/MuonStub.h lines 79-87). Two different stubs with the same layer and address
would make two unrelated premuons look as if they share a stub.
usage: check_stub_address.py <outdir>   (reads out/<job>/<job>_stubs.csv, collection b_tps and a_tps)
"""
import sys
import pandas as pd

out = sys.argv[1]
for j in ['lost', 'miss']:
    S = pd.read_csv(f'{out}/{j}/{j}_stubs.csv')
    for c in ['a_tps', 'b_tps']:
        s = S[S['coll'] == c]
        g = s.groupby(['evt', 'tfLayer', 'address'])
        n = g.size(); nd = g.coord1.nunique()
        dup = s[s.duplicated(['evt', 'tfLayer', 'coord1', 'coord2', 'eta1', 'eta2', 'type', 'etaRegion', 'phiRegion', 'depth'], keep=False)]
        print(f'{j} {c}: stubs {len(s)} (by type {s.type.value_counts().to_dict()}), (evt, layer, address) groups {len(n)}, '
              f'with > 1 stub {(n > 1).sum()}, with > 1 distinct coord1 {(nd > 1).sum()}; exact duplicate stub rows {len(dup)}')
        if c == 'b_tps':
            x = n[nd > 1].reset_index().head(6)
            for _, r in x.iterrows():
                print(s[(s.evt == r.evt) & (s.tfLayer == r.tfLayer) & (s.address == r.address)][
                    ['evt', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'id', 'coord1', 'coord2', 'eta1', 'eta2', 'etaQuality', 'address']].to_string(header=False))
            print('  duplicate rows, first 6:')
            print(dup.head(6)[['evt', 'type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'id', 'coord1', 'coord2', 'eta1', 'eta2', 'etaQuality', 'offline_eta1', 'address']].to_string(header=False))
