# Prompt muon ID, track chi2 and SA against track momentum. 17 Dec 2026. NOT CHECKED
A. Yagil, 17 Dec, "carry chi2 / test both when we run this" and "sure for muon ID and a slide". Definitions in code/id.py. All muons of the tentative design (L1 tracker > 2 GeV plus L1 standalone), pT > 3, PU200. Cuts set on even events, numbers from odd events.
| kept, true muons | cut | BsToMuMu, N 3720 | Z, N 649 | fakes per MinBias event, N 2750 |
|---|---|---|---|---|
| no cut | | 83.6% | 99.1% | 6.6% |
| 99% | chi2/ndof < 2.04 | 82.6% | 98.9% | 6.0% |
| 99% | momentum difference < 4.15 sigma | 82.5% | 98.9% | 6.5% |
| 99% | both, 2.77 and 5.31 | 82.7% | 98.9% | 6.1% |
| 98% | chi2/ndof < 1.74 | 81.6% | 98.6% | 5.7% |
| 95% | chi2/ndof < 1.47 | 78.6% | 97.2% | 5.1% |
| 95% | momentum difference < 2.20 sigma | 79.8% | 97.8% | 6.1% |
| Release HLT, L1 tracker > 3.5 GeV in the event | | 78.7% | 95.5% | 9.4% |
chi2 < 2.04 loses 36 +- 6 BsToMuMu muons and removes 16 +- 4 of 181 fakes (even, 34 of 198). The momentum difference removes 2 +- 1.4 for 39 muons. Both together are not better than chi2 alone.
The fakes are mostly decays in flight, 87 of 181 (38 without a matched particle, 39 other particles, 10 true muons outside the cone or other crossings, 7 SA without a track). chi2 removes mainly tracks without a matched particle, 38 to 29. Of the 87 decays it removes 5.
Above 5 GeV the momentum difference separates fakes better, 0.73 +- 0.05 (0.5 = none), 40 fakes in both halves together. Too few to set a cut.
The baseline, 3109, 643 and 181, equals total.py of 2026-12-17-sa-with-track.
