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
// V4 (22 Dec 2026, his "yes, chamber search first, then port types 2 and 3", relayed by hltmenu 14:0x PT), chamberSearch=True:
//   the chamber matches of the output muons are replaced by the release's own search: TrackDetectorAssociator on the muon's tracker
//   track (direction Any, SteppingHelixPropagatorAny, the release's TrackAssociatorParameters), DT and CSC segments kept with
//   |dx| < maxAbsDx or pull x < maxAbsPullX, and the same for y, then the arbitration of MuonIdProducer::fillArbitrationInfo among
//   the muons of this collection (BelongsToTrack*, Arbitrated, BestInChamber*, BestInStation*). As MuonIdProducer::fillMuonId and
//   fillArbitrationInfo of CMSSW_20_1_0_pre5, copied. The fits above still use the segments of our own matching (unchanged).
//   FIXME: no GEM or ME0 matches and no ME1/a duplicate cleaning (arbClean), both endcap only. chamberSearch=False keeps V3 exactly.
// V5 (22 Dec 2026, his "fix outliyers.", relayed by hltmenu), outlierChi2 > 0: before both fits, the segments are filtered as the
//   release standalone muon filters them (MuonTrajectoryUpdator, Granularity 0, MaxChi2 25 in hltL2MuonsFromL1TkMuon): outwards from
//   the tracker track's outer state, a segment with chi2 above outlierChi2 against the prediction is dropped. The release global refit
//   (GlobalMuonRefitter, MuonHitsOption 1) keeps every hit of its standalone track, so this filter is the release's only outlier step.
//   outlierChi2=0 keeps V4 exactly.
// V6 (23 Dec 2026, his "yes, release isolation, no cut on pileup muons." 06:45 PT, relayed by hltmenu), fillIsolation=True: the output
//   muons get isolationR03 and isolationR05 (sumPt, nTracks, trackerVetoPt) and isIsolationValid, so PF's isolated-muon route
//   (PFMuonAlgo::isIsolatedMuon) can open. The track deposit is the release's own TrackExtractor, made through the IsoDepositExtractor
//   factory from TrackExtractorPSet and filled as MuonIdProducer::fillMuonIsolation does (CMSSW_20_1_0_pre5), on the muon's inner track.
//   FIXME: the calorimeter fields (emEt, hadEt, hoEt) and nJets stay 0; PF's isolated route reads only sumPt.
//   fillIsolation=False (default) keeps V5 exactly. Offline estimate: studies/menu/2026-12-23-pf-iso/NOTE.md.
// V7 (23 Dec 2026, his "yes, fill calo compatibility and add it upstream. note to report" 07:59 PT and "go for the calo compatibility
//   build and 7 jobs" 08:14 PT, relayed by hltmenu), fillCaloCompatibility=True: every output muon gets calEnergy (em, had, ho, 3x3 and
//   5x5 sums, max deposits and their times) from a TrackDetectorAssociator call on its inner track with ECAL, HCAL and HO on, and then
//   caloCompatibility from MuonCaloCompatibility (release templates, isPhase2 true). As MuonIdProducer::fillMuonId (energy part) and the
//   fillCaloCompatibility step of CMSSW_20_1_0_pre5, copied. Without the energy every barrel muon would get the fixed value 0.12345.
//   Reason: caloCompatibility stays -9999 at HLT, so muon::TM2DCompatibilityTight never passes below |eta| 1.52 (NOTE_pfcriteria.md).
//   FIXME: the templates (MuID_templates_*_lowPt_3_1_norm.root) were made with Run-1 calorimeter response, without PU200.
//   FIXME: direction Any, where MuonIdProducer uses Any or InsideOut by track; crossedHadRecHits are not stored.
//   fillCaloCompatibility=False (default) keeps V6 exactly. Plan: studies/menu/2026-12-23-pf-iso/PLAN_calocompat.md.
#include <algorithm>
#include <cmath>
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
#include "TrackingTools/TrackAssociator/interface/TrackDetectorAssociator.h"
#include "TrackingTools/TrackAssociator/interface/TrackAssociatorParameters.h"
#include "RecoMuon/MuonIdentification/interface/MuonArbitrationMethods.h"
#include "DataFormats/MuonDetId/interface/MuonSubdetId.h"
#include "TrackingTools/KalmanUpdators/interface/KFUpdator.h"
#include "TrackingTools/KalmanUpdators/interface/Chi2MeasurementEstimator.h"
#include "PhysicsTools/IsolationAlgos/interface/IsoDepositExtractor.h"
#include "PhysicsTools/IsolationAlgos/interface/IsoDepositExtractorFactory.h"
#include "DataFormats/MuonReco/interface/MuonIsolation.h"
#include "DataFormats/MuonReco/interface/MuonEnergy.h"
#include "RecoMuon/MuonIdentification/interface/MuonCaloCompatibility.h"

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
        debug_(p.existsAs<bool>("debug") ? p.getParameter<bool>("debug") : false),
        chamberSearch_(p.existsAs<bool>("chamberSearch") ? p.getParameter<bool>("chamberSearch") : false),
        outlierChi2_(p.existsAs<double>("outlierChi2") ? p.getParameter<double>("outlierChi2") : 0.),
        fillIsolation_(p.existsAs<bool>("fillIsolation") ? p.getParameter<bool>("fillIsolation") : false),
        fillCaloCompat_(p.existsAs<bool>("fillCaloCompatibility") ? p.getParameter<bool>("fillCaloCompatibility") : false) {
    if (fillIsolation_) {  // V6: the release track deposit (MuonIdProducer constructor, same factory call)
      const edm::ParameterSet& tp = p.getParameter<edm::ParameterSet>("TrackExtractorPSet");
      isoTrack_ = IsoDepositExtractorFactory::get()->create(tp.getParameter<std::string>("ComponentName"), tp, consumesCollector());
    }
    if (outlierChi2_ > 0) outlierEst_ = std::make_unique<Chi2MeasurementEstimator>(outlierChi2_);
    if (chamberSearch_) {
      auto ic = consumesCollector();
      assocPars_.loadParameters(p.getParameter<edm::ParameterSet>("TrackAssociatorParameters"), ic);
      assocPropToken_ = esConsumes(edm::ESInputTag("", "SteppingHelixPropagatorAny"));
      maxAbsDx_ = p.getParameter<double>("maxAbsDx");
      maxAbsPullX2_ = std::pow(p.getParameter<double>("maxAbsPullX"), 2);
      maxAbsDy_ = p.getParameter<double>("maxAbsDy");
      maxAbsPullY2_ = std::pow(p.getParameter<double>("maxAbsPullY"), 2);
    }
    if (fillCaloCompat_) {  // V7: as the MuonIdProducer constructor (TrackAssociatorParameters, MuonCaloCompatibility)
      auto ic = consumesCollector();
      caloPars_.loadParameters(p.getParameter<edm::ParameterSet>("CaloAssociatorParameters"), ic);
      if (!chamberSearch_) assocPropToken_ = esConsumes(edm::ESInputTag("", "SteppingHelixPropagatorAny"));
      caloCompat_.configure(p.getParameter<edm::ParameterSet>("MuonCaloCompatibility"), true);
    }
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
      const reco::Track& tk = *m.innerTrack();
      // one segment per chamber, the one closest to the track's extrapolated position (two segments of one chamber in the same fit
      // gave chi2/ndof 13 to 12000, 22 Dec 10:37 PT, out/globalfit_result.md)
      Trajectory::ConstRecHitContainer segHits;
      for (const auto& ch : m.matches())
        for (const auto& s : ch.segmentMatches) {
          if (&s != &ch.segmentMatches[best(ch)]) continue;
          const TrackingRecHit* seg = nullptr;
          if (s.dtSegmentRef.isNonnull()) seg = &*s.dtSegmentRef;
          else if (s.cscSegmentRef.isNonnull()) seg = &*s.cscSegmentRef;
          if (seg == nullptr) continue;
          segHits.push_back(muBuilder.build(seg));
        }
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
      // V5 outlier rejection (outlierChi2 > 0): the segment filter of the release standalone muon (hltL2MuonsFromL1TkMuon,
      // MuonTrajectoryUpdator with Granularity 0, MaxChi2 25, KFUpdator): walk the segments outwards, each segment as one measurement,
      // and drop a segment whose chi2 against the predicted state is above outlierChi2. The prediction starts from the tracker
      // track's outer state, where the release starts from its L1-seeded standalone state.
      if (outlierChi2_ > 0) {
        std::sort(segHits.begin(), segHits.end(), byPath);
        Trajectory::ConstRecHitContainer kept;
        TrajectoryStateOnSurface cur = trajectoryStateTransform::outerStateOnSurface(tk, geom, field);
        for (const auto& sh : segHits) {
          ++nSegIn_;
          TrajectoryStateOnSurface pred = cur.isValid() ? prop->propagate(cur, sh->det()->surface()) : TrajectoryStateOnSurface();
          if (!pred.isValid()) {  // FIXME: segment kept unjudged when the propagation fails (counted in the summary)
            ++nSegPropFail_;
            kept.push_back(sh);
            continue;
          }
          const auto c = outlierEst_->estimate(pred, *sh);
          if (!c.first) { ++nSegRejected_; continue; }
          const TrajectoryStateOnSurface upd = kfUpdator_.update(pred, *sh);
          if (!upd.isValid()) { ++nSegUpdFail_; continue; }  // as MuonTrajectoryUpdator: the hit is skipped, the state reverts
          cur = upd;
          kept.push_back(sh);
        }
        segHits.swap(kept);
      }
      // muon rechits: the 1D DT hits and 2D CSC hits of the kept segments (as MuonTrackLoader::unpackHit)
      Trajectory::ConstRecHitContainer muHits;
      for (const auto& sh : segHits) {
        std::vector<const TrackingRecHit*> leaves;
        unpack(sh->hit(), leaves);
        for (const TrackingRecHit* h : leaves)
          if (h->isValid()) muHits.push_back(muBuilder.build(h));
      }
      if ((int)muHits.size() < minMuonHits_) { ++nFewHits_; continue; }
      Trajectory::ConstRecHitContainer tkHits;
      for (auto it = tk.recHitsBegin(); it != tk.recHitsEnd(); ++it)
        if ((*it)->isValid()) tkHits.push_back(tkBuilder.build(&**it));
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
    if (chamberSearch_) {
      assoc_.setPropagator(&es.getData(assocPropToken_));
      for (auto& m : *out) {
        m.setMatches(search(e, es, *m.innerTrack()));
        for (const auto& k : m.matches()) nChSearch_ += !k.segmentMatches.empty();
      }
      arbitrate(*out);
      for (const auto& m : *out) nChArb_ += m.numberOfMatches(reco::Muon::SegmentAndTrackArbitration);
    }
    if (fillCaloCompat_) {  // V7: MuonIdProducer::fillMuonId energy part, then the calo compatibility
      assoc_.setPropagator(&es.getData(assocPropToken_));
      for (auto& m : *out) {
        TrackDetMatchInfo info = assoc_.associate(e, es, *m.innerTrack(), caloPars_, TrackDetectorAssociator::Any);
        reco::MuonEnergy muonEnergy;
        muonEnergy.em = info.crossedEnergy(TrackDetMatchInfo::EcalRecHits);
        muonEnergy.had = info.crossedEnergy(TrackDetMatchInfo::HcalRecHits);
        muonEnergy.ho = info.crossedEnergy(TrackDetMatchInfo::HORecHits);
        muonEnergy.tower = info.crossedEnergy(TrackDetMatchInfo::TowerTotal);
        muonEnergy.emS9 = info.nXnEnergy(TrackDetMatchInfo::EcalRecHits, 1);
        muonEnergy.emS25 = info.nXnEnergy(TrackDetMatchInfo::EcalRecHits, 2);
        muonEnergy.hadS9 = info.nXnEnergy(TrackDetMatchInfo::HcalRecHits, 1);
        muonEnergy.hoS9 = info.nXnEnergy(TrackDetMatchInfo::HORecHits, 1);
        muonEnergy.towerS9 = info.nXnEnergy(TrackDetMatchInfo::TowerTotal, 1);
        muonEnergy.ecal_position = info.trkGlobPosAtEcal;
        muonEnergy.hcal_position = info.trkGlobPosAtHcal;
        if (!info.crossedEcalIds.empty()) muonEnergy.ecal_id = info.crossedEcalIds.front();
        if (!info.crossedHcalIds.empty()) muonEnergy.hcal_id = info.crossedHcalIds.front();
        DetId emMaxId = info.findMaxDeposition(TrackDetMatchInfo::EcalRecHits, 2);
        for (const auto& hit : info.ecalRecHits) {
          if (hit->id() != emMaxId) continue;
          muonEnergy.emMax = hit->energy();
          muonEnergy.ecal_time = hit->time();
        }
        DetId hadMaxId = info.findMaxDeposition(TrackDetMatchInfo::HcalRecHits, 1);
        for (const auto& hit : info.hcalRecHits) {
          if (hit->id() != hadMaxId) continue;
          muonEnergy.hadMax = hit->energy();
          muonEnergy.hcal_time = hit->time();
        }
        m.setCalEnergy(muonEnergy);
        m.setCaloCompatibility(caloCompat_.evaluate(m));
        ++nCalo_;
        nCaloNoDep_ += (muonEnergy.em == 0. && muonEnergy.had == 0.);
      }
    }
    if (fillIsolation_) {  // V6: as MuonIdProducer::fillMuonIsolation, track part, on the inner track (every muon here has one)
      for (auto& m : *out) {
        const reco::IsoDeposit dep = isoTrack_->deposit(e, es, *m.innerTrack());
        reco::MuonIsolation r03, r05;
        r03.sumPt = dep.depositWithin(0.3);
        r03.nTracks = dep.depositAndCountWithin(0.3).second;
        r03.trackerVetoPt = dep.candEnergy();
        r05.sumPt = dep.depositWithin(0.5);
        r05.nTracks = dep.depositAndCountWithin(0.5).second;
        r05.trackerVetoPt = dep.candEnergy();
        m.setIsolation(r03, r05);
        ++nIso_;
        nIsoRel01_ += (r03.sumPt < 0.1 * m.pt());
      }
    }
    for (int x : glbTk) nGlb_ += (x >= 0);
    for (int x : saTk) nSa_ += (x >= 0);
    e.put(std::move(out));
  }

  ~MuhltGlobalFit() override {
    edm::LogPrint("MuhltGlobalFit") << "MuhltGlobalFit summary: muons " << nMu_ << ", with standalone track " << nSa_ << ", with global track "
                                    << nGlb_ << "; skipped for fewer than " << minMuonHits_ << " muon hits " << nFewHits_
                                    << "; standalone fit failed " << nSaFail_ << ", combined fit failed " << nGlbFail_
                                    << "; events with a track dropped by the loader " << nSkippedByLoader_
                                    << "; chamber search " << (chamberSearch_ ? "on" : "off") << ", chambers with a segment " << nChSearch_
                                    << ", arbitrated chambers " << nChArb_ << "; outlier chi2 cut " << outlierChi2_
                                    << ", segments judged " << nSegIn_ << ", rejected " << nSegRejected_ << ", kept unjudged (propagation failed) "
                                    << nSegPropFail_ << ", dropped (update failed) " << nSegUpdFail_
                                    << "; isolation " << (fillIsolation_ ? "filled" : "off") << " for " << nIso_ << " muons, R03 sumPt / muon pT < 0.1 for " << nIsoRel01_
                                    << "; calo compatibility " << (fillCaloCompat_ ? "filled" : "off") << " for " << nCalo_ << " muons, no ECAL or HCAL deposit " << nCaloNoDep_;
  }

private:
  // MuonIdProducer::fillMuonId, muon match part, DT and CSC only (CMSSW_20_1_0_pre5)
  std::vector<reco::MuonChamberMatch> search(edm::Event& e, const edm::EventSetup& es, const reco::Track& trk) {
    std::vector<reco::MuonChamberMatch> res;
    TrackDetMatchInfo info = assoc_.associate(e, es, trk, assocPars_, TrackDetectorAssociator::Any);
    for (const auto& chamber : info.chambers) {
      if (chamber.id.subdetId() != MuonSubdetId::DT && chamber.id.subdetId() != MuonSubdetId::CSC) continue;  // FIXME: GEM, ME0, RPC not used
      reco::MuonChamberMatch mc;
      const auto& lErr = chamber.tState.localError();
      const auto& lPos = chamber.tState.localPosition();
      const auto& lDir = chamber.tState.localDirection();
      const auto& le = lErr.positionError();
      mc.x = lPos.x(); mc.y = lPos.y(); mc.xErr = std::sqrt(le.xx()); mc.yErr = std::sqrt(le.yy());
      mc.dXdZ = lDir.z() != 0 ? lDir.x() / lDir.z() : 9999; mc.dYdZ = lDir.z() != 0 ? lDir.y() / lDir.z() : 9999;
      AlgebraicSymMatrix55 cov = lErr.matrix();
      mc.dXdZErr = cov(1, 1) > 0 ? std::sqrt(cov(1, 1)) : 0; mc.dYdZErr = cov(2, 2) > 0 ? std::sqrt(cov(2, 2)) : 0;
      mc.edgeX = chamber.localDistanceX; mc.edgeY = chamber.localDistanceY; mc.id = chamber.id; mc.dPhidZ = 9999;
      for (const auto& sg : chamber.segments) {
        reco::MuonSegmentMatch ms;
        ms.x = sg.segmentLocalPosition.x(); ms.y = sg.segmentLocalPosition.y();
        ms.dXdZ = sg.segmentLocalDirection.z() ? sg.segmentLocalDirection.x() / sg.segmentLocalDirection.z() : 0;
        ms.dYdZ = sg.segmentLocalDirection.z() ? sg.segmentLocalDirection.y() / sg.segmentLocalDirection.z() : 0;
        ms.xErr = sg.segmentLocalErrorXX > 0 ? std::sqrt(sg.segmentLocalErrorXX) : 0;
        ms.yErr = sg.segmentLocalErrorYY > 0 ? std::sqrt(sg.segmentLocalErrorYY) : 0;
        ms.dXdZErr = sg.segmentLocalErrorDxDz > 0 ? std::sqrt(sg.segmentLocalErrorDxDz) : 0;
        ms.dYdZErr = sg.segmentLocalErrorDyDz > 0 ? std::sqrt(sg.segmentLocalErrorDyDz) : 0;
        ms.t0 = sg.t0; ms.mask = 0; ms.dtSegmentRef = sg.dtSegmentRef; ms.cscSegmentRef = sg.cscSegmentRef;
        ms.hasZed_ = sg.hasZed; ms.hasPhi_ = sg.hasPhi; ms.dPhidZ = 9999;
        const double dx = std::abs(ms.x - mc.x), dy = std::abs(ms.y - mc.y);
        bool okx = dx < maxAbsDx_, oky = dy < maxAbsDy_;
        if (!okx && ms.xErr > 0 && mc.xErr > 0) okx = dx * dx < maxAbsPullX2_ * (ms.xErr * ms.xErr + mc.xErr * mc.xErr);
        if (!oky && ms.yErr > 0 && mc.yErr > 0) oky = dy * dy < maxAbsPullY2_ * (ms.yErr * ms.yErr + mc.yErr * mc.yErr);
        if (okx && oky) mc.segmentMatches.push_back(ms);
      }
      res.push_back(mc);
    }
    return res;
  }
  static bool approxEqual(double a, double b) { return std::abs(a - b) < 1e-3; }
  // MuonIdProducer::fillArbitrationInfo for tracker muons (all muons here have a tracker track), without the ME1/a cleaning
  static void arbitrate(reco::MuonCollection& mus) {
    typedef std::vector<std::pair<reco::MuonChamberMatch*, reco::MuonSegmentMatch*>> Pairs;
    using M = reco::MuonSegmentMatch;
    auto flag = [](Pairs& v, const std::vector<unsigned>& fl) {
      if (v.size() == 1) { for (unsigned f : fl) v.front().second->setMask(f); return; }
      for (unsigned f : fl) {
        if (f == M::BelongsToTrackByDX_DPhiDZ || f == M::BestInChamberByDX_DPhiDZ || f == M::BestInStationByDX_DPhiDZ)
          std::sort(v.begin(), v.end(), SortMuonSegmentMatches(f, 0.45, 0.00003));   // MuonIdProducer defaults dxNorm, dDphiDzNorm FIXME: read from the release config
        else
          std::sort(v.begin(), v.end(), SortMuonSegmentMatches(f));
        v.front().second->setMask(f);
      }
    };
    const std::vector<unsigned> belongs{M::BelongsToTrackByDRSlope, M::BelongsToTrackByDXSlope, M::BelongsToTrackByDR, M::BelongsToTrackByDX, M::BelongsToTrackByDX_DPhiDZ};
    const std::vector<unsigned> inCh{M::BestInChamberByDRSlope, M::BestInChamberByDXSlope, M::BestInChamberByDR, M::BestInChamberByDX, M::BestInChamberByDX_DPhiDZ};
    const std::vector<unsigned> inSt{M::BestInStationByDRSlope, M::BestInStationByDXSlope, M::BestInStationByDR, M::BestInStationByDX, M::BestInStationByDX_DPhiDZ};
    Pairs chamberPairs, stationPairs, arb;
    for (unsigned i1 = 0; i1 < mus.size(); ++i1) {
      auto& mu1 = mus[i1];
      for (auto& ch1 : mu1.matches()) {
        if (ch1.segmentMatches.empty()) continue;
        chamberPairs.clear();
        for (auto& s1 : ch1.segmentMatches) {
          chamberPairs.emplace_back(&ch1, &s1);
          if (s1.isMask()) continue;
          arb.clear();
          arb.emplace_back(&ch1, &s1);
          for (unsigned i2 = i1 + 1; i2 < mus.size(); ++i2)
            for (auto& ch2 : mus[i2].matches())
              for (auto& s2 : ch2.segmentMatches) {
                if (s2.isMask()) continue;
                if (approxEqual(s2.x, s1.x) && approxEqual(s2.y, s1.y) && approxEqual(s2.dXdZ, s1.dXdZ) && approxEqual(s2.dYdZ, s1.dYdZ) &&
                    approxEqual(s2.xErr, s1.xErr) && approxEqual(s2.yErr, s1.yErr) && approxEqual(s2.dXdZErr, s1.dXdZErr) &&
                    approxEqual(s2.dYdZErr, s1.dYdZErr))
                  arb.emplace_back(&ch2, &s2);
              }
          if (arb.size() == 1) { flag(arb, belongs); arb.front().second->setMask(M::Arbitrated); }
          else { flag(arb, belongs); for (auto& a : arb) a.second->setMask(M::Arbitrated); }
        }
        flag(chamberPairs, inCh);
      }
      for (int st = 1; st < 5; ++st)
        for (int det = 1; det <= 5; ++det) {
          stationPairs.clear();
          for (auto& ch : mu1.matches()) {
            if (!(ch.station() == st && ch.detector() == det)) continue;
            for (auto& s : ch.segmentMatches) stationPairs.emplace_back(&ch, &s);
          }
          if (!stationPairs.empty()) flag(stationPairs, inSt);
        }
    }
  }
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
  bool chamberSearch_;
  double outlierChi2_;
  bool fillIsolation_;                                                   // V6
  std::unique_ptr<reco::isodeposit::IsoDepositExtractor> isoTrack_;     // V6
  unsigned long nIso_ = 0, nIsoRel01_ = 0;                               // V6 summary
  bool fillCaloCompat_;                                                  // V7
  TrackAssociatorParameters caloPars_;                                   // V7
  MuonCaloCompatibility caloCompat_;                                     // V7
  unsigned long nCalo_ = 0, nCaloNoDep_ = 0;                             // V7 summary
  std::unique_ptr<Chi2MeasurementEstimator> outlierEst_;
  KFUpdator kfUpdator_;
  unsigned long nSegIn_ = 0, nSegRejected_ = 0, nSegPropFail_ = 0, nSegUpdFail_ = 0;
  TrackDetectorAssociator assoc_;
  TrackAssociatorParameters assocPars_;
  edm::ESGetToken<Propagator, TrackingComponentsRecord> assocPropToken_;
  double maxAbsDx_ = 0, maxAbsPullX2_ = 0, maxAbsDy_ = 0, maxAbsPullY2_ = 0;
  unsigned long nChSearch_ = 0, nChArb_ = 0;
  std::unique_ptr<MuonServiceProxy> service_;
  std::unique_ptr<MuonTrackLoader> loader_;
  unsigned long nMu_ = 0, nSa_ = 0, nGlb_ = 0, nFewHits_ = 0, nSaFail_ = 0, nGlbFail_ = 0, nSkippedByLoader_ = 0;
};
DEFINE_FWK_MODULE(MuhltGlobalFit);
