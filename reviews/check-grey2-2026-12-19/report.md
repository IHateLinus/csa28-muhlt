Time 12:37 PT, 19 Dec 2026. Model Claude Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 1 Jan 1980 (synced file time stamp).

Blind recompute of DEFINITIONS.md (check-grey2-2026-12-19). Own code only. Code, logs and tables are in /ceph/users/yagil/muhlt/blind-2026-12-19-grey2 (recompute.py, recompute.log, diag.py, diag.log, partB_truemuons.csv). Errors are binomial, sqrt(p(1-p)/N). Spread errors are bootstrap, 1000 resamples.

## Part A. MinBias, pileup 200, both halves, 5500 events (55 ntuples, all events)

| Candidate kpt cut | QA1 events with ok == 1 candidate | QA2 events where that candidate also has an L1 standalone within dR 0.6 |
|---|---|---|
| kpt > 20 | 24 / 5500 = 0.44 +- 0.09 % | 1 / 5500 = 0.02 +- 0.02 % |
| kpt > 10 | 39 / 5500 = 0.71 +- 0.11 % | 1 / 5500 = 0.02 +- 0.02 % |

QA2 over QA1 is 1 / 24 at kpt > 20 and 1 / 39 at kpt > 10. At kpt > 10 there are 39 qualifying candidates in 39 different events.

## Part B. Displaced muon gun, no pileup, odd events

QB2, all regions. 2250 odd events.

| | N | share of true muons |
|---|---|---|
| True muons (tp_pt > 10, abs eta < 2.4, transverse vertex < 50) | 2880 | |
| Found by ours | 2184 | 75.8 +- 0.8 % |
| Found by offline | 2848 | 98.9 +- 0.2 % |
| Found by both (muons used) | 2177 | 75.6 % |

Found by ours only 7, by offline only 671.

QB1. Spread = half of (84th minus 16th percentile) of pT / true pT, in percent.

| Region | Muons used N | Has a track | Spread standalone pT | Spread track if found | Spread offline pT |
|---|---|---|---|---|---|
| Barrel | 922 | 159 = 17.2 +- 1.2 % | 31.9 +- 1.2 % | 28.5 +- 1.7 % | 22.9 +- 1.3 % |
| Overlap | 349 | 114 = 32.7 +- 2.5 % | 43.6 +- 6.6 % | 29.5 +- 4.5 % | 25.0 +- 2.2 % |
| Endcap | 906 | 717 = 79.1 +- 1.3 % | 42.1 +- 2.2 % | 11.2 +- 1.0 % | 15.9 +- 1.2 % |
| All | 2177 | 990 = 45.5 +- 1.1 % | 35.6 +- 1.3 % | 21.4 +- 1.0 % | 20.5 +- 0.7 % |

Medians of the ratio, all regions, for orientation. Standalone 0.982, track if found 0.997, offline 0.984.

## Part C. Isolation and impact parameter, odd events

Every selected iso_odd row joined exactly one odd id_cands row. No duplicate join keys on either side, no missing sdxy_bs or reliso_dz005.

| Class | N (rows joined of rows selected) | reliso_dz005 < 0.25 | sdxy_bs < 3 | Both |
|---|---|---|---|---|
| W/Z | 965 of 965 | 959 = 99.4 +- 0.3 % | 957 = 99.2 +- 0.3 % | 951 = 98.5 +- 0.4 % |
| ttbar W | 154 of 154 | 149 = 96.8 +- 1.4 % | 154 = 100.0 % (0 fail) | 149 = 96.8 +- 1.4 % |
| ttbar b | 227 of 227 | 100 = 44.1 +- 3.3 % | 62 = 27.3 +- 3.0 % | 22 = 9.7 +- 2.0 % |
| ttbar c | 224 of 224 | 67 = 29.9 +- 3.1 % | 56 = 25.0 +- 2.9 % | 12 = 5.4 +- 1.5 % |
| ttbar fakes | 384 of 384 | 149 = 38.8 +- 2.5 % | 285 = 74.2 +- 2.2 % | 99 = 25.8 +- 2.2 % |
| MinBias fakes | 274 of 274 | 160 = 58.4 +- 3.0 % | 239 = 87.2 +- 2.0 % | 135 = 49.3 +- 3.0 % |
| ttbar pileup muons | 186 of 186 | 133 = 71.5 +- 3.3 % | 97 = 52.2 +- 3.7 % | 61 = 32.8 +- 3.4 % |
| MinBias pileup muons | 289 of 289 | 204 = 70.6 +- 2.7 % | 161 = 55.7 +- 2.9 % | 106 = 36.7 +- 2.8 % |
| BsToMuMu b decay | 3277 of 3277 | 3017 = 92.1 +- 0.5 % | 835 = 25.5 +- 0.8 % | 769 = 23.5 +- 0.7 % |

W/Z is WToMuNu plus ZMM class prompt (325 plus 640). Rows left out. 6 ttbar c rows with (abs(tp_motherId) mod 1000) // 10 == 44, and all rows of class none, mu13, other and tau.

## Readings chosen and things that look odd

1. Part A, QA1 and QA2 are counted as events out of all 5500 MinBias events in files.txt. Events are matched by (lumi, evt). All 5500 (lumi, evt) pairs are unique, run is 1 everywhere, and every candidate event is in the ntuples.
2. Part A, QA2 requires one and the same candidate to pass ok == 1, the kpt cut and the L1 match. Strict inequalities everywhere (kpt > 20, dR < 0.6, dR < 1.0).
3. Part A looks odd. All 39 candidates with ok == 1 and kpt > 10 sit at abs(eta) between 1.5 and 2.4, most above 2.15, and several repeat nearly the same eta and phi in different events, for example (-2.18, 0.82) in 3 events with kpt 186 to 234, and (2.30, -0.77) in 4 events, and (2.375, 2.86) in 3 events. This looks like a few hot spots in the endcap, not random tracks. Only 1 of them has an L1 standalone within 0.6.
4. Part A, 4 rows have ok == 1 with kpt == 0 (fit failed). They fail the kpt cut anyway.
5. Part B, I take all tp_* entries as true muons. The ntuple has no pdg id branch for tp_*, so I could not check this. Of the 2250 odd events, 1439 have 2 selected true muons, 2 have 1, and 809 have none passing the cuts.
6. Part B, the L1 standalone requirement is checked against the candidate's eta and phi, as the definition says, not the true muon's.
7. Part B, "has a track" and the track pT use only candidates that belong to the true muon. Ties in thits are broken by lowest tchi2. A remaining tie would take the first row. The same candidate may belong to two true muons when both are within dR 1.0. I did not forbid this sharing, as the definition does not mention it.
8. Part B, offline rows with a track require tracker == 1 or global == 1 and pt > 3, kinds 0 and 1 only. Offline standalone rows (kind 2) have no pt cut, as written. All kind 2 rows have tracker = global = 0.
9. Part B, regions use the true muon's abs(eta). Overlap is 0.83 <= abs(eta) < 1.24.
10. Part B, the spread uses numpy.percentile default (linear). The spread error is a bootstrap, my own choice, as the definitions give no error method for it.
11. Part B, gun.npz displaced holds odd events only, while offline holds both halves. I applied the odd selection through the true muons, so this does not matter.
12. Part C, "pt rounded to 4 decimals" is applied to the pt column of both files. The id_cands event column used is evt (it also has ev, the entry number, which I did not use). file is compared as the string given.
13. Part C, the motherId 44 exclusion is applied only to ttbar c, as written. Rows of class pileup or fake exist only in TTbar and MinBias, so the relabel covers them all.
14. files.txt lists BsToMuMu, MinBias, ZMM and gun ntuples, and no TTbar or WToMuNu. Part C uses only the csv tables, so this does not affect it.
