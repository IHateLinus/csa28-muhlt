// Light track-to-segment matching (15 Dec 2026). Every global track above ptMin against every DT and CSC segment.
// Same formula and tables as studies/io-match/2026-12-15-light-match/code/light_match.py, read from one text file (export_tables.py).
// No propagator, no magnetic field. Output: per track the bit mask of the stations that pass (bit 0-3 MB1-4, 4-7 ME1-4).
#include <array>
#include <atomic>
#include <cmath>
#include <fstream>
#include <limits>
#include <unordered_map>
#include <vector>
#include "DataFormats/CSCRecHit/interface/CSCSegmentCollection.h"
#include "DataFormats/DTRecHit/interface/DTRecSegment4DCollection.h"
#include "DataFormats/MuonDetId/interface/CSCDetId.h"
#include "DataFormats/MuonDetId/interface/DTChamberId.h"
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
  struct Seg { const Chamber* c; float x, y, ex2, ey2; bool my; };
  struct Cell { float a[3], b[3], s[4]; bool ok; };
}
class MuhltLightMatch : public edm::stream::EDProducer<> {
public:
  explicit MuhltLightMatch(const edm::ParameterSet& p)
      : trk_(consumes(p.getParameter<edm::InputTag>("tracks"))), dt_(consumes(p.getParameter<edm::InputTag>("dtSegments"))),
        csc_(consumes(p.getParameter<edm::InputTag>("cscSegments"))), ptMin_(p.getParameter<double>("ptMin")) {
    produces<std::vector<int>>();
    const auto name = p.getParameter<std::string>("tables");
    std::ifstream f(name);
    int nc = 0;
    if (!(f >> nc)) throw cms::Exception("MuhltLightMatch") << "cannot read " << name;
    for (int i = 0; i < nc; ++i) {
      uint32_t id; Chamber c; f >> id >> c.s >> c.t;
      for (float& v : c.p) f >> v;
      for (auto& q : c.r) for (float& v : q) f >> v;
      f >> c.hb >> c.ht >> c.hl; ch_[id] = c;
    }
    for (auto& q : cell_) for (auto& c : q) { int ok; f >> ok; c.ok = ok; for (float& v : c.a) f >> v; for (float& v : c.b) f >> v; for (float& v : c.s) f >> v; }
    for (auto& a : cut_) for (auto& b : a) for (auto& c : b) for (float& v : c) f >> v;
    if (!f) throw cms::Exception("MuhltLightMatch") << "table file too short " << name;
  }
  void produce(edm::Event& ev, const edm::EventSetup&) override {
    const auto& tracks = ev.get(trk_);
    auto out = std::make_unique<std::vector<int>>(tracks.size(), 0);
    seg_.clear();
    for (const auto& s : ev.get(dt_)) {
      if (!s.hasPhi()) continue;
      const auto e = s.localPositionError(); add(s.chamberId().rawId(), s.localPosition().x(), s.localPosition().y(), e.xx(), e.yy(), s.hasZed()); }
    for (const auto& s : ev.get(csc_)) { const auto e = s.localPositionError(); add(s.cscDetId().chamberId().rawId(), s.localPosition().x(), s.localPosition().y(), e.xx(), e.yy(), true); }
    ++nEv_;
    for (size_t i = 0; i < tracks.size(); ++i) {
      const auto& t = tracks[i]; const float pt = t.pt();
      if (pt <= ptMin_) continue;
      ++nTrk_;
      const float eta = t.eta(), ae = std::abs(eta), u = 1.f / pt, q = t.charge(), phi = t.phi(), dz = t.dz(), sh = std::sinh(eta);
      const int b = std::min(int(ae / 0.05f), NE - 1), cb = pt < 4 ? 0 : pt < 5 ? 1 : pt < 10 ? 2 : pt < 200 ? 3 : 4, cr = ae < .83f ? 0 : ae < 1.24f ? 1 : 2;
      // direction and errors of this track at each of the 9 planes, once
      float d[NT][3], sx[NT], sy[NT];
      for (int k = 0; k < NT; ++k) {
        const Cell& c = cell_[k][b]; if (!c.ok) continue;
        const float ph = phi + q * u * (c.a[0] + u * (c.a[1] + u * c.a[2]));
        d[k][0] = std::cos(ph); d[k][1] = std::sin(ph); d[k][2] = sh * (1.f + c.b[0] + u * u * (c.b[1] + u * c.b[2]));
        sx[k] = c.s[0] + c.s[1] * u * u; sy[k] = c.s[2] + c.s[3] * u * u;
      }
      int mask = 0;
      for (const Seg& s : seg_) {
        const Chamber& c = *s.c; if (!cell_[c.t][b].ok) continue;
        ++nPair_;
        const float* v = d[c.t]; const float w2 = c.p[2] - dz;
        const float l = (c.r[2][0] * c.p[0] + c.r[2][1] * c.p[1] + c.r[2][2] * w2) / (c.r[2][0] * v[0] + c.r[2][1] * v[1] + c.r[2][2] * v[2]);
        if (!(l > 0)) continue;
        const float g0 = v[0] * l - c.p[0], g1 = v[1] * l - c.p[1], g2 = v[2] * l - w2;
        const float x = c.r[0][0] * g0 + c.r[0][1] * g1 + c.r[0][2] * g2, dx = s.x - x;
        if (std::abs(dx) >= MAXDX) continue;
        const float y = c.r[1][0] * g0 + c.r[1][1] * g1 + c.r[1][2] * g2;
        const float hw = c.hb + (c.ht - c.hb) * std::clamp((y + c.hl) / (2 * c.hl), 0.f, 1.f);
        if (std::abs(y) >= c.hl + EDGE || std::abs(x) >= hw + EDGE) continue;
        const auto& ct = cut_[cb][cr][c.s]; const float dy = s.y - y;
        if (dx * dx >= ct[0] * ct[0] * (sx[c.t] + s.ex2)) continue;
        if (s.my && dy * dy >= ct[1] * ct[1] * (sy[c.t] + s.ey2)) continue;
        mask |= 1 << c.s;
      }
      (*out)[i] = mask; nFound_ += __builtin_popcount(mask) >= 2;
    }
    nSeg_ += seg_.size();
    ev.put(std::move(out));
  }
  void endStream() override { edm::LogPrint("MuhltLightMatch") << "LIGHTMATCH events " << nEv_ << " tracks " << nTrk_ << " segments " << nSeg_ << " pairs " << nPair_ << " found " << nFound_; }
private:
  void add(uint32_t id, float x, float y, float ex2, float ey2, bool my) {
    auto f = ch_.find(id);
    if (f == ch_.end()) { edm::LogWarning("MuhltLightMatch") << "FIXME chamber not in table, segment skipped, id " << id; return; }
    seg_.push_back({&f->second, x, y, ex2, ey2, my});
  }
  edm::EDGetTokenT<reco::TrackCollection> trk_; edm::EDGetTokenT<DTRecSegment4DCollection> dt_; edm::EDGetTokenT<CSCSegmentCollection> csc_;
  double ptMin_; std::unordered_map<uint32_t, Chamber> ch_; Cell cell_[NT][NE]; float cut_[5][3][8][2]; std::vector<Seg> seg_;
  long nEv_ = 0, nTrk_ = 0, nSeg_ = 0, nPair_ = 0, nFound_ = 0;
};
DEFINE_FWK_MODULE(MuhltLightMatch);
