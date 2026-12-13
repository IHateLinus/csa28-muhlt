// FIXME (muhlt probe-v9): copy of the CMSSW_20_1_0_pre5 release L1Trigger/Phase2L1GMT SAMuonCleaner with the OMTF stub requirement made a parameter (omtfMinStubs, release 2), to test the SA losses found in the sa-loss study (13 Dec 2026). Defaults reproduce the release. Taken from studies/sa-loss/2026-12-13-v2-bypass/plugins (v1 bypass). probe-v10: plus the optional inter-track-finder stub comparison by position (interStubDPhiMax, interStubDEtaMax, interStubDZMax; -1 = release) from studies/sa-loss/2026-12-13-v3-dedup/dedup.diff.
#ifndef Muhlt_GmtBypass_BypassSAMuonCleaner_h
#define Muhlt_GmtBypass_BypassSAMuonCleaner_h

#include "DataFormats/L1TMuonPhase2/interface/SAMuon.h"

// muhlt gmtbypass: copy of L1Trigger/Phase2L1GMT SAMuonCleaner (CMSSW_20_1_0_pre5). omtfMinStubs_ (default 2 = release)
// is the stub count an OMTF candidate needs to survive (release: > 1 stub, and sort() drops candidates with 0 stubs).
class BypassSAMuonCleaner {
public:
  BypassSAMuonCleaner() = default;
  ~BypassSAMuonCleaner() = default;
  unsigned int omtfMinStubs_ = 2;
  // muhlt gmt-dedup (13 Dec 2026): stub comparison in the inter-track-finder cleaning (interTFClean only).
  // interStubDPhiMax_ < 0 (default): stubs are the same only if MuonStub::operator== says so (release behaviour).
  // interStubDPhiMax_ >= 0: two stubs are also the same if they are in the same chamber (type, etaRegion, phiRegion,
  //   depthRegion, bxNum equal) and |dphi(offline_coord1)| <= interStubDPhiMax_ (rad), and, if the cut is >= 0,
  //   |d offline_eta1| <= interStubDEtaMax_ for endcap stubs (eta) or <= interStubDZMax_ for barrel stubs (z in cm).
  double interStubDPhiMax_ = -1.;
  double interStubDEtaMax_ = -1.;
  double interStubDZMax_ = -1.;
  bool sameStubInter(const l1t::MuonStub& a, const l1t::MuonStub& b) const;

  std::vector<l1t::SAMuon> cleanTFMuons(const std::vector<l1t::SAMuon>& muons);

private:
  std::vector<l1t::SAMuon> cleanTF(const std::vector<l1t::SAMuon>& tfMuons, unsigned int minStubs = 2);
  void overlapCleanTrack(l1t::SAMuon& source, const l1t::SAMuon& other, bool eq);
  void overlapCleanTrackInter(l1t::SAMuon& source, const l1t::SAMuon& other);
  std::vector<l1t::SAMuon> interTFClean(const std::vector<l1t::SAMuon>& bmtf,
                                        const std::vector<l1t::SAMuon>& omtf,
                                        const std::vector<l1t::SAMuon>& emtf);
  void swap(std::vector<l1t::SAMuon>&, int i, int j);
  void sort(std::vector<l1t::SAMuon>& in, bool keepNoStubOMTF = false);
};

#endif
