#include <set>
#include <sstream>
// Prompt muons of our design for the menu, version 1 (20 Dec 2026). Copy of MuhltLightMatchV3 (studies/timing/2026-12-16-module-v3), changes marked V1.
// A. Yagil 20 Dec: first menu version without standalone and GEM, drop-in for HLT_IsoMu24, Mu37_Mu27, Mu17_Mu8 (studies/menu/2026-12-20-plan/PLAN.md).
// Muon = HLT general track, pT > ptMin, matched to DT and CSC segments (z table, cut scale 0.95, 12.5 ns), station rule: with an L1 tracker muon
//   (pT > l1PtMin within l1DR) one station in barrel and overlap (|eta| < 1.24), two in the endcap, without L1 two everywhere.
// V1: track chi2/ndof < maxChi2 when pT <= chi2PtMax (A. Yagil 17 Dec "ok" to 2.04, "3. agree" no chi2 cut above 200 GeV).
// V1: outputs named for the menu. reco::MuonCollection (the menu's hltPhase2L3Muons) and an aligned reco::RecoChargedCandidateCollection
//   (hltPhase2L3MuonCandidates), one candidate per muon in the same order, as HLTMuonTrkL1TkMuFilter requires. The trigger L1 match is
//   done by that filter (dR 0.3 to the L1 seed objects, his "agree a-c" of 20 Dec), the "l1" vector here is only the station rule's L1.
// Also: "stations" vector<int> per input track, bit mask of the stations that pass (bit 0-3 MB1-4, 4-7 ME1-4). "l1" vector<int> per muon.
// V2 (21 Dec, his "2 & 3 are OK", "for now fix the other losses as agreed", "including the chi2"): three options for tracks with an L1 tracker
//   muon, all off by default (defaults keep V1 exactly). gapScale: all matching cuts times gapScale at gapEtaMin <= |eta| < gapEtaMax (DT wheel 0/1 gap).
//   maxChi2L1: chi2/ndof cut for L1-matched tracks. oneStationL1EtaMin: one station is enough with L1 at |eta| >= this value (endcap).
// FIXME: segment arbitration flags are not set (a segment can belong to several muons), so selectors that ask for arbitrated segments find none.
// FIXME: no calorimeter energy, no quality, no standalone or global fit in the object. ID score and impact parameter not yet stored (plan module 1, next step).
#include <algorithm>
#include <cmath>
#include <fstream>
#include <unordered_map>
#include <vector>
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"
#include "DataFormats/L1TMuonPhase2/interface/TrackerMuon.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/MuonDetId/interface/CSCDetId.h"
#include "DataFormats/MuonDetId/interface/DTChamberId.h"
#include "DataFormats/MuonReco/interface/Muon.h"
#include "DataFormats/MuonReco/interface/MuonFwd.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/TrackReco/interface/Track.h"
#include "DataFormats/TrackReco/interface/TrackFwd.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/stream/EDProducer.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
namespace {
  constexpr int NT = 9, NE = 52;
  constexpr float EDGE = 5.f, MAXDX = 50.f;
  struct Chamber { float p[3], r[3][3], hb, ht, hl; int s, t; };
  struct Seg { const Chamber* c; uint32_t id; float x, y, ex2, ey2, dx, dy, edx2, edy2; bool my; int key; };  // key: index in the DT or CSC collection
  struct Cell { float a[3], b[3], s[4], ad[3], bd[3], sd[4]; bool ok; };
  struct Hit { const Seg* g; float x, y, hw, lx, ly, sx2, sy2, sdx2, sdy2; };
  inline float poly(const float* a, float u) { return u * (a[0] + u * (a[1] + u * a[2])); }
  inline float stretch(const float* b, float u) { return 1.f + u * u * (b[0] + u * (b[1] + u * b[2])); }
}
class MuhltPromptMuons : public edm::stream::EDProducer<> {
public:
  explicit MuhltPromptMuons(const edm::ParameterSet& p)
      : trk_(consumes(p.getParameter<edm::InputTag>("tracks"))), dt_(consumes(p.getParameter<edm::InputTag>("dtSegments"))),
        csc_(consumes(p.getParameter<edm::InputTag>("cscSegments"))), l1_(consumes(p.getParameter<edm::InputTag>("l1TkMuons"))),
        ptMin_(p.getParameter<double>("ptMin")), l1PtMin_(p.getParameter<double>("l1PtMin")), l1DR2_(std::pow(p.getParameter<double>("l1DR"), 2)),
        window_(p.getParameter<double>("timeWindow")), t0DT_(p.getParameter<double>("timeOffsetDT")), t0CSC_(p.getParameter<double>("timeOffsetCSC")),
        maxChi2_(p.getParameter<double>("maxChi2")), chi2PtMax_(p.getParameter<double>("chi2PtMax")),
        debug_(p.existsAs<bool>("debug") && p.getParameter<bool>("debug")),
        gapScale_(p.existsAs<double>("gapScale") ? p.getParameter<double>("gapScale") : 1.), gapEtaMin_(p.existsAs<double>("gapEtaMin") ? p.getParameter<double>("gapEtaMin") : 0.),
        gapEtaMax_(p.existsAs<double>("gapEtaMax") ? p.getParameter<double>("gapEtaMax") : 0.), maxChi2L1_(p.existsAs<double>("maxChi2L1") ? p.getParameter<double>("maxChi2L1") : maxChi2_),
        oneStL1EtaMin_(p.existsAs<double>("oneStationL1EtaMin") ? p.getParameter<double>("oneStationL1EtaMin") : 99.) {  // V2 options, defaults = V1  // V1. debug (21 Dec, diagnostic only): why barrel tracks above 15 GeV match no station
    produces<reco::MuonCollection>(); produces<reco::RecoChargedCandidateCollection>(); produces<std::vector<int>>("stations"); produces<std::vector<int>>("l1");
    const auto name = p.getParameter<std::string>("tables");
    std::ifstream f(name);
    int nc = 0;
    if (!(f >> nc)) throw cms::Exception("MuhltPromptMuons") << "cannot read " << name;
    for (int i = 0; i < nc; ++i) {
      uint32_t id; Chamber c; f >> id >> c.s >> c.t;
      for (float& v : c.p) f >> v;
      for (auto& q : c.r) for (float& v : q) f >> v;
      f >> c.hb >> c.ht >> c.hl; ch_[id] = c;
    }
    for (auto& q : cell_) for (auto& c : q) {
      int ok; f >> ok; c.ok = ok;
      for (float& v : c.a) f >> v; for (float& v : c.b) f >> v; for (float& v : c.s) f >> v;
      for (float& v : c.ad) f >> v; for (float& v : c.bd) f >> v; for (float& v : c.sd) f >> v;
    }
    for (auto& a : cut_) for (auto& b : a) for (auto& c : b) for (float& v : c) f >> v;  // pull x, pull y, direction x, direction y
    if (!f) throw cms::Exception("MuhltPromptMuons") << "table file too short " << name;
  }
  void produce(edm::Event& ev, const edm::EventSetup&) override {
    const auto tracks = ev.getHandle(trk_); const auto dts = ev.getHandle(dt_); const auto cscs = ev.getHandle(csc_); const auto& l1 = ev.get(l1_);
    auto out = std::make_unique<reco::MuonCollection>();
    auto st = std::make_unique<std::vector<int>>(tracks->size(), 0);
    auto l1i = std::make_unique<std::vector<int>>();
    seg_.clear();
    int key = -1;
    std::ostringstream late;  // debug only: DT segments left out by the time window or for having no phi projection
    for (const auto& s : *dts) {
      ++key;
      if (!s.hasPhi()) { if (debug_) late << " " << s.chamberId().rawId() << ":nophi"; continue; }
      const float t = s.phiSegment()->t0();
      if (t == 0.f || t <= -998.f || std::abs(t - t0DT_) <= window_) add(s, s.chamberId().rawId(), s.hasZed(), key);
      else if (debug_) late << " " << s.chamberId().rawId() << ":t0=" << t;
    }
    key = -1;
    for (const auto& s : *cscs) { ++key; if (std::abs(s.time() - t0CSC_) <= window_) add(s, s.cscDetId().chamberId().rawId(), true, key); }
    ++nEv_;
    for (size_t i = 0; i < tracks->size(); ++i) {
      const auto& t = (*tracks)[i]; const float pt = t.pt();
      if (pt <= ptMin_) continue;
      ++nTrk_;
      const float eta = t.eta(), ae = std::abs(eta), u = 1.f / pt, q = t.charge(), phi = t.phi(), dz = t.dz(), sh = std::sinh(eta);
      const int b = std::min(int(ae / 0.05f), NE - 1), cb = pt < 4 ? 0 : pt < 5 ? 1 : pt < 10 ? 2 : pt < 200 ? 3 : 4, cr = ae < .83f ? 0 : ae < 1.24f ? 1 : 2;
      float d[NT][3];
      for (int k = 0; k < NT; ++k) {
        const Cell& c = cell_[k][b]; if (!c.ok) continue;
        const float ph = phi + q * poly(c.a, u); d[k][0] = std::cos(ph); d[k][1] = std::sin(ph); d[k][2] = sh * stretch(c.b, u);
      }
      int best = -1; float bd = l1DR2_;  // V2: L1 match before the segment loop (was after the chi2 cut, same result)
      for (size_t j = 0; j < l1.size(); ++j)
        if (l1[j].phPt() > l1PtMin_) { const float r2 = reco::deltaR2(eta, phi, float(l1[j].phEta()), float(l1[j].phPhi())); if (r2 < bd) { bd = r2; best = j; } }
      const float gs = (best >= 0 && ae >= gapEtaMin_ && ae < gapEtaMax_) ? gapScale_ : 1.f;  // V2 wheel gap
      int mask = 0; hit_.clear();
      const bool dbg = debug_ && pt > 15 && ae < 0.4f; std::ostringstream why;  // debug only
      for (const Seg& s : seg_) {
        const Chamber& c = *s.c; const Cell& ce = cell_[c.t][b]; if (!ce.ok) continue;
        ++nPair_;
        const float* v = d[c.t]; const float w2 = c.p[2] - dz;
        const float l = (c.r[2][0] * c.p[0] + c.r[2][1] * c.p[1] + c.r[2][2] * w2) / (c.r[2][0] * v[0] + c.r[2][1] * v[1] + c.r[2][2] * v[2]);
        if (!(l > 0)) { if (dbg && c.s < 4) why << " [MB" << c.s + 1 << " id " << s.id << " behind]"; continue; }
        const float g0 = v[0] * l - c.p[0], g1 = v[1] * l - c.p[1], g2 = v[2] * l - w2;
        const float x = c.r[0][0] * g0 + c.r[0][1] * g1 + c.r[0][2] * g2, dx = s.x - x;
        if (std::abs(dx) >= MAXDX) { if (dbg && c.s < 4 && std::abs(dx) < 100) why << " [MB" << c.s + 1 << " id " << s.id << " dx " << dx << " >= MAXDX]"; continue; }
        const float y = c.r[1][0] * g0 + c.r[1][1] * g1 + c.r[1][2] * g2, hw = c.hb + (c.ht - c.hb) * std::clamp((y + c.hl) / (2 * c.hl), 0.f, 1.f);
        const float* ct0 = cut_[cb][cr][c.s]; const float ct[4] = {ct0[0] * gs, ct0[1] * gs, ct0[2] * gs, ct0[3] * gs}; const float dy = s.y - y, u2 = u * u, sx2 = ce.s[0] + ce.s[1] * u2, sy2 = ce.s[2] + ce.s[3] * u2;
        const char* fail = (std::abs(y) >= c.hl + EDGE || std::abs(x) >= hw + EDGE) ? "outside chamber"
                           : dx * dx >= ct[0] * ct[0] * (sx2 + s.ex2) ? "dx" : (s.my && dy * dy >= ct[1] * ct[1] * (sy2 + s.ey2)) ? "dy" : nullptr;
        if (fail) {
          if (dbg && c.s < 4) why << " [MB" << c.s + 1 << " id " << s.id << " " << fail << ": track x " << x << " y " << y << ", chamber half length " << c.hl
                                  << " half width " << hw << ", segment x " << s.x << " y " << s.y << " hasZ " << s.my << ", dx " << dx << " dy " << dy
                                  << ", dx/cut " << std::abs(dx) / (ct[0] * std::sqrt(sx2 + s.ex2)) << " dy/cut " << (s.my ? std::abs(dy) / (ct[1] * std::sqrt(sy2 + s.ey2)) : 0.f) << "]";
          continue;
        }
        // direction, only for the few pairs left
        const float pd = phi + q * poly(ce.ad, u), e0 = std::cos(pd), e1 = std::sin(pd), e2 = sh * stretch(ce.bd, u), ez = c.r[2][0] * e0 + c.r[2][1] * e1 + c.r[2][2] * e2;
        const float lx = (c.r[0][0] * e0 + c.r[0][1] * e1 + c.r[0][2] * e2) / ez, ly = (c.r[1][0] * e0 + c.r[1][1] * e1 + c.r[1][2] * e2) / ez;
        const float sdx2 = ce.sd[0] + ce.sd[1] * u2, sdy2 = ce.sd[2] + ce.sd[3] * u2, ddx = s.dx - lx, ddy = s.dy - ly;
        if (ddx * ddx >= ct[2] * ct[2] * (sdx2 + s.edx2)) { if (dbg && c.s < 4) why << " [MB" << c.s + 1 << " id " << s.id << " ddx " << ddx << " ddx/cut " << std::abs(ddx) / (ct[2] * std::sqrt(sdx2 + s.edx2)) << "]"; continue; }
        if (s.my && ddy * ddy >= ct[3] * ct[3] * (sdy2 + s.edy2)) { if (dbg && c.s < 4) why << " [MB" << c.s + 1 << " id " << s.id << " ddy " << ddy << " ddy/cut " << std::abs(ddy) / (ct[3] * std::sqrt(sdy2 + s.edy2)) << "]"; continue; }
        mask |= 1 << c.s; hit_.push_back({&s, x, y, hw, lx, ly, sx2, sy2, sdx2, sdy2});
      }
      (*st)[i] = mask;
      if (dbg && mask == 0)
        edm::LogPrint("MuhltPromptMuons") << "DEBUG no station: event " << ev.id().event() << " track " << i << " pT " << pt << " eta " << eta << " phi " << phi
                                         << " dz " << dz << " segments in time " << seg_.size() << " |" << why.str() << " | DT segments left out (chamber id:reason):" << late.str();
      const int ns = __builtin_popcount(mask);
      if (ns < (cr == 2 && !(best >= 0 && ae >= oneStL1EtaMin_) ? 2 : 1)) continue;  // V2 one station with L1 at |eta| >= oneStationL1EtaMin
      if (pt <= chi2PtMax_ && t.chi2() / std::max(t.ndof(), 1.) >= (best >= 0 ? maxChi2L1_ : maxChi2_)) continue;  // V2 maxChi2L1  // V1, after the station mask so "stations" stays the matching of every track, track chi2/ndof, ndof at least 1 as the python (trackfit.py, nol1.py)
      if (best < 0 && ns < 2) continue;
      ++nFound_;
      out->push_back(muon(t, reco::TrackRef(tracks, i), dts, cscs));
      l1i->push_back(best); nL1_ += best >= 0;
    }
    nSeg_ += seg_.size();
    auto cands = std::make_unique<reco::RecoChargedCandidateCollection>();  // V1, aligned with the muons
    for (const auto& mu : *out) { reco::RecoChargedCandidate c(mu.charge(), mu.p4(), mu.vertex(), -13 * mu.charge()); c.setTrack(mu.innerTrack()); cands->push_back(c); }
    ev.put(std::move(out)); ev.put(std::move(cands)); ev.put(std::move(st), "stations"); ev.put(std::move(l1i), "l1");
  }
  void endStream() override { edm::LogPrint("MuhltPromptMuons") << "PROMPTMUONS events " << nEv_ << " tracks " << nTrk_ << " segments " << nSeg_ << " pairs " << nPair_ << " found " << nFound_ << " with L1 " << nL1_; }
private:
  template <class S> void add(const S& g, uint32_t id, bool my, int key) {
    auto f = ch_.find(id);
    if (f == ch_.end()) { edm::LogWarning("MuhltPromptMuons") << "FIXME chamber not in table, segment skipped, id " << id; return; }
    const auto p = g.localPosition(); const auto v = g.localDirection(); const auto pe = g.localPositionError(), de = g.localDirectionError();
    seg_.push_back({&f->second, id, p.x(), p.y(), pe.xx(), pe.yy(), v.x() / v.z(), v.y() / v.z(), de.xx(), de.yy(), my, key});
  }
  reco::Muon muon(const reco::Track& t, const reco::TrackRef& ref, const edm::Handle<DTRecSegment4DCollection>& dts, const edm::Handle<CSCSegmentCollection>& cscs) {
    constexpr double m = 0.1056583755;
    reco::Muon mu(t.charge(), reco::Candidate::LorentzVector(t.px(), t.py(), t.pz(), std::sqrt(t.p() * t.p() + m * m)), t.vertex());
    mu.setInnerTrack(ref); mu.setBestTrack(reco::Muon::InnerTrack); mu.setTunePBestTrack(reco::Muon::InnerTrack); mu.setType(reco::Muon::TrackerMuon);
    std::vector<reco::MuonChamberMatch> cm;
    for (const Hit& h : hit_) {
      auto c = std::find_if(cm.begin(), cm.end(), [&](const auto& k) { return k.id.rawId() == h.g->id; });
      if (c == cm.end()) {
        reco::MuonChamberMatch k; k.id = DetId(h.g->id); k.x = h.x; k.y = h.y; k.xErr = std::sqrt(h.sx2); k.yErr = std::sqrt(h.sy2); k.edgeX = std::abs(h.x) - h.hw; k.edgeY = std::abs(h.y) - h.g->c->hl;
        k.dXdZ = h.lx; k.dYdZ = h.ly; k.dXdZErr = std::sqrt(h.sdx2); k.dYdZErr = std::sqrt(h.sdy2); k.nDigisInRange = 0; k.dPhidZ = 0;
        cm.push_back(k); c = cm.end() - 1;
      }
      reco::MuonSegmentMatch s; const Seg& g = *h.g;
      s.x = g.x; s.y = g.y; s.xErr = std::sqrt(g.ex2); s.yErr = std::sqrt(g.ey2); s.dXdZ = g.dx; s.dYdZ = g.dy; s.dXdZErr = std::sqrt(g.edx2); s.dYdZErr = std::sqrt(g.edy2);
      s.mask = 0; s.hasZed_ = g.my; s.hasPhi_ = true; s.t0 = 0;
      if (g.c->s < 4) s.dtSegmentRef = DTRecSegment4DRef(dts, g.key); else s.cscSegmentRef = CSCSegmentRef(cscs, g.key);
      c->segmentMatches.push_back(s);
    }
    // V1 (20 Dec): the release filter HLTMuonTrkL1TkMuFilter counts stations with Muon::numberOfMatchedStations(), which needs the
    // arbitration bits. Our matching already decided which segments belong to the track, so one segment per station gets
    // BestInStationByDR and BelongsToTrackByDR. The count it gives must equal our station count (checked in check 2, stations product).
    std::set<std::pair<int, int>> done;
    for (auto& k : cm)
      if (!k.segmentMatches.empty() && done.insert({k.detector(), k.station()}).second)
        k.segmentMatches.front().mask = reco::MuonSegmentMatch::BestInStationByDR | reco::MuonSegmentMatch::BelongsToTrackByDR;
    mu.setMatches(cm);
    return mu;
  }
  edm::EDGetTokenT<reco::TrackCollection> trk_; edm::EDGetTokenT<DTRecSegment4DCollection> dt_; edm::EDGetTokenT<CSCSegmentCollection> csc_; edm::EDGetTokenT<l1t::TrackerMuonCollection> l1_;
  double ptMin_, l1PtMin_; float l1DR2_, window_, t0DT_, t0CSC_; double maxChi2_, chi2PtMax_; bool debug_ = false; double gapScale_, gapEtaMin_, gapEtaMax_, maxChi2L1_, oneStL1EtaMin_; std::unordered_map<uint32_t, Chamber> ch_; Cell cell_[NT][NE]; float cut_[5][3][8][4]; std::vector<Seg> seg_; std::vector<Hit> hit_;
  long nEv_ = 0, nTrk_ = 0, nSeg_ = 0, nPair_ = 0, nFound_ = 0, nL1_ = 0;
};
DEFINE_FWK_MODULE(MuhltPromptMuons);
