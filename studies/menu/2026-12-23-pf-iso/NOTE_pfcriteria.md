# PF muon criteria on HLT muons, and answers on the blind check of the PF isolation test (23 Dec 2026, about 08:00 PT)

NOT CHECKED. Code reading of CMSSW_20_1_0_pre5 and MuhltGlobalFit V6, plus counts from saved files (no new jobs).
Asked by the master session for his words of 07:54-07:55 PT, "these criteria are crazy. we must make a note, fix and/or report them." and "we can look also at the track failures".

## 1. Does our muon carry what the release muon carries for these criteria?

The main finding is the same for both. In the barrel, TM2DCompatibilityTight can never pass for an HLT muon, ours or the release's.
- MuonSelectors.cc 374-380. TM2DCompatibility = 0.8 x caloCompatibility + 1.2 x segmentCompatibility, cut at 1.0 for Tight.
- In the endcap of a Phase-2 muon (isPhase2Muon and |eta| >= 1.52) it uses 2 x segmentCompatibility alone.
- The calo compatibility is never filled at HLT.
  - The release HLT muon producer has fillCaloCompatibility = False (hltPhase2L3MuonsNoID_cfi.py 240).
  - MuhltGlobalFit does not set it either.
  - The default is -9999 (Muon.cc 15), so in the barrel the sum is about -8000.
- [M] The release HLT muons of study B (hltPhase2L3Muons, side R, all samples) have caloCompatibility < 0 for all 799 muons, 370 barrel and 429 endcap.
- [M] Our muons with the isolation on (isotest outputs, PF reader flow rows) give these counts.

| region | muons | TM2DCompatibilityTight passes | nMatches > 2 | GlobalTight fails with TM2D or nMatches first | TrackerTight fails with TM2D first |
|---|---|---|---|---|---|
| barrel, abs(eta) < 1.52 | 834 | 0 | 628 | 174 | 727 |
| endcap, abs(eta) >= 1.52 | 390 | 336 | 331 | 45 | 18 |

What follows.
- TrackerTight cannot pass in the barrel (PFMuonAlgo.cc 185-190 needs TM2DCompatibilityTight). That is 727 of the 745 TrackerTight failures counted by the master.
- In the barrel, GlobalTight needs nMatches > 2, three arbitrated chamber matches (PFMuonAlgo.cc 123-126).
- The release has the same defect, so this is a report to the PF and muon groups as well as a fix for us.

How the other muon fields compare.
- Chamber matches and arbitration. V4 replaces our matches by the release search (TrackDetectorAssociator, MuonIdProducer::fillMuonId and fillArbitrationInfo copied, MuhltGlobalFit.cc 11-17 and 254-262).
  - Missing are GEM and ME0 matches and the ME1/a cleaning. These are endcap only (FIXME at line 17 and line 302).
  - isMatchesValid is set, and Phase2Muon is set on every muon (line 241).
- segmentCompatibility uses the matches and the arbitration bits. Ours are filled as the release fills them, within the FIXME above.
- Calo energy (fillEnergy) and global track quality (fillGlobalTrackQuality) are False in the release HLT too. Neither is set by us.
- nTrackerHits <= 12 fails TrackerTight below |eta| 2.3 (PFMuonAlgo.cc 180-183). 83 of our muons fail there.
  - Withdrawn 08:10: my guess here that this is a Run-2 number. Prompt muons have 13 to 26 hits, and the cut loses 2 of 311 (PLAN_calocompat.md section 5).
  - This is the "track failures" point.

## 2. Which PF muon criteria make sense for HLT muons, and how PF could take them [P], his choice

Option A, fill what the criteria read, and do not touch PF.
- Fill caloCompatibility in our producer as MuonIdProducer does (MuonCaloCompatibility, fillCaloCompatibility, MuonIdProducer.cc 119 and 331).
- Then the release criteria work as designed in the barrel.
- The cost is a calorimeter association per muon, and the calo energy deposits would have to be filled first.
- The release HLT could take the same switch.

Option B, a configurable PF muon selection.
- PFMuonAlgo::isMuon and the selectors it calls are static (PFMuonAlgo.cc 103-105), and PFAlgo calls them directly (PFAlgo.cc 1829-1830).
- A selection chosen in the configuration means changing PFMuonAlgo.h/.cc, PFAlgo and the PFProducer configuration in RecoParticleFlow, release code that the release HLT and offline share.
- It could be one flag from our muon producer (for example "muhlt good muon": global fit ok, matched stations, tracker hits above a Phase-2 number) or new thresholds for the Run-2 numbers.
  - The Run-2 numbers are nTrackerHits > 12, standalone DT hits >= 22 or CSC hits >= 15 (lines 135-137), and the TM2D weights.

Option C, both. A fills the missing input, and B replaces the Run-2 numbers with Phase-2 ones.

Recommendation: start with A, because it uses the release logic unchanged and is one change in our producer.
Measure what it gives with the per-muon flow before any PF change.
B touches shared release code and needs the PF group.

## 3. The blind check of the PF isolation test

(a) MET differs in 48 of 1063 events, while my note said "no bin shows a difference".
- My line came from ana_studyB.py. It calls a bin better or worse only when the 16-84 % band of the paired ratio excludes 1.
- No MET, jet or tau bin was called. That says the distributions do not move beyond their intervals.
- It does not say that no event changes. My wording was too strong.
- Corrected line: no jet, MET or tau bin moves beyond its interval. Per event, MET changes in 48 of 1063 events, 46 of them with a change in the PF muon set (blind check).
- [I] Why a new PF muon moves MET. Its track leaves the charged hadrons. As an isolated muon it may also absorb the calo energy linked to it (PFAlgo.cc 1844-1860, letMuonEatCaloEnergy), which removes or shrinks a neutral hadron.

(b) An R03 sumPt of exactly 0 is common for prompt muons that were PF before. [M] Isolation on, all 1224 muons:

| class | PF status | muons | sumPt exactly 0 |
|---|---|---|---|
| prompt | PF before | 288 | 207 (72 %) |
| prompt | newly PF | 22 | 17 |
| prompt | not PF | 5 | 0 |
| non-prompt | PF before | 553 | 49 (9 %) |
| non-prompt | newly PF | 5 | 5 |
| no match | PF before | 161 | 77 (48 %) |
| no match | newly PF | 21 | 21 |

- [I] The release R03 counts only tracks within 0.2 cm in z and 0.1 cm in dxy of the muon. A prompt muon with no such track in dR 0.3 is the usual case, even at PU200.
- An exact 0 is the expected value for an isolated muon, so 43 of 48 is not a sign of an unfilled field.
- isIsolationValid is set on all 1224, and the module sums equal my offline sums.

(c) 2 events with a MET change and no change in the PF muon set.
- [I] Isolation also changes muons that were PF muons before. A PF muon that is now isolated:
  - takes the calo energy linked to it (PFAlgo.cc 1844-1860);
  - is exempt from the punch-through cleaning (PFMuonAlgo.cc 979 needs !isIsolatedMuon).
- Either changes MET with the same PF muon set.
- The other differences of the second run do not reach PF.
  - hltSeededPrimaryVertex (HM_VTX=add) is read by no module of the menu.
  - Keeping more products changes only the output module.
- Not checked per event. The blind report gives no event numbers. With them, one FWLite look at the PF neutral hadrons near the muon would settle it.

Sources: PFMuonAlgo.cc, PFAlgo.cc, MuonSelectors.cc, Muon.cc and hltPhase2L3MuonsNoID_cfi.py of CMSSW_20_1_0_pre5. MuhltGlobalFit.cc in studies/menu/2026-12-20-v1/code/Muhlt/GlobalFit.
Counts come from out/isotest/flow_*_M.json, out/r03/flow_*_M.json and /ceph/users/yagil/muhlt/studyB-5744401/*/R/out.root (read only).
