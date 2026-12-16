# The decided standalone muon next to the matched track and the release HLT (15 Dec 2026). NOT CHECKED
Decided by A. Yagil 15 Dec 17:23 PT. Only segments no matched track has claimed, candidate pT above 5 GeV. Code code/leftover.py, its header has every rule. Output run.log, found.csv, minbias.csv, minbias_standalone.csv.
Odd events. 3720 BsToMuMu and 649 ZMM prompt true muons, pT > 3 GeV, |eta| < 2.4. 2750 MinBias events.

| | BsToMuMu found | ZMM found | real per MinBias event | fakes per MinBias event |
|---|---|---|---|---|
| release HLT | 2176 | 446 | 0.053 +- 0.004 | 0.079 +- 0.005 |
| track, pull cut | 3054 | 631 | 0.092 +- 0.006 | 0.284 +- 0.010 |
| the same + standalone | 3110 | 643 | 0.101 +- 0.006 | 0.576 +- 0.014 |
| track, pull and direction cut | 3015 | 628 | 0.091 +- 0.006 | 0.145 +- 0.007 |
| the same + standalone | 3082 | 641 | 0.101 +- 0.006 | 0.439 +- 0.013 |

What differs. The release starts from the L1 as released (with the barrel eta bug) and is seeded, ours uses no L1. Release and track are matched to truth within dR 0.05, the standalone within 0.2, because it has no tracker direction. The standalone starts at 5 GeV, the others at 3 GeV.
The release and track numbers are equal to those of studies/io-match/2026-12-15-proper-comparison.
