// muhlt probe ntuple (12 Dec 2026; v7 13 Dec 2026: L1 SA at muon station 1, KMTF rerun, track at muon surfaces;
// v8 13 Dec 2026: track also at the MB2 cylinder, for barrel SA muons whose phi is at DT station 2;
// v9 13 Dec 2026: second L1 SA list l1sb_* from l1SbMuonsPrompt/l1SbMuonsDisplaced (the GMT bypass, Muhlt/GmtBypass),
// same content as l1sa_*; empty when the tags are empty. Tracks are also preselected for the muon surfaces near l1sb prompt muons).
// Reads stored objects of a Phase-2 RelVal GEN-SIM-DIGI-RAW file (L1 muons, HLT general tracks,
// L2 muons, Path A HLT muons, truth) and writes one flat TTree per event.
// Positions "at the outer tracker surface" (OTS): a cylinder of radius otsR closed by planes at |z| = otsZ.
// No Path B reconstruction here: this is the input for the DeltaR study.
// v7: L1 SA muons are NOT at the vertex. Barrel (KMTF) SA phi is phi at muon station 1
// (Phase2L1TGMTKMTFProducer.cc:108, KMTFCore.cc:1278); OMTF/EMTF reference surface not checked.
// The SA swim to the OTS (l1sa_ots_*, v1-v6) is removed. Instead: tracks are propagated out to muon
// surfaces (MB1 cylinder, ME1 and ME2 planes, radii and z from the muon geometry), the truth muon's own
// sim hits give its position per station, and KMTF is rerun from the stored stubs to read phi at the vertex.
// v11 14 Dec 2026: inside-out muon matching. A copy of the release HLT tracker-muon builder (MuonIdProducer,
// hltPhase2L3MuonsNoID) is run on hltGeneralTracks alone with the stored DT, CSC and GEM segments (no L1 input, no
// outside-in input). Segment match on local x by |dx| < maxAbsDx only (A. Yagil 14 Dec: "use only dx cut and store
// pull value"). Stored per chamber crossed and per matched segment (io_ch_*, io_seg_*), keyed by the general-track
// index (trk_* arrays). Tracks with no matched DT/CSC segment are not in the builder output, so they have no io_ entry.
// v11b 14 Dec 2026: segment truth link io_seg_tp: the signal muon (tp_ index) that owns at least half of the segment's
// hits, else -1. A hit is owned when the muon has a sim hit in the same DT wire, or in the same CSC layer or GEM eta
// partition within |local x| < 0.5 cm (my choice). io_seg_nhit, io_seg_nown: hits of the segment and hits owned by
// that muon (by the best muon when io_seg_tp is -1).
// v12 14 Dec 2026: "shower" measure per io_ch_ row (A. Yagil 14 Dec ~14:04 PT: "these BGs will have a 'shower' of hits
// not just a segment.. so we may use these."; 14:50 PT: "finish the shower mesaure"). Muon rechits in the crossed chamber
// counted around the track position. DT (hltDt1DRecHits, remade in the cfg) and CSC (hltCsc2DRecHits, stored) only,
// -1 for other detectors. io_ch_nrh: all rechits of the chamber. io_ch_nrh5/10/20: rechits with |x_hit - io_ch_x| < 5,
// 10, 20 cm, hit position taken to the chamber local frame through the geometry (layer -> global -> chamber). DT: only
// phi-superlayer hits (SL1, SL3) enter the x counts, at the wire position (DTRecHit1DPair::localPosition, the mean of
// the left and right hypotheses, my choice); theta-superlayer (SL2) hits measure the chamber y and are counted in
// io_ch_nrhz10 (|y_hit - io_ch_y| < 10 cm). io_ch_nrhz10 is -1 for CSC. A missing collection or a failed geometry
// look-up gives a LogWarning and -1 (missing collection) or an uncounted hit (failed look-up).
// v13 14 Dec 2026: L1 tracker muons rerun with the barrel stub eta fix, stored BESIDE the released ones (A. Yagil 14 Dec
// ~15:50 PT: "2. fixed L1. agree to add it in"). Second set of branches l1tkfix_* from l1TkMuonsFix, filled by the same
// code as l1tk_* (fillL1Tk below). l1tk_* stay the stored released collection. Empty when the l1TkMuonsFix tag is empty.
// v14 15 Dec 2026 (A. Yagil 15 Dec ~13:48 PT, "yes" to a new ntuple version with segment direction, chamber id and pileup truth):
//  - io_ch_id raw chamber id; io_ch_dxdz, dydz and errors: track direction in the chamber local frame; io_seg_dxdz, dydz and
//    errors: segment direction. Direction residual = io_seg_dxdz - io_ch_dxdz (9999 in the builder when undefined).
//  - ms_*: every DT (hltDt4DSegments) and CSC (hltCscSegments) segment of the event in its chamber frame, matched or not. With
//    io_ch_id and io_ch_x this allows matching the tracks of one event to the segments of another (random-match control).
//  - trk_any_*: best tracking particle of each general track from ANY interaction (trk_tp keeps signal muons only): pdgId, bx,
//    interaction number (0 = signal), pT, production radius, shared-hit quality, and mudec_r = radius of the decay vertex with a
//    muon among its daughters (-1: none stored). Interaction number -1 and pdgId 0: no tracking particle.
// v15 15 Dec 2026 (A. Yagil 15 Dec 17:23 PT, segment time into a new ntuple version): time of every segment in the ms_* list, ns. No other change.
//  - ms_time: CSC = CSCSegment::time() (mean of strip peak times and wire times of the hits, 0 = in-time muon by calibration).
//    DT = t0 of the phi view (DTRecSegment2D::t0(), 3-parameter fit in DTSegmentUpdator::calculateT0corr, run for every 4D segment in the
//    HLT because computeT0Seg defaults to true; it is computed only, the segment position is not corrected). -999: no phi view or fit failed
//    (the fit needs hits on both sides of the wires); exactly 0: fewer than 3 hits, not computed.
//  - ms_timez: the same for the DT z view, -999 for CSC. ms_nhitphi: hits of the DT phi view, all hits for CSC.
//    io_seg_* rows have no own time: the ms_ row with the same event, io_ch_id and x (io_ch_x + io_seg_dx) is the same segment.
//  - pumu_*: every muon tracking particle above tpPtMin from interactions other than the signal one, in time and out of time.

#include <cmath>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>

#include "FWCore/Framework/interface/Frameworkfwd.h"
#include "FWCore/Framework/interface/one/EDAnalyzer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/EventSetup.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "FWCore/ServiceRegistry/interface/Service.h"
#include "CommonTools/UtilAlgos/interface/TFileService.h"

#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/HepMCCandidate/interface/GenParticle.h"
#include "DataFormats/L1TMuonPhase2/interface/SAMuon.h"
#include "DataFormats/L1TMuonPhase2/interface/KMTFTrack.h"
#include "Geometry/DTGeometry/interface/DTGeometry.h"
#include "Geometry/CSCGeometry/interface/CSCGeometry.h"
#include "Geometry/Records/interface/MuonGeometryRecord.h"
#include "DataFormats/L1TMuonPhase2/interface/TrackerMuon.h"
#include "DataFormats/L1Trigger/interface/P2GTAlgoBlock.h"
#include "DataFormats/GeometrySurface/interface/Cylinder.h"
#include "DataFormats/GeometrySurface/interface/Plane.h"
#include "SimDataFormats/TrackingAnalysis/interface/TrackingParticle.h"
#include "SimDataFormats/TrackingAnalysis/interface/TrackingVertex.h"  // v14
#include "SimDataFormats/TrackingHit/interface/PSimHitContainer.h"
#include "DataFormats/MuonDetId/interface/DTChamberId.h"
#include "DataFormats/MuonDetId/interface/DTWireId.h"
#include "DataFormats/MuonDetId/interface/CSCDetId.h"
#include "DataFormats/MuonDetId/interface/RPCDetId.h"
#include "DataFormats/MuonDetId/interface/GEMDetId.h"
#include "DataFormats/MuonDetId/interface/MuonSubdetId.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4D.h"
#include "DataFormats/CSCRecHit/interface/CSCSegment.h"
#include "DataFormats/DTRecHit/interface/DTRecHitCollection.h"  // v12
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"  // v14
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"  // v14
#include "DataFormats/CSCRecHit/interface/CSCRecHit2DCollection.h"  // v12
#include "DataFormats/GEMRecHit/interface/GEMSegment.h"
#include "SimDataFormats/Associations/interface/TrackToTrackingParticleAssociator.h"
#include "SimDataFormats/Associations/interface/TTTrackAssociationMap.h"
#include "DataFormats/L1TrackTrigger/interface/TTTypes.h"
#include "MagneticField/Engine/interface/MagneticField.h"
#include "MagneticField/Records/interface/IdealMagneticFieldRecord.h"
#include "TrackingTools/GeomPropagators/interface/Propagator.h"
#include "TrackingTools/Records/interface/TrackingComponentsRecord.h"
#include "TrackingTools/TrajectoryState/interface/FreeTrajectoryState.h"
#include "TrackingTools/TrajectoryState/interface/TrajectoryStateOnSurface.h"
#include "TrackingTools/TrajectoryState/interface/TrajectoryStateTransform.h"
#include "TrackingTools/TrajectoryParametrization/interface/GlobalTrajectoryParameters.h"

#include "TTree.h"

class MuhltProbeNtuple : public edm::one::EDAnalyzer<edm::one::SharedResources> {
public:
  explicit MuhltProbeNtuple(const edm::ParameterSet&);
  void analyze(const edm::Event&, const edm::EventSetup&) override;

private:
  // propagate a free state to the OTS; returns false if it fails
  bool toOTS(const FreeTrajectoryState& fts, const Propagator& prop, float& eta, float& phi, float& r, float& z) const;
  // propagate a free state to one surface; returns false if it fails
  bool toSurface(const FreeTrajectoryState& fts, const Propagator& prop, const Surface& surf, float& eta, float& phi,
                 float& r, float& z) const;
  // muon surfaces from the geometry (first event): MB1 cylinder radius, ME1 and ME2 plane |z|
  void initMuonSurfaces(const DTGeometry& dt, const CSCGeometry& csc);
  FreeTrajectoryState ftsFromKinematics(double pt, double eta, double phi, int q, double x, double y, double z,
                                        const MagneticField* field) const;

  edm::EDGetTokenT<edm::View<reco::Track>> genTrkTok_;
  edm::EDGetTokenT<edm::View<reco::Track>> l2Tok_;
  edm::EDGetTokenT<reco::RecoToSimCollection> l2AssocTok_;  // muon hits association (MuonAssociatorByHits)
  edm::EDGetTokenT<reco::MuonCollection> l3Tok_;
  edm::EDGetTokenT<l1t::TrackerMuonCollection> l1TkTok_;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SaPromptTok_;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SaDisplTok_;
  // v9: second SA list (GMT bypass); not read when its tags are empty
  bool useSb_ = false;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SbPromptTok_;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SbDisplTok_;
  // KMTF rerun from the stored stubs (v7): prompt SA muons and KMTF tracks, same order for prompt
  edm::EDGetTokenT<l1t::SAMuonCollection> kmtfSaTok_;
  edm::EDGetTokenT<std::vector<l1t::KMTFTrack>> kmtfTrkTok_;
  edm::ESGetToken<DTGeometry, MuonGeometryRecord> dtGeomTok_;
  edm::ESGetToken<CSCGeometry, MuonGeometryRecord> cscGeomTok_;
  bool muSurfInit_ = false;
  float mb1R_ = 0, mb2R_ = 0, me1Z_ = 0, me2Z_ = 0;
  Cylinder::CylinderPointer mb1Cyl_, mb2Cyl_;
  Plane::PlanePointer me1Pos_, me1Neg_, me2Pos_, me2Neg_;
  double muPreselDEta_;
  edm::EDGetTokenT<l1t::P2GTAlgoBlockMap> gtTok_;
  edm::EDGetTokenT<TrackingParticleCollection> tpTok_;
  edm::EDGetTokenT<reco::TrackToTrackingParticleAssociator> assocTok_;
  edm::EDGetTokenT<TTTrackAssociationMap<Ref_Phase2TrackerDigi_>> l1TrkAssocTok_;
  edm::EDGetTokenT<std::vector<TTTrack<Ref_Phase2TrackerDigi_>>> l1TrkTok_;
  // muon PSimHits of the signal interaction: DT, CSC, RPC, GEM, ME0 (in this order)
  std::vector<edm::EDGetTokenT<edm::PSimHitContainer>> muSimHitToks_;
  edm::ESGetToken<MagneticField, IdealMagneticFieldRecord> fieldTok_;
  // along momentum: from the origin and from a track's outer state outwards. opposite: L2 inwards.
  edm::ESGetToken<Propagator, TrackingComponentsRecord> propAlongTok_, propOppTok_;

  double otsR_, otsZ_, trkPtMinOTS_, tpPtMin_;
  Cylinder::CylinderPointer cyl_;
  Plane::PlanePointer planePos_, planeNeg_;

  TTree* tree_;
  unsigned run_, lumi_;
  unsigned long long evt_;
  // L1 GT muon seeds: names and final decisions of all algos whose name contains "Mu" or "mu"
  std::vector<std::string> gtName_;
  std::vector<int> gtPass_;
  // truth: signal (bx 0, event 0) muon TrackingParticles
  std::vector<float> tpPt_, tpEta_, tpPhi_, tpVx_, tpVy_, tpVz_, tpOtsEta_, tpOtsPhi_, tpOtsR_, tpOtsZ_;
  std::vector<int> tpQ_, tpMotherId_, tpTrk_;
  std::vector<float> tpTrkQual_;
  // muon PSimHits of the muon itself (|particleType| 13, trackId of its SimTrack): hits per system, distinct stations
  std::vector<int> tpNDT_, tpNCSC_, tpNRPC_, tpNGEM_, tpNME0_, tpNStDT_, tpNStCSC_, tpNStRPC_, tpNStGEM_;
  // L1 tracks (GMT tkMuon input) whose principal TP is this muon: count and highest pT
  std::vector<int> tpNL1Trk_;
  std::vector<float> tpL1TrkPt_;
  // v7: mean global position of the muon's own sim hits in DT station 1, DT station 2, CSC station 1, CSC station 2
  // [station][eta, phi, r, z]; -999 when none
  std::vector<float> tpSt_[4][4];
  // HLT general tracks
  std::vector<float> trkPt_, trkEta_, trkPhi_, trkDxy_, trkDz_, trkOtsEta_, trkOtsPhi_, trkOtsR_, trkOtsZ_;
  std::vector<int> trkQ_, trkNHits_, trkTp_;
  // v7: track outer state propagated out to the MB1 cylinder and the ME1, ME2 planes (side of the track's eta)
  // [surface: mb1, me1, me2][eta, phi, r, z]; -999 when not propagated or failed.
  // Propagated only if pT > trkPtMinOTS and |deta| < muPreselDEta to a prompt L1 SA or a signal truth muon (cost).
  std::vector<float> trkMu_[4][4];  // v8: [mb1, me1, me2, mb2]
  // L1 tracker muons
  std::vector<float> l1tkPt_, l1tkEta_, l1tkPhi_, l1tkZ0_, l1tkD0_, l1tkOtsEta_, l1tkOtsPhi_;
  std::vector<int> l1tkQ_, l1tkQual_, l1tkNSt_;
  // truth of the L1 track of the L1 tracker muon: index in tp_ arrays (signal muon) or -1; pdgId of its TP (0: none)
  std::vector<int> l1tkTp_, l1tkTpPdg_;
  // v13: the same for the L1 tracker muons with the barrel stub eta fix (l1tkfix_*); not read when the tag is empty
  bool useTkFix_ = false;
  edm::EDGetTokenT<l1t::TrackerMuonCollection> l1TkFixTok_;
  std::vector<float> l1tkfixPt_, l1tkfixEta_, l1tkfixPhi_, l1tkfixZ0_, l1tkfixD0_, l1tkfixOtsEta_, l1tkfixOtsPhi_;
  std::vector<int> l1tkfixQ_, l1tkfixQual_, l1tkfixNSt_, l1tkfixTp_, l1tkfixTpPdg_;
  // L1 standalone muons, prompt (kind 0) and displaced (kind 1). tf: l1t::tftype (0 bmtf, 1-2 omtf, 3-4 emtf)
  std::vector<float> l1saPt_, l1saEta_, l1saPhi_, l1saZ0_, l1saD0_;
  std::vector<int> l1saQ_, l1saQual_, l1saKind_, l1saTf_, l1saHwPt_, l1saHwEta_, l1saHwPhi_;
  // v9: the same for the second SA list (l1sb)
  std::vector<float> l1sbPt_, l1sbEta_, l1sbPhi_, l1sbZ0_, l1sbD0_;
  std::vector<int> l1sbQ_, l1sbQual_, l1sbKind_, l1sbTf_, l1sbHwPt_, l1sbHwEta_, l1sbHwPhi_;
  // KMTF rerun, prompt SA muons with their KMTF track: phi at vertex and at muon (rad), curvature at vertex, stubs
  std::vector<float> rsaPhiV_, rsaPhiM_;
  std::vector<int> rsaHwPt_, rsaHwEta_, rsaHwPhi_, rsaCurvV_, rsaNStub_;
  // L2 muons, innermost state propagated back to the OTS
  std::vector<float> l2Pt_, l2Eta_, l2Phi_, l2OtsEta_, l2OtsPhi_, l2OtsR_, l2OtsZ_;
  std::vector<int> l2Q_, l2NHits_, l2Tp_, l2TpPdg_;
  std::vector<float> l2TpQual_;
  // Path A HLT muons
  std::vector<float> l3Pt_, l3Eta_, l3Phi_;
  std::vector<int> l3Q_, l3Type_;
  // v11: inside-out matching (tracker muons built from hltGeneralTracks); not read when the tag is empty
  bool useIo_ = false;
  edm::EDGetTokenT<reco::MuonCollection> ioTok_;
  // per chamber crossed: track index, det (1 DT, 2 CSC, 3 GEM, 4 ME0), station, wheel or ring, track local x, y and
  // their errors, edge distances (negative inside), number of matched segments
  std::vector<int> ioChTrk_, ioChDet_, ioChSt_, ioChRing_, ioChNSeg_;
  std::vector<float> ioChX_, ioChY_, ioChXErr_, ioChYErr_, ioChEdgeX_, ioChEdgeY_;
  // per matched segment: chamber row (io_ch_ index), dx = segment x - track x, pull_x = dx / sqrt(errors added in
  // quadrature, -999 when an error is 0), dy, pull_y, arbitration mask (reco::MuonSegmentMatch), hasPhi, hasZed
  std::vector<int> ioSegCh_, ioSegMask_, ioSegHasPhi_, ioSegHasZed_;
  std::vector<float> ioSegDx_, ioSegPullX_, ioSegDy_, ioSegPullY_;
  std::vector<int> ioSegTp_, ioSegNHit_, ioSegNOwn_;  // v11b truth link
  // v12 shower measure per io_ch_ row (see header); not read when the tags are empty
  edm::EDGetTokenT<DTRecHitCollection> dtRecHitTok_;
  edm::EDGetTokenT<CSCRecHit2DCollection> cscRecHitTok_;
  bool useDtRh_ = false, useCscRh_ = false;
  // v14 (see header)
  edm::EDGetTokenT<DTRecSegment4DCollection> dtSegTok_;
  edm::EDGetTokenT<CSCSegmentCollection> cscSegTok_;
  std::vector<unsigned int> ioChId_, msId_;
  std::vector<float> ioChDxDz_, ioChDyDz_, ioChDxDzErr_, ioChDyDzErr_, ioSegDxDz_, ioSegDyDz_, ioSegDxDzErr_, ioSegDyDzErr_;
  std::vector<float> ioSegXErr_, ioSegYErr_;
  std::vector<int> msDet_, msSt_, msRing_, msHasPhi_, msHasZed_, msNHit_, msNHitPhi_;
  std::vector<float> msX_, msY_, msXErr_, msYErr_, msDxDz_, msDyDz_, msDxDzErr_, msDyDzErr_, msTime_, msTimeZ_;
  std::vector<int> trkAnyPdg_, trkAnyBx_, trkAnyEvt_;
  std::vector<float> trkAnyPt_, trkAnyR_, trkAnyQual_, trkAnyMuDecR_;
  std::vector<int> pumuBx_, pumuEvt_, pumuQ_, pumuMother_;
  std::vector<float> pumuPt_, pumuEta_, pumuPhi_, pumuR_, pumuZ_;
  template <class F>
  void forV14(F&& f) {
    for (auto* v : {&ioChId_, &msId_}) f(*v);
    for (auto* v : {&ioChDxDz_, &ioChDyDz_, &ioChDxDzErr_, &ioChDyDzErr_, &ioSegDxDz_, &ioSegDyDz_, &ioSegDxDzErr_, &ioSegDyDzErr_,
                    &ioSegXErr_, &ioSegYErr_, &msX_, &msY_, &msXErr_, &msYErr_, &msDxDz_, &msDyDz_, &msDxDzErr_, &msDyDzErr_, &msTime_, &msTimeZ_,
                    &trkAnyPt_, &trkAnyR_, &trkAnyQual_, &trkAnyMuDecR_, &pumuPt_, &pumuEta_, &pumuPhi_, &pumuR_, &pumuZ_}) f(*v);
    for (auto* v : {&msDet_, &msSt_, &msRing_, &msHasPhi_, &msHasZed_, &msNHit_, &msNHitPhi_, &trkAnyPdg_, &trkAnyBx_, &trkAnyEvt_,
                    &pumuBx_, &pumuEvt_, &pumuQ_, &pumuMother_}) f(*v);
  }
  // radius of the first decay vertex with a muon among the daughters, -1 when none is stored
  static float muonDecayR(const TrackingParticle& tp) {
    for (const auto& dv : tp.decayVertices())
      for (const auto& d : dv->daughterTracks())
        if (std::abs(d->pdgId()) == 13)
          return dv->position().Rho();
    return -1.f;
  }
  std::vector<int> ioChNrh_, ioChNrh5_, ioChNrh10_, ioChNrh20_, ioChNrhz10_;
};

MuhltProbeNtuple::MuhltProbeNtuple(const edm::ParameterSet& p)
    : genTrkTok_(consumes(p.getParameter<edm::InputTag>("generalTracks"))),
      l2Tok_(consumes(p.getParameter<edm::InputTag>("l2Muons"))),
      l2AssocTok_(consumes(p.getParameter<edm::InputTag>("l2Associator"))),
      l3Tok_(consumes(p.getParameter<edm::InputTag>("hltMuons"))),
      l1TkTok_(consumes(p.getParameter<edm::InputTag>("l1TkMuons"))),
      l1SaPromptTok_(consumes(p.getParameter<edm::InputTag>("l1SaMuonsPrompt"))),
      l1SaDisplTok_(consumes(p.getParameter<edm::InputTag>("l1SaMuonsDisplaced"))),
      useSb_(!p.getParameter<edm::InputTag>("l1SbMuonsPrompt").label().empty()),
      kmtfSaTok_(consumes(p.getParameter<edm::InputTag>("kmtfRerunPrompt"))),
      kmtfTrkTok_(consumes(p.getParameter<edm::InputTag>("kmtfRerunTracks"))),
      dtGeomTok_(esConsumes()),
      cscGeomTok_(esConsumes()),
      muPreselDEta_(p.getParameter<double>("muPreselDEta")),
      gtTok_(consumes(p.getParameter<edm::InputTag>("gtAlgoBlocks"))),
      tpTok_(consumes(p.getParameter<edm::InputTag>("trackingParticles"))),
      assocTok_(consumes(p.getParameter<edm::InputTag>("trackAssociator"))),
      l1TrkAssocTok_(consumes(p.getParameter<edm::InputTag>("l1TrackAssociator"))),
      l1TrkTok_(consumes(p.getParameter<edm::InputTag>("l1Tracks"))),
      fieldTok_(esConsumes()),
      propAlongTok_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("propagatorAlong")))),
      propOppTok_(esConsumes(edm::ESInputTag("", p.getParameter<std::string>("propagatorOpposite")))),
      otsR_(p.getParameter<double>("otsR")),
      otsZ_(p.getParameter<double>("otsZ")),
      trkPtMinOTS_(p.getParameter<double>("trkPtMinOTS")),
      tpPtMin_(p.getParameter<double>("tpPtMin")) {
  if (useSb_) {
    l1SbPromptTok_ = consumes<l1t::SAMuonCollection>(p.getParameter<edm::InputTag>("l1SbMuonsPrompt"));
    l1SbDisplTok_ = consumes<l1t::SAMuonCollection>(p.getParameter<edm::InputTag>("l1SbMuonsDisplaced"));
  } else
    edm::LogWarning("MuhltProbe") << "l1SbMuonsPrompt empty: l1sb_* branches stay empty";
  useTkFix_ = !p.getParameter<edm::InputTag>("l1TkMuonsFix").label().empty();  // v13
  if (useTkFix_)
    l1TkFixTok_ = consumes<l1t::TrackerMuonCollection>(p.getParameter<edm::InputTag>("l1TkMuonsFix"));
  else  // FIXME none: switch for v12 reproduction
    edm::LogWarning("MuhltProbe") << "l1TkMuonsFix empty: l1tkfix_* branches stay empty";
  useIo_ = !p.getParameter<edm::InputTag>("ioMuons").label().empty();
  if (useIo_)
    ioTok_ = consumes<reco::MuonCollection>(p.getParameter<edm::InputTag>("ioMuons"));
  else
    edm::LogWarning("MuhltProbe") << "ioMuons empty: io_* branches stay empty";  // FIXME none: switch for v10 reproduction
  dtSegTok_ = consumes<DTRecSegment4DCollection>(p.getParameter<edm::InputTag>("dtSegments"));  // v14
  cscSegTok_ = consumes<CSCSegmentCollection>(p.getParameter<edm::InputTag>("cscSegments"));
  // v12
  useDtRh_ = !p.getParameter<edm::InputTag>("dtRecHits").label().empty();
  useCscRh_ = !p.getParameter<edm::InputTag>("cscRecHits").label().empty();
  if (useDtRh_)
    dtRecHitTok_ = consumes<DTRecHitCollection>(p.getParameter<edm::InputTag>("dtRecHits"));
  else  // FIXME: DT shower counts not filled (-1) when the tag is empty
    edm::LogWarning("MuhltProbe") << "dtRecHits empty: DT io_ch_nrh* stay -1";
  if (useCscRh_)
    cscRecHitTok_ = consumes<CSCRecHit2DCollection>(p.getParameter<edm::InputTag>("cscRecHits"));
  else  // FIXME: CSC shower counts not filled (-1) when the tag is empty
    edm::LogWarning("MuhltProbe") << "cscRecHits empty: CSC io_ch_nrh* stay -1";
  usesResource("TFileService");
  for (const auto& tag : p.getParameter<std::vector<edm::InputTag>>("muonSimHits"))
    muSimHitToks_.push_back(consumes<edm::PSimHitContainer>(tag));
  Surface::RotationType rot;
  cyl_ = Cylinder::build(otsR_, GlobalPoint(0, 0, 0), rot);
  planePos_ = Plane::build(GlobalPoint(0, 0, otsZ_), rot);
  planeNeg_ = Plane::build(GlobalPoint(0, 0, -otsZ_), rot);

  edm::Service<TFileService> fs;
  tree_ = fs->make<TTree>("t", "muhlt probe");
  tree_->Branch("run", &run_);
  tree_->Branch("lumi", &lumi_);
  tree_->Branch("evt", &evt_);
  tree_->Branch("gt_name", &gtName_);
  tree_->Branch("gt_pass", &gtPass_);
#define B(n, v) tree_->Branch(n, &v)
  B("tp_pt", tpPt_); B("tp_eta", tpEta_); B("tp_phi", tpPhi_); B("tp_q", tpQ_);
  B("tp_vx", tpVx_); B("tp_vy", tpVy_); B("tp_vz", tpVz_); B("tp_motherId", tpMotherId_);
  B("tp_ots_eta", tpOtsEta_); B("tp_ots_phi", tpOtsPhi_); B("tp_ots_r", tpOtsR_); B("tp_ots_z", tpOtsZ_);
  B("tp_trk", tpTrk_); B("tp_trk_qual", tpTrkQual_);
  B("tp_ndt", tpNDT_); B("tp_ncsc", tpNCSC_); B("tp_nrpc", tpNRPC_); B("tp_ngem", tpNGEM_); B("tp_nme0", tpNME0_);
  B("tp_nst_dt", tpNStDT_); B("tp_nst_csc", tpNStCSC_); B("tp_nst_rpc", tpNStRPC_); B("tp_nst_gem", tpNStGEM_);
  B("tp_nl1trk", tpNL1Trk_); B("tp_l1trk_pt", tpL1TrkPt_);
  {
    const char* st[4] = {"dt1", "dt2", "csc1", "csc2"};
    const char* sf[4] = {"mb1", "me1", "me2", "mb2"};
    const char* c[4] = {"eta", "phi", "r", "z"};
    for (int i = 0; i < 4; ++i)
      for (int j = 0; j < 4; ++j)
        tree_->Branch((std::string("tp_") + st[i] + "_" + c[j]).c_str(), &tpSt_[i][j]);
    for (int i = 0; i < 4; ++i)
      for (int j = 0; j < 4; ++j)
        tree_->Branch((std::string("trk_") + sf[i] + "_" + c[j]).c_str(), &trkMu_[i][j]);
  }
  B("trk_pt", trkPt_); B("trk_eta", trkEta_); B("trk_phi", trkPhi_); B("trk_q", trkQ_);
  B("trk_dxy", trkDxy_); B("trk_dz", trkDz_); B("trk_nhits", trkNHits_); B("trk_tp", trkTp_);
  B("trk_ots_eta", trkOtsEta_); B("trk_ots_phi", trkOtsPhi_); B("trk_ots_r", trkOtsR_); B("trk_ots_z", trkOtsZ_);
  B("l1tk_pt", l1tkPt_); B("l1tk_eta", l1tkEta_); B("l1tk_phi", l1tkPhi_); B("l1tk_q", l1tkQ_);
  B("l1tk_z0", l1tkZ0_); B("l1tk_d0", l1tkD0_); B("l1tk_qual", l1tkQual_); B("l1tk_nst", l1tkNSt_);
  B("l1tk_ots_eta", l1tkOtsEta_); B("l1tk_ots_phi", l1tkOtsPhi_); B("l1tk_tp", l1tkTp_); B("l1tk_tp_pdg", l1tkTpPdg_);
  // v13
  B("l1tkfix_pt", l1tkfixPt_); B("l1tkfix_eta", l1tkfixEta_); B("l1tkfix_phi", l1tkfixPhi_); B("l1tkfix_q", l1tkfixQ_);
  B("l1tkfix_z0", l1tkfixZ0_); B("l1tkfix_d0", l1tkfixD0_); B("l1tkfix_qual", l1tkfixQual_); B("l1tkfix_nst", l1tkfixNSt_);
  B("l1tkfix_ots_eta", l1tkfixOtsEta_); B("l1tkfix_ots_phi", l1tkfixOtsPhi_); B("l1tkfix_tp", l1tkfixTp_); B("l1tkfix_tp_pdg", l1tkfixTpPdg_);
  B("l1sa_pt", l1saPt_); B("l1sa_eta", l1saEta_); B("l1sa_phi", l1saPhi_); B("l1sa_q", l1saQ_);
  B("l1sa_z0", l1saZ0_); B("l1sa_d0", l1saD0_); B("l1sa_qual", l1saQual_); B("l1sa_kind", l1saKind_);
  B("l1sa_tf", l1saTf_); B("l1sa_hwpt", l1saHwPt_); B("l1sa_hweta", l1saHwEta_); B("l1sa_hwphi", l1saHwPhi_);
  B("l1sb_pt", l1sbPt_); B("l1sb_eta", l1sbEta_); B("l1sb_phi", l1sbPhi_); B("l1sb_q", l1sbQ_);
  B("l1sb_z0", l1sbZ0_); B("l1sb_d0", l1sbD0_); B("l1sb_qual", l1sbQual_); B("l1sb_kind", l1sbKind_);
  B("l1sb_tf", l1sbTf_); B("l1sb_hwpt", l1sbHwPt_); B("l1sb_hweta", l1sbHwEta_); B("l1sb_hwphi", l1sbHwPhi_);
  B("rsa_hwpt", rsaHwPt_); B("rsa_hweta", rsaHwEta_); B("rsa_hwphi", rsaHwPhi_);
  B("rsa_phiv", rsaPhiV_); B("rsa_phim", rsaPhiM_); B("rsa_curvv", rsaCurvV_); B("rsa_nstub", rsaNStub_);
  B("l2_pt", l2Pt_); B("l2_eta", l2Eta_); B("l2_phi", l2Phi_); B("l2_q", l2Q_); B("l2_nhits", l2NHits_);
  B("l2_tp", l2Tp_); B("l2_tp_pdg", l2TpPdg_); B("l2_tp_qual", l2TpQual_);
  B("l2_ots_eta", l2OtsEta_); B("l2_ots_phi", l2OtsPhi_); B("l2_ots_r", l2OtsR_); B("l2_ots_z", l2OtsZ_);
  B("l3_pt", l3Pt_); B("l3_eta", l3Eta_); B("l3_phi", l3Phi_); B("l3_q", l3Q_); B("l3_type", l3Type_);
  B("io_ch_trk", ioChTrk_); B("io_ch_det", ioChDet_); B("io_ch_st", ioChSt_); B("io_ch_ring", ioChRing_);
  B("io_ch_nseg", ioChNSeg_); B("io_ch_x", ioChX_); B("io_ch_y", ioChY_); B("io_ch_xerr", ioChXErr_);
  B("io_ch_yerr", ioChYErr_); B("io_ch_edgex", ioChEdgeX_); B("io_ch_edgey", ioChEdgeY_);
  B("io_seg_ch", ioSegCh_); B("io_seg_mask", ioSegMask_); B("io_seg_hasphi", ioSegHasPhi_); B("io_seg_haszed", ioSegHasZed_);
  B("io_seg_dx", ioSegDx_); B("io_seg_pullx", ioSegPullX_); B("io_seg_dy", ioSegDy_); B("io_seg_pully", ioSegPullY_);
  B("io_seg_tp", ioSegTp_); B("io_seg_nhit", ioSegNHit_); B("io_seg_nown", ioSegNOwn_);
  B("io_ch_nrh", ioChNrh_); B("io_ch_nrh5", ioChNrh5_); B("io_ch_nrh10", ioChNrh10_); B("io_ch_nrh20", ioChNrh20_);  // v12
  B("io_ch_nrhz10", ioChNrhz10_);  // v12
  // v14
  B("io_ch_id", ioChId_); B("io_ch_dxdz", ioChDxDz_); B("io_ch_dydz", ioChDyDz_);
  B("io_ch_dxdzerr", ioChDxDzErr_); B("io_ch_dydzerr", ioChDyDzErr_);
  B("io_seg_dxdz", ioSegDxDz_); B("io_seg_dydz", ioSegDyDz_); B("io_seg_dxdzerr", ioSegDxDzErr_); B("io_seg_dydzerr", ioSegDyDzErr_);
  B("io_seg_xerr", ioSegXErr_); B("io_seg_yerr", ioSegYErr_);
  B("ms_id", msId_); B("ms_det", msDet_); B("ms_st", msSt_); B("ms_ring", msRing_); B("ms_hasphi", msHasPhi_); B("ms_haszed", msHasZed_);
  B("ms_nhit", msNHit_); B("ms_x", msX_); B("ms_y", msY_); B("ms_xerr", msXErr_); B("ms_yerr", msYErr_);
  B("ms_dxdz", msDxDz_); B("ms_dydz", msDyDz_); B("ms_dxdzerr", msDxDzErr_); B("ms_dydzerr", msDyDzErr_);
  B("ms_time", msTime_); B("ms_timez", msTimeZ_); B("ms_nhitphi", msNHitPhi_);  // v15
  B("trk_any_pdg", trkAnyPdg_); B("trk_any_bx", trkAnyBx_); B("trk_any_evt", trkAnyEvt_); B("trk_any_pt", trkAnyPt_);
  B("trk_any_r", trkAnyR_); B("trk_any_qual", trkAnyQual_); B("trk_any_mudec_r", trkAnyMuDecR_);
  B("pumu_pt", pumuPt_); B("pumu_eta", pumuEta_); B("pumu_phi", pumuPhi_); B("pumu_q", pumuQ_); B("pumu_r", pumuR_); B("pumu_z", pumuZ_);
  B("pumu_bx", pumuBx_); B("pumu_evt", pumuEvt_); B("pumu_mother", pumuMother_);
#undef B
}

FreeTrajectoryState MuhltProbeNtuple::ftsFromKinematics(
    double pt, double eta, double phi, int q, double x, double y, double z, const MagneticField* field) const {
  GlobalVector mom(pt * std::cos(phi), pt * std::sin(phi), pt * std::sinh(eta));
  return FreeTrajectoryState(GlobalTrajectoryParameters(GlobalPoint(x, y, z), mom, q, field));
}

bool MuhltProbeNtuple::toOTS(
    const FreeTrajectoryState& fts, const Propagator& prop, float& eta, float& phi, float& r, float& z) const {
  eta = phi = r = z = -999.f;
  TrajectoryStateOnSurface tsos = prop.propagate(fts, *cyl_);
  if (!tsos.isValid() || std::abs(tsos.globalPosition().z()) > otsZ_) {
    tsos = prop.propagate(fts, fts.momentum().z() > 0 ? *planePos_ : *planeNeg_);
    // for a back-propagated (L2) state the direction of the momentum still points outwards: same choice of plane
    if (!tsos.isValid() || tsos.globalPosition().perp() > otsR_)
      return false;
  }
  const GlobalPoint& gp = tsos.globalPosition();
  eta = gp.eta();
  phi = gp.phi();
  r = gp.perp();
  z = gp.z();
  return true;
}

bool MuhltProbeNtuple::toSurface(const FreeTrajectoryState& fts, const Propagator& prop, const Surface& surf,
                                 float& eta, float& phi, float& r, float& z) const {
  eta = phi = r = z = -999.f;
  TrajectoryStateOnSurface tsos = prop.propagate(fts, surf);
  if (!tsos.isValid())
    return false;
  const GlobalPoint& gp = tsos.globalPosition();
  eta = gp.eta();
  phi = gp.phi();
  r = gp.perp();
  z = gp.z();
  return true;
}

void MuhltProbeNtuple::initMuonSurfaces(const DTGeometry& dt, const CSCGeometry& csc) {
  double sr = 0, sr2 = 0, s1 = 0, s2 = 0;
  int nr = 0, nr2 = 0, n1 = 0, n2 = 0;
  for (const auto* ch : dt.chambers()) {
    if (ch->id().station() == 1) {
      sr += ch->surface().position().perp();
      ++nr;
    } else if (ch->id().station() == 2) {
      sr2 += ch->surface().position().perp();
      ++nr2;
    }
  }
  for (const auto* ch : csc.chambers()) {
    const CSCDetId id = ch->id();
    if (id.station() == 1 && id.ring() == 2) {  // ME1/2 (the middle ring of ME1); choice, FIXME: ME1/1 sits ~1 m closer
      s1 += std::abs(ch->surface().position().z());
      ++n1;
    } else if (id.station() == 2) {
      s2 += std::abs(ch->surface().position().z());
      ++n2;
    }
  }
  mb1R_ = nr ? sr / nr : 0;
  mb2R_ = nr2 ? sr2 / nr2 : 0;
  me1Z_ = n1 ? s1 / n1 : 0;
  me2Z_ = n2 ? s2 / n2 : 0;
  Surface::RotationType rot;
  mb1Cyl_ = Cylinder::build(mb1R_, GlobalPoint(0, 0, 0), rot);
  mb2Cyl_ = Cylinder::build(mb2R_, GlobalPoint(0, 0, 0), rot);
  me1Pos_ = Plane::build(GlobalPoint(0, 0, me1Z_), rot);
  me1Neg_ = Plane::build(GlobalPoint(0, 0, -me1Z_), rot);
  me2Pos_ = Plane::build(GlobalPoint(0, 0, me2Z_), rot);
  me2Neg_ = Plane::build(GlobalPoint(0, 0, -me2Z_), rot);
  edm::LogPrint("MuhltProbe") << "muon surfaces from geometry: MB2 r = " << mb2R_ << " cm (" << nr2 << " chambers), MB1 r = " << mb1R_ << " cm (" << nr
                              << " chambers), ME1/2 |z| = " << me1Z_ << " cm (" << n1 << "), ME2 |z| = " << me2Z_
                              << " cm (" << n2 << ")";
  muSurfInit_ = true;
}

void MuhltProbeNtuple::analyze(const edm::Event& ev, const edm::EventSetup& es) {
  run_ = ev.id().run();
  lumi_ = ev.id().luminosityBlock();
  evt_ = ev.id().event();
  for (auto* v : {&tpPt_, &tpEta_, &tpPhi_, &tpVx_, &tpVy_, &tpVz_, &tpOtsEta_, &tpOtsPhi_, &tpOtsR_, &tpOtsZ_,
                  &tpTrkQual_, &tpL1TrkPt_, &trkPt_, &trkEta_, &trkPhi_, &trkDxy_, &trkDz_, &trkOtsEta_, &trkOtsPhi_, &trkOtsR_,
                  &trkOtsZ_, &l1tkPt_, &l1tkEta_, &l1tkPhi_, &l1tkZ0_, &l1tkD0_, &l1tkOtsEta_, &l1tkOtsPhi_, &l1tkfixPt_, &l1tkfixEta_, &l1tkfixPhi_, &l1tkfixZ0_, &l1tkfixD0_,
                  &l1tkfixOtsEta_, &l1tkfixOtsPhi_, &l1saPt_,
                  &l1saEta_, &l1saPhi_, &l1saZ0_, &l1saD0_, &l1sbPt_, &l1sbEta_, &l1sbPhi_, &l1sbZ0_, &l1sbD0_, &rsaPhiV_, &rsaPhiM_, &l2Pt_, &l2Eta_, &l2Phi_,
                  &l2OtsEta_, &l2OtsPhi_, &l2OtsR_, &l2OtsZ_, &l2TpQual_, &l3Pt_, &l3Eta_, &l3Phi_})
    v->clear();
  for (auto* v : {&tpQ_, &tpMotherId_, &tpTrk_, &tpNDT_, &tpNCSC_, &tpNRPC_, &tpNGEM_, &tpNME0_, &tpNStDT_,
                  &tpNStCSC_, &tpNStRPC_, &tpNStGEM_, &tpNL1Trk_, &trkQ_, &trkNHits_, &trkTp_, &l1tkQ_, &l1tkQual_, &l1tkNSt_, &l1tkTp_, &l1tkTpPdg_, &l1tkfixQ_, &l1tkfixQual_, &l1tkfixNSt_, &l1tkfixTp_, &l1tkfixTpPdg_, &l1saQ_,
                  &l1saQual_, &l1saKind_, &l1saTf_, &l1saHwPt_, &l1saHwEta_, &l1saHwPhi_, &l1sbQ_, &l1sbQual_, &l1sbKind_, &l1sbTf_,
                  &l1sbHwPt_, &l1sbHwEta_, &l1sbHwPhi_, &rsaHwPt_, &rsaHwEta_,
                  &rsaHwPhi_, &rsaCurvV_, &rsaNStub_, &l2Q_, &l2NHits_, &l2Tp_, &l2TpPdg_, &l3Q_, &l3Type_})
    v->clear();
  forV14([](auto& v) { v.clear(); });
  gtName_.clear();
  gtPass_.clear();
  for (auto* v : {&ioChTrk_, &ioChDet_, &ioChSt_, &ioChRing_, &ioChNSeg_, &ioSegCh_, &ioSegMask_, &ioSegHasPhi_, &ioSegHasZed_, &ioSegTp_, &ioSegNHit_, &ioSegNOwn_,
                  &ioChNrh_, &ioChNrh5_, &ioChNrh10_, &ioChNrh20_, &ioChNrhz10_})
    v->clear();
  for (auto* v : {&ioChX_, &ioChY_, &ioChXErr_, &ioChYErr_, &ioChEdgeX_, &ioChEdgeY_, &ioSegDx_, &ioSegPullX_, &ioSegDy_, &ioSegPullY_})
    v->clear();
  for (auto& a : tpSt_)
    for (auto& v : a)
      v.clear();
  for (auto& a : trkMu_)
    for (auto& v : a)
      v.clear();
  const DTGeometry& dtGeom = es.getData(dtGeomTok_);
  const CSCGeometry& cscGeom = es.getData(cscGeomTok_);
  if (!muSurfInit_)
    initMuonSurfaces(dtGeom, cscGeom);

  const MagneticField* field = &es.getData(fieldTok_);
  const Propagator& prop = es.getData(propAlongTok_);
  const Propagator& propOpp = es.getData(propOppTok_);

  // L1 GT
  for (const auto& [name, blk] : ev.get(gtTok_)) {
    if (name.find("Mu") != std::string::npos || name.find("mu") != std::string::npos) {
      gtName_.push_back(name);
      gtPass_.push_back(blk.decisionFinal() ? 1 : 0);
    }
  }

  // tracks and truth association
  edm::Handle<edm::View<reco::Track>> trkH;
  ev.getByToken(genTrkTok_, trkH);
  edm::Handle<TrackingParticleCollection> tpH;
  ev.getByToken(tpTok_, tpH);
  const auto& assoc = ev.get(assocTok_);
  reco::RecoToSimCollection r2s = assoc.associateRecoToSim(trkH, tpH);
  reco::SimToRecoCollection s2r = assoc.associateSimToReco(trkH, tpH);

  // muon PSimHits of muons, keyed by (event, trackId): hit counts and stations per system
  // sys 0 DT, 1 CSC, 2 RPC, 3 GEM, 4 ME0 (ME0 has one station, counted as station 1)
  struct MuHits {
    int n[5] = {0, 0, 0, 0, 0};
    std::set<int> st[5];
    double pos[4][3] = {};  // v7: sum of global x, y, z of hits in DT st1, DT st2, CSC st1, CSC st2
    int npos[4] = {0, 0, 0, 0};
    std::vector<std::pair<uint32_t, float>> hits;  // v11b: detUnitId raw and local x, DT, CSC and GEM
  };
  std::map<std::pair<uint32_t, unsigned>, MuHits> muHits;
  for (size_t sys = 0; sys < muSimHitToks_.size() && sys < 5; ++sys) {
    for (const auto& h : ev.get(muSimHitToks_[sys])) {
      if (std::abs(h.particleType()) != 13)
        continue;
      auto& mh = muHits[{h.eventId().rawId(), h.trackId()}];
      mh.n[sys]++;
      int st = 1;
      int ipos = -1;
      GlobalPoint gp;
      if (sys == 0) {
        const DTWireId wid(h.detUnitId());
        st = wid.station();
        if (st <= 2) {
          ipos = st - 1;
          gp = dtGeom.layer(wid.layerId())->toGlobal(h.localPosition());
        }
      } else if (sys == 1) {
        const CSCDetId cid(h.detUnitId());
        st = cid.station();
        if (st <= 2) {
          ipos = 2 + st - 1;
          gp = cscGeom.layer(cid)->toGlobal(h.localPosition());
        }
      }
      else if (sys == 2)
        st = RPCDetId(h.detUnitId()).station();
      else if (sys == 3)
        st = GEMDetId(h.detUnitId()).station();
      mh.st[sys].insert(st);
      if (sys == 0 || sys == 1 || sys == 3)
        mh.hits.emplace_back(h.detUnitId(), h.localPosition().x());
      if (ipos >= 0) {
        mh.pos[ipos][0] += gp.x();
        mh.pos[ipos][1] += gp.y();
        mh.pos[ipos][2] += gp.z();
        mh.npos[ipos]++;
      }
    }
  }
  const auto& l1TrkAssoc = ev.get(l1TrkAssocTok_);
  edm::Handle<std::vector<TTTrack<Ref_Phase2TrackerDigi_>>> l1TrkH;
  ev.getByToken(l1TrkTok_, l1TrkH);

  // signal muon TPs; map TP key -> index in tp_ arrays
  std::vector<int> tpIndexOfKey(tpH->size(), -1);
  std::vector<std::vector<std::pair<uint32_t, float>>> tpSimHits;  // v11b: per tp_ index
  for (size_t k = 0; k < tpH->size(); ++k) {
    const TrackingParticle& tp = (*tpH)[k];
    if (std::abs(tp.pdgId()) != 13)
      continue;
    if (tp.eventId().bunchCrossing() != 0 || tp.eventId().event() != 0)
      continue;  // signal interaction only
    if (tp.pt() < tpPtMin_)
      continue;
    tpIndexOfKey[k] = tpPt_.size();
    tpPt_.push_back(tp.pt());
    tpEta_.push_back(tp.eta());
    tpPhi_.push_back(tp.phi());
    tpQ_.push_back(tp.charge());
    tpVx_.push_back(tp.vx());
    tpVy_.push_back(tp.vy());
    tpVz_.push_back(tp.vz());
    int mid = 0;
    if (!tp.genParticles().empty() && tp.genParticles()[0]->numberOfMothers() > 0)
      mid = tp.genParticles()[0]->mother(0)->pdgId();
    tpMotherId_.push_back(mid);
    float e, f, r, z;
    toOTS(ftsFromKinematics(tp.pt(), tp.eta(), tp.phi(), tp.charge(), tp.vx(), tp.vy(), tp.vz(), field), prop, e, f, r,
          z);
    tpOtsEta_.push_back(e);
    tpOtsPhi_.push_back(f);
    tpOtsR_.push_back(r);
    tpOtsZ_.push_back(z);
    int best = -1;
    float bestQ = -1;
    TrackingParticleRef ref(tpH, k);
    auto it = s2r.find(ref);
    if (it != s2r.end()) {
      for (const auto& [trkRef, q] : it->val) {
        if (q > bestQ) {
          bestQ = q;
          best = trkRef.key();
        }
      }
    }
    tpTrk_.push_back(best);
    tpTrkQual_.push_back(bestQ);
    MuHits sum;
    tpSimHits.emplace_back();
    for (const auto& g4 : tp.g4Tracks()) {
      auto hit = muHits.find({g4.eventId().rawId(), g4.trackId()});
      if (hit == muHits.end())
        continue;
      tpSimHits.back().insert(tpSimHits.back().end(), hit->second.hits.begin(), hit->second.hits.end());
      for (int s = 0; s < 5; ++s) {
        sum.n[s] += hit->second.n[s];
        sum.st[s].insert(hit->second.st[s].begin(), hit->second.st[s].end());
      }
      for (int s = 0; s < 4; ++s) {
        for (int c = 0; c < 3; ++c)
          sum.pos[s][c] += hit->second.pos[s][c];
        sum.npos[s] += hit->second.npos[s];
      }
    }
    for (int s = 0; s < 4; ++s) {
      if (sum.npos[s] > 0) {
        const GlobalPoint m(sum.pos[s][0] / sum.npos[s], sum.pos[s][1] / sum.npos[s], sum.pos[s][2] / sum.npos[s]);
        tpSt_[s][0].push_back(m.eta());
        tpSt_[s][1].push_back(m.phi());
        tpSt_[s][2].push_back(m.perp());
        tpSt_[s][3].push_back(m.z());
      } else {
        for (int c = 0; c < 4; ++c)
          tpSt_[s][c].push_back(-999.f);
      }
    }
    tpNDT_.push_back(sum.n[0]);
    tpNCSC_.push_back(sum.n[1]);
    tpNRPC_.push_back(sum.n[2]);
    tpNGEM_.push_back(sum.n[3]);
    tpNME0_.push_back(sum.n[4]);
    tpNStDT_.push_back(sum.st[0].size());
    tpNStCSC_.push_back(sum.st[1].size());
    tpNStRPC_.push_back(sum.st[2].size());
    tpNStGEM_.push_back(sum.st[3].size());
    int nl1 = 0;
    float l1pt = -1;
    for (size_t j = 0; j < l1TrkH->size(); ++j) {
      TTTrackPtr tp1(l1TrkH, j);
      const TrackingParticlePtr& tpp = l1TrkAssoc.findTrackingParticlePtr(tp1);
      if (tpp.isNonnull() && tpp.id() == tpH.id() && tpp.key() == k) {
        ++nl1;
        l1pt = std::max(l1pt, float(tp1->momentum().perp()));
      }
    }
    tpNL1Trk_.push_back(nl1);
    tpL1TrkPt_.push_back(l1pt);
  }

  const auto& saPrompt = ev.get(l1SaPromptTok_);
  const l1t::SAMuonCollection noSb;
  const auto& sbPrompt = useSb_ ? ev.get(l1SbPromptTok_) : noSb;
  for (size_t i = 0; i < trkH->size(); ++i) {
    const reco::Track& t = (*trkH)[i];
    trkPt_.push_back(t.pt());
    trkEta_.push_back(t.eta());
    trkPhi_.push_back(t.phi());
    trkQ_.push_back(t.charge());
    trkDxy_.push_back(t.dxy());
    trkDz_.push_back(t.dz());
    trkNHits_.push_back(t.numberOfValidHits());
    int tpi = -1;
    auto it = r2s.find(trkH->refAt(i));
    if (it != r2s.end() && !it->val.empty())
      tpi = tpIndexOfKey[it->val.front().first.key()];  // -1 when best TP is not a signal muon
    trkTp_.push_back(tpi);
    if (it != r2s.end() && !it->val.empty()) {  // v14
      const auto& [anyRef, anyQ] = it->val.front();
      trkAnyPdg_.push_back(anyRef->pdgId());
      trkAnyBx_.push_back(anyRef->eventId().bunchCrossing());
      trkAnyEvt_.push_back(anyRef->eventId().event());
      trkAnyPt_.push_back(anyRef->pt());
      trkAnyR_.push_back(anyRef->vertex().Rho());
      trkAnyQual_.push_back(anyQ);
      trkAnyMuDecR_.push_back(muonDecayR(*anyRef));
    } else {
      trkAnyPdg_.push_back(0); trkAnyBx_.push_back(-99); trkAnyEvt_.push_back(-1);
      trkAnyPt_.push_back(-1); trkAnyR_.push_back(-1); trkAnyQual_.push_back(-1); trkAnyMuDecR_.push_back(-1);
    }
    float e = -999, f = -999, r = -999, z = -999;
    if (t.pt() > trkPtMinOTS_) {
      // outer state beyond the OTS (last hit outside r = otsR or |z| = otsZ): propagate back inwards (v5 fix)
      const bool beyond = t.outerPosition().rho() > otsR_ || std::abs(t.outerPosition().z()) > otsZ_;
      toOTS(trajectoryStateTransform::outerFreeState(t, field), beyond ? propOpp : prop, e, f, r, z);
    }
    trkOtsEta_.push_back(e);
    trkOtsPhi_.push_back(f);
    trkOtsR_.push_back(r);
    trkOtsZ_.push_back(z);
    // v7: out to the muon surfaces, from the outer state, along the momentum
    bool presel = false;
    if (t.pt() > trkPtMinOTS_) {
      for (const auto& m : saPrompt)
        presel = presel || std::abs(m.phEta() - t.eta()) < muPreselDEta_;
      for (const auto& m : sbPrompt)  // v9
        presel = presel || std::abs(m.phEta() - t.eta()) < muPreselDEta_;
      for (float te : tpEta_)
        presel = presel || std::abs(te - t.eta()) < muPreselDEta_;
    }
    float v[4][4];
    for (auto& a : v)
      for (auto& x : a)
        x = -999.f;
    if (presel) {
      const FreeTrajectoryState fo = trajectoryStateTransform::outerFreeState(t, field);
      const bool fwd = t.eta() > 0;
      toSurface(fo, prop, *mb1Cyl_, v[0][0], v[0][1], v[0][2], v[0][3]);
      toSurface(fo, prop, *mb2Cyl_, v[3][0], v[3][1], v[3][2], v[3][3]);
      toSurface(fo, prop, fwd ? *me1Pos_ : *me1Neg_, v[1][0], v[1][1], v[1][2], v[1][3]);
      toSurface(fo, prop, fwd ? *me2Pos_ : *me2Neg_, v[2][0], v[2][1], v[2][2], v[2][3]);
    }
    for (int a = 0; a < 4; ++a)
      for (int c = 0; c < 4; ++c)
        trkMu_[a][c].push_back(v[a][c]);
  }

  // L1 tracker muons: helix from (0,0,z0) with the L1 kinematics
  // v13: the fill code is a lambda, used for l1tk_* (stored, released) and l1tkfix_* (barrel stub eta fix)
  auto fillL1Tk = [&](const l1t::TrackerMuonCollection& coll, std::vector<float>& vPt, std::vector<float>& vEta,
                      std::vector<float>& vPhi, std::vector<int>& vQ, std::vector<float>& vZ0, std::vector<float>& vD0,
                      std::vector<int>& vQual, std::vector<int>& vNSt, std::vector<float>& vOtsEta,
                      std::vector<float>& vOtsPhi, std::vector<int>& vTp, std::vector<int>& vTpPdg) {
    for (const auto& m : coll) {
      int l1tp = -1, l1pdg = 0;
      if (m.trkPtr().isNonnull()) {
        const TrackingParticlePtr& tpp = l1TrkAssoc.findTrackingParticlePtr(m.trkPtr());
        if (tpp.isNonnull()) {
          l1pdg = tpp->pdgId();
          if (tpp.id() == tpH.id())
            l1tp = tpIndexOfKey[tpp.key()];
          else
            edm::LogWarning("MuhltProbe") << "L1 track truth points to another TP collection; l1tk_tp left -1";  // FIXME if seen
        }
      }
      vTp.push_back(l1tp);
      vTpPdg.push_back(l1pdg);
      vPt.push_back(m.phPt());
      vEta.push_back(m.phEta());
      vPhi.push_back(m.phPhi());
      vQ.push_back(m.phCharge());
      vZ0.push_back(m.phZ0());
      vD0.push_back(m.phD0());
      vQual.push_back(m.hwQual());
      vNSt.push_back(m.numberOfStations());
      float e, f, r, z;
      toOTS(ftsFromKinematics(m.phPt(), m.phEta(), m.phPhi(), m.phCharge(), 0, 0, m.phZ0(), field), prop, e, f, r, z);
      vOtsEta.push_back(e);
      vOtsPhi.push_back(f);
    }
  };
  fillL1Tk(ev.get(l1TkTok_), l1tkPt_, l1tkEta_, l1tkPhi_, l1tkQ_, l1tkZ0_, l1tkD0_, l1tkQual_, l1tkNSt_, l1tkOtsEta_,
           l1tkOtsPhi_, l1tkTp_, l1tkTpPdg_);
  if (useTkFix_)  // v13
    fillL1Tk(ev.get(l1TkFixTok_), l1tkfixPt_, l1tkfixEta_, l1tkfixPhi_, l1tkfixQ_, l1tkfixZ0_, l1tkfixD0_, l1tkfixQual_,
             l1tkfixNSt_, l1tkfixOtsEta_, l1tkfixOtsPhi_, l1tkfixTp_, l1tkfixTpPdg_);
  // L1 standalone muons, as stored (v7: no swim; barrel phi is at muon station 1)
  int kind = 0;
  for (const auto& tok : {l1SaPromptTok_, l1SaDisplTok_}) {
    for (const auto& m : ev.get(tok)) {
      l1saPt_.push_back(m.phPt());
      l1saEta_.push_back(m.phEta());
      l1saPhi_.push_back(m.phPhi());
      l1saQ_.push_back(m.phCharge());
      l1saZ0_.push_back(m.phZ0());
      l1saD0_.push_back(m.phD0());
      l1saQual_.push_back(m.hwQual());
      l1saKind_.push_back(kind);
      l1saTf_.push_back(int(m.tfType()));
      l1saHwPt_.push_back(m.hwPt());
      l1saHwEta_.push_back(m.hwEta());
      l1saHwPhi_.push_back(m.hwPhi());
    }
    ++kind;
  }
  // v9: second SA list (GMT bypass), same content
  if (useSb_) {
    int kindb = 0;
    for (const auto& tok : {l1SbPromptTok_, l1SbDisplTok_}) {
      for (const auto& m : ev.get(tok)) {
        l1sbPt_.push_back(m.phPt());
        l1sbEta_.push_back(m.phEta());
        l1sbPhi_.push_back(m.phPhi());
        l1sbQ_.push_back(m.phCharge());
        l1sbZ0_.push_back(m.phZ0());
        l1sbD0_.push_back(m.phD0());
        l1sbQual_.push_back(m.hwQual());
        l1sbKind_.push_back(kindb);
        l1sbTf_.push_back(int(m.tfType()));
        l1sbHwPt_.push_back(m.hwPt());
        l1sbHwEta_.push_back(m.hwEta());
        l1sbHwPhi_.push_back(m.hwPhi());
      }
      ++kindb;
    }
  }
  // KMTF rerun: prompt SA muon i was made from KMTF track i (Phase2L1TGMTKMTFProducer.cc: same loop)
  {
    const auto& rsa = ev.get(kmtfSaTok_);
    const auto& rtk = ev.get(kmtfTrkTok_);
    for (size_t i = 0; i < rsa.size(); ++i) {
      rsaHwPt_.push_back(rsa[i].hwPt());
      rsaHwEta_.push_back(rsa[i].hwEta());
      rsaHwPhi_.push_back(rsa[i].hwPhi());
      float pv = -999, pm = -999;
      int cv = 0, ns = 0;
      if (i < rtk.size()) {
        // phi LSB pi/2^17, as in KMTFCore::setFourVectors (phiAtMuon/32 * pi/2^12)
        pv = rtk[i].phiAtVertex() * M_PI / (1 << 17);
        pm = rtk[i].phiAtMuon() * M_PI / (1 << 17);
        cv = rtk[i].curvatureAtVertex();
        ns = rtk[i].stubs().size();
      }
      rsaPhiV_.push_back(pv);
      rsaPhiM_.push_back(pm);
      rsaCurvV_.push_back(cv);
      rsaNStub_.push_back(ns);
    }
  }

  // L2 muons: innermost state, propagated inwards to the OTS
  edm::Handle<edm::View<reco::Track>> l2H;
  ev.getByToken(l2Tok_, l2H);
  const auto& l2r2s = ev.get(l2AssocTok_);
  for (size_t i = 0; i < l2H->size(); ++i) {
    const reco::Track& t = (*l2H)[i];
    int l2tp = -1, l2pdg = 0;
    float l2q = -1;
    auto ait = l2r2s.find(l2H->refAt(i));
    if (ait != l2r2s.end() && !ait->val.empty()) {
      const auto& [tpRef, q] = ait->val.front();
      l2pdg = tpRef->pdgId();
      l2q = q;
      if (tpRef.id() == tpH.id())
        l2tp = tpIndexOfKey[tpRef.key()];
      else
        edm::LogWarning("MuhltProbe") << "L2 truth points to another TP collection; l2_tp left -1";  // FIXME if seen
    }
    l2Tp_.push_back(l2tp);
    l2TpPdg_.push_back(l2pdg);
    l2TpQual_.push_back(l2q);
    l2Pt_.push_back(t.pt());
    l2Eta_.push_back(t.eta());
    l2Phi_.push_back(t.phi());
    l2Q_.push_back(t.charge());
    l2NHits_.push_back(t.numberOfValidHits());
    float e, f, r, z;
    toOTS(trajectoryStateTransform::innerFreeState(t, field), propOpp, e, f, r, z);
    l2OtsEta_.push_back(e);
    l2OtsPhi_.push_back(f);
    l2OtsR_.push_back(r);
    l2OtsZ_.push_back(z);
  }

  // Path A HLT muons
  for (const auto& m : ev.get(l3Tok_)) {
    l3Pt_.push_back(m.pt());
    l3Eta_.push_back(m.eta());
    l3Phi_.push_back(m.phi());
    l3Q_.push_back(m.charge());
    l3Type_.push_back(m.type());
  }

  // v11: inside-out matching from the tracker-muon builder run on the general tracks
  if (useIo_) {
    std::vector<DetId> rowId;  // v12: chamber id per io_ch_ row
    for (const auto& m : ev.get(ioTok_)) {
      if (m.innerTrack().isNull())
        continue;
      // the builder input is the same hltGeneralTracks product as trk_*: the ref key is the trk_ index
      if (trkH->empty() || m.innerTrack().id() != trkH->refAt(0).id()) {
        edm::LogWarning("MuhltProbe") << "io muon track is not from the general tracks; skipped";  // should not happen
        continue;
      }
      const int ti = m.innerTrack().key();
      for (const auto& ch : m.matches()) {
        const int det = ch.detector() == MuonSubdetId::DT    ? 1
                        : ch.detector() == MuonSubdetId::CSC ? 2
                        : ch.detector() == MuonSubdetId::GEM ? 3
                        : ch.detector() == MuonSubdetId::ME0 ? 4
                        : ch.detector() == MuonSubdetId::RPC ? 5
                                                             : 0;
        const int row = ioChTrk_.size();
        rowId.push_back(ch.id);  // v12
        ioChTrk_.push_back(ti);
        ioChDet_.push_back(det);
        ioChSt_.push_back(ch.station());
        int ring = -99;
        if (det == 1)
          ring = DTChamberId(ch.id).wheel();
        else if (det == 2)
          ring = CSCDetId(ch.id).ring();
        else if (det == 3)
          ring = GEMDetId(ch.id).ring();
        ioChRing_.push_back(ring);
        ioChX_.push_back(ch.x);
        ioChY_.push_back(ch.y);
        ioChXErr_.push_back(ch.xErr);
        ioChYErr_.push_back(ch.yErr);
        ioChEdgeX_.push_back(ch.edgeX);
        ioChEdgeY_.push_back(ch.edgeY);
        ioChId_.push_back(ch.id.rawId());  // v14
        ioChDxDz_.push_back(ch.dXdZ);
        ioChDyDz_.push_back(ch.dYdZ);
        ioChDxDzErr_.push_back(ch.dXdZErr);
        ioChDyDzErr_.push_back(ch.dYdZErr);
        int nseg = 0;
        for (const auto* segs : {&ch.segmentMatches, &ch.gemMatches, &ch.me0Matches}) {
          for (const auto& sg : *segs) {
            ++nseg;
            ioSegCh_.push_back(row);
            ioSegMask_.push_back(sg.mask);
            ioSegHasPhi_.push_back(sg.hasPhi() ? 1 : 0);
            ioSegHasZed_.push_back(sg.hasZed() ? 1 : 0);
            const float dx = sg.x - ch.x, dy = sg.y - ch.y;
            ioSegDx_.push_back(dx);
            ioSegDy_.push_back(dy);
            const float ex = std::hypot(sg.xErr, ch.xErr), ey = std::hypot(sg.yErr, ch.yErr);
            ioSegPullX_.push_back(sg.xErr > 0 && ch.xErr > 0 ? dx / ex : -999.f);
            ioSegPullY_.push_back(sg.yErr > 0 && ch.yErr > 0 ? dy / ey : -999.f);
            ioSegDxDz_.push_back(sg.dXdZ);  // v14
            ioSegDyDz_.push_back(sg.dYdZ);
            ioSegDxDzErr_.push_back(sg.dXdZErr);
            ioSegDyDzErr_.push_back(sg.dYdZErr);
            ioSegXErr_.push_back(sg.xErr);
            ioSegYErr_.push_back(sg.yErr);
            // v11b truth link: the segment's hits (detUnitId raw, local x, DT wire id raw or 0)
            std::vector<std::tuple<uint32_t, float, uint32_t>> rh;
            if (sg.dtSegmentRef.isNonnull()) {
              const auto& s4 = *sg.dtSegmentRef;
              if (s4.hasPhi())
                for (const auto& h : s4.phiSegment()->specificRecHits())
                  rh.emplace_back(h.wireId().layerId().rawId(), h.localPosition().x(), h.wireId().rawId());
              if (s4.hasZed())
                for (const auto& h : s4.zSegment()->specificRecHits())
                  rh.emplace_back(h.wireId().layerId().rawId(), h.localPosition().x(), h.wireId().rawId());
            } else if (sg.cscSegmentRef.isNonnull()) {
              for (const auto& h : sg.cscSegmentRef->specificRecHits())
                rh.emplace_back(h.cscDetId().rawId(), h.localPosition().x(), 0u);
            } else if (sg.gemSegmentRef.isNonnull()) {
              for (const auto& h : sg.gemSegmentRef->specificRecHits())
                rh.emplace_back(h.gemId().rawId(), h.localPosition().x(), 0u);
            }
            int bestTp = -1, bestOwn = 0;
            for (size_t ti2 = 0; ti2 < tpSimHits.size(); ++ti2) {
              int own = 0;
              for (const auto& [id, x, wire] : rh) {
                for (const auto& [sid, sx] : tpSimHits[ti2]) {
                  const bool hitOwned = wire != 0 ? sid == wire : (sid == id && std::abs(sx - x) < 0.5f);
                  if (hitOwned) {
                    ++own;
                    break;
                  }
                }
              }
              if (own > bestOwn) {
                bestOwn = own;
                bestTp = ti2;
              }
            }
            ioSegNHit_.push_back(rh.size());
            ioSegNOwn_.push_back(bestOwn);
            ioSegTp_.push_back(!rh.empty() && 2 * bestOwn >= (int)rh.size() ? bestTp : -1);
          }
        }
        ioChNSeg_.push_back(nseg);
      }
    }

    // v12 shower measure. Chambers needed by the rows, then their rechits in the chamber local frame:
    // (kind, x, y), kind 0 = DT phi superlayer (SL1, SL3) or CSC, kind 1 = DT theta superlayer (SL2).
    std::set<uint32_t> needDt, needCsc;
    for (size_t r = 0; r < rowId.size(); ++r) {
      if (ioChDet_[r] == 1)
        needDt.insert(DTChamberId(rowId[r]).rawId());
      else if (ioChDet_[r] == 2)
        needCsc.insert(CSCDetId(rowId[r]).chamberId().rawId());
    }
    std::map<uint32_t, std::vector<std::tuple<int, float, float>>> rhByCh;
    bool dtOk = false, cscOk = false;
    int nFail = 0;
    if (useDtRh_ && !needDt.empty()) {
      auto h = ev.getHandle(dtRecHitTok_);
      if (!h.isValid())  // FIXME: DT shower counts -1 for this event
        edm::LogWarning("MuhltProbe") << "v12: DT rechit collection missing, DT io_ch_nrh* left -1 in this event";
      else {
        dtOk = true;
        for (auto it = h->begin(); it != h->end(); ++it) {
          const DTWireId w = it->wireId();
          const DTChamberId cid = w.chamberId();
          if (!needDt.count(cid.rawId()))
            continue;
          const auto* lay = dtGeom.layer(w.layerId());
          const auto* chm = dtGeom.chamber(cid);
          if (lay == nullptr || chm == nullptr) {  // FIXME: hit not counted
            ++nFail;
            continue;
          }
          const LocalPoint lp = chm->toLocal(lay->toGlobal(it->localPosition()));
          rhByCh[cid.rawId()].emplace_back(w.superlayer() == 2 ? 1 : 0, lp.x(), lp.y());
        }
      }
    }
    if (useCscRh_ && !needCsc.empty()) {
      auto h = ev.getHandle(cscRecHitTok_);
      if (!h.isValid())  // FIXME: CSC shower counts -1 for this event
        edm::LogWarning("MuhltProbe") << "v12: CSC rechit collection missing, CSC io_ch_nrh* left -1 in this event";
      else {
        cscOk = true;
        for (auto it = h->begin(); it != h->end(); ++it) {
          const CSCDetId lid = it->cscDetId();
          const CSCDetId cid = lid.chamberId();
          if (!needCsc.count(cid.rawId()))
            continue;
          const auto* lay = cscGeom.layer(lid);
          const auto* chm = cscGeom.chamber(cid);
          if (lay == nullptr || chm == nullptr) {  // FIXME: hit not counted
            ++nFail;
            continue;
          }
          const LocalPoint lp = chm->toLocal(lay->toGlobal(it->localPosition()));
          rhByCh[cid.rawId()].emplace_back(0, lp.x(), lp.y());
        }
      }
    }
    if (nFail > 0)
      edm::LogWarning("MuhltProbe") << "v12 FIXME: " << nFail << " muon rechits not counted (geometry look-up failed)";
    for (size_t r = 0; r < rowId.size(); ++r) {
      const int det = ioChDet_[r];
      int n = -1, n5 = -1, n10 = -1, n20 = -1, nz10 = -1;
      if ((det == 1 && dtOk) || (det == 2 && cscOk)) {
        const uint32_t key = det == 1 ? DTChamberId(rowId[r]).rawId() : CSCDetId(rowId[r]).chamberId().rawId();
        n = n5 = n10 = n20 = 0;
        if (det == 1)
          nz10 = 0;
        auto f = rhByCh.find(key);
        if (f != rhByCh.end()) {
          for (const auto& [kind, x, y] : f->second) {
            ++n;
            if (kind == 1) {
              if (std::abs(y - ioChY_[r]) < 10.f)
                ++nz10;
            } else {
              const float adx = std::abs(x - ioChX_[r]);
              n5 += adx < 5.f;
              n10 += adx < 10.f;
              n20 += adx < 20.f;
            }
          }
        }
      }
      ioChNrh_.push_back(n);
      ioChNrh5_.push_back(n5);
      ioChNrh10_.push_back(n10);
      ioChNrh20_.push_back(n20);
      ioChNrhz10_.push_back(nz10);
    }
  }

  // v14: all DT and CSC segments
  auto addSeg = [&](const auto& g, unsigned int id, int det, int st, int ring, int hasPhi, int hasZed, int nhit, float time, float timeZ, int nhitPhi) {
    msTime_.push_back(time); msTimeZ_.push_back(timeZ); msNHitPhi_.push_back(nhitPhi);  // v15
    const LocalPoint lp = g.localPosition();
    const LocalVector ld = g.localDirection();
    const LocalError pe = g.localPositionError(), de = g.localDirectionError();
    msId_.push_back(id); msDet_.push_back(det); msSt_.push_back(st); msRing_.push_back(ring);
    msHasPhi_.push_back(hasPhi); msHasZed_.push_back(hasZed); msNHit_.push_back(nhit);
    msX_.push_back(lp.x()); msY_.push_back(lp.y());
    msXErr_.push_back(pe.xx() > 0 ? std::sqrt(pe.xx()) : 0.f); msYErr_.push_back(pe.yy() > 0 ? std::sqrt(pe.yy()) : 0.f);
    msDxDz_.push_back(ld.z() != 0 ? ld.x() / ld.z() : 9999.f); msDyDz_.push_back(ld.z() != 0 ? ld.y() / ld.z() : 9999.f);
    msDxDzErr_.push_back(de.xx() > 0 ? std::sqrt(de.xx()) : 0.f); msDyDzErr_.push_back(de.yy() > 0 ? std::sqrt(de.yy()) : 0.f);
  };
  for (const auto& g : ev.get(dtSegTok_)) {
    int nh = 0;
    if (g.hasPhi()) nh += g.phiSegment()->specificRecHits().size();
    if (g.hasZed()) nh += g.zSegment()->specificRecHits().size();
    addSeg(g, g.chamberId().rawId(), 1, g.chamberId().station(), g.chamberId().wheel(), g.hasPhi(), g.hasZed(), nh,
           g.hasPhi() ? float(g.phiSegment()->t0()) : -999.f, g.hasZed() ? float(g.zSegment()->t0()) : -999.f,
           g.hasPhi() ? int(g.phiSegment()->specificRecHits().size()) : 0);
  }
  for (const auto& g : ev.get(cscSegTok_)) {
    const CSCDetId cid = g.cscDetId();
    addSeg(g, cid.chamberId().rawId(), 2, cid.station(), cid.ring(), 1, 1, g.specificRecHits().size(), g.time(), -999.f, g.specificRecHits().size());
  }
  // v14: muons of the other interactions
  for (const auto& tp : *tpH) {
    if (std::abs(tp.pdgId()) != 13 || tp.pt() < tpPtMin_)
      continue;
    if (tp.eventId().bunchCrossing() == 0 && tp.eventId().event() == 0)
      continue;  // signal interaction: tp_*
    pumuPt_.push_back(tp.pt()); pumuEta_.push_back(tp.eta()); pumuPhi_.push_back(tp.phi()); pumuQ_.push_back(tp.charge());
    pumuR_.push_back(tp.vertex().Rho()); pumuZ_.push_back(tp.vz());
    pumuBx_.push_back(tp.eventId().bunchCrossing()); pumuEvt_.push_back(tp.eventId().event());
    int mother = 0;
    const auto& pv = tp.parentVertex();
    if (pv.isNonnull() && !pv->sourceTracks().empty())
      mother = (*pv->sourceTracks_begin())->pdgId();
    else if (!tp.genParticles().empty() && tp.genParticles()[0]->numberOfMothers() > 0)
      mother = tp.genParticles()[0]->mother(0)->pdgId();
    pumuMother_.push_back(mother);
  }

  tree_->Fill();
}

DEFINE_FWK_MODULE(MuhltProbeNtuple);
