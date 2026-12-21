// HGCAL isolation of muons in four depths, menu version 1 (20 Dec 2026). A. Yagil 12:44 PT, "add such a producer", after "is the iso task
// using 2 depths?" (the release MuonHLTHGCalLayerClusterIsolationProducer sums CE-E and CE-H and the filter cuts only on the total).
// Reads the muon candidates and the TOPCLUS clusters of the hgcal thread, one reco::PFClusterCollection per depth (their producer
// HGCalTowerPFClusterProducer, label hltTopclusPFClusters, instances EM1, EM2, HAD1, HAD2; raw energies, EM scale not checked). The depth
// meaning comes from the tower map of the job: hgcal package v1-b17cfb1a28b has HAD2 from CE-H layer 13, the menu uses layer 8
// (A. Yagil 20 Dec, "ok w depth of 8").
// For each muon and each depth: sum of cluster energy (or ET, useEt) with dR(cluster, muon) in [drVeto, drMax), clusters above minEnergy.
// The muon direction is the candidate's eta, phi at the vertex, as in the release producer (no propagation to the calorimeter).
// No cut here and no pileup correction: the cut and any correction are chosen later from data. All cone values are placeholders.
// Output, keyed by the candidates: edm::AssociationMap<OneToValue<RecoChargedCandidateCollection, float>> (the type the release calorimeter
// isolation producers write and HLTMuonGenericFilter reads), one per depth ("em1", "em2", "had1", "had2") and their sum (no instance name).
// Pileup subtraction (20 Dec 2026, A. Yagil "go into v1 but make it its own producer"): if 'rho' names a HgcalTowerRhoProducer module, also
// "<name>Sub" per depth and "sumSub": value - rhoScale x depth rho (band of abs(eta) of the muon) x pi (drMax^2 - drVeto^2). A muon
// outside the rho bands gets nothing subtracted. Raw values are kept as before.
#include <algorithm>
#include <cmath>
#include <string>
#include <vector>
#include "DataFormats/Common/interface/AssociationMap.h"
#include "DataFormats/Common/interface/OneToValue.h"
#include "DataFormats/Math/interface/deltaR.h"
#include "DataFormats/ParticleFlowReco/interface/PFCluster.h"
#include "DataFormats/ParticleFlowReco/interface/PFClusterFwd.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/Exception.h"
class MuhltHgcalDepthIso : public edm::global::EDProducer<> {
  typedef edm::AssociationMap<edm::OneToValue<reco::RecoChargedCandidateCollection, float>> Map;
public:
  explicit MuhltHgcalDepthIso(const edm::ParameterSet& p)
      : cand_(consumes(p.getParameter<edm::InputTag>("candidates"))), useEt_(p.getParameter<bool>("useEt")) {
    const auto rho = p.getParameter<std::string>("rho");
    useRho_ = !rho.empty();
    const auto tags = p.getParameter<std::vector<edm::InputTag>>("clusters");
    const auto vetos = p.getParameter<std::vector<double>>("drVeto");
    const auto maxs = p.getParameter<std::vector<double>>("drMax");
    const auto mins = p.getParameter<std::vector<double>>("minEnergy");
    names_ = p.getParameter<std::vector<std::string>>("names");
    if (tags.size() != names_.size() || vetos.size() != names_.size() || maxs.size() != names_.size() || mins.size() != names_.size())
      throw cms::Exception("MuhltHgcalDepthIso") << "clusters, names, drVeto, drMax, minEnergy must have the same length";
    for (size_t i = 0; i < tags.size(); ++i) {
      tok_.push_back(consumes<reco::PFClusterCollection>(tags[i])); veto2_.push_back(vetos[i] * vetos[i]); max2_.push_back(maxs[i] * maxs[i]); minE_.push_back(mins[i]);
      produces<Map>(names_[i]);
    }
    produces<Map>();
    if (useRho_) {
      const auto rn = p.getParameter<std::vector<std::string>>("rhoNames"); rhoScale_ = p.getParameter<std::vector<double>>("rhoScale");
      if (rn.size() != names_.size() || rhoScale_.size() != names_.size())
        throw cms::Exception("MuhltHgcalDepthIso") << "rhoNames, rhoScale must have the same length as names";
      for (size_t i = 0; i < rn.size(); ++i) { rhoTok_.push_back(consumes<std::vector<double>>(edm::InputTag(rho, rn[i]))); produces<Map>(names_[i] + "Sub"); }
      edgeTok_ = consumes<std::vector<double>>(edm::InputTag(rho, "etaEdges"));
      produces<Map>("sumSub");
    }
  }
  void produce(edm::StreamID, edm::Event& ev, const edm::EventSetup&) const override {
    const auto cands = ev.getHandle(cand_);
    std::vector<float> tot(cands->size(), 0.f), totSub(cands->size(), 0.f);
    std::vector<int> band(cands->size(), -1);
    std::vector<double> edges;
    if (useRho_) {
      edges = ev.get(edgeTok_);
      for (size_t i = 0; i < cands->size(); ++i) {
        const double a = std::abs((*cands)[i].eta());
        if (a >= edges.front() && a < edges.back()) band[i] = std::upper_bound(edges.begin(), edges.end(), a) - edges.begin() - 1;
      }
    }
    for (size_t d = 0; d < tok_.size(); ++d) {
      const auto& cl = ev.get(tok_[d]);
      std::vector<float> s(cands->size(), 0.f);
      for (size_t i = 0; i < cands->size(); ++i) {
        const auto& c = (*cands)[i];
        for (const auto& k : cl) {
          if (k.energy() <= minE_[d]) continue;
          const double r2 = reco::deltaR2(k.eta(), k.phi(), c.eta(), c.phi());
          if (r2 >= veto2_[d] && r2 < max2_[d]) s[i] += useEt_ ? k.energy() / std::cosh(k.eta()) : k.energy();
        }
        tot[i] += s[i];
      }
      put(ev, cands, s, names_[d]);
      if (useRho_) {
        const auto& r = ev.get(rhoTok_[d]);
        const double area = M_PI * (max2_[d] - veto2_[d]);
        std::vector<float> sub(s);
        for (size_t i = 0; i < cands->size(); ++i) {
          if (band[i] >= 0) sub[i] -= rhoScale_[d] * r[band[i]] * area;
          totSub[i] += sub[i];
        }
        put(ev, cands, sub, names_[d] + "Sub");
      }
    }
    put(ev, cands, tot, "");
    if (useRho_) put(ev, cands, totSub, "sumSub");
  }
private:
  static void put(edm::Event& ev, const edm::Handle<reco::RecoChargedCandidateCollection>& h, const std::vector<float>& v, const std::string& n) {
    auto m = std::make_unique<Map>(h);
    for (size_t i = 0; i < v.size(); ++i) m->insert(reco::RecoChargedCandidateRef(h, i), v[i]);
    ev.put(std::move(m), n);
  }
  edm::EDGetTokenT<reco::RecoChargedCandidateCollection> cand_;
  std::vector<edm::EDGetTokenT<reco::PFClusterCollection>> tok_;
  std::vector<std::string> names_;
  std::vector<double> veto2_, max2_, minE_;
  bool useEt_;
  bool useRho_;
  std::vector<double> rhoScale_;
  std::vector<edm::EDGetTokenT<std::vector<double>>> rhoTok_;
  edm::EDGetTokenT<std::vector<double>> edgeTok_;
};
DEFINE_FWK_MODULE(MuhltHgcalDepthIso);
