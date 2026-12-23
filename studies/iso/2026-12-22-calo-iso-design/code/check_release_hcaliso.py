"""MD-2 step 1 (22 Dec 2026): recompute the release HCAL isolation of IsoMu24 offline, from stored products of our 20 Dec debug jobs
(menu_cfg debugKeep=1: hltParticleFlowClusterHCAL, hltPhase2L3MuonCandidates, the release map hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000).
Release definition (MuonHLTHcalPFClusterIsolationProducer, HLT:75e33 cfi): sum of cluster ET within dR < 0.3 of the candidate (vertex direction),
no veto, no energy threshold, no eta strip, no rho, no HF. The filter cuts sum / pT < 0.40. Known answer: equal muon by muon.
usage: check_release_hcaliso.py <out.root> [...]   (FWLite, CMSSW env). NOT CHECKED by a second reader."""
import sys, math
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from DataFormats.FWLite import Events, Handle
import amap
hc = Handle('std::vector<reco::io_v1::RecoChargedCandidate>'); hp = Handle('std::vector<reco::io_v1::PFCluster>')
hm = Handle('edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >')
def dr(e1, p1, e2, p2):
    d = abs(p1 - p2); d = 2 * math.pi - d if d > math.pi else d
    return math.hypot(e1 - e2, d)
n = same = 0; worst = 0.
for f in sys.argv[1:]:
    for e in Events(f):
        e.getByLabel('hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000', '', 'MUHLT', hm)
        if not hm.isValid():
            continue
        e.getByLabel('hltPhase2L3MuonCandidates', '', 'MUHLT', hc); e.getByLabel('hltParticleFlowClusterHCAL', '', 'MUHLT', hp)
        C = list(hc.product()); V = amap.values(hm.product(), C); P = [(c.eta(), c.phi(), c.pt()) for c in hp.product()]
        for i, c in enumerate(C):
            s = sum(pt for ce, cp, pt in P if dr(c.eta(), c.phi(), ce, cp) < 0.3)
            d = abs(s - V[i]); worst = max(worst, d); n += 1; same += d < 1e-3 * max(1., s)
            print(f'event {e.eventAuxiliary().event()} muon pT {c.pt():.2f} eta {c.eta():+.3f} ours {s:.4f} release {V[i]:.4f}')
print(f'SUMMARY muons {n} equal (1e-3 relative) {same} largest difference {worst:.6f} GeV')
