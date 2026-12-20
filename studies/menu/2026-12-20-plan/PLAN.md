# First menu version of our muon reconstruction, plan for his approval. 20 Dec 2026, draft
A. Yagil 20 Dec (about 11:00 PT), "cant we put the path in, and then later add the GEM and standlone..." and "agree" to: isolation = our track isolation only, paths = IsoMu24 and the dimuon paths first.

## Later versions
His words about 11:40 PT, "we'll add back the standalone. note it. also the GEM. Note that too." The standalone (prompt starts from L1 standalone muons and the displaced path, rule B, option C) and GEM come back in later versions of the menu code. Version 1 is built so that they plug into the same producer and collections.

## What the release paths read (CMSSW_20_1_0_pre5, HLT_75e33)
- HLT_IsoMu24_FromL1TkMuon, HLT_Mu37_Mu27_FromL1TkMuon, HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon.
- Their muon filters are HLTMuonTrkL1TkMuFilter (HLTrigger/Muon/plugins/HLTMuonTrkL1TkMuFilter.cc). It reads hltPhase2L3Muons (reco::MuonCollection) and hltPhase2L3MuonCandidates (RecoChargedCandidates, aligned one to one), and does the L1 match itself, dR < 0.3 to the GMT tracker muons of the L1 seed that fired. Then pT, eta, and optional stations, hits, chi2 cuts.
- Track isolation, L3MuonCombinedRelativeIsolationProducer on hltPhase2L3MuonCandidates (cut 0.07 in IsoMu24, 0.4 in Mu17_Mu8), read by HLTMuonIsoFilter. IsoMu24 also has three calorimeter isolation filters (ECAL 0.41, HCAL 0.40, HGCAL 4.70).
- Dimuon DZ, HLT2MuonMuonDZ on the candidates.
So a drop-in replacement makes these two collections with the same names, and everything downstream runs unchanged.

## Modules
1. MuhltPromptMuonProducer, new EDProducer, from the 16 Dec matching module (studies/timing/2026-12-16-module-v3) brought to the 17 Dec design: HLT general tracks matched to DT and CSC segments with the z table of 16 Dec and cut scale 0.95, the station rule, the 12.5 ns window, the chi2/ndof cut, rule B without the displaced part. Inputs hltGeneralTracks, hltDt4DSegments, hltCscSegments, L1 tracker muons (for the station rule). Outputs hltPhase2L3Muons (innerTrack = the general track, matched stations filled) and hltPhase2L3MuonCandidates, plus value maps for the ID BDT score and the impact parameter (dxy and its error with the beam width).
2. Track isolation, our definition (cone 0.3, tracks above 0.8 GeV, |dz| < 0.05 cm, sum over muon pT). The release producer reconfigured if its parameters allow it, else a small new producer. Read by the release HLTMuonIsoFilter.
3. A customisation function that, in the three paths, replaces HLTMuonsSequence by muon local reco, HLT general tracking and module 1, swaps the track isolation producer, and takes the three calorimeter isolation filters out of IsoMu24.

## Checks
1. Module 1 against our Python, muon for muon, on the stored events of BsToMuMu, ZMM and MinBias (as done for the 16 Dec module).
2. Path decisions, ours against the release, same events, ZMM, WToMuNu, TTbar, MinBias.
3. MinBias rates of the three paths.
4. First timing of the paths on CPU (only on his word, as every timing).

## Numbers this version should reproduce, no displaced path and no standalone, odd events, NOT CHECKED
studies/io-match/2026-12-20-prompt-only (copy of ruleb.py with the displaced muons left out, NOSA=1 also leaves out the muons started by our standalone, out/prompt_only_nosa.csv).
| | N | Release HLT | New, L1 muons only | New, all | New all, release L1 condition |
|---|---|---|---|---|---|
| BsToMuMu all | 3720 | 78.7% | 79.2% | 84.8% | 81.7% |
| Z all | 649 | 95.5% | 95.2% | 98.6% | 98.2% |
| fakes per MinBias event | 2750 | 9.4% | 5.0% | 6.7% (183) | 4.4% |
With the standalone-started muons but no displaced path (first table of 11:23 PT, out/prompt_only.csv): 82.3, 85.8, 82.7% / 98.2, 98.8, 98.3% / 5.7, 7.0, 4.7%. Under rule B with both, 86.2%, 99.5%, 7.1% (DESIGN.md).

## Choices for him
Decided, his words about 11:30 PT, "agree a-c": a release filter L1 match (dR 0.3), b ID and impact parameter stored and not cut, c Mu17_Mu8 keeps 0.4 with our isolation definition.
a. L1 match. The release filter matches within dR 0.3 to the L1 tracker muons of the seed that fired. Our studies match the HLT track to an L1 tracker muon within 0.025. Drop-in means the release filter.
b. ID and impact parameter. Stored as value maps and not cut in this version (the release paths have no ID cut), or cut in a new filter.
c. Isolation cut in Mu17_Mu8 (VVL, 0.4 in the release) with our definition. IsoMu24 gets 0.25.
d. Settled, his words about 11:25 PT, "cant we remove tracking from muon path and just use general tracks?". Yes. The muon paths run no tracking of their own. They list the menu's HLTTrackingSequence (hltGeneralTracks) only so that it exists. A module listed in several paths runs once per event, so it costs nothing when a PF, jet or tau path has already run it. Removed from the muon paths: the L1-seeded inside-out iterations, the outside-in step, and the regional HLTPhase2L3MuonGeneralTracksSequence of the release isolation. Our isolation also uses hltGeneralTracks.
