# PF muon ID of muhlt muons with MuhltGlobalFit V5 (chamber search on, segment outlier cut 25), full ZMM, 22 Dec 2026 17:44 PT. NOT CHECKED.

Asked: his "fix outliyers." (relayed by the master, 14:4x PT, read 17:18 PT).
What the release does (read in the CMSSW_20_1_0_pre5 code): its global refit (GlobalMuonRefitter, MuonHitsOption 1 in hltPhase2L3GlbMuon) keeps every hit.
Its only outlier step is in the standalone muon (hltL2MuonsFromL1TkMuon, MuonTrajectoryUpdator, one segment as one measurement, MaxChi2 25).
The 14:44 note said the release refitter has outlier rejection. That was wrong.
Change from V4: before both fits, the segments are walked outwards from the tracker track's outer state, and a segment with chi2 above 25
against the prediction is dropped (Chi2MeasurementEstimator and KFUpdator, as MuonTrajectoryUpdator). The release's prediction starts from
its L1-seeded standalone state instead. Code: MuhltGlobalFit.cc V5 (commit 0c73321), outlierChi2=25 in pfprobe_cfg.py.
Check: outlierChi2=0 gives the V4 per-muon table exactly on the 81-event file.
Sample and matching as V4: RelValZMM_14 D128 PU200, pre5 + #52259, 15 files, 1288 events, fixed L1, prompt generator muons pT > 20, |eta| < 2.4, dR < 0.01.
Jobs: /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-v5oc25-zmm15-fixL1-1/job0..8, all rc 0.
Tables: out/globalfit_probe_v5oc25_zmm15_fixL1-1_muons.csv and .txt. Counts made with code/pf_same_muons.py (reproduces the V4 table).

## Same generator muons, matched in both (and in V4)

| region | N | release PF muon | muhlt PF muon V5 | (V4) | release only | muhlt only | release PF loose | muhlt PF loose V5 |
|---|---|---|---|---|---|---|---|---|
| barrel | 845 | 701 (83.0%) | 701 (83.0%) | 680 (80.5%) | 2 | 2 | 705 (83.4%) | 699 (82.7%) |
| endcap | 747 | 745 (99.7%) | 745 (99.7%) | 744 (99.6%) | 0 | 0 | 665 (89.0%) | 683 (91.4%) |

Failures with 2 chambers: release 134, muhlt 134 (barrel). The 2 barrel muons PF accepts only for the release have 3 chambers and our
global chi2/ndof 10.27 and 11.04 (cut 10), out/fail_glb_v5oc25_barrel.txt.
Segments: 6814 judged, 429 dropped (6.3%), 12 kept unjudged because the propagation failed. 1978 of 1984 muons have a global track.

## CPU, real time per event, 1-thread jobs at nice 19 on the shared cgpu-1 (TimeReport, 1288 events, code/timereport.py)
| module | V5 run | V4 run |
|---|---|---|
| muhltGlobalMuons (our standalone and global fits, chamber search) | 3.10 ms | 3.07 ms |
| hltL2MuonsFromL1TkMuon (release standalone) | 2.34 ms | 2.44 ms |
| hltPhase2L3GlbMuon (release global fit) | 2.00 ms | 2.10 ms |
| hltPhase2L3MuonsNoID (release muon making and chamber search) | 7.15 ms | 7.43 ms |
The outlier filter adds no measurable time. Our module and the release modules do different work (ours refits muons that exist, the
release builds standalones and matches them to tracks), so the rows are not a like-for-like comparison.
