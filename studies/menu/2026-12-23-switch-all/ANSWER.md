# Which modules still read today's L3 muons (hltPhase2L3Muons and its chain), 23 Dec 2026

Question (relayed by the HLT menu session, his 11:18 PT "switch all muon paths to ours"): list the paths, modules and input tags that still read hltPhase2L3Muons or collections made from it, and what each should read.

Config read: ~/csa28/hltmenu/muint-2026-12-23/cfg_muint_t2off.py (the integration test dump of 11:12 PT, S7 with the muhlt switches). The scan reads InputTags in the dumped config only (code/readers.py, readers2.py, paths.py, seqs.py, seq_readers.py, dead.py; outputs in out/). Not checked by a run.

## 1. Muon path filters: nothing left to switch [M]
All 6 muon paths already run only muhlt filters on muhltL3Muons:
- HLT_IsoMu24_FromL1TkMuon: muhltL3fL1TkSingleMu22L3Filtered24Q, muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25
- HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1: muhltL3fL1TkSingleMu18Filtered20, muhltL3crIsoL1TkSingleMu18f20TrkIso0p25
- HLT_Mu50_FromL1TkMuon: muhltL3fL1TkSingleMu22L3Filtered50Q
- HLT_Mu37_Mu27_FromL1TkMuon: muhltL3fL1DoubleMu155fPreFiltered27, muhltL3fL1DoubleMu155fFiltered37
- HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon: muhltL3fL1DoubleMu155fPreFiltered8, ...Filtered17, muhltDiMuon178RelTrkIsoFiltered0p4, ...DzFiltered0p2
- HLT_TriMu_10_5_5_DZ_FromL1TkMuon: muhltL3fL1TkTripleMu533PreFiltered555, ...L3Filtered1055, ...L31055DZFiltered0p2
The 20 release filters that read hltPhase2L3Muons / hltPhase2L3MuonCandidates (hltL3f*, hltL3crIso*, hltDiMuon178*) are defined but on no path.

## 2. PF and the other consumers: already ours [M]
hltParticleFlowBlock, hltParticleFlowTmpBarrel, hltPfTICL, hltPfTrack, hltTopclusCharged, hltTopclusSubtractTracks (and hltTiclCandidate, off path) read muhltGlobalMuons.

## 3. hltPhase2L3MuonPixelTracksAndHighPtTripletTrackingRegions [M]
Reads RegionPSet.input = hltPhase2L3MuonCandidates. It runs on no path. Its only use is the muon-seeded tracks hltPhase2L3MuonGeneralTracks, which feed only the release IsoMu track isolation producers, also on no path. Nothing to switch. If kept defined, input would be muhltL3Muons.

## 4. What still runs: today's L3 chain, read by nobody [M]
HLTMuonsSequence (47 modules) sits in 12 non-muon paths (jets, b-tag, HT, MET, taus, Ele30+tau, IsoMu20+tau) and in muhltEveryEvent, ahead of PF.
8 of its modules are needed: hltCsc2DRecHits, hltCscSegments, hltDt1DRecHits, hltDt4DSegments, hltGemRecHits, hltGemSegments, muhltGlobalMuons, muhltL3Muons.
39 are read by no module on any path (dead.py): hltRpcRecHits, hltL2MuonSeedsFromL1TkMuon, hltL2MuonsFromL1TkMuon, the 7 hltPhase2L3FromL1TkMuonPixel* modules, the 5 hltIter0Phase2L3FromL1TkMuon*, the 12 hltIter2Phase2L3FromL1TkMuon*, the 5 hltPhase2L3OI*, hltPhase2L3MuonFilter, hltPhase2L3MuonMerged, hltPhase2L3GlbMuon, hltPhase2L3MuonsNoID, hltPhase2L3Muons, hltPhase2L3MuonCandidates (full list in out/dead_t2off.txt).
[P] Remove these 39 from HLTMuonsSequence so the menu has one muon collection. By construction no path result changes; it saves their CPU. Check: one short run with and without, all path decisions and PF products identical.
Caveat: a module reading a product through a C++ default or a string parameter is not seen by a config scan. The check run covers that.

## 5. Ours, off path
muhltHgcalDepthIso reads hltPhase2L3MuonCandidates. It is on no path (muhltHgcalIso, its on-path twin, reads muhltL3Muons). It should read muhltL3Muons or be dropped.

## Side note (not a muon-path issue)
muhltGlobalMuons' associator blocks carry offline labels rpcRecHits, gemRecHits, me0RecHits for hit collections. These come from the release TrackAssociatorParameterBlock and are unused with segment matching. Noted for the upstream report.
