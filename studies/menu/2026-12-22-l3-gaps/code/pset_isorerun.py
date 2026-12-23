"""MD-9 (the master, 22 Dec 23:31 PT): rerun of the 20 IsoMu24 events passed with our muons and failed with the release muons in study B
(out/isomu24_excess_5744401.md), side R only (release muons), with the release isolation inputs and maps kept.
Same as pset_studyB.py (side R environment: MENU=switch HM_FIXL1=1), plus:
- source.eventsToProcess from the environment ISO_EVENTS, a comma separated list of run:lumi:event;
- keep the release ECAL, HCAL, HGCAL and track isolation maps of IsoMu24, the release L3 candidates, the ECAL and HCAL PF clusters
  and the regional isolation tracks.
usage: ISO_EVENTS=1:7:287737,... cmsRun pset_isorerun.py threads=1 maxEvents=-1 inputFiles=<file> outputFile=<out.root>"""
import os, sys
exec(open('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/pset_studyB.py').read())
process.source.eventsToProcess = cms.untracked.VEventRange(*os.environ['ISO_EVENTS'].split(','))
for k in ("keep *_hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000_*_*", "keep *_hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000_*_*",
          "keep *_hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00_*_*",
          "keep *_hltPhase2L3MuonsTrkIsoRegionalNewdR0p3dRVeto0p005dz0p25dr0p20ChisqInfPtMin0p0Cut0p07_*_*",
          "keep *_hltPhase2L3MuonCandidates_*_*", "keep *_hltParticleFlowClusterECAL*_*_*", "keep *_hltParticleFlowClusterHCAL_*_*",
          "keep *_hltPhase2L3MuonGeneralTracks_*_*", "keep *_hltPhase2L3MuonMerged_*_*", "keep *_TriggerResults_*_*"):
    process.cmpOut.outputCommands.append(k)
print('isorerun events', os.environ['ISO_EVENTS'])
