# Study B, early finding on ZMM: release PF makes almost no PF muons. 22 Dec 2026 about 23:05 PT. NOT CHECKED.

## What was seen
- ZMM, 2 files, 163 events, fixed L1, the master's menu (demo-dev hltmenu-muhltA). PF in every event on both sides (muhltEveryEvent).
- Prompt generator muons with pT above 20 GeV and |eta| below 2.4, 197 of them.
  - Release muons in PF (side R): 7 are PF muons (3.6%). All 197 have a PF charged hadron within dR 0.01.
  - Our muons in PF (side M): 181 are PF muons (91.9%). 18 have a PF charged hadron.
- 10-20 GeV: R 0 of 29, M 26 of 29. 3-10 GeV: R 0 of 5, M 3 of 5.
- Tables: ext_studyB.py output for the 4 ZMM jobs. The final tables go with the full result.

## Not an artefact of my every-event path
- The master's own run (muhlt-ka-A-v1/B, HM_MUHLT=add, release PF on release muons, no muhlt path) has 2 PF muons above 10 GeV in 81 ZMM events.
- In my side R, the release L3 muons are there: 57 above 10 GeV in 40 events. PF makes 3 PF muons from them.

## Cause (config and data read, NOT CHECKED)
- The release L3 muons (hltPhase2L3Muons, MuonIdProducer hltPhase2L3MuonsNoID) take their inner tracks from hltPhase2L3MuonMerged, the muon-seeded tracking. Its inputCollectionLabels are hltPhase2L3MuonMerged, hltPhase2L3GlbMuon and hltL2MuonsFromL1TkMuon:UpdatedAtVtx.
- PF tracks come from hltGeneralTracks (hltPfTrack TkColList). The PF block links a muon to a PF track by track reference.
- Data: in side R, the release muons' inner tracks come from product (3, 818). Our muhltGlobalMuons point to a different product (3, 738 in side M), which is hltGeneralTracks, as our module reads it.
- Code (CMSSW_20_1_0_pre5):
  - RecoParticleFlow/PFProducer/plugins/importers/GeneralTracksImporter.cc, lines 144 and 165, call PFMuonAlgo::muAssocToTrack(trackRef, muons).
  - RecoParticleFlow/PFProducer/src/PFMuonAlgo.cc, lines 485-490, return the muon whose m.track() == trackref. This is an edm::Ref comparison, so it needs the same product and the same key.
- So a release muon never finds its PF track, and its track becomes a charged hadron.
- The PF muon test of earlier today (PFMuonAlgo isMuon on the muon objects, 83% for the release) did not include this link step.

## What it means, if it holds
- In the release Phase-2 HLT menu, PF muons are almost absent. PUPPI, jets, MET and taus see muons as charged hadrons.
- Our muons, built on hltGeneralTracks, become PF muons (92% on ZMM above 20 GeV).
- The jet, MET and tau comparison of study B measures this difference, not a fine difference in muon ID.

## To check
- A blind reader recomputes the PF muon counts from the tables.
- Check whether the release intends hltPhase2L3Muons inner tracks to be in hltGeneralTracks (a known issue, or a menu choice).
