// muhlt probe ntuple (12 Dec 2026).
// Reads stored objects of a Phase-2 RelVal GEN-SIM-DIGI-RAW file (L1 muons, HLT general tracks,
// L2 muons, Path A HLT muons, truth) and writes one flat TTree per event.
// Positions "at the outer tracker surface" (OTS): a cylinder of radius otsR closed by planes at |z| = otsZ.
// No Path B reconstruction here: this is the input for the DeltaR study.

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
#include "DataFormats/L1TMuonPhase2/interface/TrackerMuon.h"
#include "DataFormats/L1Trigger/interface/P2GTAlgoBlock.h"
#include "DataFormats/GeometrySurface/interface/Cylinder.h"
#include "DataFormats/GeometrySurface/interface/Plane.h"
#include "SimDataFormats/TrackingAnalysis/interface/TrackingParticle.h"
#include "SimDataFormats/TrackingHit/interface/PSimHitContainer.h"
#include "DataFormats/MuonDetId/interface/DTChamberId.h"
#include "DataFormats/MuonDetId/interface/CSCDetId.h"
#include "DataFormats/MuonDetId/interface/RPCDetId.h"
#include "DataFormats/MuonDetId/interface/GEMDetId.h"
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
  FreeTrajectoryState ftsFromKinematics(double pt, double eta, double phi, int q, double x, double y, double z,
                                        const MagneticField* field) const;

  edm::EDGetTokenT<edm::View<reco::Track>> genTrkTok_;
  edm::EDGetTokenT<edm::View<reco::Track>> l2Tok_;
  edm::EDGetTokenT<reco::RecoToSimCollection> l2AssocTok_;  // muon hits association (MuonAssociatorByHits)
  edm::EDGetTokenT<reco::MuonCollection> l3Tok_;
  edm::EDGetTokenT<l1t::TrackerMuonCollection> l1TkTok_;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SaPromptTok_;
  edm::EDGetTokenT<l1t::SAMuonCollection> l1SaDisplTok_;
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
  // HLT general tracks
  std::vector<float> trkPt_, trkEta_, trkPhi_, trkDxy_, trkDz_, trkOtsEta_, trkOtsPhi_, trkOtsR_, trkOtsZ_;
  std::vector<int> trkQ_, trkNHits_, trkTp_;
  // L1 tracker muons
  std::vector<float> l1tkPt_, l1tkEta_, l1tkPhi_, l1tkZ0_, l1tkD0_, l1tkOtsEta_, l1tkOtsPhi_;
  std::vector<int> l1tkQ_, l1tkQual_, l1tkNSt_;
  // truth of the L1 track of the L1 tracker muon: index in tp_ arrays (signal muon) or -1; pdgId of its TP (0: none)
  std::vector<int> l1tkTp_, l1tkTpPdg_;
  // L1 standalone muons, prompt (kind 0) and displaced (kind 1)
  std::vector<float> l1saPt_, l1saEta_, l1saPhi_, l1saZ0_, l1saD0_, l1saOtsEta_, l1saOtsPhi_;
  std::vector<int> l1saQ_, l1saQual_, l1saKind_;
  // L2 muons, innermost state propagated back to the OTS
  std::vector<float> l2Pt_, l2Eta_, l2Phi_, l2OtsEta_, l2OtsPhi_, l2OtsR_, l2OtsZ_;
  std::vector<int> l2Q_, l2NHits_, l2Tp_, l2TpPdg_;
  std::vector<float> l2TpQual_;
  // Path A HLT muons
  std::vector<float> l3Pt_, l3Eta_, l3Phi_;
  std::vector<int> l3Q_, l3Type_;
};

MuhltProbeNtuple::MuhltProbeNtuple(const edm::ParameterSet& p)
    : genTrkTok_(consumes(p.getParameter<edm::InputTag>("generalTracks"))),
      l2Tok_(consumes(p.getParameter<edm::InputTag>("l2Muons"))),
      l2AssocTok_(consumes(p.getParameter<edm::InputTag>("l2Associator"))),
      l3Tok_(consumes(p.getParameter<edm::InputTag>("hltMuons"))),
      l1TkTok_(consumes(p.getParameter<edm::InputTag>("l1TkMuons"))),
      l1SaPromptTok_(consumes(p.getParameter<edm::InputTag>("l1SaMuonsPrompt"))),
      l1SaDisplTok_(consumes(p.getParameter<edm::InputTag>("l1SaMuonsDisplaced"))),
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
  B("trk_pt", trkPt_); B("trk_eta", trkEta_); B("trk_phi", trkPhi_); B("trk_q", trkQ_);
  B("trk_dxy", trkDxy_); B("trk_dz", trkDz_); B("trk_nhits", trkNHits_); B("trk_tp", trkTp_);
  B("trk_ots_eta", trkOtsEta_); B("trk_ots_phi", trkOtsPhi_); B("trk_ots_r", trkOtsR_); B("trk_ots_z", trkOtsZ_);
  B("l1tk_pt", l1tkPt_); B("l1tk_eta", l1tkEta_); B("l1tk_phi", l1tkPhi_); B("l1tk_q", l1tkQ_);
  B("l1tk_z0", l1tkZ0_); B("l1tk_d0", l1tkD0_); B("l1tk_qual", l1tkQual_); B("l1tk_nst", l1tkNSt_);
  B("l1tk_ots_eta", l1tkOtsEta_); B("l1tk_ots_phi", l1tkOtsPhi_); B("l1tk_tp", l1tkTp_); B("l1tk_tp_pdg", l1tkTpPdg_);
  B("l1sa_pt", l1saPt_); B("l1sa_eta", l1saEta_); B("l1sa_phi", l1saPhi_); B("l1sa_q", l1saQ_);
  B("l1sa_z0", l1saZ0_); B("l1sa_d0", l1saD0_); B("l1sa_qual", l1saQual_); B("l1sa_kind", l1saKind_);
  B("l1sa_ots_eta", l1saOtsEta_); B("l1sa_ots_phi", l1saOtsPhi_);
  B("l2_pt", l2Pt_); B("l2_eta", l2Eta_); B("l2_phi", l2Phi_); B("l2_q", l2Q_); B("l2_nhits", l2NHits_);
  B("l2_tp", l2Tp_); B("l2_tp_pdg", l2TpPdg_); B("l2_tp_qual", l2TpQual_);
  B("l2_ots_eta", l2OtsEta_); B("l2_ots_phi", l2OtsPhi_); B("l2_ots_r", l2OtsR_); B("l2_ots_z", l2OtsZ_);
  B("l3_pt", l3Pt_); B("l3_eta", l3Eta_); B("l3_phi", l3Phi_); B("l3_q", l3Q_); B("l3_type", l3Type_);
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

void MuhltProbeNtuple::analyze(const edm::Event& ev, const edm::EventSetup& es) {
  run_ = ev.id().run();
  lumi_ = ev.id().luminosityBlock();
  evt_ = ev.id().event();
  for (auto* v : {&tpPt_, &tpEta_, &tpPhi_, &tpVx_, &tpVy_, &tpVz_, &tpOtsEta_, &tpOtsPhi_, &tpOtsR_, &tpOtsZ_,
                  &tpTrkQual_, &tpL1TrkPt_, &trkPt_, &trkEta_, &trkPhi_, &trkDxy_, &trkDz_, &trkOtsEta_, &trkOtsPhi_, &trkOtsR_,
                  &trkOtsZ_, &l1tkPt_, &l1tkEta_, &l1tkPhi_, &l1tkZ0_, &l1tkD0_, &l1tkOtsEta_, &l1tkOtsPhi_, &l1saPt_,
                  &l1saEta_, &l1saPhi_, &l1saZ0_, &l1saD0_, &l1saOtsEta_, &l1saOtsPhi_, &l2Pt_, &l2Eta_, &l2Phi_,
                  &l2OtsEta_, &l2OtsPhi_, &l2OtsR_, &l2OtsZ_, &l2TpQual_, &l3Pt_, &l3Eta_, &l3Phi_})
    v->clear();
  for (auto* v : {&tpQ_, &tpMotherId_, &tpTrk_, &tpNDT_, &tpNCSC_, &tpNRPC_, &tpNGEM_, &tpNME0_, &tpNStDT_,
                  &tpNStCSC_, &tpNStRPC_, &tpNStGEM_, &tpNL1Trk_, &trkQ_, &trkNHits_, &trkTp_, &l1tkQ_, &l1tkQual_, &l1tkNSt_, &l1tkTp_, &l1tkTpPdg_, &l1saQ_,
                  &l1saQual_, &l1saKind_, &l2Q_, &l2NHits_, &l2Tp_, &l2TpPdg_, &l3Q_, &l3Type_})
    v->clear();
  gtName_.clear();
  gtPass_.clear();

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
  };
  std::map<std::pair<uint32_t, unsigned>, MuHits> muHits;
  for (size_t sys = 0; sys < muSimHitToks_.size() && sys < 5; ++sys) {
    for (const auto& h : ev.get(muSimHitToks_[sys])) {
      if (std::abs(h.particleType()) != 13)
        continue;
      auto& mh = muHits[{h.eventId().rawId(), h.trackId()}];
      mh.n[sys]++;
      int st = 1;
      if (sys == 0)
        st = DTChamberId(h.detUnitId()).station();
      else if (sys == 1)
        st = CSCDetId(h.detUnitId()).station();
      else if (sys == 2)
        st = RPCDetId(h.detUnitId()).station();
      else if (sys == 3)
        st = GEMDetId(h.detUnitId()).station();
      mh.st[sys].insert(st);
    }
  }
  const auto& l1TrkAssoc = ev.get(l1TrkAssocTok_);
  edm::Handle<std::vector<TTTrack<Ref_Phase2TrackerDigi_>>> l1TrkH;
  ev.getByToken(l1TrkTok_, l1TrkH);

  // signal muon TPs; map TP key -> index in tp_ arrays
  std::vector<int> tpIndexOfKey(tpH->size(), -1);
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
    for (const auto& g4 : tp.g4Tracks()) {
      auto hit = muHits.find({g4.eventId().rawId(), g4.trackId()});
      if (hit == muHits.end())
        continue;
      for (int s = 0; s < 5; ++s) {
        sum.n[s] += hit->second.n[s];
        sum.st[s].insert(hit->second.st[s].begin(), hit->second.st[s].end());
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
  }

  // L1 tracker muons: helix from (0,0,z0) with the L1 kinematics
  for (const auto& m : ev.get(l1TkTok_)) {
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
    l1tkTp_.push_back(l1tp);
    l1tkTpPdg_.push_back(l1pdg);
    l1tkPt_.push_back(m.phPt());
    l1tkEta_.push_back(m.phEta());
    l1tkPhi_.push_back(m.phPhi());
    l1tkQ_.push_back(m.phCharge());
    l1tkZ0_.push_back(m.phZ0());
    l1tkD0_.push_back(m.phD0());
    l1tkQual_.push_back(m.hwQual());
    l1tkNSt_.push_back(m.numberOfStations());
    float e, f, r, z;
    toOTS(ftsFromKinematics(m.phPt(), m.phEta(), m.phPhi(), m.phCharge(), 0, 0, m.phZ0(), field), prop, e, f, r, z);
    l1tkOtsEta_.push_back(e);
    l1tkOtsPhi_.push_back(f);
  }
  // L1 standalone muons. FIXME: assumes eta, phi of SAMuon are at the vertex; to be checked in the GMT producer.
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
      float e = -999, f = -999, r, z;
      if (m.phPt() > 0)
        toOTS(ftsFromKinematics(m.phPt(), m.phEta(), m.phPhi(), m.phCharge(), 0, 0, m.phZ0(), field), prop, e, f, r,
              z);
      l1saOtsEta_.push_back(e);
      l1saOtsPhi_.push_back(f);
    }
    ++kind;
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

  tree_->Fill();
}

DEFINE_FWK_MODULE(MuhltProbeNtuple);
