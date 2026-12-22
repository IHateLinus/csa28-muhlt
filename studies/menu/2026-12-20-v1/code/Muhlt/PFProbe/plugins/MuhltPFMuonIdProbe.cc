// PF muon-ID probe (22 Dec 2026, his "agree 100% go w b", design sent to hltmenu 08:48 PT, go 08:51 PT).
// For every prompt generator muon (status 1, isPromptFinalState, pT > 20 GeV, |eta| < 2.4) and every muon collection given,
// takes the nearest muon within dR < 0.01 and calls PF's own static tests on it (PFMuonAlgo, the functions the PF block
// importer and the post-muon cleaning call). No PF rerun. One line per generator muon and collection in the log:
// PFPROBE run lumi event coll genPt genEta matched(1 yes, 0 no, -2 collection absent) dR pt isMuon isLoose GlobalTight TrackerTight Isolated GlobalLoose TrackerLoose isGlobal isTracker isSA nMatchesArb
// then the TrackerTight parts (hltmenu 08:57 PT): nValidTrackerHits AllArbitrated TM2DCompatibilityTight ptErr/pt isPhase2Muon caloCompatibility segmentCompatibility
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/MuonReco/interface/MuonSelectors.h"
#include "DataFormats/HepMCCandidate/interface/GenParticle.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "RecoParticleFlow/PFProducer/interface/PFMuonAlgo.h"
#include <cstdio>

class MuhltPFMuonIdProbe : public edm::one::EDAnalyzer<> {
public:
  explicit MuhltPFMuonIdProbe(const edm::ParameterSet& p)
      : gen_(consumes<reco::GenParticleCollection>(p.getParameter<edm::InputTag>("gen"))),
        names_(p.getParameter<std::vector<std::string>>("muonLabels")) {
    for (const auto& n : names_) mu_.push_back(consumes<reco::MuonCollection>(edm::InputTag(n)));
  }
  void analyze(const edm::Event& e, const edm::EventSetup&) override {
    const auto& gens = e.get(gen_);
    for (size_t c = 0; c < mu_.size(); ++c) {
      edm::Handle<reco::MuonCollection> h;
      e.getByToken(mu_[c], h);
      const bool have = h.isValid();  // the collection is absent when its path stopped before it in this event (matched = -2)
      for (const auto& g : gens) {
        if (!(std::abs(g.pdgId()) == 13 && g.status() == 1 && g.isPromptFinalState() && g.pt() > 20 && std::abs(g.eta()) < 2.4))
          continue;
        if (!have) {
          printf("PFPROBE %u %u %llu %s %.3f %.4f -2 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1\n", e.id().run(), e.id().luminosityBlock(),
                 e.id().event(), names_[c].c_str(), g.pt(), g.eta());
          continue;
        }
        int best = -1;
        double bdr = 0.01;
        for (size_t i = 0; i < h->size(); ++i) {
          const double dr = reco::deltaR((*h)[i], g);
          if (dr < bdr) { bdr = dr; best = i; }
        }
        if (best < 0) {
          printf("PFPROBE %u %u %llu %s %.3f %.4f 0 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1 -1\n", e.id().run(), e.id().luminosityBlock(),
                 e.id().event(), names_[c].c_str(), g.pt(), g.eta());
          continue;
        }
        reco::MuonRef r(h, best);
        printf("PFPROBE %u %u %llu %s %.3f %.4f 1 %.5f %.3f %d %d %d %d %d %d %d %d %d %d %d %d %d %d %.4f %d %.2f %.4f\n", e.id().run(), e.id().luminosityBlock(),
               e.id().event(), names_[c].c_str(), g.pt(), g.eta(), bdr, r->pt(), PFMuonAlgo::isMuon(r), PFMuonAlgo::isLooseMuon(r),
               PFMuonAlgo::isGlobalTightMuon(r), PFMuonAlgo::isTrackerTightMuon(r), PFMuonAlgo::isIsolatedMuon(r),
               PFMuonAlgo::isGlobalLooseMuon(r), PFMuonAlgo::isTrackerLooseMuon(r), r->isGlobalMuon(), r->isTrackerMuon(),
               r->isStandAloneMuon(), r->numberOfMatches(reco::Muon::SegmentAndTrackArbitration),
               r->track().isNonnull() ? r->track()->hitPattern().numberOfValidTrackerHits() : -1,
               muon::isGoodMuon(*r, muon::AllArbitrated), muon::isGoodMuon(*r, muon::TM2DCompatibilityTight),
               r->track().isNonnull() ? r->track()->ptError() / r->track()->pt() : -1., r->isPhase2Muon(), r->caloCompatibility(),
               muon::segmentCompatibility(*r));
      }
    }
  }

private:
  edm::EDGetTokenT<reco::GenParticleCollection> gen_;
  std::vector<std::string> names_;
  std::vector<edm::EDGetTokenT<reco::MuonCollection>> mu_;
};
DEFINE_FWK_MODULE(MuhltPFMuonIdProbe);
