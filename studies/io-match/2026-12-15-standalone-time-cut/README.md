# Standalone muon with a time cut, full sample (15 Dec 2026). CHECKED by blind recompute, 20:01 PT, all 156 cells equal (reviews/check-time-cut-2026-12-15/REPORT.md)
Question. With the segment time, how many fakes of the standalone muon go away, and how many of its muons stay?
Decided by A. Yagil, 15 Dec 17:23 PT: segments no track has claimed, pT above 5 GeV, segment time in the ntuples. Definitions in the header of code/time_cut.py. Rerun with code/run.sh, about 2 minutes plus 1 for the check of the ntuples.
Data. Ntuple v15, /ceph/users/yagil/muhlt/probe-v15-prod-v1, 150 files, 13707 events. All 215 branches of v14 are identical in all files (out/verify.log).
Set on even events. Window -6.8 to 6.8 ns, holds 99% of 2475 in-time candidates. On odd events it keeps 2569 of 2594. My choice was the 99% rule, fixed before looking at odd events. A window of +-12.5 ns gives the same result.

| odd events | release, L1 fixed | new | new + standalone, no time cut | new + standalone, time cut |
|---|---|---|---|---|
| BsToMuMu found of 3720 | 2927 | 3029 | 3081 | 3079 |
| ZMM found of 649 | 620 | 634 | 641 | 641 |
| fakes in 2750 MinBias events | 259 | 410 | 1219 | 422 |

Of 832 standalone candidates in MinBias 30 stay. Other crossings 658 to 1, no muon 151 to 11, real 23 to 18. The 5 real ones removed have times of 2 or 3 crossings away, so they are likely muons of another crossing next to a real one.
The track and release counts equal the final table (84 numbers). The release with the fixed L1 is taken from that table.
The check confirms that the 5 are muons of another crossing. No in-time muon is lost.
Limits named by the check. The simulated times are ideal, in data they will be wider, so +-12.5 ns is the safer window. The MinBias events share pileup. The same fake is seen in more than one event, so the errors on fakes are about 1.2 times sqrt(N) (code/repeated_pileup.py, NOT CHECKED).
Not done. The time cut on the tracks' own segments. The CPU time of the standalone.
Files. out/window.csv, found.csv, minbias.csv, candidates_odd.csv (one line per candidate), segment_hist.csv, run.log.
