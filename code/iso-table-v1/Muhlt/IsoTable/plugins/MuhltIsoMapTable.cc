// Release HLT muon isolation values as columns of a flat table. A. Yagil 19 Dec 2026, "measure cal iso" (with release numbers,
// 15 Dec "compare always w release #s"). Reads the release muon candidates (hltPhase2L3MuonCandidates) and the isolation maps the
// release isolation producers make for them (AssociationMap OneToValue<RecoChargedCandidateCollection, float>), and writes one
// float column per map, in the order of the candidates, as an extension of the table named by 'name'. A candidate missing from
// a map gets -1, counted in the log (FIXME if it ever happens: the release producers fill every candidate).
#include "FWCore/Framework/interface/global/EDProducer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/MessageLogger/interface/MessageLogger.h"
#include "DataFormats/Common/interface/AssociationMap.h"
#include "DataFormats/Common/interface/OneToValue.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidate.h"
#include "DataFormats/RecoCandidate/interface/RecoChargedCandidateFwd.h"
#include "DataFormats/NanoAOD/interface/FlatTable.h"

class MuhltIsoMapTable : public edm::global::EDProducer<> {
public:
  typedef edm::AssociationMap<edm::OneToValue<std::vector<reco::RecoChargedCandidate>, float>> IsoMap;
  explicit MuhltIsoMapTable(const edm::ParameterSet& ps)
      : name_(ps.getParameter<std::string>("name")),
        candToken_(consumes<reco::RecoChargedCandidateCollection>(ps.getParameter<edm::InputTag>("src"))),
        columns_(ps.getParameter<std::vector<std::string>>("columns")) {
    for (const auto& t : ps.getParameter<std::vector<edm::InputTag>>("maps"))
      mapTokens_.push_back(consumes<IsoMap>(t));
    if (mapTokens_.size() != columns_.size())
      throw cms::Exception("Configuration") << "MuhltIsoMapTable: maps and columns differ in length";
    produces<nanoaod::FlatTable>();
  }
  void produce(edm::StreamID, edm::Event& ev, const edm::EventSetup&) const override {
    auto cands = ev.getHandle(candToken_);
    auto tab = std::make_unique<nanoaod::FlatTable>(cands->size(), name_, false, true);
    for (size_t m = 0; m < mapTokens_.size(); ++m) {
      const IsoMap& map = ev.get(mapTokens_[m]);
      std::vector<float> v(cands->size(), -1.f);
      unsigned nMissing = 0;
      for (size_t i = 0; i < cands->size(); ++i) {
        reco::RecoChargedCandidateRef r(cands, i);
        auto it = map.find(r);
        if (it != map.end())
          v[i] = it->val;
        else
          ++nMissing;
      }
      if (nMissing)
        edm::LogWarning("MuhltIsoMapTable") << "FIXME " << nMissing << " candidates without a value in " << columns_[m];
      tab->addColumn<float>(columns_[m], v, "release HLT isolation");
    }
    ev.put(std::move(tab));
  }

private:
  const std::string name_;
  const edm::EDGetTokenT<reco::RecoChargedCandidateCollection> candToken_;
  const std::vector<std::string> columns_;
  std::vector<edm::EDGetTokenT<IsoMap>> mapTokens_;
};
DEFINE_FWK_MODULE(MuhltIsoMapTable);
