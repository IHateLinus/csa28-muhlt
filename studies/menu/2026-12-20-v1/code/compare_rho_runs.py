"""Compare two menu runs on the same events: hltHgcalTowerRho products and muhltHgcalIso values (raw, Sub per depth, sum, sumSub).
21 Dec 2026, switch to hgcal's tower rho (A. Yagil, "keep pf rho, use muhly tower rho, hgcal owner drop unused calo rho").
usage: compare_rho_runs.py <out.root A> <out.root B>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from DataFormats.FWLite import Events, Handle
import amap
hv = Handle('std::vector<double>'); hc = Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
hm = Handle('edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >')
RHO = ['tower', 'EM1', 'EM2', 'HAD1', 'HAD2', 'etaEdges']
ISO = [n + s for n in ('em1', 'em2', 'had1', 'had2') for s in ('', 'Sub')] + ['', 'sumSub']  # '' is the raw sum


def read(f):
    out = {}
    for e in Events(f):
        k = e.eventAuxiliary().event(); r = {}
        for n in RHO:
            e.getByLabel(('hltHgcalTowerRho', n), hv)
            if hv.isValid():
                r['rho_' + n] = list(hv.product())
        e.getByLabel('muhltL3Muons', hc)
        if hc.isValid():
            cands = list(hc.product())
            for n in ISO:
                e.getByLabel(('muhltHgcalIso', n), hm)
                if hm.isValid():
                    d = amap.values(hm.product(), cands); r['iso_' + n] = [d[i] for i in range(len(cands))]  # amap returns {index: value}
        out[k] = r
    return out


A, B = read(sys.argv[1]), read(sys.argv[2])
common = sorted(set(A) & set(B))
print(f'events A {len(A)}, B {len(B)}, common {len(common)}')
for q in ['rho_' + n for n in RHO] + ['iso_' + n for n in ISO]:
    n = nd = 0; worst = 0.; miss = 0
    for k in common:
        if (q in A[k]) != (q in B[k]):
            miss += 1; continue
        if q not in A[k]:
            continue
        a, b = A[k][q], B[k][q]
        if len(a) != len(b):
            miss += 1; continue
        for x, y in zip(a, b):
            n += 1; nd += x != y; worst = max(worst, abs(x - y))
    print(f'{q:14s} values {n:5d}  not identical {nd:4d}  largest abs difference {worst:.3g}  events present in only one run or length differs {miss}')
