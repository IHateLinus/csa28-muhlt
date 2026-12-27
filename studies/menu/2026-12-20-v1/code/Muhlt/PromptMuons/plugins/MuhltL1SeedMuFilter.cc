// MuhltL1SeedMuFilter (26 Dec 2026, his "yes to all three muon points" relayed by the HLT menu session 15:22 PT, point 3).
// The release HLTMuonTrkL1TkMuFilter with one change: it accepts a muon with any seed L1 muon within dR 0.3, here the muon's own L1 tracker muon
// (index stored by MuhltPromptMuons, instance "l1MatchedL1" beside "l1Matched") must be one of the GMTTkMuons objects of a seed algorithm that fired.
// The Global Trigger copies the L1 tracker muons one to one, first 12 (L1GTProducer::produceGMTTkMuons), so the key of a seed object is the index in the
// L1 tracker muon collection. The position is checked for every seed object, a disagreement stops the job.
// All other cuts and parameters are those of the release filter.
#include <algorithm>
#include <cmath>
#include "DataFormats/HLTReco/interface/TriggerFilterObjectWithRefs.h"
#include "DataFormats/L1TMuonPhase2/interface/TrackerMuon.h"
#include "DataFormats/L1Trigger/interface/P2GTAlgoBlock.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/MuonReco/interface/MuonSelectors.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ConfigurationDescriptions.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ParameterSet/interface/ParameterSetDescription.h"
#include "FWCore/Utilities/interface/Exception.h"
#include "HLTrigger/HLTcore/interface/HLTFilter.h"

class MuhltL1SeedMuFilter : public HLTFilter {
public:
  explicit MuhltL1SeedMuFilter(const edm::ParameterSet& p)
      : HLTFilter(p), candTag_(p.getParameter<edm::InputTag>("inputCandCollection")), mu_(consumes(p.getParameter<edm::InputTag>("inputMuonCollection"))), cand_(consumes(candTag_)),
        l1i_(consumes(p.getParameter<edm::InputTag>("l1Index"))), l1_(consumes(p.getParameter<edm::InputTag>("l1TkMuons"))), gt_(consumes(p.getParameter<edm::InputTag>("l1GTAlgoBlockTag"))),
        algos_(p.getParameter<std::vector<std::string>>("l1GTAlgoNames")), minPt_(p.getParameter<double>("minPt")), maxAbsEta_(p.getParameter<double>("maxAbsEta")),
        maxChi2_(p.getParameter<double>("maxNormalizedChi2")), minN_(p.getParameter<unsigned int>("minN")), minTrkHits_(p.getParameter<int>("minTrkHits")),
        minMuonHits_(p.getParameter<int>("minMuonHits")), minStations_(p.getParameter<int>("minMuonStations")) {
    if (algos_.empty()) throw cms::Exception("Configuration") << "MuhltL1SeedMuFilter: l1GTAlgoNames is empty";
  }

  // no defaults: a missing or unknown parameter stops the job (saveTags comes from HLTFilter)
  static void fillDescriptions(edm::ConfigurationDescriptions& descriptions) {
    edm::ParameterSetDescription d; makeHLTFilterDescription(d);
    for (const char* n : {"inputMuonCollection", "inputCandCollection", "l1Index", "l1TkMuons", "l1GTAlgoBlockTag"}) d.add<edm::InputTag>(n);
    d.add<std::vector<std::string>>("l1GTAlgoNames");
    for (const char* n : {"minTrkHits", "minMuonHits", "minMuonStations"}) d.add<int>(n);
    for (const char* n : {"maxNormalizedChi2", "minPt", "maxAbsEta"}) d.add<double>(n);
    d.add<unsigned int>("minN");
    descriptions.addWithDefaultLabel(d);
  }

  bool hltFilter(edm::Event& ev, const edm::EventSetup&, trigger::TriggerFilterObjectWithRefs& fp) const override {
    const auto& mus = ev.get(mu_); const auto cands = ev.getHandle(cand_); const auto& idx = ev.get(l1i_); const auto& l1 = ev.get(l1_); const auto& gt = ev.get(gt_);
    if (saveTags()) fp.addCollectionTag(candTag_);
    if (cands->size() != mus.size() || idx.size() != mus.size())
      throw cms::Exception("Configuration") << "MuhltL1SeedMuFilter: muons, candidates and l1Index must be aligned, sizes " << mus.size() << " " << cands->size() << " " << idx.size();
    std::vector<int> seed;
    for (const auto& a : algos_) {
      const auto it = gt.find(a);
      if (it == gt.end() || !it->second.decisionBeforeBxMaskAndPrescale()) continue;
      for (const auto& o : it->second.trigObjects()) {
        if (o->objectType() != l1t::P2GTCandidate::ObjectType::GMTTkMuons) continue;
        const size_t k = o.key();
        if (k >= l1.size() || reco::deltaR2(o->eta(), o->phi(), double(l1[k].phEta()), double(l1[k].phPhi())) > 0.01 * 0.01)
          throw cms::Exception("LogicError") << "MuhltL1SeedMuFilter: seed object " << k << " of " << a << " is not L1 tracker muon " << k << " of l1TkMuons, wrong collection";
        seed.push_back(k);
      }
    }
    unsigned n = 0;
    for (size_t i = 0; i < mus.size(); ++i) {
      const auto& m = mus[i];
      if (idx[i] < 0 || std::find(seed.begin(), seed.end(), idx[i]) == seed.end()) continue;
      if (m.numberOfMatchedStations() < minStations_) continue;
      if (!m.innerTrack().isNull() && m.innerTrack()->numberOfValidHits() < minTrkHits_) continue;
      if (!m.globalTrack().isNull() && (m.globalTrack()->normalizedChi2() > maxChi2_ || m.globalTrack()->hitPattern().numberOfValidMuonHits() < minMuonHits_)) continue;
      if (m.pt() < minPt_ || std::abs(m.eta()) > maxAbsEta_) continue;
      fp.addObject(trigger::TriggerMuon, reco::RecoChargedCandidateRef(cands, i)); ++n;
    }
    return n >= minN_;
  }

private:
  edm::InputTag candTag_; edm::EDGetTokenT<reco::MuonCollection> mu_; edm::EDGetTokenT<reco::RecoChargedCandidateCollection> cand_; edm::EDGetTokenT<std::vector<int>> l1i_;
  edm::EDGetTokenT<l1t::TrackerMuonCollection> l1_; edm::EDGetTokenT<l1t::P2GTAlgoBlockMap> gt_; std::vector<std::string> algos_;
  double minPt_, maxAbsEta_, maxChi2_; unsigned minN_; int minTrkHits_, minMuonHits_, minStations_;
};
DEFINE_FWK_MODULE(MuhltL1SeedMuFilter);
