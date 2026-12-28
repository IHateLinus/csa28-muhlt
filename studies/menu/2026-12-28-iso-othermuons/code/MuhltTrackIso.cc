// Track isolation of our design for the menu, version 1 (20 Dec 2026). Plan module 2 (studies/menu/2026-12-20-plan/PLAN.md).
// Definition as studies/iso/2026-12-18-track-iso-ttbar/code/cands.py, decided 19 Dec (DESIGN.md): sum pT of HLT general tracks with pT > trackPtMin,
// dR < coneDR to the muon track (eta, phi at the point of closest approach, no propagation), |dz - dz(muon)| < maxDz (dz() to the origin),
// the muon's own track left out (same track), divided by the muon track pT. Cut: isolated when the sum over pT is below "cut".
// IsoMu24 uses cut 0.25 (A. Yagil 19 Dec 12:02 PT ".25 for W/Z muons"), Mu17_Mu8 uses 0.4 (his "agree a-c", 20 Dec).
// Output, keyed by the candidates: edm::ValueMap<bool> (the decision, read by the release HLTMuonIsoFilter with an empty IsolatorPSet)
// and edm::ValueMap<float> "value" (the relative isolation).
// Optional endcap rule (21 Dec 2026, A. Yagil "agree" to track < 0.15 and rho-subtracted HGCAL < 0.738 at |eta| >= 1.5, barrel kept at 0.25):
// if "hgcal" names the rho-subtracted four-depth sum of MuhltHgcalDepthIso (sumSub), a candidate with |eta| >= endcapEtaMin is isolated when
// value < endcapCut and sumSub / candidate pT < hgcalCut. Tuning: studies/iso/2026-12-20-hgcal-depth-iso/out/tune_both.txt (98.5% target row).
// Without "hgcal" the module is unchanged. The value map is the track isolation in both regions.
// Option releaseR03 (23 Dec 2026, his "yes, prepare it, working point after rates" 08:55 PT, relayed by hltmenu; B1 scan
// studies/iso/2026-12-22-calo-iso-design/out/b1_scan_5815a3c.md): the sum is the release offline muon track isolation R03, computed by the
// release TrackExtractor (IsoDepositExtractorFactory, ComponentName and settings from TrackExtractorPSet = MIsoTrackExtractorBlock on the HLT
// tracks and beam spot: |dz| < 0.2 cm, |dxy| < 0.1 cm, no pT minimum, veto dR < 0.01) on the candidate's track, depositWithin(0.3), as
// MuonIdProducer::fillMuonIsolation and MuhltGlobalFit V6 fill isolationR03().sumPt, divided by the muon track pT. coneDR, trackPtMin and
// maxDz are then not used. The cuts (cut, endcapCut) are the menu's until the working point is set from rates (his 08:55 words).
// releaseR03 = False (default) keeps the module exactly as before.
// Option skipOtherMuons (28 Dec 2026, his "yes, reopen muons for the isolation fix only.", relayed by hltmenu 12:00 PT): the tracks of all other
// candidates of "candidates" are left out of the sum too, as the release does (L3MuonCombinedRelativeIsolationProducer passes the vetoes of all
// muons to every muon). In the default branch by track key. In the releaseR03 branch by a veto of dR 1e-4 around each other candidate's track
// direction, which is that track alone, because the deposits carry no track key. False (default) keeps the module exactly as before.
#include <algorithm>
#include <cmath>
#include <memory>
#include <string>
#include <vector>
#include "DataFormats/Common/interface/AssociationMap.h"
#include "DataFormats/Common/interface/ValueMap.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "FWCore/Framework/interface/ConsumesCollector.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
#include "PhysicsTools/IsolationAlgos/interface/IsoDepositExtractor.h"
#include "PhysicsTools/IsolationAlgos/interface/IsoDepositExtractorFactory.h"
class MuhltTrackIso : public edm::global::EDProducer<> {
public:
  explicit MuhltTrackIso(const edm::ParameterSet& p)
      : cand_(consumes(p.getParameter<edm::InputTag>("candidates"))), trk_(consumes(p.getParameter<edm::InputTag>("tracks"))),
        dr2_(std::pow(p.getParameter<double>("coneDR"), 2)), ptMin_(p.getParameter<double>("trackPtMin")), dz_(p.getParameter<double>("maxDz")),
        cut_(p.getParameter<double>("cut")) {
    produces<edm::ValueMap<bool>>(); produces<edm::ValueMap<float>>("value");
    if (p.existsAs<bool>("releaseR03") && p.getParameter<bool>("releaseR03")) {
      const edm::ParameterSet& tp = p.getParameter<edm::ParameterSet>("TrackExtractorPSet");
      rel_ = IsoDepositExtractorFactory::get()->create(tp.getParameter<std::string>("ComponentName"), tp, consumesCollector());
    }
    skipOther_ = p.existsAs<bool>("skipOtherMuons") && p.getParameter<bool>("skipOtherMuons");
    if (p.existsAs<edm::InputTag>("hgcal")) {
      hg_ = consumes<Map>(p.getParameter<edm::InputTag>("hgcal")); useHg_ = true;
      etaMin_ = p.getParameter<double>("endcapEtaMin"); ecut_ = p.getParameter<double>("endcapCut"); hcut_ = p.getParameter<double>("hgcalCut");
    }
  }
  void produce(edm::StreamID, edm::Event& ev, const edm::EventSetup& es) const override {
    const auto cands = ev.getHandle(cand_); const auto tracks = ev.getHandle(trk_);
    std::vector<bool> dec; std::vector<float> val;
    const Map* hg = useHg_ ? &ev.get(hg_) : nullptr;
    std::vector<size_t> muKeys;   // tracks of all candidates, skipOtherMuons only
    if (skipOther_) for (const auto& c : *cands) {
      if (c.track().isNull() || c.track().id() != tracks.id()) throw cms::Exception("MuhltTrackIso") << "candidate track is not from the track collection given";
      muKeys.push_back(c.track().key());
    }
    for (size_t k = 0; k < cands->size(); ++k) {
      const auto& c = (*cands)[k];
      const reco::TrackRef mu = c.track();
      if (mu.isNull() || mu.id() != tracks.id()) throw cms::Exception("MuhltTrackIso") << "candidate track is not from the track collection given";
      double s = 0;
      if (rel_ && skipOther_) {
        reco::IsoDeposit::Vetos others;
        for (const size_t j : muKeys) if (j != mu.key()) others.emplace_back(reco::isodeposit::Direction((*tracks)[j].eta(), (*tracks)[j].phi()), 1.e-4);
        s = rel_->deposit(ev, es, *mu).depositWithin(0.3, others);
      }
      else if (rel_) s = rel_->deposit(ev, es, *mu).depositWithin(0.3);
      else for (size_t j = 0; j < tracks->size(); ++j) {
        if (j == mu.key()) continue;
        if (skipOther_ && std::find(muKeys.begin(), muKeys.end(), j) != muKeys.end()) continue;
        const reco::Track& t = (*tracks)[j];
        if (t.pt() > ptMin_ && reco::deltaR2(t.eta(), t.phi(), mu->eta(), mu->phi()) < dr2_ && std::abs(t.dz() - mu->dz()) < dz_) s += t.pt();
      }
      const float r = s / mu->pt(); val.push_back(r);
      if (hg && std::abs(c.eta()) >= etaMin_) {
        const auto it = hg->find(reco::RecoChargedCandidateRef(cands, k));
        if (it == hg->end()) throw cms::Exception("MuhltTrackIso") << "candidate has no HGCAL isolation value";
        dec.push_back(r < ecut_ && it->val / c.pt() < hcut_);
      } else {
        dec.push_back(r < cut_);
      }
    }
    auto d = std::make_unique<edm::ValueMap<bool>>(); edm::ValueMap<bool>::Filler fd(*d); fd.insert(cands, dec.begin(), dec.end()); fd.fill();
    auto v = std::make_unique<edm::ValueMap<float>>(); edm::ValueMap<float>::Filler fv(*v); fv.insert(cands, val.begin(), val.end()); fv.fill();
    ev.put(std::move(d)); ev.put(std::move(v), "value");
  }
private:
  typedef edm::AssociationMap<edm::OneToValue<reco::RecoChargedCandidateCollection, float>> Map;
  edm::EDGetTokenT<reco::RecoChargedCandidateCollection> cand_; edm::EDGetTokenT<reco::TrackCollection> trk_; double dr2_, ptMin_, dz_, cut_;
  std::unique_ptr<reco::isodeposit::IsoDepositExtractor> rel_;   // releaseR03
  bool skipOther_ = false;
  edm::EDGetTokenT<Map> hg_; bool useHg_ = false; double etaMin_ = 99., ecut_ = 0., hcut_ = 0.;
};
DEFINE_FWK_MODULE(MuhltTrackIso);
