Time 11:16 PT, 17 Dec 2026. Model Claude Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works SKILL.md, 19932 bytes, file date 1980-01-01 00:00.

**Broken rules.** None that I know of. I saw no expected number. Blindness is partial, because DEFINITIONS.md names the L1 branches and "standalone candidates", so the nature of B can be guessed from it.

**Main points**
- M4 finds more true muons than M1. BsToMuMu 3109 against 2927 of 3720 (+182 +- 18). ZMM 643 against 620 of 649 (+23 +- 5).
- M4 has fewer MinBias fakes than M1, 181 against 259 in 2750 events (-78 +- 17).
- M4 against M3 costs 31 more fakes (+31 +- 5.6), from 150 to 181.
- M2 finds slightly fewer BsToMuMu muons than M1 (-26 +- 12, 2.1 sigma), with far fewer fakes (104 against 259).
- **Unequal L1 condition in M4 - M1.** Every M1 muon is in an event with an l1tkfix muon of pt >= 3.5. M3 and the M3 part of M4 carry no L1 condition. See "What looks wrong", point 1.

**Input checks.** Odd events are 2542 BsToMuMu, 442 ZMM and 2750 MinBias. No duplicate events, and no list row without an event. All M3 muons were found as trk_* tracks (3463, 688, 403).

## C1. True muons found, all regions
| sample | tp_pt | true | M1 | M2 | M3 | M4 |
|---|---|---|---|---|---|---|
| BsToMuMu | >3 | 3720 | 2927 | 2901 | 2975 | 3109 |
| | 3-4 | 1106 | 531 | 522 | 596 | 621 |
| | 4-5 | 762 | 654 | 645 | 645 | 685 |
| | 5-10 | 1415 | 1329 | 1322 | 1322 | 1372 |
| | >10 | 437 | 413 | 412 | 412 | 431 |
| ZMM | >3 | 649 | 620 | 619 | 619 | 643 |
| | 3-4 | 4 | 3 | 3 | 3 | 3 |
| | 4-5 | 1 | 1 | 1 | 1 | 1 |
| | 5-10 | 10 | 9 | 9 | 9 | 10 |
| | >10 | 634 | 607 | 606 | 606 | 629 |

By region above 3, as true / M1 / M2 / M3 / M4:
- BsToMuMu barrel 1377/1000/983/988/1049, overlap 694/495/505/513/555, endcap 1649/1432/1413/1474/1505.
- ZMM barrel 239/227/228/228/238, overlap 108/102/101/101/105, endcap 302/291/290/290/300.

## C2. MinBias, 2750 events, fake / real objects
| object pT | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| >3 | 259 / 199 | 104 / 215 | 150 / 253 | 181 / 273 |
| 3-4 | 153 / 71 | 56 / 83 | 102 / 121 | 112 / 129 |
| 4-5 | 81 / 48 | 36 / 48 | 36 / 48 | 47 / 53 |
| 5-10 | 25 / 72 | 12 / 75 | 12 / 75 | 22 / 81 |
| >10 | 0 / 8 | 0 / 9 | 0 / 9 | 0 / 10 |

By region above 3, fake / real for M1, M2, M3, M4:
- barrel 43/71, 30/76, 31/78, 52/86
- overlap 27/36, 22/39, 27/46, 32/50
- endcap 189/92, 52/100, 92/129, 97/137

The 51 objects M4 adds to M3 split into 35 with a track (24 fake, 11 real) and 16 without (7 fake, 9 real).

## C3. Paired differences, all regions
Found true muons. The error is sqrt(gained + lost). Grouping by event gives nearly the same error.
| sample | tp_pt | M4-M3 | M2-M1 | M4-M1 |
|---|---|---|---|---|
| BsToMuMu | >3 | +134 +- 11.6 (3.60 +- 0.31 %) | -26 +- 12.1 (-0.70 +- 0.32 %) | +182 +- 17.6 (4.89 +- 0.47 %) |
| | 3-4 | +25 +- 5.0 | -9 +- 8.8 | +90 +- 12.7 |
| | 4-5 | +40 +- 6.3 | -9 +- 4.8 | +31 +- 7.3 |
| | 5-10 | +50 +- 7.1 | -7 +- 6.4 | +43 +- 8.5 |
| | >10 | +19 +- 4.4 | -1 +- 2.2 | +18 +- 4.7 |
| ZMM | >3 | +24 +- 4.9 (3.70 +- 0.75 %) | -1 +- 3.0 (-0.15 +- 0.46 %) | +23 +- 5.0 (3.54 +- 0.77 %) |
| | >10 | +23 +- 4.8 | -1 +- 3.0 | +22 +- 4.9 |

Gained / lost above 3: BsToMuMu M4-M3 134/0, M2-M1 60/86, M4-M1 246/64. ZMM 24/0, 4/5, 24/1.

MinBias objects. The error is from per-event differences, sqrt(sum d^2).
| kind | pT | M4-M3 | M2-M1 | M4-M1 |
|---|---|---|---|---|
| fake | >3 | +31 +- 5.6 | -155 +- 15.1 | -78 +- 17.0 |
| fake | 3-4 | +10 +- 3.2 | -97 +- 11.9 | -41 +- 13.7 |
| fake | 4-5 | +11 +- 3.3 | -45 +- 8.1 | -34 +- 8.6 |
| fake | 5-10 | +10 +- 3.2 | -13 +- 3.6 | -3 +- 4.6 |
| real | >3 | +20 +- 4.5 | +16 +- 5.7 | +74 +- 9.6 |

Between 5 and 10 GeV the fakes of M4 and M1 show no material difference.

## C4. New true muons (found by M4, not by M3)
| sample | tp_pt | new | trk pt>2 within 0.05 | l1tkfix pt>2 within 0.025 | search track within 0.05 |
|---|---|---|---|---|---|
| BsToMuMu | >3 | 134 | 130 | 22 | 124 |
| | 3-4 | 25 | 25 | 6 | 25 |
| | 4-5 | 40 | 38 | 7 | 36 |
| | 5-10 | 50 | 48 | 9 | 45 |
| | >10 | 19 | 19 | 0 | 18 |
| ZMM | >3 | 24 | 19 | 4 | 19 |

- BsToMuMu by region, in the same column order: barrel 61/60/9/58, overlap 42/39/10/37, endcap 31/31/3/29.
- ZMM by region: barrel 10/9/1/9, overlap 4/1/2/1, endcap 10/9/1/9.
- M1 already finds 22 of the 134 (BsToMuMu) and 4 of the 24 (ZMM).

## C5. pT over true pT, new BsToMuMu muons
| pT used | n | median | half of 16-84 % width |
|---|---|---|---|
| 1/abs(k), all new | 134 | 0.997 +- 0.013 | 0.118 +- 0.015 |
| 1/abs(k), only those with a track | 124 | 0.993 +- 0.014 | 0.119 +- 0.013 |
| track pT | 124 | 1.001 +- 0.001 | 0.0105 +- 0.0012 |

Errors are from a bootstrap. The bins and regions are in C5.csv.

## Readings taken, and what the other reading changes
1. **Smallest dphi within abs(deta) < 0.6, then the two cuts.** Accepting any l1sa inside 0.1 and 0.3 changes used candidates from 238 to 240 in BsToMuMu, and nothing in ZMM (39) or MinBias (51).
2. **MinBias truth has no eta or vertex cut**, as written. With abs(eta) < 2.4 and production radius < 1 cm, fakes / real become M1 274/184, M2 124/195, M3 178/225, M4 215/239. M4 - M1 fakes go from -78 to -59.
3. **The abs(deta) < 0.3 cap** overrides the overlap 3-5 window of 0.340.
4. **Bin edges.** Lower edges are inclusive, and the region boundary 1.24 counts as overlap. I did not test the other choice.
5. **"The search gives a track"** means the chosen track of any used candidate in the event. Dropping the L1 match condition gives the same counts.
6. **C5 candidate** is the added object nearest to the muon.

## What looks wrong or needs care
1. **The L1 condition differs between the lists.** M2 and M1 are like for like, M4 and M1 are not.
   - All 3709 + 755 + 458 M1 muons sit in events with an l1tkfix muon of pt >= 3.5. M4 adds candidates on an l1sa match, and keeps M3 with no L1 condition.
   - 61 of the true BsToMuMu muons counted for both M3 and M4 are in events with no L1 muon of either kind. So are 43 of their MinBias fakes and 33 of their real objects.
   - Without those events M4 has 3048 found in BsToMuMu and 138 fakes / 240 real in MinBias. ZMM is unchanged at 643. M4 - M1 is then +121 found instead of +182.
   - In events with the l1tkfix muon only, M4 finds 3016 in BsToMuMu and 640 in ZMM, with 123 fakes.
2. **M4 double counts some muons.** 45 of the 238 BsToMuMu additions lie within 0.2 of an M3 muon (10 within 0.05). 42 true muons are matched by more than one M4 object, against 2 for M3 and 6 for M1. In MinBias this is 7 true muons, against 1 for M3. C1 is not affected. The "real" count of M4 in C2 is inflated by a few.
3. **The 0.2 distance for candidates without a track is loose.** With 0.05 for every object, M4 finds 3104 instead of 3109 in BsToMuMu and 642 instead of 643 in ZMM, and M4 fakes rise from 181 to 190.
4. **The search is run on only part of the candidates.** The L1 match keeps 238 of 733 candidates in BsToMuMu and 51 of 189 in MinBias. Using all of S, M4 finds 3255 in BsToMuMu and 647 in ZMM, with 255 MinBias fakes instead of 181.
5. **Some fakes are near real muons of other bunch crossings**, 22 for M1, 13 for M3 and 26 for M4. They are counted as fake, as the definition says.
6. **Not tested.** I cannot tell from these files whether the windows were derived on other events than the odd ones used here. The lists are taken as given.

## Commands and raw output
All commands ran with 1 thread at nice 19. The main run took 19 s.
```
bash check/code/run.sh check/code/count.py  | tee check/out/count.log
bash check/code/run.sh check/code/sanity.py | tee check/out/sanity.log
bash check/code/run.sh check/code/gate.py   | tee check/out/gate.log
```
Raw output, main tables from count.log:
```
BsToMuMu: entries 5089, odd unique events 2542, duplicate odd 0 ... rows {'M1': 3709, 'M3': 3463, 'S': 733}
  S L1 matched 238, used with track 164, used without track 74
ZMM: entries 853, odd unique events 442 ... rows {'M1': 755, 'M3': 688, 'S': 82}
  S L1 matched 39, used with track 25, used without track 14
MinBias: entries 5500, odd unique events 2750 ... rows {'M1': 458, 'M3': 403, 'S': 189}
  S L1 matched 51, used with track 35, used without track 16
C1   sample region tp_pt true M1 M2 M3 M4
BsToMuMu all >3   3720 2927 2901 2975 3109
BsToMuMu all 3-4  1106  531  522  596  621
BsToMuMu all 4-5   762  654  645  645  685
BsToMuMu all 5-10 1415 1329 1322 1322 1372
BsToMuMu all >10   437  413  412  412  431
ZMM      all >3    649  620  619  619  643
C2   region pt events M1_fake M1_real M2_fake M2_real M3_fake M3_real M4_fake M4_real
all >3   2750 259 199 104 215 150 253 181 273
all 3-4  2750 153  71  56  83 102 121 112 129
all 4-5  2750  81  48  36  48  36  48  47  53
all 5-10 2750  25  72  12  75  12  75  22  81
all >10  2750   0   8   0   9   0   9   0  10
C3   diff err_pair err_event gain loss
BsToMuMu found all >3 M4-M3 134 11.58 11.75 134 0
BsToMuMu found all >3 M2-M1 -26 12.08 12.33  60 86
BsToMuMu found all >3 M4-M1 182 17.61 17.78 246 64
ZMM found all >3 M4-M3 24 4.899 4.899 24 0
ZMM found all >3 M2-M1 -1 3 3 4 5
ZMM found all >3 M4-M1 23 5 5 24 1
MinBias fake all >3 M4-M3   31  5.568  5.568 31 0
MinBias fake all >3 M2-M1 -155 13.75  15.07  17 172
MinBias fake all >3 M4-M1  -78 15.68  16.97  84 162
```
These lines are shortened from the log (some columns and wording dropped). The complete raw output, with every bin, C4 and C5, is in the log files.

**Files**, all in /home/users/yagil/csa28/exchange/muhlt/reviews/check-l1-standalone-2026-12-17/check
- code: run.sh, load.py, count.py, sanity.py, gate.py
- out: C1.csv, C2.csv, C2_truth_with_eta_vertex_cut.csv, C3.csv, C4.csv, C5.csv, count.log, sanity.log, gate.log

Nothing was committed to git and nothing was deleted.
