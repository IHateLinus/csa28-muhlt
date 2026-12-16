# Redesign of the light standalone muon, three steps. 16 Dec 2026. NOT CHECKED
Agreed by A. Yagil, 16 Dec, "agree w plan". Question. How many muons does a clean standalone still add to our tracks, at how many fakes?
Answer. Very few. With the station rule and the fixed L1 it adds 21 of 3720 muons and 0 fakes at pT > 5 (odd), 54 and 22 at pT > 3.
Base. Stored table and errors, chi2 cut 20 in the barrel below 10 GeV, 10 elsewhere.
Step 1. Segments more than 12.5 ns (half a crossing) from zero are dropped before pairing. No cut on the candidate time. Segments without a time (0.25%) are kept.
Step 2. The pair confirmed by the most other stations sets pT and direction, then the smallest error. A station confirms a pair if one of its segments passes with both. Grouping not changed. 3 options were looked at beyond the one of today.
Step 3. Segments claimed by a track that meets the station rule are removed first. New z table, scale 0.95.

| odd, fixed L1 for both | muons of 3720 | fakes in 2750 MinBias | ZMM of 649 |
|---|---|---|---|
| release final muons | 2927 | 259 | 620 |
| our tracks | 2981 | 167 | 619 |
| tracks + standalone, pT > 5 | 3002 | 167 | 623 |
| tracks + standalone, pT > 3 | 3035 | 189 | 623 |
| old rule, two stations everywhere, tracks | 2830 | 133 | 614 |
| old rule + standalone, pT > 5 | 2871 | 133 | 618 |

Frozen before the one odd run, out/frozen.txt. Definitions in the headers of code/sa.py, ana.py, step3.py. Run code/run_all.sh.
Files. out/step3_odd.csv and step3_even.csv (all cells), classes_*.csv (what the added and missed muons are), steps12_*.log, extra.log. Candidates in /ceph/users/yagil/muhlt/standalone-redesign-v1.
