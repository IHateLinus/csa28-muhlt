"""Study B: per event, are the products we compare present and filled? usage: check_products.py <out.root> (FWLite)."""
import sys
from DataFormats.FWLite import Events, Handle
P = [('hltParticleFlowTmp', 'std::vector<reco::io_v1::PFCandidate>'), ('hltAK4PFPuppiJetsCorrected', 'std::vector<reco::io_v1::PFJet>'),
     ('hltPFPuppiMETTypeOne', 'std::vector<reco::io_v1::PFMET>'), ('hltHpsPFTauProducer', 'std::vector<reco::io_v1::PFTau>'),
     ('hltPhase2L3Muons', 'std::vector<reco::io_v1::Muon>'), ('muhltGlobalMuons', 'std::vector<reco::io_v1::Muon>'),
     ('genParticles', 'std::vector<reco::io_v1::GenParticle>'), ('ak4GenJetsNoNu', 'std::vector<reco::io_v1::GenJet>'), ('genMetTrue', 'std::vector<reco::io_v1::GenMET>')]
H = [Handle(t) for _, t in P]; n = 0; ok = [0] * len(P); sz = [0] * len(P)
for e in Events(sys.argv[1]):
    n += 1
    for i, (l, _) in enumerate(P):
        e.getByLabel(l, H[i])
        if H[i].isValid(): ok[i] += 1; sz[i] += H[i].product().size()
for i, (l, _) in enumerate(P): print(f'{l:28s} present in {ok[i]} of {n} events, mean size {sz[i] / max(ok[i], 1):.1f}')
