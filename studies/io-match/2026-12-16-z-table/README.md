# New z table for our track-to-segment matching. 16 Dec 2026. NOT CHECKED
Agreed by A. Yagil, 16 Dec, "agree w plan". Question. The blind check found our crossing point off along z in the inner DT. Fix it and count again.
Cause. The old form tan(lambda) = sinh(eta)(1 + b0 + b1 u^2 + b2 u^3), u = 1/pT, fitted without weights, followed the 3 to 5 GeV tracks and did not go to zero at high pT.
Fix. tan(lambda) = sinh(eta)(1 + b0 u^2 + b1 u^3 + b2 u^4), weight 1/(release y error), for position and direction. Same number of constants. Also filled now for |eta| < 0.1.
Miss in local y above 20 GeV, even events, median and half width in cm. MB1 14.2, 11.1 to 0.1, 0.3. MB2 9.9, 8.6 to 0.1, 0.3. ME2 0.1, 8.8 to 0.0, 0.1. Below 1 cm in the median in every station and pT bin (out/zfit.log).
Everything that depends on it was derived again on even events with the same rules (code/derive.py). The scale of the position cuts comes out at 0.90 by that rule (0.95 before, the two are 36 and 42 candidates from the target of 1079). Both are counted.

Station rule of A. Yagil, fixed L1. Muons found / fakes in 2750 MinBias events. The old row and the release equal the blind recompute.
| | odd, of 3720 | gained, lost | odd fakes | even, of 3676 | gained, lost | even fakes |
|---|---|---|---|---|---|---|
| release | 2927 | | 259 | not run | | |
| ours, old table | 2974 | | 178 | 2945 | | 186 |
| new table, scale 0.95 | 2981 | 9, 2 | 167 (-11 +- 3.9) | 2950 | 8, 3 | 180 (-6 +- 2.4) |
| new table, scale 0.90 | 2969 | 6, 11 | 173 (-5 +- 4.1) | 2934 | 6, 17 | 173 (-13 +- 3.9) |
ZMM, odd, release 620, all of ours 619 of 649.
Scale 0.95 chosen by A. Yagil, 16 Dec, ".95 is good".
Not done. The CMSSW module used for the timing still has the old form. Three |eta| bins (0.85 to 1.0) of the inner CSC ring table have no usable tracks and stay without a z correction.
Files. code/zfit.py, match.py, derive.py, count.py. out/tables-scale0.95.npz, tables.npz (0.90), count.csv, count.log. Run after source of two-paths-consistent/code/env.sh.
