# MuhltGlobalFit, first result. 22 Dec 2026, 09:58 PT. NOT CHECKED

Go: his "1. yes / tracker track and revisit ;later" (hltmenu 09:40 PT), answering out/global_fit_design.md.
Code: code/Muhlt/GlobalFit/plugins/MuhltGlobalFit.cc, configured in code/pfprobe_cfg.py (muhltGlobalMuons, run on demand from the probe's EndPath). The menu paths still read muhltL3Muons.
Jobs: /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-probe-fixL1-0 and -fixL1-1. Same 81 ZMM D128 PU200 events as before, pre5 + #52259, lostFixes=1, 1 thread each, run together 09:49-09:55 PT, load average about 33-44.

## What it does
- Each muhltL3Muons muon gets two fits, both with the release global refit's fitter (hltESPL3MuKFTrajectoryFitter):
  - a standalone fit through the DT 1D and CSC 2D hits of its matched segments
  - a combined fit through the tracker track's hits plus those hits
- The tracks are written by MuonTrackLoader with smoothing, as in hltPhase2L3GlbMuon.
- The muon copy gets outerTrack and globalTrack, type Global | StandAlone | Tracker | Phase2Muon, and BestInChamberByDR on each matched chamber.
- The p4 stays the tracker track.

## Checks
- Fits: with the stored L1, 114 muons, 113 with a standalone track and 114 with a global track. With the fixed L1, 126 muons, 125 and 126. No track was dropped by the loader.
- Path counts are unchanged by the new module (TrigReport, release and ours):
  - stored L1: 45/12/19 and 52/12/19, the same as the earlier probe job
  - fixed L1: 55/26/44 and 57/26/44, the same as the earlier probe job
- The p4 is unchanged: the matched pT of muhltGlobalMuons equals that of muhltL3Muons in the probe lines.

## PF tests on generator-matched muons (prompt, pT > 20, |eta| < 2.4, dR < 0.01)
| PF test | release barrel | release endcap | muhlt before | muhlt global, barrel | muhlt global, endcap |
|---|---|---|---|---|---|
| stored L1, N | 25 | 47 | 96 | 49 | 47 |
| PF muon (isMuon) | 21 (84%) | 47 (100%) | 0 | 25 (51%) | 47 (100%) |
| PF loose muon | 22 (88%) | 40 (85%) | 0 | 41 (84%) | 40 (85%) |
| fixed L1, N | 56 | 47 | 105 | 57 | 48 |
| PF muon (isMuon) | 47 (84%) | 47 (100%) | 0 | 27 (47%) | 48 (100%) |
| PF loose muon | 49 (88%) | 40 (85%) | 0 | 48 (84%) | 41 (85%) |
Full tables: out/globalfit_probe_fixL1-0.txt and -1.txt. Per muon: out/globalfit_probe_fixL1-*_muons.csv.

- The endcap now equals the release.
- The PF loose muon equals the release in both regions.
- The barrel PF muon is below the release, 27 of 57 against 47 of 56 with the fixed L1.

## Why the barrel is short (found, cause not yet known)
- 30 of our barrel muons fail GlobalTight. 14 have only 2 arbitrated chambers, which the release also fails (9 of its 9 failures have nMatches 2).
- 16 have 3 or 4 chambers but fail GlobalMuonPromptTight. Their global track has 0 valid muon hits: ndof about 13, a tracker-only fit. Their standalone track has about 30 muon hits each.
- This happens to 16 of 57 barrel global tracks with pT > 20 and 1 of 47 endcap ones (fixed L1).
- So in those barrel muons the combined fit loses every muon hit after the tracker part.
- Code reading (KFTrajectoryFitter.cc lines 83-99 and 126-156). The fitter has no chi2 cut on hits, so the estimator is ruled out. It stops silently and keeps the tracker part when the propagation to the next hit fails. It logs FailedUpdate, TrajectoryNaN or TrajectoryNotPosDef when an update fails, and none of these appear in the job logs.
- The candidates left are a propagation failure from the tracker to the first DT hit, or the track loader's smoother.
- The next step is to instrument the fit: valid muon hits in each fitted trajectory before the loader, and whether the propagation fails (one 10-event job).

## CPU [M, one job each on a loaded machine, NOT CHECKED]
| module | stored L1, ms per event where muhltL3Muons ran | fixed L1 |
|---|---|---|
| muhltGlobalMuons (ours, two fits per muon) | 2.3 | 2.6 |
| hltPhase2L3GlbMuon (release combined fit) | 2.3 | 3.3 |
| hltL2MuonsFromL1TkMuon (release standalone) | 3.0 | 3.5 |
| hltPhase2L3MuonsNoID (release MuonIdProducer) | 9.5 | 10.2 |
muhltL3Muons ran in 58 and 64 of 81 events. Our module's time per job event, 1.68 and 2.05 ms, is divided by those fractions. This agrees with the 1-4 ms estimate.
