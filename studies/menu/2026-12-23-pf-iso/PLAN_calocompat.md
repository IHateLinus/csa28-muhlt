# Plan: fill the calo compatibility of our HLT muons (23 Dec 2026, about 08:10 PT)

His decision, relayed by the master: "yes, fill calo compatibility and add it upstream. note to report" (07:59 PT).
Fill caloCompatibility in our muon producer. No PF change. Build and jobs go to him through the master.
The reason is in NOTE_pfcriteria.md. caloCompatibility stays at -9999 at HLT, so TM2DCompatibilityTight never passes below |eta| 1.52.

## 1. What the release does offline (MuonIdProducer, CMSSW_20_1_0_pre5)

Two steps, both in MuonIdProducer.
- fillEnergy (MuonIdProducer.cc 936-980). TrackDetectorAssociator on the muon's track, with useEcal, useHcal and useHO. It fills calEnergy: em, had, ho and the 3x3 and 5x5 sums.
- fillCaloCompatibility (MuonIdProducer.cc 119 and 331). MuonCaloCompatibility::evaluate(muon) compares em, had and ho with muon and pion templates in p and eta. The result is a likelihood ratio between 0 and 1.
  - Templates: MuID_templates_muons_lowPt_3_1_norm.root and MuID_templates_pions_lowPt_3_1_norm.root, the files the HLT config already names (hltPhase2L3MuonsNoID_cfi.py 111-117).
  - For a Phase-2 muon at |eta| >= 1.52 it returns 0.5, "unknown" (MuonCaloCompatibility.cc 157). TM2D does not read it there anyway.
  - If em and had are both 0 it returns 0.12345, a fixed value for "no deposit found" (line 262).
- So fillCaloCompatibility alone is not enough. Without fillEnergy every barrel muon gets 0.12345, and TM2D becomes a pure segment cut, segmentCompatibility > 0.75.

## 2. What we add to MuhltGlobalFit (V7) [P]

New option fillCaloCompatibility, default False. With False the output is exactly V6.

With True, for every output muon, after the chamber search and before the isolation, in this order:
1. Energy. A second TrackDetectorAssociator call on the inner track, with useEcal, useHcal and useHO on and useMuon off.
   - Inputs: EB rechits hltEcalRecHit:EcalRecHitsEB, HBHE hltHbhereco, HO hltHoreco.
   - These are already made in the menu for PF (HLTDoLocalHcalSequence and the ECAL unpacking).
   - The cone sizes and preselection are those of the release MuonIdProducer offline (TrackAssociatorParameters of muons1stStep), copied, not invented.
   - m.setCalEnergy(...) with the same fields as fillMuonId.
2. Compatibility. MuonCaloCompatibility configured with the release PSet (isPhase2 = true), then m.setCaloCompatibility(evaluate(m)).
- Code copied from MuonIdProducer, with a header line per copied block, as in V4 to V6.
- Files: MuhltGlobalFit.cc, BuildFile.xml (RecoMuon/MuonIdentification and TrackingTools/TrackAssociator are already there or added), muhltGlobalMuons_cfi.py (the option, the PSets).
- FIXME to carry: the templates were made for Run-1 calorimeter response (CMSSW 3_1). The barrel ECAL and HB are the same detectors in Phase-2, but the response at PU200 is not what the templates saw. This is a known limit of the release code, and it goes into the upstream report.

Scheduling risk. The muon producer must now run after the local ECAL and HCAL reconstruction. In the menu the muon and PF modules sit in tasks and run on demand, so the consumes declaration should be enough. If the master's integration puts muhltGlobalMuons in a plain sequence before HLTDoLocalHcalSequence, the event fails with "product not found". The test job will show it.

## 3. CPU cost [I]

- One extra calorimeter association per muon, 1 to 3 muons per event in these samples.
- Offline MuonIdProducer does the same association for every track above its pT cut, so the per-track cost is known to be small. [I] A few ms per event, below 1 % of the menu.
- Measured in the test from the TimeReport of muhltGlobalMuons, on and off, same events. To be quoted as a number then.

## 4. Test, one job set on the study B files, side M only [P]

- Same 7 study B files and events as the isotest (zmm 2, tt 3, qcd50 1, qcd80 1), 7 one-thread jobs, isolation on (his 07:31-07:33 decision), type 2 on as in the integration.
- Compared with the isotest outputs (isolation on, calo compatibility off), same events.

Per muon, from the PF reader rows (flow.py, the fresh agent's reader, unchanged):
- caloCompatibility: the distribution by class (prompt, non-prompt, no match) in the barrel. Also how many muons got 0.12345 (no deposit found) and how many got -9999 (must be 0).
- TM2DCompatibilityTight pass by class and |eta| (0-1.2, 1.2-1.52, 1.52-2.4, above 2.4).
- GlobalTight, TrackerTight, isolated and isMuon, by class and |eta|.
- PF muons by class: before (isotest) and after, with which muons are gained and lost.

Per event:
- jets, MET and taus with ana_studyB.py, off against on. Also the per-event count of events where MET, the leading jet or the taus change, with the blind check's 1e-3 GeV definition.
- The CPU of muhltGlobalMuons, on against off.

Expected. Prompt barrel muons should mostly gain TrackerTight. Non-prompt muons in jets should mostly keep failing it. The numbers decide.
Cost: 7 jobs of about 20 minutes, 7 threads, about 4 GB each.

## 5. nTrackerHits > 12 for Phase-2 [M] then [P]

PFMuonAlgo::isTrackerTightMuon asks for more than 12 valid tracker hits below |eta| 2.3, and more than 8 above (PFMuonAlgo.cc 180-183).
Our muons, isolation on, all 7 files, number of valid tracker hits of the inner track:

| class | abs(eta) | muons | 12 or fewer hits | 10 or fewer hits |
|---|---|---|---|---|
| prompt | below 1.2 | 172 | 2 | 1 |
| prompt | 1.2-2.3 | 139 | 0 | 0 |
| non-prompt | below 1.2 | 366 | 34 | 18 |
| non-prompt | 1.2-2.3 | 263 | 15 | 7 |
| no match | below 1.2 | 115 | 18 | 5 |
| no match | 1.2-2.3 | 135 | 14 | 10 |

- Prompt muons have 13 to 26 hits (the Phase-2 outer tracker modules give two hits per layer).
- The cut loses 2 of 311 prompt muons and removes 49 of 629 non-prompt and 32 of 250 unmatched muons.
- Proposal: keep the cut as it is. It works as a quality cut on Phase-2 tracks. I withdraw my earlier "[I] it is a Run-2 number" in NOTE_pfcriteria.md. The data say the number still fits.

NOT CHECKED. Counts from out/isotest/flow_*_M.json (trk_nhits). Code lines from CMSSW_20_1_0_pre5.
