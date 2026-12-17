// Same as MuhltKFSeg of 2026-12-17-kalman-on-ours, and the fitted candidates are put in the event as tracks and muons.
// Kalman fit of the release on the segments of given standalone candidates (17 Dec 2026). NOT CHECKED.
// No pattern recognition, no beam spot, no RPC or GEM. The hits are those of the listed segments of hltDt4DSegments and hltCscSegments
// (DT wire hits of both views, CSC 2D hits). Fitter, smoother, updator of TrackingTools with SteppingHelixPropagatorAny (as offline standalone).
// Fit from outside in, smoothed, repeated nIter times from the smoothed outermost state with errors x 100. The innermost state goes to the beam line
// as in MuonTrackLoader::buildTrackAtPCA of the offline standalone muon (same kind of propagator, with energy loss).
// Input text, one line per candidate: lumi evt cand k n i1 x1 ... in xn.  k = q/pT of the start, i = row in the ms_ list of the event (all DT, then all CSC), x = local x to verify.
// Output text: lumi evt cand status q/pt pt eta phi err(q/p)*p dxy z chi2 ndof nhits pt_inner.   status 0 ok, 1 too few hits, 2 fit failed, 3 not reaching the beam line
#include "FWCore/Framework/interface/one/EDProducer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
#include "DataFormats/BeamSpot/interface/BeamSpot.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"
#include "Geometry/CommonTopologies/interface/GlobalTrackingGeometry.h"
#include "Geometry/Records/interface/GlobalTrackingGeometryRecord.h"
#include "MagneticField/Engine/interface/MagneticField.h"
#include "MagneticField/Records/interface/IdealMagneticFieldRecord.h"
#include "TrackingTools/GeomPropagators/interface/Propagator.h"
#include "TrackingTools/KalmanUpdators/interface/Chi2MeasurementEstimator.h"
#include "TrackingTools/KalmanUpdators/interface/KFUpdator.h"
#include "TrackingTools/Records/interface/TrackingComponentsRecord.h"
#include "TrackingTools/Records/interface/TransientRecHitRecord.h"
#include "TrackingTools/TrackFitters/interface/KFTrajectoryFitter.h"
#include "TrackingTools/TrackFitters/interface/KFTrajectorySmoother.h"
#include "TrackingTools/TrajectoryState/interface/TrajectoryStateOnSurface.h"
#include "TrackingTools/TransientTrackingRecHit/interface/TransientTrackingRecHitBuilder.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>

struct MuhltCandT {
  int id;
  double k;
  std::vector<std::pair<int, double>> seg;
};

class MuhltKFTrack : public edm::one::EDProducer<> {
public:
  explicit MuhltKFTrack(const edm::ParameterSet& p)
      : dtTok_(consumes<DTRecSegment4DCollection>(p.getParameter<edm::InputTag>("dtSegments"))),
        cscTok_(consumes<CSCSegmentCollection>(p.getParameter<edm::InputTag>("cscSegments"))),
        bsTok_(consumes<reco::BeamSpot>(p.getParameter<edm::InputTag>("beamSpot"))),
        geoTok_(esConsumes()),
        magTok_(esConsumes()),
        propTok_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("propagator")))),
        bldTok_(esConsumes(edm::ESInputTag("", "MuonRecHitBuilder"))),
        nIter_(p.getParameter<int>("nIter")),
        startPt_(p.getParameter<double>("startPt")),
        sigmaK_(p.getParameter<double>("sigmaK")),
        out_(p.getParameter<std::string>("output")) {
    std::ifstream f(p.getParameter<std::string>("candidates"));
    if (!f.good())
      throw cms::Exception("MuhltKFTrack") << "no candidate file";
    std::string l;
    while (std::getline(f, l)) {
      std::istringstream s(l);
      unsigned int lumi;
      unsigned long long evt;
      MuhltCandT c;
      int n;
      s >> lumi >> evt >> c.id >> c.k >> n;
      for (int i = 0; i < n; ++i) {
        int a;
        double x;
        s >> a >> x;
        c.seg.emplace_back(a, x);
      }
      if (s.fail())
        throw cms::Exception("MuhltKFTrack") << "bad line " << l;
      cand_[{lumi, evt}].push_back(c);
    }
    of_.open(out_);
    produces<reco::TrackCollection>();
    produces<reco::MuonCollection>();
    produces<std::vector<int>>("cand");
  }

  void produce(edm::Event& ev, const edm::EventSetup& es) override {
    const auto it = cand_.find({ev.luminosityBlock(), ev.id().event()});
    auto tks = std::make_unique<reco::TrackCollection>();
    auto mus = std::make_unique<reco::MuonCollection>();
    auto ids = std::make_unique<std::vector<int>>();
    if (it == cand_.end()) {
      ev.put(std::move(tks));
      ev.put(std::move(mus));
      ev.put(std::move(ids), "cand");
      return;
    }
    const auto& geo = es.getData(geoTok_);
    const auto& mag = es.getData(magTok_);
    const auto& bld = es.getData(bldTok_);
    const auto& bs = ev.get(bsTok_);
    std::vector<const DTRecSegment4D*> dt;
    std::vector<const CSCSegment*> csc;
    for (const auto& g : ev.get(dtTok_))
      dt.push_back(&g);
    for (const auto& g : ev.get(cscTok_))
      csc.push_back(&g);
    KFUpdator upd;
    Chi2MeasurementEstimator est(100000., 3.);
    std::unique_ptr<Propagator> pr(es.getData(propTok_).clone());
    KFTrajectoryFitter fit(*pr, upd, est, 3);
    KFTrajectorySmoother smo(*pr, upd, est, 100.f, 3);
    for (const auto& c : it->second) {
      std::vector<std::pair<float, TransientTrackingRecHit::ConstRecHitPointer>> h;
      GlobalPoint far;
      GlobalVector fdir;
      float best = -1;
      const int nd = dt.size();
      for (const auto& [i, x] : c.seg) {
        const bool isDT = i < nd;
        if (i < 0 || i >= nd + int(csc.size()))
          throw cms::Exception("MuhltKFTrack") << "segment row out of range";
        const LocalPoint lp = isDT ? dt[i]->localPosition() : csc[i - nd]->localPosition();
        const LocalVector ld = isDT ? dt[i]->localDirection() : csc[i - nd]->localDirection();
        if (std::abs(lp.x() - x) > 0.01)
          throw cms::Exception("MuhltKFTrack") << "segment does not match its row " << lp.x() << " " << x;
        const GeomDet* ch = geo.idToDet(isDT ? DetId(dt[i]->chamberId().rawId()) : DetId(csc[i - nd]->cscDetId().chamberId().rawId()));
        const GlobalPoint gp = ch->toGlobal(lp);
        GlobalVector gd = ch->toGlobal(ld);
        if (gd.x() * gp.x() + gd.y() * gp.y() + gd.z() * gp.z() < 0)
          gd = -gd;
        if (gp.mag() > best) {
          best = gp.mag();
          far = gp;
          fdir = gd.unit();
        }
        auto add = [&](const TrackingRecHit& r) {
          if (r.isValid())
            h.emplace_back(0.f, bld.build(&r));
        };
        if (isDT) {
          if (dt[i]->hasPhi())
            for (const auto& r : dt[i]->phiSegment()->specificRecHits())
              add(r);
          if (dt[i]->hasZed())
            for (const auto& r : dt[i]->zSegment()->specificRecHits())
              add(r);
        } else
          for (const auto& r : csc[i - nd]->specificRecHits())
            add(r);
      }
      of_ << it->first.first << " " << it->first.second << " " << c.id << " ";
      if (h.size() < 4) {
        of_ << "1 0 0 0 0 0 0 0 0 0 " << h.size() << " 0\n";
        continue;
      }
      for (auto& q : h) {
        const auto& p = q.second->det()->surface().position();
        q.first = p.x() * fdir.x() + p.y() * fdir.y() + p.z() * fdir.z();
      }
      // outermost first
      std::stable_sort(h.begin(), h.end(), [](const auto& a, const auto& b) { return a.first > b.first; });
      TransientTrackingRecHit::ConstRecHitContainer hits;
      for (auto& q : h)
        hits.push_back(q.second);
      const double kin = startPt_ > 0 ? 1. / startPt_ : c.k;  // startPt > 0: the same start for every candidate, positive charge, nothing from our fit
      const double pt = std::clamp(1. / std::max(std::abs(kin), 1e-4), 3., 200.);
      const double pp = pt / std::max(double(fdir.perp()), .05);
      AlgebraicSymMatrix55 C;
      C(0, 0) = sigmaK_ > 0 ? std::pow(sigmaK_ * fdir.perp(), 2) : 1. / (pp * pp);  // sigmaK = error of q/pT in 1/GeV, 0 = 100% of the start
      C(1, 1) = C(2, 2) = .1 * .1;
      C(3, 3) = C(4, 4) = 10. * 10.;
      const GlobalVector mom(fdir.x() * pp, fdir.y() * pp, fdir.z() * pp);
      const FreeTrajectoryState fts(GlobalTrajectoryParameters(far, mom, kin > 0 ? 1 : -1, &mag), CurvilinearTrajectoryError(C));
      TrajectoryStateOnSurface start = pr->propagate(fts, hits.front()->det()->surface());
      Trajectory last;
      bool ok = start.isValid(), have = false;  // a repeated pass that fails leaves the last good fit

      for (int n = 0; ok && n < nIter_; ++n) {
        const TrajectorySeed seed({}, {}, oppositeToMomentum);
        const Trajectory t = fit.fitOne(seed, hits, start, TrajectoryFitter::standard);
        ok = t.isValid() && !t.empty();
        if (!ok)
          break;
        const Trajectory s = smo.trajectory(t);
        ok = s.isValid() && !s.empty();
        if (!ok)
          break;
        last = s;
        have = true;
        const TrajectoryStateOnSurface a = s.firstMeasurement().updatedState(), b = s.lastMeasurement().updatedState();
        start = a.globalPosition().mag() > b.globalPosition().mag() ? a : b;  // outermost
        if (sigmaK_ > 0)  // same wide start error in every pass
          start = TrajectoryStateOnSurface(FreeTrajectoryState(start.globalParameters(), CurvilinearTrajectoryError(C)), start.surface());
        else
          start.rescaleError(100.);
        start = pr->propagate(start, hits.front()->det()->surface());
        if (!start.isValid() && n < nIter_ - 1)
          ok = false;
      }
      if (!have) {
        of_ << "2 0 0 0 0 0 0 0 0 0 " << h.size() << " 0\n";
        continue;
      }
      const TrajectoryStateOnSurface in = last.geometricalInnermostState();
      const FreeTrajectoryState r = pr->propagate(*in.freeState(), bs);
      if (!r.hasError()) {
        of_ << "3 0 0 0 0 0 0 0 0 0 " << h.size() << " " << in.globalMomentum().perp() << "\n";
        continue;
      }
      const GlobalVector m = r.momentum();
      const GlobalPoint v = r.position();
      const double phi = m.phi();
      of_ << "0 " << r.charge() / m.perp() << " " << m.perp() << " " << m.eta() << " " << phi << " "
          << std::sqrt(r.curvilinearError().matrix()(0, 0)) * m.mag() << " " << -v.x() * std::sin(phi) + v.y() * std::cos(phi) << " " << v.z() << " "
          << last.chiSquared() << " " << last.ndof() << " " << h.size() << " " << in.globalMomentum().perp() << "\n";
      tks->emplace_back(last.chiSquared(), last.ndof(), reco::Track::Point(v.x(), v.y(), v.z()), reco::Track::Vector(m.x(), m.y(), m.z()), r.charge(), reco::Track::CovarianceMatrix(r.curvilinearError().matrix()));
      ids->push_back(c.id);
    }
    const auto h = ev.put(std::move(tks));
    for (unsigned i = 0; i < h->size(); ++i) {
      const auto& t = (*h)[i];
      reco::Muon mu(t.charge(), reco::Muon::LorentzVector(t.px(), t.py(), t.pz(), std::sqrt(t.p() * t.p() + 0.011163613)), t.referencePoint());
      mu.setOuterTrack(reco::TrackRef(h, i));
      mus->push_back(mu);
    }
    ev.put(std::move(mus));
    ev.put(std::move(ids), "cand");
  }

private:
  const edm::EDGetTokenT<DTRecSegment4DCollection> dtTok_;
  const edm::EDGetTokenT<CSCSegmentCollection> cscTok_;
  const edm::EDGetTokenT<reco::BeamSpot> bsTok_;
  const edm::ESGetToken<GlobalTrackingGeometry, GlobalTrackingGeometryRecord> geoTok_;
  const edm::ESGetToken<MagneticField, IdealMagneticFieldRecord> magTok_;
  const edm::ESGetToken<Propagator, TrackingComponentsRecord> propTok_;
  const edm::ESGetToken<TransientTrackingRecHitBuilder, TransientRecHitRecord> bldTok_;
  const int nIter_;
  const double startPt_, sigmaK_;
  const std::string out_;
  std::ofstream of_;
  std::map<std::pair<unsigned int, unsigned long long>, std::vector<MuhltCandT>> cand_;
};
DEFINE_FWK_MODULE(MuhltKFTrack);
