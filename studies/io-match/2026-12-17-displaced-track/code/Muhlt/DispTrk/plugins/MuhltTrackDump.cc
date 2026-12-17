// Text output of the tracker tracks found from our candidates. lumi evt cand pt eta phi q dxy dz chi2 ndof hits lost pixelhits pterr x_in y_in
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "DataFormats/BeamSpot/interface/BeamSpot.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackExtra.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "DataFormats/TrajectorySeed/interface/TrajectorySeed.h"
#include "DataFormats/TrackCandidate/interface/TrackCandidate.h"
#include "DataFormats/TrackCandidate/interface/TrackCandidateCollection.h"
#include "DataFormats/SiStripDetId/interface/StripSubdetector.h"
#include "DataFormats/DetId/interface/DetId.h"
#include <fstream>
class MuhltTrackDump : public edm::one::EDAnalyzer<> {
public:
  explicit MuhltTrackDump(const edm::ParameterSet& p)
      : t_(consumes<reco::TrackCollection>(p.getParameter<edm::InputTag>("tracks"))),
        r_(consumes<std::vector<int>>(p.getParameter<edm::InputTag>("seedRow"))),
        c_(consumes<std::vector<int>>(p.getParameter<edm::InputTag>("cand"))),
        b_(consumes<reco::BeamSpot>(p.getParameter<edm::InputTag>("beamSpot"))),
        s_(consumes<std::vector<TrajectorySeed>>(p.getParameter<edm::InputTag>("seeds"))),
        k_(consumes<TrackCandidateCollection>(p.getParameter<edm::InputTag>("trackCands"))),
        of_(p.getParameter<std::string>("output")),
        sd_(p.getParameter<std::string>("output") + ".seeds") {}
  void analyze(const edm::Event& e, const edm::EventSetup&) override {
    const auto& row = e.get(r_);
    const auto& id = e.get(c_);
    const auto& bs = e.get(b_);
    // one line per seed: lumi evt cand subdet rawid pt err(x) err(y) of the updated state, hits of the track candidate made from it (0 none)
    const auto& sd = e.get(s_);
    std::vector<int> nh(sd.size(), 0);
    for (const auto& c : e.get(k_))
      nh.at(c.seedRef().key()) = std::distance(c.recHits().begin(), c.recHits().end());
    for (unsigned i = 0; i < sd.size(); ++i) {
      const auto& st = sd[i].startingState();
      sd_ << e.luminosityBlock() << " " << e.id().event() << " " << id.at(row.at(i)) << " " << DetId(st.detId()).subdetId() << " " << st.detId() << " " << st.pt() << " " << std::sqrt(st.error(9)) << " "
          << std::sqrt(st.error(14)) << " " << nh[i] << "\n";
    }
    for (const auto& t : e.get(t_))
      of_ << e.luminosityBlock() << " " << e.id().event() << " " << id.at(row.at(t.seedRef().key())) << " " << t.pt() << " " << t.eta() << " " << t.phi() << " " << t.charge() << " "
          << t.dxy(bs.position()) << " " << t.dz() << " " << t.chi2() << " " << t.ndof() << " " << t.numberOfValidHits() << " " << t.numberOfLostHits() << " " << t.hitPattern().numberOfValidPixelHits()
          << " " << t.ptError() << " " << t.innerPosition().x() << " " << t.innerPosition().y() << "\n";
  }
private:
  const edm::EDGetTokenT<reco::TrackCollection> t_;
  const edm::EDGetTokenT<std::vector<int>> r_, c_;
  const edm::EDGetTokenT<reco::BeamSpot> b_;
  const edm::EDGetTokenT<std::vector<TrajectorySeed>> s_;
  const edm::EDGetTokenT<TrackCandidateCollection> k_;
  std::ofstream of_, sd_;
};
DEFINE_FWK_MODULE(MuhltTrackDump);
