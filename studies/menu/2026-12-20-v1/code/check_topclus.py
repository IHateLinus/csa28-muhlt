"""Check of the depth isolation in the menu job (20 Dec 2026): recompute in python, from the kept TOPCLUS clusters (hltTopclusPFClusters
EM1, EM2, HAD1, HAD2), the ET sum within dR < 0.3 of each of our muon candidates, and compare with muhltHgcalIso. Also prints the
number of clusters per depth and the sums of the muons. usage: check_topclus.py out.root (debugKeep=1). NOT CHECKED."""
import sys, math
from DataFormats.FWLite import Events, Handle
from amap import values
M = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hc, hm, hk = Handle('std::vector<reco::io_v1::PFCluster>'), Handle(M), Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
D = ['EM1', 'EM2', 'HAD1', 'HAD2']; n = bad = ev = 0; mx = 0.; ncl = {d: 0 for d in D}; rows = []
for e in Events(sys.argv[1]):
    e.getByLabel('muhltL3Muons', hk)
    e.getByLabel('hltTopclusPFClusters', 'EM1', hc)
    if not hc.isValid(): continue
    ev += 1; cands = list(hk.product())
    for d in D:
        e.getByLabel('hltTopclusPFClusters', d, hc); cl = [(k.eta(), k.phi(), k.energy()) for k in hc.product()]; ncl[d] += len(cl)
        e.getByLabel('muhltHgcalIso', d.lower(), hm); got = values(hm.product(), cands)
        for i, c in enumerate(cands):
            s = sum(E / math.cosh(eta) for eta, phi, E in cl if (eta - c.eta())**2 + (math.remainder(phi - c.phi(), 2 * math.pi))**2 < 0.09)
            n += 1; mx = max(mx, abs(s - got[i])); bad += abs(s - got[i]) > 1e-3 * max(1., s)
            rows.append((e.eventAuxiliary().event(), i, round(c.pt(), 1), round(c.eta(), 2), d, round(got[i], 2)))
print('events with TOPCLUS', ev, 'clusters per event', {d: round(ncl[d] / max(ev, 1)) for d in D})
print('muon-depth values', n, 'differ (1e-3 relative)', bad, 'largest difference GeV', mx)
for r in rows:
    if abs(r[3]) > 1.4: print(*r)
