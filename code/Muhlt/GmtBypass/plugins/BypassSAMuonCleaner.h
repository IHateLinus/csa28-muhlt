// FIXME (muhlt probe-v9): copy of the CMSSW_20_1_0_pre5 release L1Trigger/Phase2L1GMT SAMuonCleaner with the OMTF stub requirement made a parameter (omtfMinStubs, release 2), to test the SA losses found in the sa-loss study (13 Dec 2026). Defaults reproduce the release. Taken from studies/sa-loss/2026-12-13-v2-bypass/plugins (v1 bypass).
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
