# PF isolated route and muons above |eta| 2.4, notes for the master, 23 Dec 2026

The master's two questions of 23 Dec morning, after his "accept item 2, pass isolation and eta 2.4 to muhlt".
These are offline reads of the existing study B files (/ceph/users/yagil/muhlt/studyB-5744401, side M). There were no jobs, no builds and no menu changes.
All numbers are NOT CHECKED. No fresh agent has recomputed them.
The muon classes and PF states come from the fresh agent's flow tables (hltmenu/reviews/muon-pf-flow-2026-12-23, flow/*_M.json, copied to out/r03/flow_*). Those tables are also not checked by a second agent.

## 1. Filling R03 isolation on the muons PF reads

### What PF needs
PFMuonAlgo::isIsolatedMuon (CMSSW_20_1_0_pre5 PFMuonAlgo.cc 285-327) passes a muon when all of these hold:
- isIsolationValid is true;
- the muon is global;
- the muon is a tracker muon, or its standalone track has DT or CSC hits;
- isolationR03().sumPt divided by the smallest of the global, standalone and tracker pT is below 0.1.

isMuon is isGlobalTight or isTrackerTight or isIsolated (PFMuonAlgo.cc 103-105).
Today muhltGlobalFit copies muhltL3Muons and never calls setIsolation. So isIsolationValid is false for all 1224 muons.

### What the release fills offline
MuonIdProducer fills isolationR03().sumPt from TrackExtractor (MIsoTrackExtractorBlock) with these settings:
- general tracks with |vz - muon vz| < 0.2 cm and |dxy(beam spot)| < 0.1 cm;
- no pT minimum;
- dR < 0.3, with a veto cone of 0.01 that removes the muon's own track.

### Estimate [I, offline, NOT CHECKED]
The sums were computed per muon from hltGeneralTracks in the files, for two definitions:
- **release:** the release's offline R03 definition above, with hltOnlineBeamSpot, the only beam spot in the files;
- **ours:** the MuhltTrackIso definition of our IsoMu paths, with pT > 0.8, |dz0 - dz0 muon| < 0.05 cm and dR < 0.3.

The table counts the muons that pass the isolated route, and how many of those are not PF muons today.

| PF state today | Generator class | N | Isolated route, release definition | Of which not PF today | Isolated route, our definition | Of which not PF today |
|---|---|---|---|---|---|---|
| Fails tight, passes loose | prompt | 25 | 19 | 14 | 21 | 16 |
| Fails tight, passes loose | non-prompt | 61 | 1 | 1 | 9 | 5 |
| Fails tight, passes loose | no generator match | 42 | 14 | 11 | 16 | 13 |
| Fails tight and loose | prompt | 8 | 8 | 8 | 8 | 8 |
| Fails tight and loose | non-prompt | 52 | 4 | 4 | 6 | 6 |
| Fails tight and loose | no generator match | 70 | 10 | 10 | 14 | 14 |
| All 258 that fail tight | all | 258 | 56 | 48 | 74 | 62 |

What it means:
- With the release definition, 48 muons that are not PF muons today would pass isMuon. That is 22 prompt, 5 non-prompt and 21 with no generator match.
- Prompt PF muons would go from 288 of 315 today to at most 310 of 315.
- The non-prompt muons barely move, 5 of 113.
- The 21 muons with no generator match are not understood. They may be pileup muons or fakes.
- Our narrower dz window lets more muons through: 62 instead of 48. Most of the extra ones are non-prompt or have no generator match, which fits what MD-11 found.
- The step from isMuon to a PF muon is inferred from the flow table, where 966 of 966 isMuon muons are PF muons. PF itself was not rerun.

Per-muon list: out/r03_nontight_muons.txt. Table: out/r03_route_table.txt. Code: code/r03_iso.py and code/tab_r03.py.

### Plan [P], nothing built
1. In MuhltGlobalFit, fill reco::MuonIsolation R03 and R05 sumPt and nTracks from hltGeneralTracks, then call setIsolation. That sets isIsolationValid. The calorimeter fields stay 0, because PF reads only sumPt. This is a new module option, off by default, so the current output stays bit for bit the same.
2. **His choice:** the definition. A is the release offline definition (vz 0.2 cm, dxy 0.1 cm, no pT minimum, veto 0.01), as PF was tuned. B is our IsoMu definition (dz 0.05 cm, pT > 0.8). Recommendation: A, because PF's 0.1 cut was set for it, and B lets in more non-prompt muons.
3. Test: rebuild, then the ZMM PF test as for type 2 (9 jobs), plus one TTbar and one QCD file, comparing PF muons and jets with the option off and on. The build and jobs need his go through the master.

## 2. No HLT muons above |eta| 2.4

### Where the coverage stops (from the code, CMSSW_20_1_0_pre5)
- **L1.**
  - L1 tracks are made only to |eta| 2.4 (L1TrackTrigger EtaRegions -2.4 to 2.4), so L1 tracker muons stop at 2.4.
  - The L1 menu's tracker muon seeds also cut at 2.4 (l1tGTtkMuon minEta -2.4, maxEta 2.4, used by pSingleTkMuon22).
  - Every release muon path starts from such a seed.
- **Release HLT reconstruction.**
  - ME0 is switched off. useME0 is False in hltPhase2L3MuonsNoID, and EnableME0Measurement is False in hltL2MuonsFromL1TkMuon.
  - hltMe0Segments is defined but sits in no sequence.
  - GEM is used.
- **Our muons.** muhltL3Muons match tracks to DT and CSC segments only, with two stations in the endcap. CSCs reach |eta| 2.4, so no muon can be made above that, except at the edge.
- **Path filters.** The IsoMu24 L3 filter has maxAbsEta 1e99, and the L1 seed filter in the HLT has maxAbsEta 9999. The paths do not cut. The 2.4 limit comes from L1 and from the muon detectors used.
- **Detector.** ME0 covers about 2.0-2.8. Above 2.8 there is no muon detector, only the tracker (to 4.0) and HGCAL.

### HLT tracks exist out there [M, offline, NOT CHECKED]
Generator muons in all 7 study B directories, counting an HLT general track within dR < 0.01 and with pT within 20 %, and our muon within dR < 0.1:

| pT | abs(eta) | N | HLT track | Our muon |
|---|---|---|---|---|
| 20+ | 2.0-2.4 | 39 | 39 | 39 |
| 20+ | 2.4-2.8 | 24 | 20 | 1 |
| 20+ | 2.8-3.0 | 10 | 10 | 0 |
| 20+ | 3.0-4.0 | 48 | 42 | 0 |
| 3-20 | 2.4-2.8 | 23 | 20 | 2 |
| 3-20 | 2.8-4.0 | 21 | 20 | 0 |

Table: out/fwd_tracks_table.txt. Code: code/fwd_tracks.py.

### Answer
This is by design, and it is the same in both menus. Phase-2 L1 and the release HLT muon reconstruction stop at |eta| 2.4. It is not a bug in our chain.

What covering it would take, from the simplest step up:
- **2.4-2.8 with ME0.**
  - Add ME0 segments (hltMe0RecHits and hltMe0Segments exist in the release) to our segment matching, with z tables for ME0.
  - Seed the path without an L1 tracker muon, because none exists above 2.4. That means a seed from an L1 standalone muon if the forward L1 makes one there (not checked), or an HLT path that is not L1 muon seeded.
  - This is a design question for L1 and for the menu, beyond our module.
- **Above 2.8.** Only a track with an HGCAL MIP signature can serve. That would be a new object.
- **First step [P], offline and cheap.** Count how many study B events have ME0 segments near the 2.4-2.8 generator muons, and whether any L1 standalone muon is there. The study B files store neither, so this needs a small cmsRun job, which needs his go.

## 3. Decision and the code (23 Dec 2026)
His words, 06:45 PT, relayed by the master: "yes, release isolation, no cut on pileup muons."

**Code, V6 of MuhltGlobalFit.** It is in studies/menu/2026-12-20-v1/code/Muhlt/GlobalFit, the copy the master's build takes. It has not been built or run.
- The option is fillIsolation, False by default. With False the output is V5 exactly.
- With True, the module makes the release's own TrackExtractor through the IsoDepositExtractor factory, with the same call as MuonIdProducer. It reads TrackExtractorPSet, which is MIsoTrackExtractorBlock with hltGeneralTracks and hltOnlineBeamSpot.
- For every output muon it fills the R03 and R05 sumPt, nTracks and trackerVetoPt, on the inner track, as MuonIdProducer::fillMuonIsolation does. setIsolation then sets isIsolationValid.
- The calorimeter fields stay 0, with a FIXME. PF reads only sumPt.
- The end-of-job summary line gives the number of muons with isolation filled.
- The BuildFile gains PhysicsTools/IsolationAlgos and DataFormats/RecoCandidate. The cfi loads in python.

**Build [P].** The master copies the 3 files into demo-dev and builds Muhlt/GlobalFit. That is one package, a few minutes.

**PF test [P].**
- Run study B side M again with fillIsolation True, on the same 7 inputs and events as studyB-5744401.
  - ZMM 82 + 81 events, TTbar 3 x 100, QCD50 300, QCD80 300.
  - 7 jobs, 1 thread each, run together, so 7 threads and about 35 GB (4.9 GB per job measured).
  - About 26 minutes for the QCD jobs and 7-9 minutes for the rest, from the study B logs.
- The comparison is against the existing side M outputs (isolation off). Same events, one change.
  - Per-muon check: the module's R03 sumPt against my offline sums (code/r03_iso.py, same definition).
  - PF muons by generator class, off against on, against the offline estimate: +48 (22 prompt, 5 non-prompt, 21 no match).
  - Jets, MET and taus, off against on, with ana_studyB.py.
