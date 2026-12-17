# Independent recompute of methods A, B and D
Time Thu 17 Dec 2026 08:39 PT. Model Claude Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works/SKILL.md, 19932 bytes, file date 1980-01-01.

## 1. Short answer
Odd events, no pileup, pT cut at 20 GeV, unless said otherwise. Differences are numbers of muons with paired errors.
- B has the better pT than A. Half width of the pT ratio is 0.333 against 0.459 in GUN1 and 0.296 against 0.418 in GUN2. The gain is largest in the endcap and smallest in the barrel.
- B lets fewer low muons over 20 GeV. True pT 10 to 20, B - A = -69 +- 11 of 702 (GUN1) and -95 +- 12 of 870 (GUN2).
- B keeps more muons of true pT above 30 GeV over the 20 GeV cut. B - A = +54 +- 9 of 1432 (GUN1) and +37 +- 9 of 928 (GUN2).
- D has the narrowest pT overall and the lowest feed-up from below. In the GUN2 overlap B and D are level within errors. For true pT above 30 D and B pass 20 GeV equally often, -3 +- 14 and -3 +- 11. With a wider match in GUN1 D is behind B there by 26 +- 13.
- In MinBias B fires more often than A, mostly through not real candidates of pass 2. Above 20 GeV, form 0, either pass, B - A = +15 +- 8 events. Pass 1 gives -3 +- 6, pass 2 gives +18 +- 5. This is the weak side of B.
- The dR < 0.5 match loses about 160 found muons for A and for B in GUN1, and about 80 for D, compared with a cone of 1.0. It makes A and B look worse than D for displaced muons. See 6.1.

## 2. Commands
Run in bash after sourcing env.sh, one thread each, nice 19, from check/.
    python3 code/explore.py
    python3 code/guns.py            (G1, G2, G3)
    python3 -W ignore code/minbias.py        (M1, M2)
    python3 -W ignore code/slow_check.py     (cross-check, out/log_slow_check.txt)
    python3 -W ignore code/extras.py         (readings, pull.csv, out/log_extras.txt)
    python3 -W ignore code/pull2.py          (out/log_pull2.txt)
    python3 -W ignore code/cone.py           (out/log_cone.txt)
    python3 code/duplicates.py
    python3 -W ignore code/minbias_extra.py  (M2_cluster_errors.csv, out/log_minbias_extra.txt)
    python3 -W ignore code/cone2.py          (out/log_cone2.txt)
The logs of explore.py and duplicates.py are out/log_explore.txt and out/log_duplicates.txt. All files join by lumi and evt with nothing left over. 4500, 3600 and 5500 events.

## 3. Readings I took
- "All" in tp_pt means all true muons above 2 GeV, so it also holds 2 to 5 GeV. Bins include the lower edge. The 30-100 bin of GUN2 is really 30-40.
- Above means strictly above. Overlap includes 1.24. Muon regions use tp_eta.
- pT is 1/|q/pT| for A and B, the pt column for D. G1 and G2 use the highest pT in the cone, G3 uses the nearest object. Using the nearest for G1 too gives, above 20, GUN1 A 2034 to 2001, B 2007 to 1970, D 1916 unchanged. GUN2 changes by at most 1.
- l1sa means every l1sa object, any kind, pT or quality. Real uses no vertex or eta cut.
- "Not real" and "l1sa" apply to the same candidate that passes the pT cut.
- Paired error = sqrt(gained + lost - (gained - lost)^2 / n), each muon on its own. Errors by event instead are at most 5% larger for the totals.
- Errors on median and width are from 200 resamplings.

## 4. Main tables
### G1 and G2, odd events, pT above 20
| sample | true pT | muons | A | B | D | B - A (gained, lost) | D - A | D - B |
|---|---|---|---|---|---|---|---|---|
| GUN1 | all | 4326 | 2034 | 2007 | 1916 | -27 +- 20 (180, 207) | -118 +- 25 | -91 +- 22 |
| GUN1 | 5-10 | 1010 | 72 | 48 | 11 | -24 +- 7 (11, 35) | -61 +- 8 | -37 +- 7 |
| GUN1 | 10-20 | 702 | 209 | 140 | 99 | -69 +- 11 (26, 95) | -110 +- 12 | -41 +- 9 |
| GUN1 | 20-30 | 746 | 520 | 532 | 531 | +12 +- 11 (69, 57) | +11 +- 13 | -1 +- 12 |
| GUN1 | 30-100 | 1432 | 1222 | 1276 | 1273 | +54 +- 9 (72, 18) | +51 +- 15 | -3 +- 14 |
| GUN2 | all | 3462 | 1698 | 1658 | 1609 | -40 +- 20 (186, 226) | -89 +- 23 | -49 +- 19 |
| GUN2 | 5-10 | 462 | 20 | 10 | 5 | -10 +- 3 (0, 10) | -15 +- 4 | -5 +- 3 |
| GUN2 | 10-20 | 870 | 237 | 142 | 130 | -95 +- 12 (26, 121) | -107 +- 13 | -12 +- 10 |
| GUN2 | 20-30 | 922 | 645 | 673 | 648 | +28 +- 13 (97, 69) | +3 +- 14 | -25 +- 12 |
| GUN2 | 30-100 | 928 | 792 | 829 | 826 | +37 +- 9 (63, 26) | +34 +- 12 | -3 +- 11 |

Totals at any pT and the other thresholds
| sample | method | found | >10 | >20 | >30 |
|---|---|---|---|---|---|
| GUN1, 4326 | A | 4010 | 2764 | 2034 | 1604 |
| | B | 4006 | 2752 | 2007 | 1490 |
| | D | 4150 | 2722 | 1916 | 1352 |
| GUN2, 3462 | A | 3318 | 2550 | 1698 | 1087 |
| | B | 3312 | 2560 | 1658 | 835 |
| | D | 3323 | 2547 | 1609 | 768 |

By region, true pT 30-100, above 20, B - A. GUN1 barrel -1 +- 3 of 509, overlap +6 +- 3 of 222, endcap +49 +- 8 of 701. GUN2 barrel -1 +- 3 of 328, overlap +9 +- 4 of 140, endcap +29 +- 8 of 460.
By dxy in GUN1, same muons, B - A. 0-5 cm +1 +- 3 of 154, 5-20 cm +24 +- 6 of 462, 20-50 cm +29 +- 7 of 816. D - B there is +1 +- 4, -16 +- 7 and +12 +- 11.
Even events agree in the main points. One does not repeat. The +28 +- 13 of B - A in GUN2 at 20-30 is -15 +- 13 on even events. So no difference should be claimed at 20-30.

### G3, odd events, (q/pT of object) * true q * true pT, 1 is perfect
| sample | true pT | method | found | median | half width | share above 0 |
|---|---|---|---|---|---|---|
| GUN1 | all | A | 4010 | 0.918 +- 0.008 | 0.459 +- 0.010 | 93.2 +- 0.4 % |
| | | B | 4006 | 1.006 +- 0.007 | 0.333 +- 0.008 | 95.2 +- 0.3 % |
| | | D | 4150 | 1.049 +- 0.005 | 0.277 +- 0.006 | 96.7 +- 0.3 % |
| GUN1 | 30-100 | A | 1371 | 0.764 +- 0.015 | 0.669 +- 0.035 | 89.5 +- 0.8 % |
| | | B | 1371 | 1.000 +- 0.014 | 0.468 +- 0.015 | 91.9 +- 0.7 % |
| | | D | 1378 | 1.066 +- 0.012 | 0.434 +- 0.017 | 93.5 +- 0.7 % |
| GUN2 | all | A | 3318 | 0.955 +- 0.009 | 0.418 +- 0.009 | 95.7 +- 0.4 % |
| | | B | 3312 | 1.024 +- 0.006 | 0.296 +- 0.006 | 96.6 +- 0.3 % |
| | | D | 3323 | 1.056 +- 0.007 | 0.266 +- 0.005 | 97.7 +- 0.3 % |
| GUN2 | 30-100 | A | 917 | 0.853 +- 0.019 | 0.533 +- 0.024 | 94.1 +- 0.8 % |
| | | B | 915 | 1.024 +- 0.013 | 0.379 +- 0.016 | 95.5 +- 0.7 % |
| | | D | 901 | 1.058 +- 0.015 | 0.327 +- 0.014 | 96.3 +- 0.6 % |

Half width by region, all pT, A / B / D. GUN1 barrel 0.290 / 0.269 / 0.233, overlap 0.401 / 0.291 / 0.255, endcap 0.682 / 0.432 / 0.329. GUN2 barrel 0.299 / 0.252 / 0.241, overlap 0.346 / 0.254 / 0.282, endcap 0.539 / 0.339 / 0.288.
B has its own offset in the barrel, median 1.062 (GUN1) and 1.083 (GUN2). It reads pT 6 to 8% low there.

### M1 and M2, MinBias, 5500 events, number of events, A then B, with B - A and the paired error
| form | candidates | above | pass 1 | pass 2 | either |
|---|---|---|---|---|---|
| 0 | all | 3 | 878, 1015, +137 +- 16 | 235, 398, +163 +- 15 | 1063, 1316, +253 +- 20 |
| 0 | all | 5 | 337, 329, -8 +- 12 | 100, 159, +59 +- 10 | 428, 479, +51 +- 15 |
| 0 | all | 10 | 82, 73, -9 +- 8 | 55, 77, +22 +- 7 | 135, 149, +14 +- 10 |
| 0 | all | 20 | 43, 40, -3 +- 6 | 29, 47, +18 +- 5 | 72, 87, +15 +- 8 |
| 0 | all | 30 | 31, 33, +2 +- 5 | 22, 38, +16 +- 5 | 53, 71, +18 +- 7 |
| 0 | with l1sa | 3 | 44, 44, 0 | 10, 14, +4 +- 2 | 54, 58, +4 +- 2 |
| 0 | with l1sa | 5 | 41, 41, 0 | 2, 6, +4 +- 2 | 43, 47, +4 +- 2 |
| 0 | with l1sa | 10 | 22, 21, -1 +- 2 | 1, 2, +1 +- 1 | 23, 23, 0 +- 2 |
| 0 | with l1sa | 20 | 12, 10, -2 +- 2 | 1, 2, +1 +- 1 | 13, 12, -1 +- 2 |
| 0 | with l1sa | 30 | 7, 6, -1 +- 2 | 1, 2, +1 +- 1 | 8, 8, 0 +- 2 |
| 0 | not real | 3 | 108, 137, +29 +- 9 | 164, 300, +136 +- 13 | 268, 422, +154 +- 15 |
| 0 | not real | 5 | 44, 45, +1 +- 6 | 71, 122, +51 +- 9 | 114, 165, +51 +- 10 |
| 0 | not real | 10 | 25, 23, -2 +- 4 | 45, 60, +15 +- 6 | 70, 83, +13 +- 7 |
| 0 | not real | 20 | 16, 14, -2 +- 4 | 24, 37, +13 +- 5 | 40, 51, +11 +- 6 |
| 0 | not real | 30 | 14, 11, -3 +- 3 | 17, 29, +12 +- 4 | 31, 40, +9 +- 5 |
| 1 | all | 3 | 332, 431, +99 +- 14 | 226, 371, +145 +- 14 | 534, 750, +216 +- 19 |
| 1 | all | 5 | 101, 107, +6 +- 8 | 101, 157, +56 +- 10 | 200, 262, +62 +- 12 |
| 1 | all | 10 | 39, 38, -1 +- 6 | 54, 75, +21 +- 7 | 93, 113, +20 +- 9 |
| 1 | all | 20 | 25, 24, -1 +- 4 | 28, 46, +18 +- 5 | 53, 70, +17 +- 7 |
| 1 | all | 30 | 21, 20, -1 +- 4 | 21, 37, +16 +- 5 | 42, 57, +15 +- 6 |
| 1 | with l1sa | 3 | 1, 1, 0 | 6, 7, +1 +- 1 | 7, 8, +1 +- 1 |
| 1 | with l1sa | 5 | 1, 1, 0 | 0, 3, +3 +- 2 | 1, 4, +3 +- 2 |
| 1 | with l1sa | 10, 20 and 30, each | 1, 1, 0 | 0, 1, +1 +- 1 | 1, 2, +1 +- 1 |
| 1 | not real | 3 | 93, 121, +28 +- 9 | 164, 288, +124 +- 13 | 254, 398, +144 +- 15 |
| 1 | not real | 5 | 42, 43, +1 +- 6 | 72, 122, +50 +- 8 | 114, 164, +50 +- 10 |
| 1 | not real | 10 | 24, 23, -1 +- 4 | 45, 60, +15 +- 6 | 69, 83, +14 +- 7 |
| 1 | not real | 20 | 16, 14, -2 +- 4 | 24, 37, +13 +- 5 | 40, 51, +11 +- 6 |
| 1 | not real | 30 | 14, 11, -3 +- 3 | 17, 29, +12 +- 4 | 31, 40, +9 +- 5 |

These errors treat events as independent. They are not quite, see 6.2.

## 5. Cross-check and the pull question
Cross-check. A second version reads every file again and goes one muon and one candidate at a time, with its own angle and percentile code. It covers all of G1, G3 and M2, and the above-20 rows of G2. 6600 numbers compared, 0 disagreements. Both versions are mine and use the same readings.

Is kB pulled towards kA? Residual = value - 1 from G3, odd events.
- The offset of A does not carry over. At true pT 30-100 the median of A is 0.76 and 0.85, of B 1.00 and 1.02.
- B does follow A muon by muon. With residuals below 1, B moves by 0.51 +- 0.01 (GUN1) and 0.53 +- 0.01 (GUN2) for each unit that A moves. D, with its own muon, moves by 0.32 and 0.40. So part of it is shared by any fit of the same muon. B follows A more than D does. After taking out what D sees, the A to B correlation is still 0.52 +- 0.02 and 0.50 +- 0.02.
- In the tail it is clear. Where A has the wrong sign, B is wrong too in 139 of 254 (GUN1) and 76 of 131 (GUN2). D is wrong in 55 and 32 of the same muons. Where A has the right sign, B is wrong in 40 of 3676 and 20 of 3118.
- Too much pull? If B leaned too much on A, moving B away from A would sharpen it. The data ask for the opposite, a move towards A by 0.22 +- 0.02 and 0.16 +- 0.02. Applying that does not narrow the 16 to 84 width (0.263 to 0.262, and 0.251 to 0.255). So the core shows no harmful pull.
- What the data cannot say. A and B use the same candidate and probably the same hits. Shared hits and a pull from the start value look alike here. The test that separates them is to refit B from a different start value.

## 6. What would mislead a reader
1. The cone of 0.5 is too small for the displaced gun. The position of an A or B candidate is far from the direction of the muon at its origin. Median dR of the nearest A candidate is 0.28 for dxy 20-50 cm at pT above 20, and 0.01 in GUN2. GUN1, odd:
   | cone | found A | found B | found D | >20 A | >20 B | >20 D |
   |---|---|---|---|---|---|---|
   | 0.5 | 4010 | 4006 | 4150 | 2034 | 2007 | 1916 |
   | 0.7 | 4145 | 4139 | 4195 | 2102 | 2069 | 1919 |
   | 1.0 | 4170 | 4165 | 4232 | 2106 | 2072 | 1921 |
   For true pT above 10 the found numbers at 0.7 are 2820, 2820 and 2825. So most of the lead of D in found muons comes from the cone. D - B at true pT 20-100, above 20, goes from -4 to -47 (1.0 gives -47). In true pT 30-100 D - B goes from -3 +- 14 to -26 +- 13 at cone 1.0, B - A stays +54 +- 10. GUN2 hardly changes. The guns have no pileup and two muons back to back, so a wide cone is safe there.
2. MinBias events repeat pileup. Of 441822 in-time pileup muons only 253301 are distinct, and one appears up to 7 times. 9 pairs of events have the same in-time pileup list. The 1797 form 0 candidates matched to a pileup muon come from 993 distinct muons. I grouped events that share a muon or a look-alike candidate. Errors on B - A then grow by 4 to 14% above 20 GeV and 25 to 28% above 3 GeV (form 0, all candidates). Pass 2 above 20 stays +18 +- 5.5. Either pass above 20 is +15 +- 8.4, which is 1.8 errors. See M2_cluster_errors.csv.
3. "Real" does not mean a real high pT muon. Real asks for a true muon above 2 GeV. Form 0 candidates above 20 GeV matched to pileup have a median true pT near 4 GeV in pass 1 and 2 to 3 GeV in pass 2. True pT is above 10 for 8 of 32 with A and 7 of 36 with B. The "not real" table therefore misses most of the mismeasured muons.
4. "Not real" is also not the same as no muon. 92% of the not real form 0 candidates have an in-time muon of 0.5 to 2 GeV within 0.5. By chance it would be 60%. The chance of a false real match is about 2%.
5. A cut at 20 GeV is not the same working point for A, B and D. Their pT scales differ (medians 0.92, 1.01, 1.05 in GUN1). Added check, my choice. I set each cut on even events so that muons of 5 to 15 GeV pass equally often, about 19.6, 15.0, 13.1 in GUN1 and 19.9, 17.1, 15.1 in GUN2. On odd events, true pT 20-30, B - A is then +111 +- 11 and +138 +- 13, and D - B is +44 +- 10 and +46 +- 11. True 30-100, B - A is +67 +- 10 and +63 +- 10, D - B is +12 +- 13 and +4 +- 10. In GUN1 the low muons did not come out fully equal on odd events (152, 170, 143), which favours B a little.
6. The "all" rows mix flat pT samples. Feed-up from below and loss from above cancel in them. The -27 +- 20 of B - A looks like nothing and hides -69 and +54. Read the pT bins.
7. The half width hides the tails. The share of muons off by more than 100% is 13.2% for A and 9.3% for B in GUN1, 9.9% and 7.1% in GUN2.
8. kA never exceeds 0.5 in size (pT 2 GeV). 36, 20 and 946 candidates sit exactly on that limit in GUN1, GUN2 and MinBias. kB has no such limit and reaches 39. Of 478 form 0 MinBias candidates at the limit, 96 have B above 3 GeV. So part of the rise of B in MinBias comes from candidates where A sits on its limit.
9. B gives no value for 9, 15 and 13 candidates. That loses 4 and 6 muons on odd events.
10. D has a few broken tracks. 26 and 16 have zero hits, 21 and 6 have pT above 1000 GeV. Dropping the zero-hit ones changes found by 1 and above 20 by 0.
11. The B gains of pass 2 above 20 GeV are 23 candidates, all at |eta| 2.05 to 2.38. Their pT in A is 2 to 12 GeV, median 3.8.
12. D has no MinBias here. Its low feed-up in the guns says nothing about its fake rate.

## 7. Not done
No timing and no plots. No trigger rate, only event counts. I did not test why D is narrower, and I do not know what A, B and D are.
