Tue 15 Dec 2026 13:55 PT
Model Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works/SKILL.md, 19932 bytes, 15 Dec 2026 08:08. performance-comparison-method and code-and-jobs also loaded.

# Blind recomputation of cut sets K, M, R, T

Computed only from DEFINITIONS.md, cut_K.csv, signal/ and minbias/. No number of the other computation was seen. All numbers below are measured from the saved tables. Odd events unless said otherwise.

## Checks of this code
- A second, row by row implementation of the counting (code/slowcheck.py, plain python) gives the same counts for K, M, R and T f=0.99, all and tagged. It reads the cut csv files of the first one.
- A plain python derivation (code/slowderive.py) reproduces 4 direct cells and 2 pooled-source steps of the cuts. The other cells were not derived twice.
- Three tracks were printed segment by segment and checked by hand. Each has segments in one station only (det 2 st 1), so the hand check tests the cut logic and the same-segment rule. The sum over stations is tested by the row by row code.
- The sum of the 15 cells in table 2 equals table 1 for every set.

## Ambiguities and the reading taken
Each line gives the effect on table 1 (found muons / background) of the other reading.
1. Reference muons in the 3-4 bin when choosing q. Taken tp_pt > 3. With tp_pt down to 2 only tagged T f=0.99 changes, from 2857 / 412 to 2858 / 422 (3-4 endcap q goes from 0.99 to 0.9925).
2. Two own segments with the same smallest x. Taken the first in the file. Taking the smallest or largest y first moves muons by at most 7 and background by at most 3 (largest: tagged T f=0.95 2780 becomes 2787 or 2782). K does not change.
3. Cy of a pooled source. Taken x < Cx of the cell itself. Using the Cx of the pooled source changes no count in table 1.
4. "Best segment among those with has_v = 1 and x < Cx". Taken as the smallest-x measuring segment. Using the overall best segment only if it measures changes no count in table 1.
5. A cell with no Cx entries in any source (det 1 st 4, track pT 3-4, all regions). The definitions give a rule for y only. Taken no x cut. Making the station never pass changes no count in table 1.
6. Prompt-muon tracks in minbias. Taken as counted in the background, as the definition says tracks. Leaving them out lowers the background by 1 for K and by 2 for every other set, all and tagged.
7. The 200 entry threshold for Cy is applied to the entries after x < Cx. Entries with undefined x are dropped from Cx and those with undefined y from Cy. The alternative (count before the x cut) was not run.
8. Tagged efficiency. The denominator stays all muons with tp_pt > 3.
9. Table 2 for muons uses BsToMuMu. Table 4 is given pooled over stations and per station.
10. f=1 in 4-5 endcap. No q reaches R, so q = 0.999 is used by the rule, with k 299 against 300 (all) and 277 against 278 (tagged).
11. Clopper-Pearson treats muons as independent, although events hold two or more. Bootstrap uses 5000 resamplings of the 2750 odd events, seed 1. Intervals of different sets are strongly correlated, since the events are the same. No paired interval was computed.

## What looks odd in the data
- u stops at 50 in all files (largest 49.9999). Many loose u cuts of M and R sit close to it (3-4 endcap det 2 st 4 45.2, 3-4 all regions det 1 st 1 49.4), as do the low p quantiles of u in table 4. Those quantiles are of the truncated distribution, so the true ones can be larger.
- 1886 signal muon tracks have a track number but are absent from tracks.csv.gz, 1828 of them with tp_pt < 4 in barrel or overlap (1802) or endcap (26). They are counted as not found. 68 further muons have no track. Among the odd BsToMuMu muons with tp_pt > 3 it is 331 and 15 of 3720.
- 17 tracks flagged is_true_muon_track = 1 have no row in muons.csv.gz. They enter the cut derivation when even. 4 entries of table 4 were dropped for this reason.
- 554 signal and 285 minbias segment rows are exact duplicates. They do not change any station decision.
- s reaches 1097 and t 994 in the signal. s is undefined in 427 signal rows. 2 signal rows have has_v = 1 and t undefined.
- Few entries set some cuts. 3-4 det 1 st 3 has 22 entries in all regions together, 3-4 det 1 st 2 has 158, 4-5 det 1 st 3 has 190, 4-5 det 1 st 4 has 51.
- Keys are unique, event numbers agree between tables, regions agree with tp_eta, has_v is 0 for all of det 1 st 4.

## Results

### 1. All tracks. BsToMuMu odd events, tp_pt > 3. MinBias 2750 odd events, track pT > 3

| set | muons k of n | efficiency | 68% CP | background tracks | per event | 68% bootstrap |
|---|---|---|---|---|---|---|
| K | 2995 of 3720 | 0.8051 | 0.7984 to 0.8117 | 3135 | 1.1400 | 1.1175 to 1.1629 |
| M | 3091 of 3720 | 0.8309 | 0.8245 to 0.8371 | 4461 | 1.6222 | 1.5960 to 1.6495 |
| R | 3080 of 3720 | 0.8280 | 0.8215 to 0.8342 | 3366 | 1.2240 | 1.2015 to 1.2473 |
| T f=1 | 3071 of 3720 | 0.8255 | 0.8191 to 0.8318 | 1231 | 0.4476 | 0.4345 to 0.4607 |
| T f=0.99 | 3054 of 3720 | 0.8210 | 0.8145 to 0.8273 | 1015 | 0.3691 | 0.3575 to 0.3811 |
| T f=0.98 | 3038 of 3720 | 0.8167 | 0.8101 to 0.8231 | 937 | 0.3407 | 0.3291 to 0.3524 |
| T f=0.95 | 2983 of 3720 | 0.8019 | 0.7951 to 0.8085 | 726 | 0.2640 | 0.2542 to 0.2742 |

### 1. Tagged tracks (in_tag = 1). BsToMuMu odd events, tp_pt > 3. MinBias 2750 odd events, track pT > 3

| set | muons k of n | efficiency | 68% CP | background tracks | per event | 68% bootstrap |
|---|---|---|---|---|---|---|
| K | 2807 of 3720 | 0.7546 | 0.7473 to 0.7617 | 562 | 0.2044 | 0.1953 to 0.2127 |
| M | 2885 of 3720 | 0.7755 | 0.7685 to 0.7824 | 643 | 0.2338 | 0.2240 to 0.2433 |
| R | 2876 of 3720 | 0.7731 | 0.7660 to 0.7800 | 576 | 0.2095 | 0.2004 to 0.2182 |
| T f=1 | 2872 of 3720 | 0.7720 | 0.7650 to 0.7790 | 442 | 0.1607 | 0.1527 to 0.1684 |
| T f=0.99 | 2857 of 3720 | 0.7680 | 0.7609 to 0.7750 | 412 | 0.1498 | 0.1422 to 0.1575 |
| T f=0.98 | 2840 of 3720 | 0.7634 | 0.7563 to 0.7705 | 406 | 0.1476 | 0.1400 to 0.1549 |
| T f=0.95 | 2780 of 3720 | 0.7473 | 0.7400 to 0.7545 | 367 | 0.1335 | 0.1265 to 0.1404 |

### 2a. BsToMuMu muons found, k (efficiency, 68% CP interval, in %), true pT and true region

| pT | region | n | K | M | R | T f=1 | T f=0.99 | T f=0.98 | T f=0.95 |
|---|---|---|---|---|---|---|---|---|---|
| 3-4 | barrel | 402 | 66 (16.4, 14.5 to 18.5) | 99 (24.6, 22.4 to 27.0) | 99 (24.6, 22.4 to 27.0) | 97 (24.1, 21.9 to 26.5) | 97 (24.1, 21.9 to 26.5) | 97 (24.1, 21.9 to 26.5) | 93 (23.1, 21.0 to 25.4) |
| 3-4 | overlap | 224 | 58 (25.9, 22.9 to 29.2) | 78 (34.8, 31.5 to 38.3) | 78 (34.8, 31.5 to 38.3) | 77 (34.4, 31.1 to 37.8) | 77 (34.4, 31.1 to 37.8) | 77 (34.4, 31.1 to 37.8) | 77 (34.4, 31.1 to 37.8) |
| 3-4 | endcap | 480 | 454 (94.6, 93.3 to 95.6) | 458 (95.4, 94.3 to 96.4) | 457 (95.2, 94.0 to 96.2) | 455 (94.8, 93.6 to 95.8) | 453 (94.4, 93.1 to 95.4) | 451 (94.0, 92.7 to 95.1) | 437 (91.0, 89.5 to 92.4) |
| 4-5 | barrel | 278 | 193 (69.4, 66.4 to 72.3) | 217 (78.1, 75.3 to 80.6) | 217 (78.1, 75.3 to 80.6) | 214 (77.0, 74.2 to 79.6) | 213 (76.6, 73.8 to 79.2) | 211 (75.9, 73.1 to 78.5) | 206 (74.1, 71.2 to 76.8) |
| 4-5 | overlap | 135 | 92 (68.1, 63.6 to 72.4) | 105 (77.8, 73.6 to 81.5) | 105 (77.8, 73.6 to 81.5) | 110 (81.5, 77.5 to 84.9) | 110 (81.5, 77.5 to 84.9) | 110 (81.5, 77.5 to 84.9) | 109 (80.7, 76.7 to 84.2) |
| 4-5 | endcap | 349 | 344 (98.6, 97.6 to 99.2) | 346 (99.1, 98.3 to 99.6) | 342 (98.0, 96.9 to 98.7) | 343 (98.3, 97.3 to 99.0) | 340 (97.4, 96.3 to 98.3) | 338 (96.8, 95.6 to 97.8) | 332 (95.1, 93.7 to 96.3) |
| 5-10 | barrel | 512 | 486 (94.9, 93.8 to 95.9) | 487 (95.1, 94.0 to 96.1) | 487 (95.1, 94.0 to 96.1) | 483 (94.3, 93.1 to 95.4) | 480 (93.8, 92.5 to 94.8) | 477 (93.2, 91.9 to 94.3) | 473 (92.4, 91.0 to 93.6) |
| 5-10 | overlap | 258 | 234 (90.7, 88.5 to 92.5) | 238 (92.2, 90.2 to 93.9) | 237 (91.9, 89.8 to 93.6) | 235 (91.1, 88.9 to 92.9) | 235 (91.1, 88.9 to 92.9) | 235 (91.1, 88.9 to 92.9) | 235 (91.1, 88.9 to 92.9) |
| 5-10 | endcap | 645 | 640 (99.2, 98.7 to 99.6) | 640 (99.2, 98.7 to 99.6) | 638 (98.9, 98.3 to 99.3) | 629 (97.5, 96.7 to 98.1) | 623 (96.6, 95.7 to 97.3) | 620 (96.1, 95.2 to 96.9) | 612 (94.9, 93.9 to 95.8) |
| 10-200 | barrel | 185 | 178 (96.2, 94.2 to 97.6) | 174 (94.1, 91.8 to 95.8) | 174 (94.1, 91.8 to 95.8) | 177 (95.7, 93.6 to 97.2) | 175 (94.6, 92.4 to 96.3) | 173 (93.5, 91.2 to 95.3) | 166 (89.7, 87.0 to 92.0) |
| 10-200 | overlap | 77 | 75 (97.4, 94.1 to 99.1) | 74 (96.1, 92.5 to 98.2) | 74 (96.1, 92.5 to 98.2) | 77 (100.0, 97.6 to 100.0) | 77 (100.0, 97.6 to 100.0) | 77 (100.0, 97.6 to 100.0) | 75 (97.4, 94.1 to 99.1) |
| 10-200 | endcap | 175 | 175 (100.0, 99.0 to 100.0) | 175 (100.0, 99.0 to 100.0) | 172 (98.3, 96.6 to 99.2) | 174 (99.4, 98.1 to 99.9) | 174 (99.4, 98.1 to 99.9) | 172 (98.3, 96.6 to 99.2) | 168 (96.0, 93.9 to 97.5) |
| 3-4 | all | 1106 | 578 (52.3, 50.7 to 53.8) | 635 (57.4, 55.9 to 58.9) | 634 (57.3, 55.8 to 58.8) | 629 (56.9, 55.3 to 58.4) | 627 (56.7, 55.2 to 58.2) | 625 (56.5, 55.0 to 58.0) | 607 (54.9, 53.3 to 56.4) |
| 4-5 | all | 762 | 629 (82.5, 81.1 to 83.9) | 668 (87.7, 86.4 to 88.9) | 664 (87.1, 85.8 to 88.4) | 667 (87.5, 86.2 to 88.7) | 663 (87.0, 85.7 to 88.2) | 659 (86.5, 85.1 to 87.7) | 647 (84.9, 83.5 to 86.2) |
| 5-10 | all | 1415 | 1360 (96.1, 95.5 to 96.6) | 1365 (96.5, 95.9 to 97.0) | 1362 (96.3, 95.7 to 96.8) | 1347 (95.2, 94.6 to 95.8) | 1338 (94.6, 93.9 to 95.2) | 1332 (94.1, 93.4 to 94.8) | 1320 (93.3, 92.6 to 94.0) |
| 10-200 | all | 437 | 428 (97.9, 97.0 to 98.6) | 423 (96.8, 95.7 to 97.6) | 420 (96.1, 94.9 to 97.0) | 428 (97.9, 97.0 to 98.6) | 426 (97.5, 96.5 to 98.2) | 422 (96.6, 95.5 to 97.4) | 409 (93.6, 92.2 to 94.8) |
| all | barrel | 1377 | 923 (67.0, 65.7 to 68.3) | 977 (71.0, 69.7 to 72.2) | 977 (71.0, 69.7 to 72.2) | 971 (70.5, 69.2 to 71.8) | 965 (70.1, 68.8 to 71.3) | 958 (69.6, 68.3 to 70.8) | 938 (68.1, 66.8 to 69.4) |
| all | overlap | 694 | 459 (66.1, 64.2 to 68.0) | 495 (71.3, 69.5 to 73.1) | 494 (71.2, 69.4 to 72.9) | 499 (71.9, 70.1 to 73.6) | 499 (71.9, 70.1 to 73.6) | 499 (71.9, 70.1 to 73.6) | 496 (71.5, 69.7 to 73.2) |
| all | endcap | 1649 | 1613 (97.8, 97.4 to 98.2) | 1619 (98.2, 97.8 to 98.5) | 1609 (97.6, 97.1 to 98.0) | 1601 (97.1, 96.6 to 97.5) | 1590 (96.4, 95.9 to 96.9) | 1581 (95.9, 95.3 to 96.4) | 1549 (93.9, 93.3 to 94.5) |

### 2b. MinBias background tracks found (per event times 1000, 68% bootstrap), track pT and track region

| pT | region | K | M | R | T f=1 | T f=0.99 | T f=0.98 | T f=0.95 |
|---|---|---|---|---|---|---|---|---|
| 3-4 | barrel | 25 (9.1, 7.3 to 10.9) | 31 (11.3, 9.1 to 13.1) | 31 (11.3, 9.1 to 13.1) | 31 (11.3, 9.1 to 13.1) | 31 (11.3, 9.1 to 13.1) | 31 (11.3, 9.1 to 13.1) | 31 (11.3, 9.1 to 13.1) |
| 3-4 | overlap | 31 (11.3, 9.1 to 13.1) | 49 (17.8, 15.3 to 20.4) | 49 (17.8, 15.3 to 20.4) | 45 (16.4, 13.8 to 18.9) | 45 (16.4, 13.8 to 18.9) | 45 (16.4, 13.8 to 18.9) | 43 (15.6, 13.1 to 17.8) |
| 3-4 | endcap | 2011 (731.3, 714.2 to 748.7) | 3180 (1156.4, 1134.9 to 1178.5) | 2552 (928.0, 909.1 to 947.6) | 850 (309.1, 297.8 to 320.4) | 660 (240.0, 230.5 to 249.8) | 600 (218.2, 209.5 to 227.3) | 430 (156.4, 149.1 to 164.0) |
| 4-5 | barrel | 39 (14.2, 12.0 to 16.4) | 50 (18.2, 15.6 to 20.7) | 50 (18.2, 15.6 to 20.7) | 52 (18.9, 16.4 to 21.5) | 47 (17.1, 14.5 to 19.6) | 44 (16.0, 13.5 to 18.2) | 37 (13.5, 11.3 to 15.6) |
| 4-5 | overlap | 9 (3.3, 2.2 to 4.4) | 15 (5.5, 4.0 to 6.9) | 15 (5.5, 4.0 to 6.9) | 15 (5.5, 4.0 to 6.9) | 14 (5.1, 3.6 to 6.5) | 14 (5.1, 3.6 to 6.5) | 14 (5.1, 3.6 to 6.5) |
| 4-5 | endcap | 537 (195.3, 186.5 to 204.4) | 717 (260.7, 250.9 to 271.6) | 398 (144.7, 137.1 to 152.7) | 112 (40.7, 36.7 to 44.7) | 96 (34.9, 31.3 to 38.5) | 91 (33.1, 29.5 to 36.7) | 64 (23.3, 20.4 to 26.2) |
| 5-10 | barrel | 48 (17.5, 14.9 to 20.0) | 51 (18.5, 16.0 to 21.1) | 51 (18.5, 16.0 to 21.1) | 49 (17.8, 15.3 to 20.4) | 49 (17.8, 15.3 to 20.4) | 47 (17.1, 14.5 to 19.6) | 44 (16.0, 13.5 to 18.5) |
| 5-10 | overlap | 13 (4.7, 3.3 to 6.2) | 13 (4.7, 3.3 to 6.2) | 13 (4.7, 3.3 to 6.2) | 13 (4.7, 3.6 to 6.2) | 13 (4.7, 3.6 to 6.2) | 13 (4.7, 3.6 to 6.2) | 13 (4.7, 3.6 to 6.2) |
| 5-10 | endcap | 392 (142.5, 134.5 to 149.8) | 341 (124.0, 116.7 to 130.9) | 197 (71.6, 66.2 to 76.7) | 51 (18.5, 16.0 to 21.1) | 47 (17.1, 14.5 to 19.6) | 43 (15.6, 13.1 to 18.2) | 41 (14.9, 12.4 to 17.1) |
| 10-200 | barrel | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) |
| 10-200 | overlap | 2 (0.7, 0.4 to 1.1) | 1 (0.4, 0.0 to 0.7) | 1 (0.4, 0.0 to 0.7) | 2 (0.7, 0.4 to 1.1) | 2 (0.7, 0.4 to 1.1) | 2 (0.7, 0.4 to 1.1) | 2 (0.7, 0.4 to 1.1) |
| 10-200 | endcap | 27 (9.8, 8.0 to 11.6) | 12 (4.4, 3.3 to 5.5) | 8 (2.9, 1.8 to 4.0) | 10 (3.6, 2.5 to 4.7) | 10 (3.6, 2.5 to 4.7) | 6 (2.2, 1.5 to 2.9) | 6 (2.2, 1.5 to 2.9) |
| 3-4 | all | 2067 (751.6, 733.8 to 769.1) | 3260 (1185.5, 1164.0 to 1207.6) | 2632 (957.1, 937.8 to 977.1) | 926 (336.7, 325.5 to 348.4) | 736 (267.6, 257.8 to 277.8) | 676 (245.8, 236.4 to 255.3) | 504 (183.3, 175.3 to 191.3) |
| 4-5 | all | 585 (212.7, 203.3 to 222.2) | 782 (284.4, 274.2 to 295.3) | 463 (168.4, 160.4 to 176.7) | 179 (65.1, 60.0 to 70.2) | 157 (57.1, 52.4 to 61.8) | 149 (54.2, 49.5 to 58.9) | 115 (41.8, 37.8 to 45.8) |
| 5-10 | all | 453 (164.7, 156.4 to 172.7) | 405 (147.3, 139.3 to 154.9) | 261 (94.9, 88.7 to 100.7) | 113 (41.1, 37.5 to 44.7) | 109 (39.6, 36.0 to 43.3) | 103 (37.5, 33.8 to 41.1) | 98 (35.6, 32.0 to 39.3) |
| 10-200 | all | 30 (10.9, 9.1 to 12.7) | 14 (5.1, 3.6 to 6.5) | 10 (3.6, 2.5 to 4.7) | 13 (4.7, 3.3 to 6.2) | 13 (4.7, 3.3 to 6.2) | 9 (3.3, 2.2 to 4.4) | 9 (3.3, 2.2 to 4.4) |
| all | barrel | 113 (41.1, 37.1 to 45.1) | 133 (48.4, 44.0 to 52.4) | 133 (48.4, 44.0 to 52.4) | 133 (48.4, 44.0 to 52.4) | 128 (46.5, 42.2 to 50.5) | 123 (44.7, 40.4 to 48.7) | 113 (41.1, 37.1 to 45.1) |
| all | overlap | 55 (20.0, 17.5 to 22.5) | 78 (28.4, 25.1 to 31.6) | 78 (28.4, 25.1 to 31.6) | 75 (27.3, 24.0 to 30.2) | 74 (26.9, 23.6 to 29.8) | 74 (26.9, 23.6 to 29.8) | 72 (26.2, 22.9 to 29.1) |
| all | endcap | 2967 (1078.9, 1057.1 to 1101.1) | 4250 (1545.5, 1520.0 to 1572.4) | 3155 (1147.3, 1125.1 to 1169.8) | 1023 (372.0, 359.6 to 384.4) | 813 (295.6, 285.1 to 306.5) | 740 (269.1, 258.5 to 279.6) | 541 (196.7, 188.0 to 205.8) |

The bin above 200 GeV has 0 BsToMuMu muons and 0 background tracks for every set, in all three regions. For 0 counts in 2750 events the bootstrap gives 0 to 0, which is no real interval. The 84% Poisson upper limit is 1.84 tracks, or 0.00067 per event.

### 3. Other signal samples, all tracks, odd events, tp_pt > 3, k (efficiency, 68% CP, in %)

| sample | n | K | M | R | T f=1 | T f=0.99 | T f=0.98 | T f=0.95 |
|---|---|---|---|---|---|---|---|---|
| EtaBToJpsiJpsi | 233 | 187 (80.3, 77.3 to 82.9) | 198 (85.0, 82.3 to 87.4) | 197 (84.5, 81.8 to 87.0) | 197 (84.5, 81.8 to 87.0) | 196 (84.1, 81.4 to 86.6) | 191 (82.0, 79.1 to 84.6) | 185 (79.4, 76.4 to 82.1) |
| SingleMuPt1000 | 438 | 432 (98.6, 97.8 to 99.2) | 431 (98.4, 97.6 to 99.0) | 431 (98.4, 97.6 to 99.0) | 429 (97.9, 97.0 to 98.6) | 429 (97.9, 97.0 to 98.6) | 429 (97.9, 97.0 to 98.6) | 423 (96.6, 95.5 to 97.4) |
| Upsilon1S | 298 | 275 (92.3, 90.4 to 93.8) | 279 (93.6, 91.9 to 95.0) | 278 (93.3, 91.5 to 94.7) | 277 (93.0, 91.1 to 94.4) | 276 (92.6, 90.8 to 94.1) | 274 (91.9, 90.0 to 93.5) | 268 (89.9, 87.9 to 91.7) |
| WToMuNu | 329 | 322 (97.9, 96.7 to 98.7) | 326 (99.1, 98.2 to 99.6) | 325 (98.8, 97.8 to 99.4) | 326 (99.1, 98.2 to 99.6) | 326 (99.1, 98.2 to 99.6) | 318 (96.7, 95.3 to 97.6) | 308 (93.6, 92.0 to 95.0) |
| ZMM | 649 | 630 (97.1, 96.3 to 97.7) | 638 (98.3, 97.6 to 98.8) | 638 (98.3, 97.6 to 98.8) | 635 (97.8, 97.1 to 98.4) | 631 (97.2, 96.4 to 97.9) | 628 (96.8, 95.9 to 97.5) | 612 (94.3, 93.2 to 95.2) |
| ZpToMM_m6000 | 223 | 214 (96.0, 94.2 to 97.3) | 215 (96.4, 94.7 to 97.6) | 215 (96.4, 94.7 to 97.6) | 210 (94.2, 92.1 to 95.7) | 210 (94.2, 92.1 to 95.7) | 209 (93.7, 91.6 to 95.4) | 204 (91.5, 89.2 to 93.4) |

### 4. Endcap own segments, all signal events, track pT < 5, track |eta| >= 1.24

| station | p bin (GeV) | entries | 99.5% quantile of u | 99% quantile of s |
|---|---|---|---|---|
| all | 0-7 | 1158 | 46.402 | 2.359 |
| all | 7-10 | 2825 | 40.968 | 2.246 |
| all | 10-14 | 2925 | 27.271 | 2.135 |
| all | 14-20 | 1781 | 20.784 | 2.204 |
| all | >20 | 456 | 12.433 | 1.862 |
| 1 | 0-7 | 381 | 34.204 | 2.562 |
| 1 | 7-10 | 796 | 23.716 | 2.310 |
| 1 | 10-14 | 794 | 11.947 | 2.224 |
| 1 | 14-20 | 463 | 6.409 | 2.172 |
| 1 | >20 | 119 | 3.608 | 1.806 |
| 2 | 0-7 | 237 | 44.210 | 2.327 |
| 2 | 7-10 | 714 | 31.464 | 2.219 |
| 2 | 10-14 | 741 | 18.914 | 2.089 |
| 2 | 14-20 | 451 | 16.339 | 2.062 |
| 2 | >20 | 117 | 7.958 | 1.824 |
| 3 | 0-7 | 289 | 46.469 | 1.930 |
| 3 | 7-10 | 691 | 38.086 | 2.217 |
| 3 | 10-14 | 716 | 25.224 | 2.123 |
| 3 | 14-20 | 453 | 20.308 | 2.194 |
| 3 | >20 | 117 | 11.516 | 1.848 |
| 4 | 0-7 | 251 | 47.938 | 1.629 |
| 4 | 7-10 | 624 | 45.385 | 2.189 |
| 4 | 10-14 | 674 | 31.444 | 2.057 |
| 4 | 14-20 | 414 | 26.137 | 2.205 |
| 4 | >20 | 103 | 13.987 | 1.854 |

### Chosen q, all tracks. Even reference muons, k at the chosen q in brackets

| pT | region | n even | k of R | f=1 | f=0.99 | f=0.98 | f=0.95 |
|---|---|---|---|---|---|---|---|
| 3-4 | barrel | 440 | 116 | 0.995 (116) | 0.99 (115) | 0.99 (115) | 0.97 (111) |
| 3-4 | overlap | 203 | 74 | 0.97 (75) | 0.97 (75) | 0.97 (75) | 0.96 (71) |
| 3-4 | endcap | 495 | 466 | 0.995 (466) | 0.9925 (465) | 0.99 (460) | 0.975 (445) |
| 4-5 | barrel | 281 | 206 | 0.9965 (206) | 0.985 (204) | 0.98 (202) | 0.96 (196) |
| 4-5 | overlap | 127 | 100 | 0.985 (100) | 0.98 (99) | 0.975 (98) | 0.97 (95) |
| 4-5 | endcap | 305 | 300 | 0.999 (299) | 0.995 (297) | 0.9925 (295) | 0.97 (286) |
| 5-10 | barrel | 544 | 517 | 0.995 (519) | 0.99 (515) | 0.98 (507) | 0.97 (499) |
| 5-10 | overlap | 257 | 236 | 0.98 (236) | 0.98 (236) | 0.975 (233) | 0.97 (229) |
| 5-10 | endcap | 636 | 621 | 0.99 (622) | 0.985 (617) | 0.98 (613) | 0.97 (601) |
| 10-200 | barrel | 221 | 215 | 0.9965 (215) | 0.99 (214) | 0.98 (212) | 0.94 (205) |
| 10-200 | overlap | 97 | 97 | 0.995 (97) | 0.995 (97) | 0.995 (97) | 0.975 (93) |
| 10-200 | endcap | 263 | 263 | 0.995 (263) | 0.99 (262) | 0.97 (260) | 0.95 (254) |
| >200 | barrel | 136 | 132 | 0.985 (132) | 0.985 (132) | 0.985 (132) | 0.96 (127) |
| >200 | overlap | 80 | 76 | 0.99 (76) | 0.99 (76) | 0.97 (75) | 0.94 (73) |
| >200 | endcap | 190 | 186 | 0.99 (186) | 0.985 (185) | 0.95 (184) | 0.94 (180) |

### Chosen q, tagged tracks. Even reference muons, k at the chosen q in brackets

| pT | region | n even | k of R | f=1 | f=0.99 | f=0.98 | f=0.95 |
|---|---|---|---|---|---|---|---|
| 3-4 | barrel | 440 | 107 | 0.99 (107) | 0.99 (107) | 0.98 (105) | 0.96 (103) |
| 3-4 | overlap | 203 | 55 | 0.97 (56) | 0.97 (56) | 0.97 (56) | 0.97 (56) |
| 3-4 | endcap | 495 | 425 | 0.995 (425) | 0.99 (421) | 0.99 (421) | 0.97 (407) |
| 4-5 | barrel | 281 | 186 | 0.9925 (186) | 0.985 (185) | 0.975 (184) | 0.96 (180) |
| 4-5 | overlap | 127 | 92 | 0.985 (92) | 0.985 (92) | 0.98 (91) | 0.97 (88) |
| 4-5 | endcap | 305 | 278 | 0.999 (277) | 0.998 (277) | 0.9925 (273) | 0.97 (266) |
| 5-10 | barrel | 544 | 506 | 0.9965 (506) | 0.985 (501) | 0.975 (496) | 0.96 (482) |
| 5-10 | overlap | 257 | 225 | 0.985 (225) | 0.98 (224) | 0.975 (221) | 0.96 (214) |
| 5-10 | endcap | 636 | 597 | 0.99 (599) | 0.985 (594) | 0.98 (590) | 0.97 (580) |
| 10-200 | barrel | 221 | 209 | 0.99 (209) | 0.98 (207) | 0.975 (205) | 0.94 (200) |
| 10-200 | overlap | 97 | 96 | 0.995 (96) | 0.995 (96) | 0.995 (96) | 0.975 (92) |
| 10-200 | endcap | 263 | 249 | 0.995 (249) | 0.99 (248) | 0.97 (246) | 0.95 (240) |
| >200 | barrel | 136 | 130 | 0.985 (130) | 0.985 (130) | 0.985 (130) | 0.96 (125) |
| >200 | overlap | 80 | 73 | 0.99 (73) | 0.99 (73) | 0.97 (72) | 0.94 (70) |
| >200 | endcap | 190 | 175 | 0.99 (175) | 0.985 (174) | 0.95 (173) | 0.92 (167) |


## Files
out/cuts_M.csv, out/cuts_R.csv (with entries nx, ny and source index, 0 is the cell itself), out/cuts_T_f0.99_all.csv, out/cuts_T_f0.99_tagged.csv, out/cuts_T_allq.csv, out/chosen_q_all.csv, out/chosen_q_tagged.csv, out/table1.csv to table4.csv, out/variants.csv. Code in code/.

## Commands
All from check/ with 1 thread and nice 19, each under a minute, in the foreground.
bash run.sh qa, main, slowcheck, variants, variant_nox, repr, slowderive, mkreport (one call each). Each log is out/<name>.log. The full raw output of tables 2, 3 and 4 is in out/main.log.

## Raw output
### main.log, start
```
odd minbias events 2750
TABLE 1
      set    k    n     eff  eff_lo  eff_hi  bkg  bkg_per_ev    b_lo    b_hi  tagged
       K 2995 3720 0.80511 0.79840 0.81165 3135     1.14000 1.11745 1.16291       0
       M 3091 3720 0.83091 0.82454 0.83710 4461     1.62218 1.59600 1.64945       0
       R 3080 3720 0.82796 0.82154 0.83419 3366     1.22400 1.20145 1.24727       0
   T f=1 3071 3720 0.82554 0.81909 0.83180 1231     0.44764 0.43455 0.46073       0
T f=0.99 3054 3720 0.82097 0.81446 0.82730 1015     0.36909 0.35745 0.38109       0
T f=0.98 3038 3720 0.81667 0.81010 0.82306  937     0.34073 0.32909 0.35236       0
T f=0.95 2983 3720 0.80188 0.79513 0.80847  726     0.26400 0.25418 0.27418       0
       K 2807 3720 0.75457 0.74731 0.76169  562     0.20436 0.19527 0.21273       1
       M 2885 3720 0.77554 0.76849 0.78244  643     0.23382 0.22400 0.24327       1
       R 2876 3720 0.77312 0.76604 0.78004  576     0.20945 0.20036 0.21818       1
   T f=1 2872 3720 0.77204 0.76496 0.77898  442     0.16073 0.15273 0.16836       1
T f=0.99 2857 3720 0.76801 0.76088 0.77499  412     0.14982 0.14218 0.15745       1
T f=0.98 2840 3720 0.76344 0.75627 0.77047  406     0.14764 0.14003 0.15491       1
T f=0.95 2780 3720 0.74731 0.73999 0.75450  367     0.13345 0.12655 0.14036       1
CHOSEN q all 
  ptbin  region  n_even  k_R  q f=1  q f=0.99  q f=0.98  q f=0.95  k f=1  k f=0.99  k f=0.98  k f=0.95
   3-4  barrel     440  116 0.9950    0.9900    0.9900     0.970    116       115       115       111
   3-4 overlap     203   74 0.9700    0.9700    0.9700     0.960     75        75        75        71
   3-4  endcap     495  466 0.9950    0.9925    0.9900     0.975    466       465       460       445
   4-5  barrel     281  206 0.9965    0.9850    0.9800     0.960    206       204       202       196
   4-5 overlap     127  100 0.9850    0.9800    0.9750     0.970    100        99        98        95
   4-5  endcap     305  300 0.9990    0.9950    0.9925     0.970    299       297       295       286
  5-10  barrel     544  517 0.9950    0.9900    0.9800     0.970    519       515       507       499
  5-10 overlap     257  236 0.9800    0.9800    0.9750     0.970    236       236       233       229
  5-10  endcap     636  621 0.9900    0.9850    0.9800     0.970    622       617       613       601
10-200  barrel     221  215 0.9965    0.9900    0.9800     0.940    215       214       212       205
10-200 overlap      97   97 0.9950    0.9950    0.9950     0.975     97        97        97        93
10-200  endcap     263  263 0.9950    0.9900    0.9700     0.950    263       262       260       254
  >200  barrel     136  132 0.9850    0.9850    0.9850     0.960    132       132       132       127
  >200 overlap      80   76 0.9900    0.9900    0.9700     0.940     76        76        75        73
  >200  endcap     190  186 0.9900    0.9850    0.9500     0.940    186       185       184       180
CHOSEN q tagged 
  ptbin  region  n_even  k_R  q f=1  q f=0.99  q f=0.98  q f=0.95  k f=1  k f=0.99  k f=0.98  k f=0.95
   3-4  barrel     440  107 0.9900     0.990    0.9800     0.960    107       107       105       103
   3-4 overlap     203   55 0.9700     0.970    0.9700     0.970     56        56        56        56
   3-4  endcap     495  425 0.9950     0.990    0.9900     0.970    425       421       421       407
   4-5  barrel     281  186 0.9925     0.985    0.9750     0.960    186       185       184       180
   4-5 overlap     127   92 0.9850     0.985    0.9800     0.970     92        92        91        88
   4-5  endcap     305  278 0.9990     0.998    0.9925     0.970    277       277       273       266
  5-10  barrel     544  506 0.9965     0.985    0.9750     0.960    506       501       496       482
  5-10 overlap     257  225 0.9850     0.980    0.9750     0.960    225       224       221       214
  5-10  endcap     636  597 0.9900     0.985    0.9800     0.970    599       594       590       580
10-200  barrel     221  209 0.9900     0.980    0.9750     0.940    209       207       205       200
10-200 overlap      97   96 0.9950     0.995    0.9950     0.975     96        96        96        92
10-200  endcap     263  249 0.9950     0.990    0.9700     0.950    249       248       246       240
  >200  barrel     136  130 0.9850     0.985    0.9850     0.960    130       130       130       125
  >200 overlap      80   73 0.9900     0.990    0.9700     0.940     73        73        72        70
  >200  endcap     190  175 0.9900     0.985    0.9500     0.920    175       174       173       167

```
### variants.log
```
set                                                                 K            M            R        T f=1     T f=0.99    T f=0.98    T f=0.95
tagged variant                                                                                                                                   
0      default                                            2995 / 3135  3091 / 4461  3080 / 3366  3071 / 1231  3054 / 1015  3038 / 937  2983 / 726
       tie: smallest y first                              2995 / 3135  3091 / 4458  3080 / 3365  3071 / 1229  3054 / 1014  3039 / 937  2979 / 724
       tie: largest y first                               2995 / 3135  3091 / 4461  3080 / 3367  3072 / 1231  3054 / 1016  3038 / 937  2984 / 727
       Cy of a pooled source uses Cx of that source       2995 / 3135  3091 / 4461  3080 / 3366  3071 / 1231  3054 / 1015  3038 / 937  2983 / 726
       Cy from overall best segment only, if it measures  2995 / 3135  3091 / 4461  3080 / 3366  3071 / 1231  3054 / 1015  3038 / 937  2983 / 726
       working point muons tp_pt>2 in 3-4 bin             2995 / 3135  3091 / 4461  3080 / 3366  3071 / 1231  3054 / 1015  3038 / 937  2983 / 726
1      default                                             2807 / 562   2885 / 643   2876 / 576   2872 / 442   2857 / 412  2840 / 406  2780 / 367
       tie: smallest y first                               2807 / 562   2885 / 643   2876 / 576   2871 / 442   2857 / 412  2842 / 406  2787 / 367
       tie: largest y first                                2807 / 562   2885 / 643   2876 / 576   2872 / 442   2855 / 411  2839 / 406  2782 / 367
       Cy of a pooled source uses Cx of that source        2807 / 562   2885 / 643   2876 / 576   2872 / 442   2857 / 412  2840 / 406  2780 / 367
       Cy from overall best segment only, if it measures   2807 / 562   2885 / 643   2876 / 576   2872 / 442   2857 / 412  2840 / 406  2780 / 367
       working point muons tp_pt>2 in 3-4 bin              2807 / 562   2885 / 643   2876 / 576   2872 / 442   2858 / 422  2840 / 406  2780 / 367
bkg without prompt-muon tracks {'K': 3134, 'M': 4459, 'R': 3364, 'T f=1': 1229, 'T f=0.99': 1013, 'T f=0.98': 935, 'T f=0.95': 724} tagged {'K': 561, 'M': 641, 'R': 574, 'T f=1': 440, 'T f=0.99': 410, 'T f=0.98': 404, 'T f=0.95': 365}
q changes with tp_pt>2: tagged True f 0.99 3-4 endcap 0.99 -> 0.9925
exit 0

```
### variant_nox.log
```
cells without x entries (M): [('3-4', 'barrel', np.int64(1), np.int64(4)), ('3-4', 'overlap', np.int64(1), np.int64(4)), ('3-4', 'endcap', np.int64(1), np.int64(4))]
same, R: 3 T: [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3]
 tagged      set    k  k_default  bkg  bkg_default
      0        K 2995       2995 3135         3135
      0        M 3091       3091 4461         4461
      0        R 3080       3080 3366         3366
      0    T f=1 3071       3071 1231         1231
      0 T f=0.99 3054       3054 1015         1015
      0 T f=0.98 3038       3038  937          937
      0 T f=0.95 2983       2983  726          726
      1        K 2807       2807  562          562
      1        M 2885       2885  643          643
      1        R 2876       2876  576          576
      1    T f=1 2872       2872  442          442
      1 T f=0.99 2857       2857  412          412
      1 T f=0.98 2840       2840  406          406
      1 T f=0.95 2780       2780  367          367
chosen q, all, f=.99 [[0.99, 0.97, 0.9925], [0.985, 0.98, 0.995], [0.99, 0.98, 0.985], [0.99, 0.995, 0.99], [0.985, 0.99, 0.985]]
exit 0

```
### slowcheck.log
```
sig n 3720 {'K': (2995, 2807), 'M': (3091, 2885), 'R': (3080, 2876), 'T': (3054, 2858), 'TT': (3053, 2857)}
HAND ('BsToMuMu', '00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root', '3', '383') pt,tag (2.11845, False)
   st 2 1 u=1.7298 v=16.2442 s=0.478774 t=4.41511 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   st 2 1 u=11.603 v=111.686 s=3.21105 t=30.39 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   stations passing {'K': [('2', '1')], 'M': [('2', '1')], 'R': [('2', '1')], 'T': [('2', '1')], 'TT': [('2', '1')]}
HAND ('BsToMuMu', '00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root', '3', '393') pt,tag (2.67372, False)
   st 2 1 u=14.4085 v=2.44009 s=5.14019 t=0.823158 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   st 2 1 u=16.1405 v=27.8619 s=5.75896 t=9.71568 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   st 2 1 u=6.49747 v=6.681 s=2.31844 t=2.25939 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   st 2 1 u=6.38535 v=33.7498 s=2.27843 t=11.7976 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   stations passing {'K': [('2', '1')], 'M': [('2', '1')], 'R': [('2', '1')], 'T': [('2', '1')], 'TT': [('2', '1')]}
HAND ('BsToMuMu', '00916ac8-620f-4370-8ab7-ce7fa6aae2a3.root', '3', '395') pt,tag (3.497, True)
   st 2 1 u=3.95294 v=5.18066 s=1.94502 t=2.45979 has_v=1 own=0 K (30.67, 38.22) R (31.825060499999967, 36.47487999999997) T (2.3919327750000003, 5.941335550000054)
   stations passing {'K': [('2', '1')], 'M': [('2', '1')], 'R': [('2', '1')], 'T': [('2', '1')], 'TT': [('2', '1')]}
bkg {'K': (3135, 562), 'M': (4461, 643), 'R': (3366, 576), 'T': (1015, 419), 'TT': (966, 412)}
exit 0

```
### slowderive.log
```
R 3-4 endcap 2/1 (948, 31.825060499999967, 943, 36.47487999999997)
R 4-5 endcap 2/4 (288, 36.57013649999998, 286, 58.565837499999965)
R 5-10 endcap 1/1 pooled with overlap, Cx only (223, 25.271517999999972, 182, 125.67320999999994)
R 5-10 endcap 1/1 all regions, Cy source, own Cx (718, 30.81460099999995, 636, 119.82185000000023)
T q.9925 3-4 endcap 2/1 (948, 2.3919327750000003, 940, 5.941335550000054)
T q.99 10-200 barrel 1/2 (482, 3.6428467999999996, 439, 24.713860000000054)
exit 0

```
