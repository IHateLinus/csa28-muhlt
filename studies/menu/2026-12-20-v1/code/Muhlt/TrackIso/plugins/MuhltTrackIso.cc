// Track isolation of our design for the menu, version 1 (20 Dec 2026). Plan module 2 (studies/menu/2026-12-20-plan/PLAN.md).
// Definition as studies/iso/2026-12-18-track-iso-ttbar/code/cands.py, decided 19 Dec (DESIGN.md): sum pT of HLT general tracks with pT > trackPtMin,
// dR < coneDR to the muon track (eta, phi at the point of closest approach, no propagation), |dz - dz(muon)| < maxDz (dz() to the origin),
// the muon's own track left out (same track), divided by the muon track pT. Cut: isolated when the sum over pT is below "cut".
// IsoMu24 uses cut 0.25 (A. Yagil 19 Dec 12:02 PT ".25 for W/Z muons"), Mu17_Mu8 uses 0.4 (his "agree a-c", 20 Dec).
// Output, keyed by the candidates: edm::ValueMap<bool> (the decision, read by the release HLTMuonIsoFilter with an empty IsolatorPSet)
// and edm::ValueMap<float> "value" (the relative isolation).
#include <cmath>
#include <vector>
#include "DataFormats/Common/interface/ValueMap.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
class MuhltTrackIso : public edm::global::EDProducer<> {
public:
  explicit MuhltTrackIso(const edm::ParameterSet& p)
      : cand_(consumes(p.getParameter<edm::InputTag>("candidates"))), trk_(consumes(p.getParameter<edm::InputTag>("tracks"))),
        dr2_(std::pow(p.getParameter<double>("coneDR"), 2)), ptMin_(p.getParameter<double>("trackPtMin")), dz_(p.getParameter<double>("maxDz")),
        cut_(p.getParameter<double>("cut")) {
    produces<edm::ValueMap<bool>>(); produces<edm::ValueMap<float>>("value");
  }
  void produce(edm::StreamID, edm::Event& ev, const edm::EventSetup&) const override {
    const auto cands = ev.getHandle(cand_); const auto tracks = ev.getHandle(trk_);
    std::vector<bool> dec; std::vector<float> val;
    for (const auto& c : *cands) {
      const reco::TrackRef mu = c.track();
      if (mu.isNull() || mu.id() != tracks.id()) throw cms::Exception("MuhltTrackIso") << "candidate track is not from the track collection given";
      double s = 0;
      for (size_t j = 0; j < tracks->size(); ++j) {
        if (j == mu.key()) continue;
        const reco::Track& t = (*tracks)[j];
        if (t.pt() > ptMin_ && reco::deltaR2(t.eta(), t.phi(), mu->eta(), mu->phi()) < dr2_ && std::abs(t.dz() - mu->dz()) < dz_) s += t.pt();
      }
      const float r = s / mu->pt(); val.push_back(r); dec.push_back(r < cut_);
    }
    auto d = std::make_unique<edm::ValueMap<bool>>(); edm::ValueMap<bool>::Filler fd(*d); fd.insert(cands, dec.begin(), dec.end()); fd.fill();
    auto v = std::make_unique<edm::ValueMap<float>>(); edm::ValueMap<float>::Filler fv(*v); fv.insert(cands, val.begin(), val.end()); fv.fill();
    ev.put(std::move(d)); ev.put(std::move(v), "value");
  }
private:
  edm::EDGetTokenT<reco::RecoChargedCandidateCollection> cand_; edm::EDGetTokenT<reco::TrackCollection> trk_; double dr2_, ptMin_, dz_, cut_;
};
DEFINE_FWK_MODULE(MuhltTrackIso);
