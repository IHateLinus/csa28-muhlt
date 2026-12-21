// Pileup density (rho) in the HGCAL from towers of summed depths, menu version 1 (20 Dec 2026).
// A. Yagil 20 Dec 2026: "maybe rho??", "rho calc may be more general than the muhlt task, so may be placed as its own producer",
// "or add ecal+hcal in towers?", "the 2nd is better I suspect", "go into v1 but make it its own producer".
// General: any set of reco::PFClusterCollection (for the menu, the TOPCLUS depths EM1, EM2, HAD1, HAD2 of the hgcal thread). Not muon code.
// Method (prototype and check: csa28-muhlt studies/iso/2026-12-20-hgcal-depth-iso/code/rho_proto.py, rho_check.py):
//   tiles: abs(eta) bands given by etaEdges, nPhi equal phi tiles, both endcaps; a cluster goes to the tile of its eta, phi.
//   tower ET of a tile = sum of cluster ET (energy / cosh(eta)) over all input collections (all depths together).
//   tiles whose centre is within excludeDR of any candidate in 'exclude' are left out (the trigger objects themselves).
//   tower rho of a band = median over the kept tiles of both endcaps of (tower ET / tile area), GeV per unit eta-phi area.
//   The median over all-depth towers is used because single depths leave most tiles empty (EM front: 29-73% occupied).
//   depth rho of a band = tower rho x share of that depth in that band (shares are configuration, measured from data).
// Products (std::vector<double>, one value per band): "tower", one per name (depth rho), and "etaEdges" (the band edges used).
// 'exclude' takes reco::RecoChargedCandidateCollection (FIXME: a View<Candidate> was ambiguous with muhltL3Muons, which also writes a
// MuonCollection under the same label; other object types, e.g. electrons, need their own entry when wanted).
// A band with no kept tile gets rho 0 and a warning (FIXME: no fallback estimate).
#include <algorithm>
#include <cmath>
#include <string>
#include <vector>
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/ParticleFlowReco/interface/PFCluster.h"
#include "DataFormats/ParticleFlowReco/interface/PFClusterFwd.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
class HgcalTowerRhoProducer : public edm::global::EDProducer<> {
public:
  explicit HgcalTowerRhoProducer(const edm::ParameterSet& p)
      : edges_(p.getParameter<std::vector<double>>("etaEdges")), nPhi_(p.getParameter<unsigned>("nPhi")),
        names_(p.getParameter<std::vector<std::string>>("names")), shares_(p.getParameter<std::vector<double>>("shares")),
        exDR2_(std::pow(p.getParameter<double>("excludeDR"), 2)) {
    for (const auto& t : p.getParameter<std::vector<edm::InputTag>>("clusters")) tok_.push_back(consumes<reco::PFClusterCollection>(t));
    for (const auto& t : p.getParameter<std::vector<edm::InputTag>>("exclude")) ex_.push_back(consumes<reco::RecoChargedCandidateCollection>(t));
    if (edges_.size() < 2 || !std::is_sorted(edges_.begin(), edges_.end()) || nPhi_ == 0)
      throw cms::Exception("HgcalTowerRhoProducer") << "etaEdges must be increasing with at least 2 values, nPhi > 0";
    nb_ = edges_.size() - 1;
    if (shares_.size() != nb_ * names_.size())
      throw cms::Exception("HgcalTowerRhoProducer") << "shares must have (number of bands) x (number of names) values, band-major";
    produces<std::vector<double>>("tower"); produces<std::vector<double>>("etaEdges");
    for (const auto& n : names_) produces<std::vector<double>>(n);
  }
  void produce(edm::StreamID, edm::Event& ev, const edm::EventSetup&) const override {
    const double dphi = 2 * M_PI / nPhi_;
    std::vector<double> t(2 * nb_ * nPhi_, 0.);   // [side][band][phi]
    for (const auto& tk : tok_)
      for (const auto& k : ev.get(tk)) {
        const double a = std::abs(k.eta());
        if (a < edges_.front() || a >= edges_.back()) continue;
        const unsigned b = std::upper_bound(edges_.begin(), edges_.end(), a) - edges_.begin() - 1;
        const unsigned ip = std::min(unsigned((k.phi() + M_PI) / dphi), nPhi_ - 1);
        t[((k.eta() > 0 ? 0 : 1) * nb_ + b) * nPhi_ + ip] += k.energy() / std::cosh(k.eta());
      }
    std::vector<std::pair<double, double>> exc;
    for (const auto& tk : ex_)
      for (const auto& c : ev.get(tk)) exc.emplace_back(c.eta(), c.phi());
    auto tower = std::make_unique<std::vector<double>>(nb_, 0.);
    for (unsigned b = 0; b < nb_; ++b) {
      const double area = (edges_[b + 1] - edges_[b]) * dphi;
      std::vector<double> v;
      for (unsigned s = 0; s < 2; ++s)
        for (unsigned ip = 0; ip < nPhi_; ++ip) {
          const double ce = (s == 0 ? 1. : -1.) * 0.5 * (edges_[b] + edges_[b + 1]), cp = -M_PI + (ip + 0.5) * dphi;
          bool keep = true;
          for (const auto& [e, ph] : exc)
            if (reco::deltaR2(ce, cp, e, ph) <= exDR2_) { keep = false; break; }
          if (keep) v.push_back(t[(s * nb_ + b) * nPhi_ + ip] / area);
        }
      if (v.empty()) { edm::LogWarning("HgcalTowerRhoProducer") << "band " << b << " has no kept tile, rho set to 0"; continue; }
      std::sort(v.begin(), v.end());
      const size_t n = v.size();
      (*tower)[b] = n % 2 ? v[n / 2] : 0.5 * (v[n / 2 - 1] + v[n / 2]);
    }
    for (size_t d = 0; d < names_.size(); ++d) {
      auto r = std::make_unique<std::vector<double>>(nb_);
      for (unsigned b = 0; b < nb_; ++b) (*r)[b] = (*tower)[b] * shares_[b * names_.size() + d];
      ev.put(std::move(r), names_[d]);
    }
    ev.put(std::move(tower), "tower");
    ev.put(std::make_unique<std::vector<double>>(edges_), "etaEdges");
  }
private:
  std::vector<double> edges_; unsigned nPhi_, nb_;
  std::vector<std::string> names_; std::vector<double> shares_; double exDR2_;
  std::vector<edm::EDGetTokenT<reco::PFClusterCollection>> tok_;
  std::vector<edm::EDGetTokenT<reco::RecoChargedCandidateCollection>> ex_;
};
DEFINE_FWK_MODULE(HgcalTowerRhoProducer);
