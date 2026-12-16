# chi2 cut of our standalone at 99.5% of the muons, barrel and overlap, pT 3-10 GeV. 16 Dec 2026. NOT CHECKED
Asked by A. Yagil, 16 Dec, "reevaluate cut value to allow 99.5% eff at this pT range."
Derived on even events of the 7 signal samples, counted on odd and even. Definitions in the header of code/chi2_cut.py. With cut 10 the earlier counts are reproduced (2810 and 151 even, 324 and 129 MinBias odd).

| even, smallest chi2 of the muon, pT 3-10 | muons | pass cut 10 | 99% cut | 99.5% cut (68% range) |
|---|---|---|---|---|
| barrel | 975 | 93.6% | 47 | 90 (58 to 158) |
| overlap | 486 | 93.4% | 38 | 44 (38 to 96) |
| endcap, not changed | 1528 | 99.4% | 8 | 12 (10 to 14) |
At 3 to 4 GeV cut 10 keeps 79% in the barrel and 73% in the overlap. A correct chi2 with 2 degrees of freedom has its 99.5% at 10.6. The endcap agrees. So the likely cause is that the expected errors are too small at low pT in barrel and overlap [I, not tested].

| time window on | odd, BsToMuMu of 3720 | odd, fakes in 2750 MinBias | even, of 3676 | even, fakes |
|---|---|---|---|---|
| cut 10 | 2837 | 129 | 2810 | 151 |
| cut 20 in barrel and overlap | 2872 | 130 | 2834 | 161 |
| 99% | 2879 | 135 | 2841 | 163 |
| 99.5% | 2874 | 136 | 2839 | 164 |
As designed (unclaimed segments, pT > 5), muons added to the tracks on odd events 50 with cut 10, 54 with 99.5%, fakes 12 and 13.
Of the 16 chi2 losses of the pilot 8 are found with the 99.5% cut. New cut only for pairs below 10 GeV, |eta| cells 0-0.8 and 0.8-1.2.
Files. out/run.log, derive.csv, count.csv, minchi2_even.npy.

## Chosen setup, 20 in the barrel only. 11:55 PT. NOT CHECKED
His words, "agree w 20 in barrel." Read as the barrel only, the overlap and endcap stay at 10. Pairs below 10 GeV, |eta| cell 0-0.8. code/barrel20.py, out/barrel20.log, out/barrel20.csv.
All segments, time window on. Odd 2837 to 2869 muons of 3720 (35 gained, 3 lost), fakes 129 to 133. Even 2810 to 2827 of 3676 (27 gained, 10 lost), fakes 151 to 157.
As designed (unclaimed segments, pT > 5), muons added to the tracks, odd 50 to 52 with 12 fakes in both, even 43 to 46 with 18 in both.
