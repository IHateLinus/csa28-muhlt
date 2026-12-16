# Light standalone muon, built from segments alone (15 Dec 2026). NOT CHECKED
Question. From the DT and CSC segments alone, without track, truth or L1, how many real muons do we find and how many fakes per event do we make?
Method. Header of code/light_sa.py. Rules for found, real and fake in the header of code/count.py. Rerun with code/run_all.sh (one process, about 2 minutes).
Table of constants out/constants.npz, readable copy out/constants.csv. Results on odd events out/odd, same on even events out/even. Candidates /ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz.

Found = candidate within dR < 0.2 of the true muon and candidate pT > 3 GeV. Fake = no true muon of the same crossing (signal or pileup) with pT > 2 GeV within dR < 0.2.

## Odd events, prompt true muons pT > 3 GeV, |eta| < 2.4, made within 1 cm
| BsToMuMu | muons | found, all segments | matched global track | matched track, or candidate from leftover segments |
|---|---|---|---|---|
| barrel | 1377 | 929 | 965 | 1044 |
| overlap | 694 | 487 | 499 | 547 |
| endcap | 1649 | 1482 | 1590 | 1631 |
| all | 3720 | 2898 | 3054 | 3222 |
| ZMM, all | 649 | 618 | 631 | 643 |

## Odd events, 2750 MinBias events, candidates per event, all regions
| | candidates | real, in time | fake | of the fakes, a muon of another crossing |
|---|---|---|---|---|
| all segments, pT > 3 | 1.202 +- 0.021 | 0.122 +- 0.007 | 1.080 +- 0.020 | 0.736 +- 0.016 |
| pT > 5 | 0.346 +- 0.011 | 0.042 +- 0.004 | 0.304 +- 0.011 | 0.244 +- 0.009 |
| pT > 10 | 0.062 +- 0.005 | 0.006 +- 0.001 | 0.056 +- 0.005 | 0.032 +- 0.003 |
| leftover segments, pT > 3 | 1.056 +- 0.020 | 0.035 +- 0.004 | 1.021 +- 0.019 | 0.710 +- 0.016 |
| pT > 5 | 0.300 +- 0.010 | 0.008 +- 0.002 | 0.292 +- 0.010 | 0.238 +- 0.009 |
| pT > 10 | 0.054 +- 0.004 | 0.001 +- 0.001 | 0.053 +- 0.004 | 0.031 +- 0.003 |

## Notes
- ms_* holds every segment of hltDt4DSegments and hltCscSegments (code loop without cut). All 1271323 DT and CSC matches of the tracks are found in it. GEM and ME0 segments are not in it.
- Leftover segments. Matched tracks are those of the release propagation, pull cut f = 0.99, at least 2 stations, pT > 3 GeV. 3054 BsToMuMu muons, equal to the checked number.
- My choices. dR < 0.2, true pT > 2 GeV for "real", windows at 99.5% per variable, chi2 < 10, cells with at least 40 true muons, ME3-ME4 pairs dropped, pT from the pair with the smallest expected error. All chosen on even events. Nothing was changed after looking at odd events.
- Looked at on even events before: chi2 cuts 6, 10, 20, 30, 50, and 25 muons per cell. Their files const-a to const-d and run-c, run-d in the /ceph folder, out/fit-d25.log and out/fit-d40.log are not used.
- The table was made with segments linked to true muons, and that link exists only for segments near a global track.
- The ntuple has no segment time, so muons of other crossings cannot be removed.
