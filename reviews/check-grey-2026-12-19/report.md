# Blind recompute, check-grey 2026-12-19

Time 19 Dec 2026 12:24 PT. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md 19932 bytes, file date 1 Jan 1980 (synced copy, no real mtime).

Blind. I read only DEFINITIONS.md, the two input folders P and I, and the ntuples named in P/files.txt (under /ceph/users/yagil/muhlt/probe-v15-prod-v1, read because files.txt points there). Code, logs and outputs are all in /ceph/users/yagil/muhlt/blind-2026-12-19-grey.
- code/read_ntuples.py reads 16 branches of the 110 non-gun ntuples into ntuples.pkl (log_read_ntuples.txt).
- code/part1.py gives Q1 and Q2 (part1.json, log_part1.txt). code/tables.py turns them into tables_part1.md.
- code/part2.py gives Q3 (log_part2.txt). Input checks are in log_checks.txt.
Errors are binomial, sqrt(p(1-p)/N). Fakes per 1000 events carry a Poisson error. All counts are [M] from the saved inputs.

## Inputs, odd events
Ntuple events: BsToMuMu 5089 (2542 odd), ZMM 853 (442 odd), MinBias 5500 (2750 odd). lumi,evt is unique in each sample and run is always 1. Every row of the prompt and displaced lists has odd evt and belongs to an ntuple event. The tracks list covers every odd event.

Objects built [M]:
| sample | release | L1 muons | muons without L1 | displaced muons | L1 muons failing the chi2ndof rule | kind 1 duplicates dropped | events with l1tkfix_pt >= 3.5 |
|---|---|---|---|---|---|---|---|
| BsToMuMu | 3709 | 3558 | 302 | 37 | 68 | 1 | 2179 of 2542 |
| ZMM | 755 | 706 | 31 | 7 | 7 | 0 | 408 of 442 |
| MinBias | 458 | 413 | 51 | 5 | 25 | 0 | 851 of 2750 |
Displaced chain (cand, then ok==1 and kpt>3, then l1sa within 0.6, then no muon with a track within 0.3): BsToMuMu 1839, 583, 105, 37. ZMM 222, 56, 21, 7. MinBias 1070, 239, 13, 5.
Every kind 0 or 1 L1 muon that passes found exactly one track with the same float32 pt. Its chi2ndof equals that track's chi2ndof in every case.

## Q1

**BsToMuMu, true muons found** (odd events: 2542). Each cell: found / N, then % found with binomial error.

| tp_pt bin (GeV) | N | R | L | All | L35 | All35 |
|---|---|---|---|---|---|---|
| 3-4 | 1106 | 531 (48.0 ± 1.5) | 617 (55.8 ± 1.5) | 694 (62.7 ± 1.5) | 540 (48.8 ± 1.5) | 601 (54.3 ± 1.5) |
| 4-5 | 762 | 654 (85.8 ± 1.3) | 674 (88.5 ± 1.2) | 701 (92.0 ± 1.0) | 667 (87.5 ± 1.2) | 688 (90.3 ± 1.1) |
| 5-10 | 1415 | 1329 (93.9 ± 0.6) | 1355 (95.8 ± 0.5) | 1376 (97.2 ± 0.4) | 1352 (95.5 ± 0.5) | 1371 (96.9 ± 0.5) |
| above 10 | 437 | 413 (94.5 ± 1.1) | 432 (98.9 ± 0.5) | 435 (99.5 ± 0.3) | 429 (98.2 ± 0.6) | 431 (98.6 ± 0.6) |
| all | 3720 | 2927 (78.7 ± 0.7) | 3078 (82.7 ± 0.6) | 3206 (86.2 ± 0.6) | 2988 (80.3 ± 0.7) | 3091 (83.1 ± 0.6) |

**ZMM, true muons found** (odd events: 442). Each cell: found / N, then % found with binomial error.

| tp_pt bin (GeV) | N | R | L | All | L35 | All35 |
|---|---|---|---|---|---|---|
| 3-4 | 4 | 3 (75.0 ± 21.7) | 3 (75.0 ± 21.7) | 3 (75.0 ± 21.7) | 3 (75.0 ± 21.7) | 3 (75.0 ± 21.7) |
| 4-5 | 1 | 1 (100.0 ± 0.0) | 1 (100.0 ± 0.0) | 1 (100.0 ± 0.0) | 1 (100.0 ± 0.0) | 1 (100.0 ± 0.0) |
| 5-10 | 10 | 9 (90.0 ± 9.5) | 10 (100.0 ± 0.0) | 10 (100.0 ± 0.0) | 9 (90.0 ± 9.5) | 9 (90.0 ± 9.5) |
| above 10 | 634 | 607 (95.7 ± 0.8) | 628 (99.1 ± 0.4) | 632 (99.7 ± 0.2) | 626 (98.7 ± 0.4) | 630 (99.4 ± 0.3) |
| all | 649 | 620 (95.5 ± 0.8) | 642 (98.9 ± 0.4) | 646 (99.5 ± 0.3) | 639 (98.5 ± 0.5) | 643 (99.1 ± 0.4) |

**Signal pairs found**. Each cell: pairs found (% with binomial error).

| sample | signal pairs N | R | L | All | L35 | All35 |
|---|---|---|---|---|---|---|
| BsToMuMu | 1365 | 902 (66.1 ± 1.3) | 941 (68.9 ± 1.3) | 1015 (74.4 ± 1.2) | 938 (68.7 ± 1.3) | 1010 (74.0 ± 1.2) |
| ZMM | 254 | 237 (93.3 ± 1.6) | 245 (96.5 ± 1.2) | 249 (98.0 ± 0.9) | 245 (96.5 ± 1.2) | 249 (98.0 ± 0.9) |

**MinBias fakes** (2750 odd events). Fakes in bins of object pT (pt, kpt for displaced). Objects below 3 GeV: 0 in every set.

| object set | all objects | fakes 3-4 | 4-5 | 5-10 | above 10 | fakes all | fakes per 1000 events |
|---|---|---|---|---|---|---|---|
| R | 458 | 153 | 81 | 25 | 0 | 259 | 94.2 ± 5.9 |
| L | 418 | 101 | 39 | 18 | 1 | 159 | 57.8 ± 4.6 |
| All | 469 | 128 | 44 | 21 | 1 | 194 | 70.5 ± 5.1 |
| L35 | 324 | 57 | 37 | 13 | 1 | 108 | 39.3 ± 3.8 |
| All35 | 352 | 71 | 42 | 15 | 1 | 129 | 46.9 ± 4.1 |

## Q2
See "Signal pairs found" above. Events with exactly two true muons: BsToMuMu 1365, all of opposite charge. ZMM 255, of which 254 have opposite charge.

## Q3, iso_odd.csv (iso_even.csv where marked), reliso_dz005 < 0.25
| class | N | passing | % passing |
|---|---|---|---|
| W/Z sample muons | 965 | 959 | 99.38 ± 0.25 |
| ttbar W | 154 | 149 | 96.75 ± 1.43 |
| ttbar b | 227 | 100 | 44.05 ± 3.30 |
| ttbar c | 224 | 67 | 29.91 ± 3.06 |
| ttbar fakes | 384 | 149 | 38.80 ± 2.49 |
| MinBias fakes | 274 | 160 | 58.39 ± 2.98 |
| ttbar pileup muons | 186 | 133 | 71.51 ± 3.31 |
| MinBias pileup muons | 289 | 204 | 70.59 ± 2.68 |
| W/Z sample muons, iso_even.csv | 909 | 900 | 99.01 ± 0.33 |
ttbar c in iso_odd: 230 rows, 6 left out by the motherId rule (all tp_motherId 443). iso_odd W/Z is ZMM 640 plus WToMuNu 325. iso_even W/Z is ZMM 591 plus WToMuNu 318.

## Readings I took and things that look wrong or ambiguous
1. "Not a kind 0 or 1 L1 muon" (muons without L1). I matched tracks against the selected L1 muons (after the chi2 rule and cleaning). Matching against the raw kind 0 and 1 list gives the same objects in all three samples (0 differences). The chi2 rule acts the same on both, because chi2ndof is identical.
2. "No muon with a track within dR 0.3" (displaced muons). I used the "muons with a track" of item 3 (L1 muons plus muons without L1) for every set, including L and L35. So the displaced muons are the same objects in L and All. A reader could take it to mean only the muons of the set itself. For L that would allow more displaced muons.
3. "Found" for a true muon means any object of the set within the distance. Objects may be shared between true muons. For pairs I required two distinct objects. I took dR < cut, strict.
4. pT bins are [3,4), [4,5), [5,10), [10,inf). The true-muon cut is tp_pt > 3, strict. No object in MinBias has pt below 3 (release included), so the fake bins add up to the total.
5. There is no |eta| cut on objects. DEFINITIONS says "Regions by |eta|" but no question uses regions. Objects beyond |eta| 2.4 are kept: tracks with stations >= 2 at |eta| > 2.4 are BsToMuMu 31 of 3643, ZMM 2 of 721, MinBias 7 of 422. Release muons at |eta| > 2.4 are 29, 2 and 4. These can count as MinBias fakes, because true muons stop at 2.4.
6. MinBias real-object matching uses every tp_* with pt > 2, with no eta or vertex cut and no charge or pdg check, as written. pumu_* with pt > 2 and bx == 0. dR 0.3 for displaced objects, 0.05 otherwise.
7. L35 and All35 keep only events with any l1tkfix_pt >= 3.5 (no other cut on the l1tkfix object). The true-muon denominators stay unchanged, so muons in other events count as not found.
8. displaced_MinBias.npz has 9 columns and a second array, cand_both_halves. The other samples have 6 columns. I used 'cand' and its first six columns, in the order the definitions give. One MinBias cand has kpt = 10000 (looks like a sentinel), but it has ok = 0 and is not used. A BsToMuMu cand has kpt 1463.
9. Part 2 "Join by lumi and evt" does not apply. The iso csv has no lumi column and needs no join. iso_odd.csv has only odd evt. Q3 asks explicitly for W/Z in iso_even.csv, which has only even evt, so for that row I set the "only odd events" rule aside.
10. ttbar c motherId rule. (|tp_motherId| mod 1000)//10 == 44 removes only 443 (J/psi) here (6 rows in odd, 0 in even). Q3 asks only for W/Z in iso_even. The other even classes are printed in log_part2.txt for completeness.
11. The rows of class "none", "mu13", "other", "tau" and "bdecay" are left out as written. Among them are 853 BsToMuMu "none" rows and 3277 "bdecay" rows in iso_odd.
12. The kind 1 cleaning compares eta, phi and pt as exact float64 equality with earlier kind 1 muons of the event, in file row order. One duplicate was dropped (BsToMuMu).
