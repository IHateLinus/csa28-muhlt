# How to apply the corrected L1 tracker muons in a full menu job. 22 Dec 2026, 09:31 PT. For hltmenu (its 09:19 PT message). Nothing run.

## The fragment
- File: studies/menu/2026-12-20-v1/code/menu_cfg.py, option fixL1=1, commit c4416d2 (the last change to the file, still current). The lines:
  - lines 48-52: the two modules
  - line 55: the repoint function
  - line 146: the path
  - lines 181-188: the repointing
- The fix was first written in studies/io-match/2026-12-15-release-fixed-l1/code/release_cfg.py (15 Dec).
- What to paste into a menu config, after the menu is built and before the schedule is set:
```
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
process.muhltStubsGmtFix = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True))
process.muhltTkMuonsGmtFix = gmtTkMuons.clone(srcStubs=cms.InputTag('muhltStubsGmtFix', 'tps', '<PROCESS>'))
process.muhltFixL1 = cms.Path(process.muhltStubsGmtFix + process.muhltTkMuonsGmtFix)   # first in the schedule
# then every parameter of every producer and filter, except the two above, that names l1tTkMuonsGmt is set to
# cms.InputTag('muhltTkMuonsGmtFix', '', '<PROCESS>')  (repoint() in menu_cfg.py walks PSets, VPSets and VInputTags)
```
- `<PROCESS>` is the job's process name. Ours is MUHLT, and it is written into both InputTags, so change it for your process.

## What it reruns
- Two L1 emulator modules, from the stored L1 inputs:
  - the GMT barrel and endcap stubs, with barrelTpsEtaFromZ=True, which takes the barrel stub eta from z. That is the whole fix.
  - the GMT tracker muons, from those stubs and the stored L1 tracks.
- Nothing else is rerun.
- Every module naming l1tTkMuonsGmt then reads the new ones. In our job that was 5:
  - l1tGTProducer.GMTTkMuons
  - hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered.L1TkMu
  - hltL2MuonSeedsFromL1TkMuon.inputObjects
  - hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions.RegionPSet.input
  - hltPhase2L3MuonFilter.l1TkMuons
- A full menu may have more. The job log prints the list ("muhlt fixL1 1 repointed N"). Please check yours.

## CPU cost [M, one job, NOT CHECKED]
- Measured in /ceph/users/yagil/muhlt/menu-v1-52259/pfprobe-c4416d2-52259-fixL1-1 (81 ZMM PU200 events, 1 thread, loaded machine):
  - muhltStubsGmtFix: 0.17 ms per event
  - muhltTkMuonsGmtFix: 3.47 ms per event
- About 3.6 ms per event in total, run in every event.

## What changes besides the L1 tracker muons
- The L1 GT decisions change, because l1tGTProducer reads the fixed tracker muons. So the L1 seeds of every path that uses tracker muons change, not only the HLT muon reconstruction.
- No other L1 object is remade. The stored stubs, standalone GMT muons, tracks and the rest stay as stored.
- The fixed tracker muons equal the l1tkfix_* products in 5734 of 5734 events (15 Dec validation).
- Not checked: whether the same two modules with the fix off reproduce the stored l1tTkMuonsGmt bit for bit. The fixL1=0 menu job reproduces the stored GT and HLT decisions, but it reads the stored muons directly.
- Effect seen so far, release HLT muons:
  - ZMM found 68.7% with the stored L1 and 95.5% with the fixed L1 (15 Dec)
  - barrel Z muons in the PF probe, 25 with the stored L1 and 56 with the fixed L1 (today)
  - MinBias fakes 0.079 and 0.094 per event (15 Dec)
