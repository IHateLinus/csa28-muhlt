# CPU cost of making muhlt muons global (a standalone track plus a combined fit). 22 Dec 2026, 09:16 PT. ESTIMATE [I] from existing timing, NOT CHECKED

Asked by hltmenu 09:07 PT, step 2. No new job was run.
Source: studies/timing/2026-12-15-two-chains (out/modules.csv). 300 BsToMuMu PU200 events, first left out, every module on every event with no filters. CMSSW_20_1_0_pre5 (plain), D128, 1 thread, cgpu-1. Mean of 2 repeats, which agree within 4%.

## Module timings, CPU ms per event [M, 15 Dec, NOT CHECKED]
| piece | release module | ms |
|---|---|---|
| L2 seeds from L1 tracker muons | hltL2MuonSeedsFromL1TkMuon | 0.17 |
| L2 standalone fit, L1-seeded | hltL2MuonsFromL1TkMuon (L2MuonProducer) | 2.12 |
| standalone from all segments (offline-style stand-in) | ancientMuonSeed + standAloneMuons | 0.44 + 47.6 |
| combined (global) fit of L2 with tracker tracks | hltPhase2L3GlbMuon (L3MuonProducer) | 1.47 |
| muon ID, matching and flags | hltPhase2L3MuonsNoID (MuonIdProducer) | 7.1 |

For comparison, muon reconstruction in total: today's chain 113.7 ms, ours 136.2 ms (with the all-segments standalone stand-in, 48.1 ms, already inside it). Our matching alone is 49.9 ms. Track isolation today is 217 ms (no filters).

## Estimate [I]
- A. Standalone seeded from L1 tracker muons, plus the combined fit: about 2.3 + 1.5 = 3.8 ms per event.
  - It reaches only muons with an L1 tracker muon. With the L1 as stored, half the barrel Z muons lack a usable one (pf_step1_release_barrel.md).
- B. Standalone from all segments, plus the combined fit: about 48 + 1.5 = 50 ms per event.
  - This is the 48 ms "standalone in every event" choice still open with him (STATE.md, 19 Dec).
  - It also gives the leftover good-quality standalone muons of his SA note.
- Adding MuonIdProducer to fill the match and arbitration flags would add about 7 ms. Setting the flags in our own module should cost little, but it is not measured.

## Caveats
- BsToMuMu has fewer muons than ZMM. Times per event grow with the number of L1 muons and standalone tracks.
- Measured on plain pre5, without #52259.
- The standalone stand-in is the release offline-style module with default settings, not tuned for HLT.
- Without a run, it is not known how many of our muons become global, or whether GlobalTight then passes.
