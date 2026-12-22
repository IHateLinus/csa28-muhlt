// MuhltGlobalFit (22 Dec 2026). His answer to out/global_fit_design.md, relayed by hltmenu 09:40 PT: "1. yes / tracker track and revisit ;later".
// For every muon of muhltL3Muons: a standalone fit through the component rechits of its matched DT/CSC segments, seeded from the
// tracker track's outer state, and a combined fit through the tracker track's hits plus the same muon rechits, seeded from its inner
// state. Both with the menu's L3 KF fitter (as the release global refit, GlobalMuonRefitter), written out by MuonTrackLoader with
// smoothing, as hltPhase2L3GlbMuon does. The output muons are copies of muhltL3Muons with
//   outerTrack = the standalone track, globalTrack = the combined track, type |= StandAloneMuon / GlobalMuon for the fits that worked,
//   type |= Phase2Muon, and BestInChamberByDR | BelongsToTrackByDR on the first segment match of every matched chamber
//   (PF's arbitrated-match count reads these bits; our matching already decided that every matched segment belongs to the track).
// The muon p4, vertex, charge and bestTrack stay the tracker track (his "tracker track and revisit later").
// The input collection muhltL3Muons and the paths that read it are not changed.
#include <algorithm>
#include <memory>
#include "FWCore/Framework/interface/stream/EDProducer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/MuonReco/interface/MuonSegmentMatch.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackExtra.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/TrackingRecHit/interface/TrackingRecHit.h"
#include "DataFormats/TrajectorySeed/interface/TrajectorySeed.h"
#include "DataFormats/TrackerCommon/interface/TrackerTopology.h"
#include "Geometry/Records/interface/TrackerTopologyRcd.h"
#include "Geometry/Records/interface/GlobalTrackingGeometryRecord.h"
#include "Geometry/CommonTopologies/interface/GlobalTrackingGeometry.h"
#include "MagneticField/Engine/interface/MagneticField.h"
#include "MagneticField/Records/interface/IdealMagneticFieldRecord.h"
#include "RecoMuon/TrackingTools/interface/MuonServiceProxy.h"
#include "RecoMuon/TrackingTools/interface/MuonTrackLoader.h"
#include "RecoTracker/TransientTrackingRecHit/interface/TkTransientTrackingRecHitBuilder.h"
#include "TrackingTools/Records/interface/TransientRecHitRecord.h"
#include "TrackingTools/Records/interface/TrackingComponentsRecord.h"
#include "TrackingTools/TrackFitters/interface/TrajectoryFitter.h"
#include "TrackingTools/TrackFitters/interface/TrajectoryFitterRecord.h"
#include "TrackingTools/TrajectoryState/interface/TrajectoryStateTransform.h"
#include "TrackingTools/TransientTrackingRecHit/interface/TransientTrackingRecHitBuilder.h"
#include "TrackingTools/GeomPropagators/interface/Propagator.h"
#include "TrackingTools/PatternTools/interface/Trajectory.h"

class MuhltGlobalFit : public edm::stream::EDProducer<> {
public:
  explicit MuhltGlobalFit(const edm::ParameterSet& p)
      : muToken_(consumes<reco::MuonCollection>(p.getParameter<edm::InputTag>("muons"))),
        fitterToken_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("fitter")))),
        tkBuilderToken_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("trackerRecHitBuilder")))),
        muBuilderToken_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("muonRecHitBuilder")))),
        geomToken_(esConsumes()),
        fieldToken_(esConsumes()),
        topoToken_(esConsumes()),
        propName_(p.getParameter<std::string>("propagator")),
        errScale_(p.getParameter<double>("rescaleError")),
        minMuonHits_(p.getParameter<int>("minMuonHits")),
        debug_(p.existsAs<bool>("debug") ? p.getParameter<bool>("debug") : false) {
    service_ = std::make_unique<MuonServiceProxy>(p.getParameter<edm::ParameterSet>("ServiceParameters"), consumesCollector());
    edm::ParameterSet lp = p.getParameter<edm::ParameterSet>("TrackLoaderParameters");
    auto cc = consumesCollector();
    loader_ = std::make_unique<MuonTrackLoader>(lp, cc, service_.get());
    for (const char* inst : {"sa", "glb"}) {
      produces<reco::TrackCollection>(inst);
      produces<reco::TrackExtraCollection>(inst);
      produces<TrackingRecHitCollection>(inst);
    }
    produces<reco::MuonCollection>();
  }

  void produce(edm::Event& e, const edm::EventSetup& es) override {
    service_->update(es);
    auto fitter = es.getData(fitterToken_).clone();
    const auto& tkBuilder = es.getData(tkBuilderToken_);
    const auto& muBuilder = es.getData(muBuilderToken_);
    TkClonerImpl cloner = static_cast<TkTransientTrackingRecHitBuilder const&>(tkBuilder).cloner();
    fitter->setHitCloner(&cloner);
    const auto& geom = es.getData(geomToken_);
    const MagneticField* field = &es.getData(fieldToken_);
    const auto& topo = es.getData(topoToken_);
    auto prop = service_->propagator(propName_);

    auto muH = e.getHandle(muToken_);
    if (!muH.isValid()) return;  // muhltL3Muons was not made in this event (its path stopped before it), so nothing is made here either
    const reco::MuonCollection& mus = *muH;
    MuonTrackLoader::TrajectoryContainer saTraj, glbTraj;
    std::vector<int> saOf, glbOf;                              // muon index of each trajectory
    for (unsigned i = 0; i < mus.size(); ++i) {
      const reco::Muon& m = mus[i];
      // muon rechits: the 1D DT hits and 2D CSC hits of the matched segments (as MuonTrackLoader::unpackHit)
      Trajectory::ConstRecHitContainer muHits;
      // one segment per chamber, the one closest to the track's extrapolated position (two segments of one chamber in the same fit
      // gave chi2/ndof 13 to 12000, 22 Dec 10:37 PT, out/globalfit_result.md)
      for (const auto& ch : m.matches())
        for (const auto& s : ch.segmentMatches) {
          if (&s != &ch.segmentMatches[best(ch)]) continue;
          const TrackingRecHit* seg = nullptr;
          if (s.dtSegmentRef.isNonnull()) seg = &*s.dtSegmentRef;
          else if (s.cscSegmentRef.isNonnull()) seg = &*s.cscSegmentRef;
          if (seg == nullptr) continue;
          std::vector<const TrackingRecHit*> leaves;
          unpack(seg, leaves);
          for (const TrackingRecHit* h : leaves)
            if (h->isValid()) muHits.push_back(muBuilder.build(h));
        }
      if ((int)muHits.size() < minMuonHits_) { ++nFewHits_; continue; }
      const reco::Track& tk = *m.innerTrack();
      Trajectory::ConstRecHitContainer tkHits;
      for (auto it = tk.recHitsBegin(); it != tk.recHitsEnd(); ++it)
        if ((*it)->isValid()) tkHits.push_back(tkBuilder.build(&**it));
      // Order the hits along the track by where their detector plane crosses the straight line from the track's vertex along its
      // direction. The 1D DT hits and strip hits carry the wire or strip centre as position, so ordering by |position| put hits of
      // one chamber out of order and the KF fit stopped at the first backward step (instrumented 22 Dec 10:28 PT, out/globalfit_result.md).
      const GlobalPoint v(tk.vx(), tk.vy(), tk.vz());
      const GlobalVector d = GlobalVector(tk.px(), tk.py(), tk.pz()).unit();
      auto along = [&](const TransientTrackingRecHit::ConstRecHitPointer& h) {
        const auto& sf = h->det()->surface();
        const GlobalVector n = sf.toGlobal(LocalVector(0, 0, 1));
        const double nd = n.dot(d);
        if (std::abs(nd) < 1e-3) return double((h->globalPosition() - v).mag());  // plane along the line: fall back to the hit
        return double(n.dot(sf.position() - v) / nd);
      };
      auto byPath = [&](const auto& a, const auto& b) { return along(a) < along(b); };
      std::sort(muHits.begin(), muHits.end(), byPath);
      std::sort(tkHits.begin(), tkHits.end(), byPath);
      // standalone: muon hits only, from the tracker track's outer state
      auto sa = fit(*fitter, *prop, trajectoryStateTransform::outerStateOnSurface(tk, geom, field), muHits);
      const std::string saInfo = sa ? std::to_string(sa->foundHits()) + " found" : "none";
      if (sa) { saTraj.push_back(std::move(sa)); saOf.push_back(i); } else ++nSaFail_;
      // combined: tracker hits then muon hits, from the tracker track's inner state
      Trajectory::ConstRecHitContainer all(tkHits);
      all.insert(all.end(), muHits.begin(), muHits.end());
      auto glb = fit(*fitter, *prop, trajectoryStateTransform::innerStateOnSurface(tk, geom, field), all);
      if (debug_) {  // instrument (hltmenu 10:23 PT go): where do barrel combined fits lose their muon hits?
        auto nMu = [](const Trajectory& t) {
          int n = 0;
          for (const auto& tm : t.measurements())
            n += tm.recHit()->isValid() && tm.recHit()->geographicalId().det() == DetId::Muon;
          return n;
        };
        // the step from the last tracker hit to the first muon hit, done alone with the service propagator and the fitter's own
        std::string step = "-";
        if (glb && !tkHits.empty()) {
          TrajectoryStateOnSurface last;
          for (const auto& tm : glb->measurements())
            if (tm.recHit()->geographicalId().det() == DetId::Tracker && tm.updatedState().isValid()) last = tm.updatedState();
          if (last.isValid()) {
            const auto& s1 = muHits.front()->det()->surface();
            step = std::string("prop ") + (prop->propagate(last, s1).isValid() ? "ok" : "FAIL") + ", last tk r " + std::to_string(last.globalPosition().perp()) + " first mu r " +
                   std::to_string(muHits.front()->globalPosition().perp()) + " z " + std::to_string(muHits.front()->globalPosition().z());
          }
        }
        edm::LogPrint("MuhltGlobalFit") << "GFDEBUG event " << e.id().event() << " muon pt " << m.pt() << " eta " << m.eta()
                                        << " | hits given tk " << tkHits.size() << " mu " << muHits.size() << " | SA traj "
                                        << saInfo
                                        << " | GLB traj " << (glb ? std::to_string(glb->foundHits()) + " found, mu " + std::to_string(nMu(*glb)) + ", chi2/ndof " + std::to_string(glb->chiSquared() / std::max(1, glb->ndof())) : "none")
                                        << " | " << step;
      }
      if (glb) { glbTraj.push_back(std::move(glb)); glbOf.push_back(i); } else ++nGlbFail_;
    }
    auto saH = loader_->loadTracks(saTraj, e, topo, "sa");
    auto glbH = loader_->loadTracks(glbTraj, e, topo, "glb");
    std::vector<int> saTk = mapBack(*saH, saOf, mus), glbTk = mapBack(*glbH, glbOf, mus);

    auto out = std::make_unique<reco::MuonCollection>();
    for (unsigned i = 0; i < mus.size(); ++i) {
      reco::Muon m = mus[i];
      unsigned type = m.type() | reco::Muon::Phase2Muon;
      if (saTk[i] >= 0) { m.setOuterTrack(reco::TrackRef(saH, saTk[i])); type |= reco::Muon::StandAloneMuon; }
      if (glbTk[i] >= 0 && saTk[i] >= 0) { m.setGlobalTrack(reco::TrackRef(glbH, glbTk[i])); type |= reco::Muon::GlobalMuon; }
      // FIXME: a combined fit without a standalone fit is dropped. PF's global tests need both, and a muon without them stays tracker-only.
      m.setType(type);
      std::vector<reco::MuonChamberMatch> cm = m.matches();
      for (auto& k : cm)
        if (!k.segmentMatches.empty())
          k.segmentMatches[best(k)].mask |= reco::MuonSegmentMatch::BestInChamberByDR | reco::MuonSegmentMatch::BelongsToTrackByDR;
      m.setMatches(cm);
      out->push_back(m);
    }
    nMu_ += mus.size();
    for (int x : glbTk) nGlb_ += (x >= 0);
    for (int x : saTk) nSa_ += (x >= 0);
    e.put(std::move(out));
  }

  ~MuhltGlobalFit() override {
    edm::LogPrint("MuhltGlobalFit") << "MuhltGlobalFit summary: muons " << nMu_ << ", with standalone track " << nSa_ << ", with global track "
                                    << nGlb_ << "; skipped for fewer than " << minMuonHits_ << " muon hits " << nFewHits_
                                    << "; standalone fit failed " << nSaFail_ << ", combined fit failed " << nGlbFail_
                                    << "; events with a track dropped by the loader " << nSkippedByLoader_;
  }

private:
  // index of the segment closest to the track's extrapolated position in the chamber (local x, y)
  static unsigned best(const reco::MuonChamberMatch& k) {
    unsigned b = 0;
    float bd = 1e30;
    for (unsigned j = 0; j < k.segmentMatches.size(); ++j) {
      const auto& s = k.segmentMatches[j];
      const float dd = (s.x - k.x) * (s.x - k.x) + (s.hasZed() ? (s.y - k.y) * (s.y - k.y) : 0.f);
      if (dd < bd) { bd = dd; b = j; }
    }
    return b;
  }
  static void unpack(const TrackingRecHit* h, std::vector<const TrackingRecHit*>& out) {
    std::vector<const TrackingRecHit*> sub = h->recHits();
    if (sub.empty()) { out.push_back(h); return; }
    for (const TrackingRecHit* s : sub) unpack(s, out);
  }
  std::unique_ptr<Trajectory> fit(const TrajectoryFitter& f, const Propagator& prop, TrajectoryStateOnSurface start,
                                  const Trajectory::ConstRecHitContainer& hits) const {
    if (hits.empty() || !start.isValid()) return nullptr;
    start.rescaleError(errScale_);
    TrajectoryStateOnSurface first = prop.propagate(start, hits.front()->det()->surface());
    if (!first.isValid()) return nullptr;
    TrajectorySeed seed(PTrajectoryStateOnDet(), TrajectorySeed::RecHitContainer(), alongMomentum);
    Trajectory t = f.fitOne(seed, hits, first);
    if (!t.isValid() || t.empty()) return nullptr;
    return std::make_unique<Trajectory>(std::move(t));
  }
  // The loader skips a trajectory whose extrapolation to the beam line fails, so the k-th track need not come from the k-th trajectory.
  // The extras just put by this module cannot be read back in this event, so tracks are mapped back in order: the k-th track goes to the
  // next trajectory whose muon's tracker track lies within dR 0.3 of it. When no trajectory was skipped, the mapping is the identity.
  std::vector<int> mapBack(const reco::TrackCollection& tks, const std::vector<int>& muOf, const reco::MuonCollection& mus) {
    std::vector<int> r(mus.size(), -1);
    if (tks.size() == muOf.size()) {
      for (unsigned k = 0; k < tks.size(); ++k) r[muOf[k]] = k;
      return r;
    }
    ++nSkippedByLoader_;
    unsigned j = 0;
    for (unsigned k = 0; k < tks.size(); ++k) {
      while (j < muOf.size() && reco::deltaR(tks[k], *mus[muOf[j]].innerTrack()) > 0.3) ++j;
      if (j == muOf.size()) {
        edm::LogWarning("MuhltGlobalFit") << "track " << k << " not mapped back to a muon";  // FIXME: left without fit refs
        break;
      }
      r[muOf[j]] = k;
      ++j;
    }
    return r;
  }

  edm::EDGetTokenT<reco::MuonCollection> muToken_;
  edm::ESGetToken<TrajectoryFitter, TrajectoryFitter::Record> fitterToken_;
  edm::ESGetToken<TransientTrackingRecHitBuilder, TransientRecHitRecord> tkBuilderToken_, muBuilderToken_;
  edm::ESGetToken<GlobalTrackingGeometry, GlobalTrackingGeometryRecord> geomToken_;
  edm::ESGetToken<MagneticField, IdealMagneticFieldRecord> fieldToken_;
  edm::ESGetToken<TrackerTopology, TrackerTopologyRcd> topoToken_;
  std::string propName_;
  double errScale_;
  int minMuonHits_;
  bool debug_;
  std::unique_ptr<MuonServiceProxy> service_;
  std::unique_ptr<MuonTrackLoader> loader_;
  unsigned long nMu_ = 0, nSa_ = 0, nGlb_ = 0, nFewHits_ = 0, nSaFail_ = 0, nGlbFail_ = 0, nSkippedByLoader_ = 0;
};
DEFINE_FWK_MODULE(MuhltGlobalFit);
