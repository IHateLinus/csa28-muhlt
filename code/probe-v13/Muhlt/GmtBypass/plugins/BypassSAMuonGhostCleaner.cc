// FIXME (muhlt probe-v9): copy of the CMSSW_20_1_0_pre5 release module L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTSAMuonGhostCleaner.cc using BypassSAMuonCleaner, whose OMTF stub requirement is a parameter (omtfMinStubs, release 2), to test the SA losses found in the sa-loss study (13 Dec 2026). Defaults reproduce the release. Taken from studies/sa-loss/2026-12-13-v2-bypass/plugins (v1 bypass). probe-v10: plus the optional inter-track-finder stub comparison by position (interStubDPhiMax, interStubDEtaMax, interStubDZMax; -1 = release) from studies/sa-loss/2026-12-13-v3-dedup/dedup.diff.
// -*- C++ -*-
// muhlt gmtbypass: copy of L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTSAMuonGhostCleaner.cc (CMSSW_20_1_0_pre5),
// using BypassSAMuonCleaner with parameter omtfMinStubs (2 = release).
#ifndef MUHLT_GMTBYPASS_SAMUONGHOSTCLEANER
#define MUHLT_GMTBYPASS_SAMUONGHOSTCLEANER

// system include files
#include <memory>
#include <sstream>

// user include files
#include "FWCore/Framework/interface/Frameworkfwd.h"
#include "FWCore/Framework/interface/stream/EDProducer.h"
#include "FWCore/Framework/interface/Event.h"
#include "FWCore/Framework/interface/MakerMacros.h"
#include "FWCore/ParameterSet/interface/ParameterSet.h"
#include "FWCore/Utilities/interface/StreamID.h"
#include "DataFormats/L1Trigger/interface/Muon.h"
#include "DataFormats/L1TMuonPhase2/interface/SAMuon.h"
#include "BypassSAMuonCleaner.h"
//
// class declaration
//
using namespace Phase2L1GMT;
using namespace l1t;

class MuhltBypassSAMuonGhostCleaner : public edm::stream::EDProducer<> {
public:
  explicit MuhltBypassSAMuonGhostCleaner(const edm::ParameterSet&);
  ~MuhltBypassSAMuonGhostCleaner() override = default;

private:
  void produce(edm::Event&, const edm::EventSetup&) override;

  std::vector<l1t::SAMuon> prodMuons(std::vector<l1t::SAMuon>& muons);

  // ----------member data ---------------------------
  edm::EDGetTokenT<std::vector<l1t::SAMuon> > barrelTokenPrompt_;
  edm::EDGetTokenT<std::vector<l1t::SAMuon> > barrelTokenDisp_;
  edm::EDGetTokenT<std::vector<l1t::SAMuon> > fwdTokenPrompt_;
  edm::EDGetTokenT<std::vector<l1t::SAMuon> > fwdTokenDisp_;

  BypassSAMuonCleaner ghostCleaner;
};
//
// constants, enums and typedefs
//

//
// static data member definitions
//

//
// constructors and destructor
//
MuhltBypassSAMuonGhostCleaner::MuhltBypassSAMuonGhostCleaner(const edm::ParameterSet& iConfig)
    : barrelTokenPrompt_(consumes<std::vector<l1t::SAMuon> >(iConfig.getParameter<edm::InputTag>("barrelPrompt"))),
      barrelTokenDisp_(consumes<std::vector<l1t::SAMuon> >(iConfig.getParameter<edm::InputTag>("barrelDisp"))),
      fwdTokenPrompt_(consumes<std::vector<l1t::SAMuon> >(iConfig.getParameter<edm::InputTag>("forwardPrompt"))),
      fwdTokenDisp_(consumes<std::vector<l1t::SAMuon> >(iConfig.getParameter<edm::InputTag>("forwardDisp"))) {
  ghostCleaner.omtfMinStubs_ = iConfig.getParameter<unsigned int>("omtfMinStubs");  // release behaviour: 2
  // muhlt gmt-dedup: optional, absent = -1 = release behaviour (exact stub equality), so existing configs are unchanged.
  if (iConfig.existsAs<double>("interStubDPhiMax"))
    ghostCleaner.interStubDPhiMax_ = iConfig.getParameter<double>("interStubDPhiMax");
  if (iConfig.existsAs<double>("interStubDEtaMax"))
    ghostCleaner.interStubDEtaMax_ = iConfig.getParameter<double>("interStubDEtaMax");
  if (iConfig.existsAs<double>("interStubDZMax"))
    ghostCleaner.interStubDZMax_ = iConfig.getParameter<double>("interStubDZMax");
  produces<std::vector<l1t::SAMuon> >("prompt");
  produces<std::vector<l1t::SAMuon> >("displaced");
}

// ===  FUNCTION  ============================================================
//         Name:  MuhltBypassSAMuonGhostCleaner::prodMuons
//  Description:
// ===========================================================================
std::vector<l1t::SAMuon> MuhltBypassSAMuonGhostCleaner::prodMuons(std::vector<l1t::SAMuon>& muons) {
  std::vector<l1t::SAMuon> cleanedMuons = ghostCleaner.cleanTFMuons(muons);
  //here switch to the offical word required by the GT
  std::vector<l1t::SAMuon> finalMuons;
  for (const auto& mu : cleanedMuons) {
    l1t::SAMuon m = mu;
    if (m.tfType() == l1t::tftype::bmtf)
      m.setHwQual(m.hwQual() >> 4);
    int bstart = 0;
    wordtype word(0);
    bstart = wordconcat<wordtype>(word, bstart, m.hwPt() > 0, 1);
    bstart = wordconcat<wordtype>(word, bstart, m.hwPt(), BITSGTPT);
    bstart = wordconcat<wordtype>(word, bstart, m.hwPhi(), BITSGTPHI);
    bstart = wordconcat<wordtype>(word, bstart, m.hwEta(), BITSGTETA);
    bstart = wordconcat<wordtype>(word, bstart, m.hwZ0(), BITSSAZ0);
    bstart = wordconcat<wordtype>(word, bstart, m.hwD0(), BITSSAD0);
    bstart = wordconcat<wordtype>(word, bstart, m.hwCharge(), 1);
    wordconcat<wordtype>(word, bstart, m.hwQual(), BITSSAQUAL);
    m.setWord(word);
    finalMuons.push_back(m);
  }
  return finalMuons;
}  // -----  end of function MuhltBypassSAMuonGhostCleaner::prodMuons  -----

// ------------ method called to produce the data  ------------
void MuhltBypassSAMuonGhostCleaner::produce(edm::Event& iEvent, const edm::EventSetup& iSetup) {
  using namespace edm;

  edm::Handle<std::vector<l1t::SAMuon> > barrelPrompt;
  iEvent.getByToken(barrelTokenPrompt_, barrelPrompt);

  edm::Handle<std::vector<l1t::SAMuon> > barrelDisp;
  iEvent.getByToken(barrelTokenDisp_, barrelDisp);

  edm::Handle<std::vector<l1t::SAMuon> > forwardPrompt;
  iEvent.getByToken(fwdTokenPrompt_, forwardPrompt);

  edm::Handle<std::vector<l1t::SAMuon> > forwardDisp;
  iEvent.getByToken(fwdTokenDisp_, forwardDisp);

  // Prompt muons
  std::vector<l1t::SAMuon> muons = *barrelPrompt.product();
  muons.insert(muons.end(), forwardPrompt->begin(), forwardPrompt->end());
  std::vector<l1t::SAMuon> finalPrompt = prodMuons(muons);

  // Displace muons
  muons.clear();
  muons = *barrelDisp.product();
  muons.insert(muons.end(), forwardDisp->begin(), forwardDisp->end());
  std::vector<l1t::SAMuon> finalDisp = prodMuons(muons);

  std::unique_ptr<std::vector<l1t::SAMuon> > prompt_ptr = std::make_unique<std::vector<l1t::SAMuon> >(finalPrompt);
  std::unique_ptr<std::vector<l1t::SAMuon> > disp_ptr = std::make_unique<std::vector<l1t::SAMuon> >(finalDisp);
  iEvent.put(std::move(prompt_ptr), "prompt");
  iEvent.put(std::move(disp_ptr), "displaced");
}

DEFINE_FWK_MODULE(MuhltBypassSAMuonGhostCleaner);

#endif
