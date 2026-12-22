# MuhltGlobalFit result, version 3. 22 Dec 2026, 10:44 PT. NOT CHECKED. Replaces out/globalfit_result.md (version 1, 09:58 PT)

Go: his "1. yes / tracker track and revisit ;later" (hltmenu 09:40 PT), answering out/global_fit_design.md. The debug job was cleared by hltmenu at 10:23 PT.
Code: code/Muhlt/GlobalFit/plugins/MuhltGlobalFit.cc, configured in code/pfprobe_cfg.py (muhltGlobalMuons, run on demand from the probe's EndPath). The menu paths still read muhltL3Muons.
Jobs: /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-probe-fixL1-0 and -fixL1-1 (version 3). Version 1 and 2 outputs are in their earlier-v1 and earlier-v2 folders.
- Same 81 ZMM D128 PU200 events as before, pre5 + #52259, lostFixes=1.
- 1 thread each, run 10:38-10:43 PT.

## What it does
- Each muhltL3Muons muon gets two fits, both with the release global refit's fitter (hltESPL3MuKFTrajectoryFitter):
  - a standalone fit through the DT 1D and CSC 2D hits of one segment per matched chamber
  - a combined fit through the tracker track's hits plus those hits
- Hits are ordered by where their detector plane crosses the straight line along the track.
- The tracks are written by MuonTrackLoader with smoothing, as in hltPhase2L3GlbMuon.
- The muon copy gets outerTrack and globalTrack, type Global | StandAlone | Tracker | Phase2Muon, and BestInChamberByDR | BelongsToTrackByDR on the chosen segment of each matched chamber.
- The p4 stays the tracker track.

## Two fixes found by instrumenting (GFDEBUG lines, /ceph/users/yagil/muhlt/menu-v1-52259/globalfit-debug10-fixL1-1)
1. Hit order (version 2).
   - Version 1 sorted hits by distance from the origin. DT 1D hits and outer-tracker strip hits carry the wire or strip centre as position, so hits came out of order.
   - The KF fitter stops silently at the first backward step. One combined fit stopped at r = 52 cm inside the tracker, which made the 16 global tracks with 0 muon hits.
   - Ordering along the track fixed every case in the 10 debug events.
2. One segment per chamber (version 3).
   - 6 barrel muons with 3 or 4 chambers had 4 to 8 segments: two segments of one chamber went into the same fit.
   - That gave chi2/ndof 13 to 12460 for the global and 23 to 19700 for the standalone fit.
   - Version 3 fits only the segment closest to the track's extrapolated position in each chamber, and marks that one as the chamber's best.

## Checks
- Fits: with the stored L1, 114 of 114 muons get a standalone and a global track. With the fixed L1, 126 of 126. No track was dropped by the loader.
- Path counts are unchanged by the new module (TrigReport, release and ours):
  - stored L1: 45/12/19 and 52/12/19
  - fixed L1: 55/26/44 and 57/26/44
  - Both equal the probe jobs without it.
- The p4 is unchanged. The matched pT of muhltGlobalMuons equals that of muhltL3Muons, 96 of 96 and 105 of 105 (version 1, the p4 code has not changed since).

## PF tests on generator-matched muons (prompt, pT > 20, |eta| < 2.4, dR < 0.01)
| PF test | release barrel | release endcap | muhlt barrel | muhlt endcap |
|---|---|---|---|---|
| stored L1, matched N | 25 | 47 | 49 | 47 |
| PF muon (isMuon) | 21 (84%) | 47 (100%) | 33 (67%) | 47 (100%) |
| PF loose muon | 22 (88%) | 40 (85%) | 44 (90%) | 45 (96%) |
| fixed L1, matched N | 56 | 47 | 57 | 48 |
| PF muon (isMuon) | 47 (84%) | 47 (100%) | 42 (74%) | 48 (100%) |
| PF loose muon | 49 (88%) | 40 (85%) | 52 (91%) | 46 (96%) |
Before the global fit, muhlt was 0 in every cell. Full tables: out/globalfit_probe_v3_fixL1-0.txt and -1.txt. Per muon: out/globalfit_probe_v3_fixL1-*_muons.csv.
Barrel PF muon with the fixed L1 was 27 in version 1 (out/globalfit_probe_fixL1-1.txt) and 37 in version 2 (out/globalfit_probe_v2_fixL1-1.txt).

## What is left in the barrel
- With the fixed L1, 15 barrel muons of ours fail GlobalTight. 14 of them have only 2 arbitrated chambers, and PF's rule for a tracker muon needs more than 2 (or TM2DCompatibility, which never passes in the barrel). The release fails the same rule for all its 9 barrel failures.
- So the gap is in the chamber count: ours has 14 muons with 2 chambers out of 57, the release 9 out of 56. With these counts the difference is not significant (about 1.1 sigma, binomial).
- Not yet looked into: why ours has more 2-chamber muons, for example a matching cut or chambers whose segments we do not match.

## CPU [M, one job each on a shared machine, NOT CHECKED]
| module | stored L1, ms per event where muhltL3Muons ran | fixed L1 |
|---|---|---|
| muhltGlobalMuons (ours, two fits per muon) | 2.3 | 2.3 |
| hltPhase2L3GlbMuon (release combined fit) | 2.2 | 2.9 |
muhltL3Muons ran in 58 and 64 of 81 events. Our module's time per job event, 1.62 and 1.79 ms, is divided by those fractions.
