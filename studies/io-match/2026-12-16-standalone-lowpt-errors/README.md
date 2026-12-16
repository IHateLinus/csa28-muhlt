# Low pT errors of the light standalone muon. 16 Dec 2026. NOT CHECKED
Asked by A. Yagil, 16 Dec, "look at fixing low pT errors". Question. Can one chi2 cut near 10 in all regions keep 99.5% of the muons?
Answer. No. The errors can be corrected, but 4% of the muons in barrel and overlap stay above 10. With fakes counted the corrected errors are no better than the barrel cut of 20.

Cause. The scattering error is taken as C1/pT^2. The muon has lost 2 to 4 GeV before it reaches the station, so the true error grows faster.
Correction. Covariance_mn = measured + C1_mn s_m s_n, s_m = (1/pT) / max(1 - E_m/pT, 0.25). E = 2.2, 2.7, 2.9, 3.8 GeV for MB1 to MB4, 2.0 for ME, used for |eta| < 1.4. dphi uses E of the inner station. C1 measured again. Beyond 1.4 nothing changes.
Starts. The fit of k is also started at k = +-0.28 and the smallest chi2 is kept, because it can end in a wrong solution.

| odd, time window on | BsToMuMu of 3720 | gained, lost against barrel 20 | fakes in 2750 MinBias | ZMM of 649 |
|---|---|---|---|---|
| cut 10 today | 2837 | 3, 35 | 129 | 612 |
| barrel 20 | 2869 | 0, 0 | 133 | 613 |
| errors of today, barrel 20, 3 starts | 2885 | 23, 7 | 135 | 613 |
| corrected errors, 3 starts, cut 10 | 2879 | 56, 46 | 137 | 615 |
| corrected errors, 3 starts, cuts 69.9 and 25.0 (99.5% on even) | 2866 | 72, 75 | 144 | 612 |

Derived on even events. Setups frozen in out/frozen.txt before the one run on odd events. 17 setups were looked at on even events.
Files. code/run_all.sh lists all steps. Logs of the same name in out/. Tables count_even*.csv, count_odd.csv. Corrected table out/constants_lowpt.npz and .csv. Pairs and all candidate tables in /ceph/users/yagil/muhlt/standalone-lowpt-errors-v1.
