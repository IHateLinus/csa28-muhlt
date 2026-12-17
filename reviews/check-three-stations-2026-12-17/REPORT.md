# Recompute of the muon and event counts. 17 Dec 2026, 09:22 PT
Model Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works SKILL.md, 19932 bytes, file date 1 Jan 1980. The skills performance-comparison-method and code-and-jobs were loaded too.

## Rule broken, read first
1. This check was NOT blind. At 09:15, before I wrote any analysis code, I listed the running processes of user yagil to count threads. The listing printed the full command of another session. It held the expected GUN1 and GUN2 totals for found, the two A all - D all differences, some pT widths, what A and D are, and that version Q had been adopted. I did not use them. The main code was not changed after its first output. The numbers I saw agree with mine. They did not include the MinBias counts, the pT above 20 counts or the split by region. If blindness matters for the GUN totals, a fresh agent has to repeat them, with no process listing.
2. The script env.sh changes the working folder. For about 3 minutes four files of mine (slow.py, explore.py, slow.txt, explore.txt) sat in ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent. I moved them to check/code. Git had no record of those four names, so no tracked file was overwritten. I opened nothing else there.

## Commands
source env.sh, cd check/code, one thread, nice 19. `python3 guns.py` (H1 H2 H3, 8 s), `python3 minbias.py` (M1 M2, 42 s), `python3 slow.py` (second version), `python3 explore.py` and `explore2.py` (other readings, data checks, H3_diff.csv), `python3 show.py` (prints the csv). Logs are the .txt files in check/code.

## Readings I took
- dR uses the eta and phi given in each file. Cone and pT cuts are strict. Bins include the lower edge. Overlap includes 1.24.
- A candidate of A2 with k not a number is dropped everywhere. Counting it as found would add 5 (P) and 4 (Q) of 4326 muons in GUN1, 6 and 7 of 3364 in GUN2.
- "All" for dxy is 0-50. H2 is made for found and for pT above 20, in every H1 bin.
- The paired error is sqrt(gained + lost - D^2/N) on muons. H2.csv also has the error by event, because the two muons of an event are not independent. It is up to about 20 % larger. A printed error of 0 means no muon changed, the true error is about 1.
- H3 is ambiguous on the population. I give each method on its own muons and both on the muons found by both. Widths change by 0.01 or less in the main rows.
- Highest pT or nearest object in the cone. Nearest changes the pT above 20 counts of A2 Q and D2 by at most 1 in each pT bin.
- M1 "with an l1sa" uses both kinds of l1sa. Each kind alone changes form 0, P, above 3 GeV from 58 to 49. A distance of 0.5 gives 160. See point 5.
- M1 "not real" at dR 0.3 gives 566 for form 0, P, above 3 GeV, at 0.5 it gives 422.

## Cross-check
A one-by-one version in plain loops on all data. H1 4928 numbers, H2 1792 numbers, M1 90 numbers compared. No disagreement. H3 and the error formulas were not done twice.

## Main tables, guns, odd events, all regions
Found, true pT above 3.

| | muons | A1 | A2 P | A2 Q | A2 R | A all | D1a | D1b | D2 | D all |
|---|---|---|---|---|---|---|---|---|---|---|
| GUN1 | 4326 | 137 | 4165 | 3969 | 3125 | 3975 | 53 | 1034 | 4232 | 4232 |
| GUN1 barrel | 1523 | 42 | 1399 | 1336 | 976 | 1338 | 8 | 80 | 1446 | 1446 |
| GUN1 overlap | 730 | 28 | 707 | 651 | 417 | 654 | 8 | 73 | 723 | 723 |
| GUN1 endcap | 2073 | 67 | 2059 | 1982 | 1732 | 1983 | 37 | 881 | 2063 | 2063 |
| GUN2 | 3364 | 3302 | 3273 | 3263 | 2935 | 3323 | 3342 | 2423 | 3268 | 3347 |
| GUN2 pT 3-4 | 84 | 51 | 46 | 46 | 37 | 54 | 65 | 0 | 61 | 67 |

pT above 20.

| | true pT | muons | A2 P | A2 Q | A2 R | A all | D2 | D all |
|---|---|---|---|---|---|---|---|---|
| GUN1 | 10-20 | 702 | 152 | 140 | 93 | 138 | 99 | 85 |
| GUN1 | 20-30 | 746 | 552 | 531 | 421 | 538 | 531 | 574 |
| GUN1 | 30-100 | 1432 | 1301 | 1254 | 1032 | 1257 | 1275 | 1300 |
| GUN2 | 10-20 | 870 | 142 | 142 | 121 | 5 | 130 | 5 |
| GUN2 | 20-30 | 922 | 673 | 673 | 613 | 910 | 648 | 917 |
| GUN2 | 30-100 | 928 | 829 | 827 | 751 | 924 | 826 | 928 |

Differences in muons, with paired error.

| | Q - P | R - P | A all - D all | A2 Q - D2 |
|---|---|---|---|---|
| GUN1 found | -196 +- 14 | -1040 +- 28 | -257 +- 16 | -263 +- 17 |
| GUN1 above 20, true 10-20 | -12 +- 3 | -59 +- 7 | +53 +- 11 | +41 +- 10 |
| GUN1 above 20, true 20-30 | -21 +- 5 | -131 +- 10 | -36 +- 13 | 0 +- 12 |
| GUN1 above 20, true 30-100 | -47 +- 7 | -269 +- 15 | -43 +- 13 | -21 +- 14 |
| GUN2 found | -10 +- 3 | -338 +- 17 | -24 +- 5 | -5 +- 11 |
| GUN2 above 20, true 20-30 | 0 | -60 +- 7 | -7 +- 3 | +25 +- 12 |
| GUN2 above 20, true 30-100 | -2 +- 1.4 | -78 +- 8 | -4 +- 2 | +1 +- 11 |

H3, true pT above 10, muons found by both. Width is half of the 16 to 84 percentile range. The difference has a paired bootstrap error.

| | muons | median A | median D | width A | width D | width A - D |
|---|---|---|---|---|---|---|
| GUN1 all | 2708 | 0.982 | 0.980 | 0.403 | 0.216 | 0.187 +- 0.017 |
| GUN1 with D1 | 983 | 0.996 | 0.999 | 0.469 | 0.072 | 0.397 +- 0.030 |
| GUN1 without D1 | 1725 | 0.971 | 0.912 | 0.372 | 0.302 | 0.070 +- 0.015 |
| GUN2 all | 2715 | 0.9995 | 1.0000 | 0.0107 | 0.0106 | 0.0001 +- 0.0002 |

## MinBias, events out of 5500

| form | candidates | version | above 3 | 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|---|---|
| 0 | any | P | 1316 | 479 | 149 | 87 | 71 |
| 0 | any | Q | 1035 | 333 | 75 | 40 | 33 |
| 0 | any | R | 773 | 243 | 45 | 22 | 18 |
| 0 | with l1sa | P | 58 | 47 | 23 | 12 | 8 |
| 0 | with l1sa | Q | 44 | 41 | 21 | 10 | 6 |
| 0 | with l1sa | R | 39 | 36 | 18 | 8 | 5 |
| 0 | not real | P | 422 | 165 | 83 | 51 | 40 |
| 0 | not real | Q | 151 | 47 | 23 | 14 | 11 |
| 0 | not real | R | 68 | 16 | 6 | 4 | 3 |
| 1 | any | P | 750 | 262 | 113 | 70 | 57 |
| 1 | any | Q | 447 | 110 | 39 | 24 | 20 |
| 1 | any | R | 248 | 49 | 18 | 11 | 10 |
| 1 | with l1sa | P | 8 | 4 | 2 | 2 | 2 |
| 1 | with l1sa | Q | 1 | 1 | 1 | 1 | 1 |
| 1 | with l1sa | R | 1 | 1 | 1 | 1 | 1 |
| 1 | not real | P | 398 | 164 | 83 | 51 | 40 |
| 1 | not real | Q | 133 | 45 | 23 | 14 | 11 |
| 1 | not real | R | 54 | 15 | 6 | 4 | 3 |

Differences, form 0, above 3 and above 20. Any, Q - P = -281 +- 16 and -47 +- 7, R - P = -543 +- 22 and -65 +- 8. Not real, Q - P = -271 +- 16 and -37 +- 6, R - P = -354 +- 18 and -47 +- 7. With l1sa, Q - P = -14 +- 4 and -2 +- 1.4, R - P = -19 +- 4 and -4 +- 2. All others are in M2.csv.

## P, Q and R in plain words
- Q removes about two thirds of the not real events at 3 GeV (422 to 151) and 72 % above 10 GeV (83 to 23).
- Q costs nothing measurable for GUN2 in A all (3323 with P and with Q). For the standalone candidates alone it costs 10 of 3273.
- Q costs 196 of 4165 muons in GUN1 (4.7 %). 149 of them have dxy 20-50. The overlap pays most, 56 of 707 (8 %).
- R removes more, down to 68 events at 3 GeV and 6 above 10 GeV. It loses a quarter of the GUN1 muons (1040 of 4165) and 41 % in the overlap. In GUN2 the standalone loses 338 of 3273, but A all loses only 5 +- 2, because A1 covers them.
- Real candidates of form 0 above 3 GeV go from 1101 (P) to 1001 (Q) and 761 (R).

## A and D in plain words
- GUN2. D all finds 24 +- 5 more of 3364. 13 of them are at true pT 3-4, 22 in barrel and overlap. Endcap -2 +- 1.4 . Above 20 GeV D passes 7 +- 3 more at true 20-30 and 4 +- 2 more at 30-100. The pT widths agree within error. The median of A is 0.05 % lower, which is significant and tiny.
- GUN2 standalone alone. A2 Q and D2 agree in total. A2 Q is better in the endcap (+29 +- 7), worse in the overlap (-21 +- 5) and the barrel (-13 +- 7).
- GUN1. D all finds 257 +- 16 more of 4326. 190 of the 270 muons that only D finds are in version P, so most of this gap is the price of Q. With P the gap would be 65.
- GUN1. D measures pT better. The big gain is in muons with a D1 track, 0.07 against 0.47. Without it the gain is small overall (0.30 against 0.37), and none is seen in the endcap (0.53 against 0.52).
- GUN1. D is better on both sides of the 20 GeV cut. It passes more muons above 30 GeV (1300 against 1257) and fewer of 10-20 GeV (85 against 138).
- A is better in one place in GUN1. Without a D1 track its median is 0.97, D has 0.91.
- The even events show the same picture (GUN1 -227 +- 16, GUN2 -20 +- 4).

## What looks wrong or would mislead
1. "Real" does not mean the pT is right. Form 0, version P has 71 candidates above 30 GeV. 31 count as real, and 23 of those sit on a true muon below 5 GeV. Only 2 have a true pT above 15. So nearly all high pT events are mismeasured or false, and the not real row alone gives 40. Version Q has 33, 22 real, 16 of them on a muon below 5 GeV.
2. The cone matters a lot in GUN1. A2 P finds 4165 muons at dR 1.0, 3186 at 0.3 and 2028 at 0.2. D2 finds 4232, 4044 and 3885. The directions of A2 and D2 are probably taken at different places, so a smaller cone would be unfair to A. I infer this, the file does not say. In GUN2 the cone hardly matters.
3. The cone of 1.0 also picks up wrong objects. With the muon turned by 90 degrees in phi, A2 P is found 57 times, Q 42 to 45, R 14 to 19, D2 55 to 65 of 4326. That is 1 to 1.5 % and an upper guide, since most muons have a right object anyway.
4. The l1sa distance of 0.3 cuts into good matches. In GUN1 4847 of 8242 A2 Q candidates have an l1sa within 0.3, 5739 within 0.5 and 6081 within 1.0. In MinBias 58 events become 160 at 0.5. The rows "with l1sa" depend on this choice and have few events.
5. MinBias has about 0.14 l1sa per event. That is very few for pileup 200 and worth a look by somebody who knows how they were stored.
6. A2 stops exactly at |eta| 2.4. D2 goes to 3.6 in GUN1 and 4.2 in GUN2, D1 to 2.5. Muons just below 2.4 can lose an A2 candidate that was cut. A2 P finds 219 of 228 muons at 2.3 to 2.4 in GUN1, D2 226.
7. GUN1 has almost no prompt muons in dxy 0-1. 82 of the 84 start more than 1 cm from the beam line. This bin must not be read as prompt. It has 84 muons only.
8. Region uses the direction of the true muon at its start. A displaced muon can cross another part of the detector.
9. Absurd pT values exist. Above 1000 GeV in GUN1, 21 in D2, 4 in D1b, 26 in A2 P. They pass every pT cut.
10. Some candidates have one muon station only, 17 in pass 1 of GUN1 and 14 in form 0 of MinBias. Q keeps those of pass 1.
11. Form 1 is nearly a part of form 0. 2095 of its 2140 candidates are identical there. Their not real counts are almost the same from 5 GeV up. So form 1 mainly drops real ones.
12. The muons "with D1" are chosen by method D itself, and most are in the endcap. That row shows where D has a track. It is no neutral comparison.
13. The guns have no pileup. They say nothing on efficiency or on D false candidates at pileup 200. MinBias has no D list, so the false rate of A and D cannot be compared from these files.

## Not done
H3 has no second version. No plots were made. The definition of k, pass and form was taken as written.

## Files
check/out: H1.csv, H2.csv, H3.csv, H3_diff.csv, M1.csv, M2.csv. check/code: the scripts and logs. The even events are in H1, H2, H3 and H3_diff with events = even.
