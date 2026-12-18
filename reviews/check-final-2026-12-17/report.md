Time 16:35 PT, 17 Dec 2026 (read with `date`). Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, file date 1 Jan 1980 (the synced copy carries that timestamp).

# Independent recompute, check-final-2026-12-17

All six items are recomputed: P1, G1, G2, G3, J1 and J2. I used only DEFINITIONS.md, the npz lists and the ntuples. I read no study code, results, STATE, DESIGN or decks. The folder `reviews/check-final-2026-12-17/code` sits next to DEFINITIONS.md and I did not open it.

Every number below is [M]. It comes from my script on the inputs in /ceph/users/yagil/muhlt/check-final-2026-12-17. Rates carry a binomial standard error, sqrt(p(1-p)/N). Matching uses dR strictly below the cut.

## Input checks
- **Ntuples.** BsToMuMu has 5089 events (2542 odd), ZMM 853 (442 odd), MinBias 5500 (2750 odd), gun 4500 (2250 odd). The files are 45, 10, 55 and 9. All are run 1, and no (lumi, evt) pair repeats.
- **Event coverage.** Every event in every list exists in the ntuples. Lists described as odd hold no even events. `tracks` covers every odd event of each prompt sample (2542, 442, 2750).
- **Float32 link.** Every kind 0 or 1 l1muon has a track of equal float32 pT in its event (0 failures in all 3 samples).
- **Duplicates.** BsToMuMu l1muons has 1 exact duplicate row, (54, 168173). It is kind 1, so the kind-1 cleaning removes it. No other duplicate rows exist in tracks or l1muons.
- **Kind 2 muons.** All have chi2ndof nan (74/74, 14/14, 16/16), as described. No kind 0 or 1 muon has nan chi2. The only pT > 200 rows are kind 2 (BsToMuMu pT 426, ZMM pT 368), so "or pt > 200" changes nothing.
- **Track stations.** Values run from 0 to 5. Track minimum pT is 3.000.
- **gun.npz has an extra array, `offline`.** It has 28818 rows and 11 columns and is not in DEFINITIONS.md. I did not use it.
- **Gun events.** There are 9 files with pT ranges 3-10, 10-30 and 30-100, three files each. Every gun event has exactly 2 tp. The pairs look mirrored: same pT and dxy, opposite eta (examples in J2). The two muons of an event are therefore correlated, so the binomial errors in the gun are somewhat optimistic.
- **Release muons in the gun are almost absent.** Only 3 of 2250 odd events have any l3 muon, and there are only 4 l3 with pT > 3. The gun also has only 8 l1tkfix entries in total, while l1sa has 6548. G1's release column of about 0 follows directly from this. Either the release truly finds none of these displaced muons, or the l3 branch is not filled for this gun. Please confirm which.
- **Displaced candidates.** `cand_both_halves`, restricted to odd events, is identical to `cand` (1070 rows). In the gun `displaced` list, no row has kpt == 0 and 2064 rows have tpt > 0.

## P1, BsToMuMu (odd events, true muons found / true muons)
| objects | 3-4 | 4-5 | 5-10 | >10 | all |
|---|---|---|---|---|---|
| release | 531/1106 = 48.01±1.50% | 654/762 = 85.83±1.26% | 1329/1415 = 93.92±0.64% | 413/437 = 94.51±1.09% | 2927/3720 = 78.68±0.67% |
| L1 muons | 614/1106 = 55.52±1.49% | 675/762 = 88.58±1.15% | 1353/1415 = 95.62±0.54% | 431/437 = 98.63±0.56% | 3073/3720 = 82.61±0.62% |
| all muons | 691/1106 = 62.48±1.46% | 701/762 = 91.99±0.98% | 1374/1415 = 97.10±0.45% | 434/437 = 99.31±0.39% | 3200/3720 = 86.02±0.57% |
| L1 muons, release L1 condition | 537/1106 = 48.55±1.50% | 667/762 = 87.53±1.20% | 1350/1415 = 95.41±0.56% | 428/437 = 97.94±0.68% | 2982/3720 = 80.16±0.65% |
| all muons, release L1 condition | 598/1106 = 54.07±1.50% | 688/762 = 90.29±1.07% | 1369/1415 = 96.75±0.47% | 430/437 = 98.40±0.60% | 3085/3720 = 82.93±0.62% |

## P1, ZMM (all pT)
| objects | found / true |
|---|---|
| release | 620/649 = 95.53±0.81% |
| L1 muons | 642/649 = 98.92±0.41% |
| all muons | 646/649 = 99.54±0.27% |
| L1 muons, release L1 condition | 639/649 = 98.46±0.48% |
| all muons, release L1 condition | 643/649 = 99.08±0.38% |

## P1, MinBias (2750 odd events, fake objects by object pT)
| objects | <3 | 3-4 | 4-5 | 5-10 | >10 | all | per event |
|---|---|---|---|---|---|---|---|
| release | 0 | 153 | 81 | 25 | 0 | 259 | 0.0942 |
| L1 muons | 0 | 102 | 39 | 20 | 0 | 161 | 0.0585 |
| all muons | 0 | 129 | 44 | 23 | 0 | 196 | 0.0713 |
| L1 muons, release L1 condition | 0 | 58 | 37 | 14 | 0 | 109 | 0.0396 |
| all muons, release L1 condition | 0 | 72 | 42 | 16 | 0 | 130 | 0.0473 |

## G1, gun (2250 odd events, found / true muons by dxy in cm)
All 4326 true muons fall inside the dxy bins.

| found by | 0-5 | 5-20 | 20-50 | all |
|---|---|---|---|---|
| release (l3 pT>3, dR<1.0) | 4/464 = 0.86±0.43% | 0/1344 = 0.00% | 0/2518 = 0.00% | 4/4326 = 0.09±0.05% |
| displaced muon (dR<1.0) | 352/464 = 75.86±1.99% | 946/1344 = 70.39±1.25% | 1568/2518 = 62.27±0.97% | 2866/4326 = 66.25±0.72% |

## G2, true pT > 10 found by a displaced muon (N = 2184)
19 of these true muons have more than one displaced muon within 1.0. I took the nearest one. The highest-kpt one is the other reading, and it gives the same result.

| | spread | median of pT / true pT | bootstrap sd of spread |
|---|---|---|---|
| kpt | 0.3620 | 0.9804 | 0.0126 |
| tpt if tpt > 0, else kpt | 0.2144 | 0.9966 | 0.0097 |

- Share with tpt > 0 is 988/2184 = 45.24±1.07%.
- With the highest-kpt reading the numbers are 0.3630, 0.2167 and 987/2184.

## G3, MinBias, both halves (5500 events)
| displaced muon with kpt above | events | share | without the l1sa requirement (events) |
|---|---|---|---|
| 3 | 28 | 0.51±0.10% | 447 |
| 5 | 16 | 0.29±0.07% | 110 |
| 10 | 1 | 0.02±0.02% | 39 |
| 20 | 1 | 0.02±0.02% | 24 |

The l1sa-within-0.6 requirement dominates this rate. It cuts the events above 3 GeV from 447 to 28.

## J1, rule A against rule B
| sample | rule A | rule B |
|---|---|---|
| gun, dxy 0-5 | 388/464 = 83.62±1.72% | 374/464 = 80.60±1.84% |
| gun, dxy 5-20 | 974/1344 = 72.47±1.22% | 957/1344 = 71.21±1.24% |
| gun, dxy 20-50 | 1608/2518 = 63.86±0.96% | 1568/2518 = 62.27±0.97% |
| gun, all | 2970/4326 = 68.65±0.71% | 2899/4326 = 67.01±0.71% |
| BsToMuMu | 3206/3720 = 86.18±0.57% | 3206/3720 = 86.18±0.57% |
| ZMM | 646/649 = 99.54±0.27% | 646/649 = 99.54±0.27% |
| MinBias fakes (2750 odd events) | 196 (0.0713 per event) | 194 (0.0705 per event) |

- **What the fakes are made of.** Rule A has 138 L1 tracker muons, 20 L1 standalones with a track, 35 tracks without L1 and 3 standalones. Rule B has the same first three and 1 displaced muon. So rule B drops 3 standalone fakes and adds 1 displaced fake.
- **Gun.** The A minus B difference is 71 of 4326 true muons, all of them found by A only. These are paired differences, so they are not noise of the two separate rates. All 71 are listed in J2. 3 of them sit in the 0-5 bin as listed but are not counted in the table's 0-5 row: the table gives 388 - 374 = 14 while the list has 17 there. The table rows themselves are from the run output.
- **BsToMuMu.** There is 1 muon found by A only and 1 found by B only, so the totals are equal.
- **ZMM.** No muon differs.

## J2, true muons found by one rule only
**Gun.** 71 muons, all found by A only. Columns are (lumi, evt), true pT, dxy, eta.
- With true pT > 10, 8 muons:
  - (14,451) 25.12, 21.49, 1.814
  - (14,459) 22.74, 26.13, 1.243
  - (15,305) 28.5, 6.46, -1.321
  - (17,35) 65.06, 5.48, 1.892
  - (17,279) 93.6, 25.06, 2.156
  - (18,383) 40.82, 32.34, -2.026
  - (11,423) 9.36, 4.36 (this one is just below 10)
  - (13,65) 9.72, 33.29 (this one is just below 10)
- The rest have true pT from 3.2 to 7. All are from the pT 3-10 gun files (lumi 11-13), at all dxy. The full list with dxy and eta is in recompute.log, section J2.
- Several are both muons of one event, for example (11,445), (12,57), (13,175), (13,201), (13,245), (13,303) and (13,467).
- My reading of why, which I have not tested per muon: in the gun every object, including a standalone, matches within dR 1.0. Rule A finds these muons through a kind 2 standalone that rule B does not use, and no displaced muon that survives rule B lies within 1.0.

**BsToMuMu.**
- A only: (56,174427), true pT 4.21, eta -1.083, phi 2.359.
- B only: (22,67813), true pT 3.78, eta 0.974, phi -2.169.

**ZMM.** None.

## Ambiguities and the readings I used
1. **Release L1 condition rows.** These are counted as found AND event condition, over all true muons, so the denominator is unchanged.
2. **Muons without L1** are tracks not equal in float32 pT to a kind 0 or 1 L1 muon after the chi2 cut and the kind-1 cleaning. The other reading, all kind 0 or 1 l1muons before the cut, changes no event in any sample.
3. **Kind 2 against kind 0 cleaning** uses the kind 0 muons that pass the chi2 cut. I did not compute the other reading.
4. **The displaced-muon l1sa match** uses any l1sa entry in the event, with no pT or quality cut on it. This is the reading that matters most for G3.
5. **G2.** For a true muon with several displaced muons, I took the nearest. The highest-kpt alternative changes nothing material.
6. **Fake bins in MinBias** use object pT. Below 3 GeV I found 0 fakes in all sets.
7. **Displaced-muon veto inside rules A and B** uses dR 0.3 also in the gun. Only the matching to true muons uses 1.0 in the gun.

Not done: the alternative of point 3, and a per-muon breakdown of what rule A found each J2 muon with.

## Files and commands
Everything is in /home/users/yagil/csa28/exchange/muhlt/reviews/check-final-2026-12-17/check/. Nothing was committed or deleted.
- `read_ntuples.py` reads the needed ntuple branches with 8 processes and caches them as `nt_<sample>.pkl`.
- `recompute.py` is the main script. It wrote `results.txt` and `recompute.log`, which hold the full raw output, including all 71 gun J2 rows.
- `extra_checks.py` with `extra_checks.log` covers the duplicate row, the pT > 200 rows and the gun l3 and l1tkfix counts.
- `look_inputs.py` and `look_tree.py` were used to inspect the inputs.
- `recompute_draft0.py` is an abandoned draft, not used. I moved it aside because guard rail 3 blocks deletes.

Commands, run at nice 19 with the three thread variables set to 1:
`bash -c "source .../code/env.sh; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; nice -19 python3 $C/read_ntuples.py"`
→ BsToMuMu files 45 events 5089, ZMM 10/853, MinBias 55/5500, gun 9/4500.

`... nice -19 python3 $C/recompute.py > $C/recompute.log` → exit 0. It ran from 16:34:39 to 16:34:47. Key raw lines:
```
  all muons                  3-4: 691/1106 = 62.48 +- 1.46 % | ... | all: 3200/3720 = 86.02 +- 0.57 %
  displaced muon (dR<1.0)      0-5: 352/464 = 75.86 +- 1.99 % | 5-20: 946/1344 = 70.39 +- 1.25 % | 20-50: 1568/2518 = 62.27 +- 0.97 % | all: 2866/4326 = 66.25 +- 0.72 %
  nearest displaced muon: kpt spread 0.3620 (median 0.9804); tpt-else-kpt spread 0.2144 (median 0.9966); tpt>0 988/2184 = 45.24 +- 1.07 %
  events with a displaced muon kpt>3: 28/5500 = 0.51 +- 0.10 %   (without the l1sa requirement: 447)
  rule A 0-5: 388/464 = 83.62 +- 1.72 % | 5-20: 974/1344 = 72.47 +- 1.22 % | 20-50: 1608/2518 = 63.86 +- 0.96 % | all: 2970/4326 = 68.65 +- 0.71 %
  rule B 0-5: 374/464 = 80.60 +- 1.84 % | 5-20: 957/1344 = 71.21 +- 1.24 % | 20-50: 1568/2518 = 62.27 +- 0.97 % | all: 2899/4326 = 67.01 +- 0.71 %
[BsToMuMu] rule A 3206/3720 = 86.18 +- 0.57 % | rule B 3206/3720 = 86.18 +- 0.57 %
[ZMM] rule A 646/649 = 99.54 +- 0.27 % | rule B 646/649 = 99.54 +- 0.27 %
[MinBias] rule A fakes 196 in 2750 odd events (0.0713/event); by kind L1 tk mu 138, L1 sa+trk 20, standalone 3, trk no L1 35
[MinBias] rule B fakes 194 in 2750 odd events (0.0705/event); by kind L1 tk mu 138, L1 sa+trk 20, trk no L1 35, displaced 1
gun odd events with any l3: 3 l3 with pT>3: 4 l1sa total: 6548 l1tkfix: 8
```

Resources used: at most 8 processes for the ntuple read, then 1 process. Memory stayed well under 20 GB. CPU only.