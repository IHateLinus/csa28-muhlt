#include <set>
#include <iomanip>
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
// V3 (22 Dec, plan studies/menu/2026-12-22-type2/PLAN.md, his "yes to muhlt plan"): type 2 of DESIGN.md, option type2 (default off = V2 exactly).
//   On the segments that type-1 tracks with an L1 tracker muon leave (station rule and L1 match, before the chi2 cut, as objects.py), our standalone
//   with the beam spot (MuhltType2.h); an L1 standalone muon at its first segment; the HLT track found in twice the 98% windows gives the muon (rule B).
//   Product "type" per muon: 1 = with L1 tracker muon, 4 = without (two stations), 2 = type 2. Option type2Dump = file name: every standalone and
//   its track search are written there, for the check against the python.
// V4 (26 Dec 2026, his "agree w all you said" relayed by the HLT menu session 15:09 PT, studies/menu/2026-12-26-duplicates): option oneMuonPerL1
//   (default off = V3 exactly). Of the muons matched to the same L1 tracker muon that also share a segment, one is kept: the better link to the
//   muon segments (his 26 Dec 15:58 PT, "which one has the better link to the muon hits/segments"). Link = sum of pull^2 / number of measurements over all
//   its matched segments, pull = (segment - track prediction) / sqrt(sum of the two variances), for x, dx/dz and, where the segment has them, y, dy/dz,
//   the same numbers the matching cuts on. Links equal after rounding to LINKTIE = 0.01 are a tie, then more valid tracker hits, then lower track chi2/ndof. "stations" (per track) and the segments left to type 2 do not change. Muons without L1 are not touched.
// V5 (26 Dec 2026, his "yes to all three muon points" relayed by the HLT menu session 15:22 PT): option l1Matched (default off = V4 exactly).
//   Writes the muons of type 1 only (own L1 tracker muon) a second time, instance "l1Matched" (muons and candidates, same order), with their L1
//   index in "l1MatchedL1". The muon path filters, the path isolation and the DZ origin tags read this one. A muon without L1 (type 4) or with
//   an L1 standalone only (type 2) is then no path leg. The full collection does not change (PF and MuhltGlobalFit).
// FIXME: no calorimeter energy, no quality, no standalone or global fit in the object. ID score and impact parameter not yet stored (plan module 1, next step).
#include <algorithm>
#include <cmath>
#include <fstream>
#include <unordered_map>
#include <vector>
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"
#include "DataFormats/L1TMuonPhase2/interface/TrackerMuon.h"
#include "DataFormats/L1TMuonPhase2/interface/SAMuon.h"
#include "MuhltType2.h"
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
#include "FWCore/ParameterSet/interface/ConfigurationDescriptions.h"
#include "FWCore/ParameterSet/interface/FileInPath.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/ParameterSet/interface/ParameterSetDescription.h"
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
        debug_(p.getParameter<bool>("debug")),
        gapScale_(p.getParameter<double>("gapScale")), gapEtaMin_(p.getParameter<double>("gapEtaMin")),
        gapEtaMax_(p.getParameter<double>("gapEtaMax")), maxChi2L1_(p.getParameter<double>("maxChi2L1")),
        oneStL1EtaMin_(p.getParameter<double>("oneStationL1EtaMin")),
        oneMuonPerL1_(p.getParameter<bool>("oneMuonPerL1")),  // V4
        l1Matched_(p.getParameter<bool>("l1Matched")),  // V5
        type2_(p.getParameter<bool>("type2")) {  // V2 options, defaults = V1  // V1. debug (21 Dec, diagnostic only): why barrel tracks above 15 GeV match no station
    produces<reco::MuonCollection>(); produces<reco::RecoChargedCandidateCollection>(); produces<std::vector<int>>("stations"); produces<std::vector<int>>("l1"); produces<std::vector<int>>("type");
    if (l1Matched_) { produces<reco::MuonCollection>("l1Matched"); produces<reco::RecoChargedCandidateCollection>("l1Matched"); produces<std::vector<int>>("l1MatchedL1"); }  // V5
    if (type2_) {  // V3
      t2_.read(tablePath(p.getParameter<std::string>("type2Tables")));
      for (const auto& t : p.getParameter<std::vector<edm::InputTag>>("l1SaMuons")) sa_.push_back(consumes<l1t::SAMuonCollection>(t));
      if (sa_.empty()) throw cms::Exception("Configuration") << "MuhltPromptMuons: type2 is on and l1SaMuons is empty";
      if (!p.getParameter<std::string>("type2Dump").empty()) dump_.open(p.getParameter<std::string>("type2Dump"));
    }
    const auto name = tablePath(p.getParameter<std::string>("tables"));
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
    auto typ = std::make_unique<std::vector<int>>();  // V3
    std::vector<char> io(tracks->size(), 0);  // V3: type-1 track with L1 (station rule), before the chi2 cut
    std::vector<std::vector<const Seg*>> used; std::vector<float> link;  // V4: segments and link of each muon in out, filled only with oneMuonPerL1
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
      if (best >= 0 && type2_) { io[i] = 1; for (const Hit& h : hit_) claimed_.insert(h.g - seg_.data()); }  // V3
      if (pt <= chi2PtMax_ && t.chi2() / std::max(t.ndof(), 1.) >= (best >= 0 ? maxChi2L1_ : maxChi2_)) continue;  // V2 maxChi2L1  // V1, after the station mask so "stations" stays the matching of every track, track chi2/ndof, ndof at least 1 as the python (trackfit.py, nol1.py)
      if (best < 0 && ns < 2) continue;
      ++nFound_;
      out->push_back(muon(t, reco::TrackRef(tracks, i), dts, cscs));
      l1i->push_back(best); nL1_ += best >= 0; typ->push_back(best >= 0 ? 1 : 4);
      if (oneMuonPerL1_) {  // V4
        used.emplace_back(); float sum = 0; int n = 0;
        for (const Hit& h : hit_) {
          const Seg& g = *h.g; used.back().push_back(h.g);
          sum += (g.x - h.x) * (g.x - h.x) / (h.sx2 + g.ex2) + (g.dx - h.lx) * (g.dx - h.lx) / (h.sdx2 + g.edx2); n += 2;
          if (g.my) { sum += (g.y - h.y) * (g.y - h.y) / (h.sy2 + g.ey2) + (g.dy - h.ly) * (g.dy - h.ly) / (h.sdy2 + g.edy2); n += 2; }
        }
        link.push_back(sum / n);  // a muon has at least one segment
      }
    }
    if (oneMuonPerL1_) dropSameL1(ev, used, link, *out, *l1i, *typ);  // V4
    if (type2_) type2(ev, tracks, dts, cscs, io, *out, *l1i, *typ);  // V3
    nSeg_ += seg_.size();
    auto cands = std::make_unique<reco::RecoChargedCandidateCollection>();  // V1, aligned with the muons
    for (const auto& mu : *out) { reco::RecoChargedCandidate c(mu.charge(), mu.p4(), mu.vertex(), -13 * mu.charge()); c.setTrack(mu.innerTrack()); cands->push_back(c); }
    if (l1Matched_) {  // V5
      auto m1 = std::make_unique<reco::MuonCollection>(); auto c1 = std::make_unique<reco::RecoChargedCandidateCollection>(); auto i1 = std::make_unique<std::vector<int>>();
      for (size_t i = 0; i < out->size(); ++i)
        if ((*typ)[i] == 1) { m1->push_back((*out)[i]); c1->push_back((*cands)[i]); i1->push_back((*l1i)[i]); }
      ev.put(std::move(m1), "l1Matched"); ev.put(std::move(c1), "l1Matched"); ev.put(std::move(i1), "l1MatchedL1");
    }
    ev.put(std::move(out)); ev.put(std::move(cands)); ev.put(std::move(st), "stations"); ev.put(std::move(l1i), "l1"); ev.put(std::move(typ), "type");
    claimed_.clear();
  }
  // 26 Dec 2026 (interface check of the full menu, M6): a parameter this library does not know stops the job. Inputs, cuts and tables have no default,
  // a missing one stops the job too. The on/off options default to off, so configs written before an option existed still run, and the end line names them.
  static void fillDescriptions(edm::ConfigurationDescriptions& descriptions) {
    edm::ParameterSetDescription d;
    for (const char* n : {"tracks", "dtSegments", "cscSegments", "l1TkMuons"}) d.add<edm::InputTag>(n);
    for (const char* n : {"ptMin", "l1PtMin", "l1DR", "timeWindow", "timeOffsetDT", "timeOffsetCSC", "maxChi2", "chi2PtMax", "gapScale", "gapEtaMin", "gapEtaMax", "maxChi2L1"}) d.add<double>(n);
    d.add<std::string>("tables");
    d.add<double>("oneStationL1EtaMin", 99.);  // 99 = off
    for (const char* n : {"oneMuonPerL1", "l1Matched", "type2", "debug"}) d.add<bool>(n, false);
    d.add<std::string>("type2Tables", ""); d.add<std::vector<edm::InputTag>>("l1SaMuons", {}); d.add<std::string>("type2Dump", "");  // read only with type2
    descriptions.addWithDefaultLabel(d);
  }
  void endStream() override { edm::LogPrint("MuhltPromptMuons") << "PROMPTMUONS events " << nEv_ << " tracks " << nTrk_ << " segments " << nSeg_ << " pairs " << nPair_ << " found " << nFound_ << " with L1 " << nL1_ << " type2 " << nType2_ << " sameL1 dropped " << nSameL1_
        << " | options type2 " << type2_ << " oneMuonPerL1 " << oneMuonPerL1_ << " l1Matched " << l1Matched_; }
private:
  // tables: an absolute path as before, or a path inside a CMSSW package (Muhlt/PromptMuons/data/...), found as any FileInPath
  static std::string tablePath(const std::string& n) { return !n.empty() && n[0] == '/' ? n : edm::FileInPath(n).fullPath(); }
  // V4: one muon per L1 tracker muon among those that share a segment. The order of the muons that stay does not change.
  void dropSameL1(const edm::Event& ev, const std::vector<std::vector<const Seg*>>& used, const std::vector<float>& link, reco::MuonCollection& out, std::vector<int>& l1i, std::vector<int>& typ) {
    const size_t n = out.size();
    const auto hits = [&](size_t i) { return out[i].innerTrack()->numberOfValidHits(); };
    const auto chi2 = [&](size_t i) { const auto& t = *out[i].innerTrack(); return t.chi2() / std::max(t.ndof(), 1.); };
    constexpr float LINKTIE = 0.01;
    // link rounded to steps of LINKTIE, so that the order is the same whatever the order of the muons
    const auto step = [&](size_t i) { return std::lround(link[i] / LINKTIE); };
    std::vector<size_t> order(n);
    for (size_t i = 0; i < n; ++i) order[i] = i;
    std::stable_sort(order.begin(), order.end(), [&](size_t a, size_t b) { return step(a) != step(b) ? step(a) < step(b) : hits(a) != hits(b) ? hits(a) > hits(b) : chi2(a) < chi2(b); });
    std::vector<char> keep(n, 0);
    bool any = false;
    for (size_t a = 0; a < n; ++a) {
      const size_t i = order[a]; bool dup = false;
      for (size_t b = 0; b < a; ++b) {
        const size_t k = order[b];
        if (!keep[k] || l1i[i] < 0 || l1i[i] != l1i[k]) continue;
        const bool share = std::any_of(used[i].begin(), used[i].end(), [&](const Seg* s) { return std::find(used[k].begin(), used[k].end(), s) != used[k].end(); });
        if (debug_)
          edm::LogPrint("MuhltPromptMuons") << "SAMEL1 event " << ev.id().event() << " share " << share << " keep link " << link[k] << " pT " << out[k].pt() << " eta " << out[k].eta() << " hits " << hits(k) << " chi2 " << chi2(k)
                                           << " other link " << link[i] << " pT " << out[i].pt() << " eta " << out[i].eta() << " hits " << hits(i) << " chi2 " << chi2(i);
        dup |= share;
      }
      keep[i] = !dup; any |= dup;
    }
    if (!any) return;
    size_t j = 0;
    for (size_t i = 0; i < n; ++i) {
      if (!keep[i]) { --nFound_; --nL1_; ++nSameL1_; continue; }
      if (j != i) { out[j] = out[i]; l1i[j] = l1i[i]; typ[j] = typ[i]; }
      ++j;
    }
    out.resize(j); l1i.resize(j); typ.resize(j);
  }
  // V3: type 2, the steps of MuhltType2.h and objects.py, cone.py, count.py
  void type2(const edm::Event& ev, const edm::Handle<reco::TrackCollection>& tracks, const edm::Handle<DTRecSegment4DCollection>& dts, const edm::Handle<CSCSegmentCollection>& cscs,
             const std::vector<char>& io, reco::MuonCollection& out, std::vector<int>& l1i, std::vector<int>& typ) {
    using namespace muhlt2;
    const Tables& T = t2_;
    std::vector<SSeg> S;
    for (size_t n = 0; n < seg_.size(); ++n) {
      if (claimed_.count(n)) continue;
      const Seg& s = seg_[n]; const Chamber& c = *s.c; const bool dt = c.s < 4, hz = s.my;
      const double l[3] = {s.x, hz ? s.y : 0., 0.}, d[3] = {s.dx, hz ? s.dy : 0., 1.};
      double X[3], V[3];
      for (int i = 0; i < 3; ++i) { X[i] = c.p[i]; V[i] = 0; for (int j = 0; j < 3; ++j) { X[i] += double(c.r[j][i]) * l[j]; V[i] += double(c.r[j][i]) * d[j]; } }
      const double sg = (V[0] * X[0] + V[1] * X[1] + V[2] * X[2]) > 0 ? 1. : -1.; for (double& v : V) v *= sg;
      const double r = std::hypot(X[0], X[1]), phi = std::atan2(X[1], X[0]), z = X[2];
      const double vr = V[0] * std::cos(phi) + V[1] * std::sin(phi), vp = -V[0] * std::sin(phi) + V[1] * std::cos(phi), vz = std::abs(V[2]);
      const double b = dt ? std::atan2(vp, vr) : std::atan(vp / vz * std::abs(z) / r), t = dt ? V[2] / vr - z / r : vr / vz - r / std::abs(z);
      if (!std::isfinite(b)) continue;
      const double eb = std::min(std::sqrt(double(s.edx2)) * (dt ? std::cos(b) * std::cos(b) : std::abs(z) / r), 1.);
      const int st = dt ? c.s : (c.t == 8 ? 4 : c.s + 1);
      S.push_back({phi, std::asinh(z / r), b, t, eb, std::sqrt(double(s.ex2)) / r, st, SID[st], hz, int(n)});
    }
    std::vector<Cand> C = build(S, T);
    std::vector<std::pair<double, double>> l1sa;  // eta, phi of every L1 standalone muon (prompt, then displaced)
    for (const auto& tok : sa_) for (const auto& m : ev.get(tok)) l1sa.emplace_back(m.phEta(), m.phPhi());
    std::set<int> usedTrk;
    for (const Cand& c : C) {
      if (!(1 / std::abs(c.k) > T.sa[0])) continue;  // SA pT > 3
      const auto bend = [&](double k) { return (k > 0 ? 1 : k < 0 ? -1 : 0) * cubic(T.g[c.s][cell(c.eta)], std::abs(k)); };
      const double ph = wrap(c.phi0 + bend(c.k));
      double de = std::nan(""), dp = std::nan(""); int bl = -1;  // objects.py: L1 SA with |deta| < 0.6 and the smallest |dphi|
      for (size_t x = 0; x < l1sa.size(); ++x) {
        const double e_ = l1sa[x].first - c.eta, p_ = wrap(l1sa[x].second - ph);
        if (std::abs(e_) < 0.6 && (bl < 0 || std::abs(p_) < std::abs(dp))) { bl = x; de = e_; dp = p_; }
      }
      const bool l1ok = std::abs(de) < T.sa[1] && std::abs(dp) < T.sa[2];
      const double ae = std::abs(c.eta), pt = 1 / std::abs(c.k); const int rg = ae < T.reg[0] ? 0 : ae < T.reg[1] ? 1 : 2, pb = pt < T.ptb[0] ? 0 : pt < T.ptb[1] ? 1 : 2;
      int bt = -1; double bq = 0;
      for (size_t i = 0; i < tracks->size(); ++i) {
        const auto& t = (*tracks)[i];
        if (!(t.pt() > T.trk[2]) || io[i] || !(std::abs(t.eta() - c.eta) < T.trk[0])) continue;  // track > 2 GeV, not an in-out muon, |deta| < 0.3
        const double kt = t.charge() / t.pt(), dphi = wrap(t.phi() - wrap(ph - bend(kt)));
        if (!(std::abs(dphi) < 0.3)) continue;
        const double q[3] = {std::abs(dphi) / T.tw[rg][pb][0], std::abs(t.eta() - c.eta) / T.tw[rg][pb][1], std::abs((kt - c.k) / c.sk) / T.tw[rg][pb][2]};
        if (!(q[0] < 2 && q[1] < 2 && q[2] < 2) || !l1ok || !(t.pt() > T.trk[1])) continue;  // box f = 2, L1 SA start, track pT > 3
        const double s2 = q[0] * q[0] + q[1] * q[1] + q[2] * q[2];
        if (bt < 0 || s2 < bq) { bt = i; bq = s2; }
      }
      const bool first = bt >= 0 && usedTrk.insert(bt).second;  // one track counts once, the first standalone keeps it
      if (dump_.is_open())
        dump_ << "SA " << ev.id().run() << " " << ev.id().luminosityBlock() << " " << ev.id().event() << " " << std::setprecision(9) << c.k << " " << c.sk << " " << c.chi2 << " " << c.eta << " " << c.phi0
              << " " << c.nst << " " << c.nseg << " " << c.s << " " << c.sj << " " << de << " " << dp << " " << l1ok << " " << bt << " " << (bt >= 0 ? (*tracks)[bt].pt() : 0.) << " " << first << "\n";
      if (!first) continue;
      const auto& t = (*tracks)[bt];
      if (t.pt() <= chi2PtMax_ && t.chi2() / std::max(t.ndof(), 1.) >= maxChi2_) continue;  // DESIGN.md All: track chi2/ndof < 2.04 below 200 GeV
      bool dup = false; for (const auto& m : out) dup |= m.innerTrack().key() == size_t(bt);
      if (dup) continue;  // already a muon of type 4
      out.push_back(muon2(t, reco::TrackRef(tracks, bt), c, dts, cscs)); l1i.push_back(-1); typ.push_back(2); ++nType2_;
    }
  }
  // V3: the type-2 muon. Track p4; matches are the standalone's segments, one per station marked as type 1 does
  reco::Muon muon2(const reco::Track& t, const reco::TrackRef& ref, const muhlt2::Cand& c, const edm::Handle<DTRecSegment4DCollection>& dts, const edm::Handle<CSCSegmentCollection>& cscs) {
    constexpr double m = 0.1056583755;
    reco::Muon mu(t.charge(), reco::Candidate::LorentzVector(t.px(), t.py(), t.pz(), std::sqrt(t.p() * t.p() + m * m)), t.vertex());
    mu.setInnerTrack(ref); mu.setBestTrack(reco::Muon::InnerTrack); mu.setTunePBestTrack(reco::Muon::InnerTrack); mu.setType(reco::Muon::TrackerMuon);
    std::vector<reco::MuonChamberMatch> cm;
    for (int n : c.segs) {
      const Seg& g = seg_[n];
      auto k = std::find_if(cm.begin(), cm.end(), [&](const auto& x) { return x.id.rawId() == g.id; });
      if (k == cm.end()) {
        reco::MuonChamberMatch x; x.id = DetId(g.id); x.x = g.x; x.y = g.y; x.xErr = std::sqrt(g.ex2); x.yErr = std::sqrt(g.ey2); x.edgeX = -1; x.edgeY = -1;  // FIXME: no track prediction stored for type 2, the segment itself
        x.dXdZ = g.dx; x.dYdZ = g.dy; x.dXdZErr = std::sqrt(g.edx2); x.dYdZErr = std::sqrt(g.edy2); x.nDigisInRange = 0; x.dPhidZ = 0;
        cm.push_back(x); k = cm.end() - 1;
      }
      reco::MuonSegmentMatch s; s.x = g.x; s.y = g.y; s.xErr = std::sqrt(g.ex2); s.yErr = std::sqrt(g.ey2); s.dXdZ = g.dx; s.dYdZ = g.dy; s.dXdZErr = std::sqrt(g.edx2); s.dYdZErr = std::sqrt(g.edy2);
      s.mask = 0; s.hasZed_ = g.my; s.hasPhi_ = true; s.t0 = 0;
      if (g.c->s < 4) s.dtSegmentRef = DTRecSegment4DRef(dts, g.key); else s.cscSegmentRef = CSCSegmentRef(cscs, g.key);
      k->segmentMatches.push_back(s);
    }
    std::set<std::pair<int, int>> done;
    for (auto& k : cm)
      if (!k.segmentMatches.empty() && done.insert({k.detector(), k.station()}).second)
        k.segmentMatches.front().mask = reco::MuonSegmentMatch::BestInStationByDR | reco::MuonSegmentMatch::BelongsToTrackByDR;
    mu.setMatches(cm);
    return mu;
  }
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
  bool oneMuonPerL1_ = false; long nSameL1_ = 0;  // V4
  bool l1Matched_ = false;  // V5
  bool type2_ = false; muhlt2::Tables t2_; std::vector<edm::EDGetTokenT<l1t::SAMuonCollection>> sa_; std::ofstream dump_; std::set<size_t> claimed_; long nType2_ = 0;  // V3
  long nEv_ = 0, nTrk_ = 0, nSeg_ = 0, nPair_ = 0, nFound_ = 0, nL1_ = 0;
};
DEFINE_FWK_MODULE(MuhltPromptMuons);
