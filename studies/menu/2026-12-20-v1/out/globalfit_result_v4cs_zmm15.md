# PF muon ID of muhlt muons with MuhltGlobalFit V4 (chamber search on), full ZMM, 22 Dec 2026 14:44 PT. NOT CHECKED.

Asked: his "yes, chamber search first, then port types 2 and 3" (relayed by the master 14:0x PT). Step 1 of 3.
Change from V3: the chamber matches PF reads are made by the release's own search (TrackDetectorAssociator on our tracker track,
SteppingHelixPropagatorAny, the TrackAssociatorParameters and segment cuts of hltPhase2L3MuonsNoID, MuonIdProducer's arbitration, copied).
The global fit still uses the segments of our own matching. Code: MuhltGlobalFit.cc V4 (commit 1cc8d33), chamberSearch=1 in pfprobe_cfg.py.
Check: chamberSearch=0 gives the V3 per-muon table exactly on the 81-event file.
Sample and matching as V3: RelValZMM_14 D128 PU200, pre5 + #52259, 15 files, 1288 events, fixed L1, prompt generator muons pT > 20, |eta| < 2.4, dR < 0.01.
Jobs: /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-v4cs-zmm15-fixL1-1/job0..8, all rc 0. Per-muon table out/globalfit_probe_v4cs_zmm15_fixL1-1_muons.csv, counts out/globalfit_probe_v4cs_zmm15_fixL1-1.txt.

## Same generator muons, matched in both

| region | N | release PF muon | muhlt PF muon V4 | (V3) | release only | muhlt only | release PF loose | muhlt PF loose V4 |
|---|---|---|---|---|---|---|---|---|
| barrel | 845 | 701 (83.0%) | 680 (80.5%) | 627 (74.2%) | 23 | 2 | 705 (83.4%) | 704 (83.3%) |
| endcap | 747 | 745 (99.7%) | 744 (99.6%) | 744 (99.6%) | 1 | 0 | 665 (89.0%) | 681 (91.2%) |

Failures with 2 chambers: release 134, muhlt 134 (barrel). The number of arbitrated chambers is the same as the release's for 844 of 845 barrel muons and 741 of 747 endcap muons.

## What is left
The 23 barrel muons PF accepts only for the release all have 3 or 4 chambers and fail GlobalMuonPromptTight on our global track:
normalized chi2 from 10.15 to 1492 (cut 10), with 16 to 44 valid muon hits (out/fail_glb_v4cs_barrel.txt). 11 are below 15, 6 above 30.
The release's global tracks are not in the output, so their chi2 is not compared here.
Our combined fit has no outlier rejection (KF fitter alone). The release's L3 global fit (GlobalMuonRefitter in L3MuonProducer) has.

Correction, 22 Dec 17:44 PT: the release's global refit has no outlier rejection (GlobalMuonRefitter, MuonHitsOption 1, keeps every hit).
The release rejects outliers in its standalone muon (MuonTrajectoryUpdator, MaxChi2 25). See globalfit_result_v5oc25_zmm15.md.
