# Kalman fit of the release on the segments of our displaced candidates. 17 Dec 2026. One pass column, ours and offline CHECKED (reviews/check-kalman-2026-12-17), wide start not
A. Yagil, 17 Dec, "check displaced numbers, KF, blind tests, displaced." Question. Does our simple fit cause the loss against offline?
code/cands.py our candidates and the segments our fit uses. code/Muhlt/KFSeg the plugin, built by build.sh in /ceph/users/yagil/muhlt/kfseg-v1. code/runall.sh the jobs. code/compare.py, paired.py the counts. Definitions in their headers.
Same candidates, same segments. Only q/pT differs. Odd events, displaced gun, dxy 20 to 50 cm, above a 20 GeV cut, difference to our fit paired.
| | muons | ours | Kalman, our fit as start, one pass | Kalman, start error 0.2/GeV, three passes | offline displaced |
|---|---|---|---|---|---|
| true 30-100, barrel | 299 | 282 | 280 (-2 +- 2) | 276 (-6 +- 3) | 281 (-1 +- 4) |
| true 30-100, overlap | 114 | 102 | 105 (+3 +- 2) | 99 (-3 +- 3) | 109 (+7 +- 3) |
| true 30-100, endcap | 403 | 297 | 325 (+28 +- 6) | 285 (-12 +- 8) | 332 (+35 +- 10) |
| true 10-20, all | 408 | 122 | 89 (-33 +- 8) | 71 (-51 +- 9) | 62 (-60 +- 10) |
Median of q/pT over true, true 30-100, all regions. Ours 0.78, Kalman 1.00 and 1.06, offline 1.06.
The one pass fit starts from our q/pT with 100% error, so it is pulled towards our value. The wide start is nearly free of it. A start at +20 GeV for every candidate gives 284 in the endcap, 265 in the barrel.
Not used. Three passes with errors x 100 (slots-kf3, all-kf3) end in a wrong solution for about 10% of the muons, start too loose.
Prompt gun, true 30-40, 928 muons. Ours 792, one pass 829 (+37 +- 9), wide start 779 (-13 +- 11), offline 826 (+34 +- 12). True 10-20 above 20 GeV, 870 muons, 237, 142, 122, 130.
Offline also uses RPC and GEM hits and its own pattern. Their part in the remaining difference is not measured. MinBias, pileup 200, 5500 events, segments left by our tracks, above 20 GeV. Ours 53, one pass 70 (+17 +- 7), with an L1 standalone muon 1 and 2. out/minbias-kf.csv, CHECKED.
