"""Type 2 check, last two steps (22 Dec 2026). The type 2 muons the C++ wrote (muhltL3Muons with type 2 in out.root) against the python
reference's final list (ref_type2.py ... <final.txt>). A muon is the same when lumi, event and track pT (relative 1e-5) agree; the C++ side uses the muon pT, which is the track pT for type 2 (tracks are not kept in out.root).
usage: final_compare.py <out.root> <final.txt> [<out.root> <final.txt> ...]   Run in a CMSSW environment (FWLite). NOT CHECKED."""
import sys
from DataFormats.FWLite import Events, Handle
hm, ht = Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<int>')
tot = dict(cpp=0, py=0, same=0, onlycpp=0, onlypy=0)
for ro, pf in zip(sys.argv[1::2], sys.argv[2::2]):
    C = []
    for e in Events(ro):
        a = e.eventAuxiliary(); e.getByLabel('muhltL3Muons', '', 'MUHLT', hm); e.getByLabel('muhltL3Muons', 'type', 'MUHLT', ht)
        if not ht.isValid():
            continue
        for m, t in zip(hm.product(), ht.product()):
            if t == 2:
                C.append((a.luminosityBlock(), a.event(), m.pt()))
    P = [(int(x[1]), int(x[2]), float(x[3])) for x in (l.split() for l in open(pf)) if x and x[0] == 'T2']
    left = list(P)
    for c in C:
        k = next((i for i, p in enumerate(left) if p[:2] == c[:2] and abs(p[2] - c[2]) < 1e-5 * c[2]), None)
        if k is None:
            print('only C++', ro, c); tot['onlycpp'] += 1
        else:
            left.pop(k); tot['same'] += 1
    for p in left:
        print('only python', pf, p); tot['onlypy'] += 1
    tot['cpp'] += len(C); tot['py'] += len(P)
print(tot)
