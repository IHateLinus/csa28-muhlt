# Blind recomputation of the time cut on standalone muon candidates

15 Dec 2026. Started 19:53 PT, written 19:59 PT. Model claude-fable-5-2. Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 08:08.

Rule broken: the task said to write only in this review folder. My per-file tables (60 MB, 110 npz files) are in /ceph/users/yagil/muhlt/check-time-cut/perfile/. I noticed after the jobs ended. Nothing else was written outside. I deleted nothing. The summary tables, logs and code are in this folder.

## Bottom line
- The time cut removes 797 of 809 standalone fakes in MinBias (809 to 12, fixed window 809 to 13). [M]
- It costs 2 of 52 added muons in BsToMuMu (fixed window 1 of 52) and none of 7 in ZMM. [M]
- After the cut the fakes are the track fakes. 410 of 422. The time cut does not touch them.
- The derived window (-6.8 to +6.8 ns) and +-12.5 ns give the same result within the counts.
- The 5 "real" MinBias candidates that the window removes are muons of other crossings. No in-time muon is lost.
- Weak points. The simulation timing is ideal. The MinBias events share their pileup muons, so the MinBias errors are too small. Details in section 5.

All numbers are [M], odd events, ntuple probe-v15-prod-v1, 45 BsToMuMu, 10 ZMM, 55 MinBias files. Not compared with the study. I did not open it.

## What I reused and what is new
- Reused. Track matching function from reviews/check-two-paths-2026-12-15/code/perfile_vec.py (nstations), changed to return which segments pass. Constants tables.npz, chambers.csv, constants.npz and the position cut file cuts_T_f0.99_all.csv, as the earlier checkers used them.
- New. The standalone build (segments, pair windows, curvature fit, chi2 < 10, groups of pairs that share segments, pT, eta, phi). I wrote it from the definition in studies/io-match/2026-12-15-light-standalone-build/code/light_sa.py, which I read for this. The earlier standalone checker imported light_sa.py, so it had no own build to reuse. All of the time, truth, window and counting code is new.
- Definition I had to take from elsewhere. Track fake in MinBias = track muon with no true muon of crossing 0 above 2 GeV within dR 0.05, no |eta| cut (definition of the two-paths check). Fixed window is applied to the candidate time after the offset.
- My build agrees with the earlier blind checks on the same events. Track found in BsToMuMu 929, 509, 1591, total 3029 of 3720. ZMM 634 of 649. MinBias track fakes 410, real 257. All-segment candidates above 3 GeV find 2898 of 3720 in BsToMuMu and 618 of 649 in ZMM. MinBias all-segment candidates above 5 GeV 951. All equal to the earlier reports.

## 1. Offsets and window
| | value |
|---|---|
| offset DT | -0.014 ns (3981 segments) |
| offset CSC | -0.174 ns (5888 segments) |
| even-event candidates behind the window | 2475 (BsToMuMu 1791, ZMM 589, MinBias 95), all have a time |
| derived window | -6.845 to +6.778 ns |
| candidate time, half of the 16 to 84% width | 1.84 ns (rms 4.40 ns, so there are tails) |
| odd-event candidates of the same kind | 2594 |
| kept by the derived window, odd | 2569, 99.04 +- 0.19% |
| kept by +-12.5 ns, odd | 2580, 99.46 +- 0.14% |
| kept, even, derived and fixed | 2449 (98.95%), 2462 (99.47%) |

## 2. Efficiency, odd events
Counts. Track = found by a track muon within 0.05. Added = found by a standalone candidate (unclaimed segments, pT > 5 GeV, within 0.2) and not by a track.

| BsToMuMu | true muons | track | added, no cut | added, derived | added, +-12.5 | track or standalone, no cut / derived / +-12.5 |
|---|---|---|---|---|---|---|
| barrel | 1377 | 929 | 25 | 23 | 24 | 954 / 952 / 953 |
| overlap | 694 | 509 | 13 | 13 | 13 | 522 / 522 / 522 |
| endcap | 1649 | 1591 | 14 | 14 | 14 | 1605 / 1605 / 1605 |
| total | 3720 | 3029 | 52 | 50 | 51 | 3081 / 3079 / 3080 |

| ZMM | true muons | track | added, no cut | added, derived | added, +-12.5 | track or standalone, no cut / derived / +-12.5 |
|---|---|---|---|---|---|---|
| barrel | 239 | 231 | 2 | 2 | 2 | 233 / 233 / 233 |
| overlap | 108 | 102 | 4 | 4 | 4 | 106 / 106 / 106 |
| endcap | 302 | 301 | 1 | 1 | 1 | 302 / 302 / 302 |
| total | 649 | 634 | 7 | 7 | 7 | 641 / 641 / 641 |

- Total found, BsToMuMu. Track 81.4%. Track or standalone 82.8% (no cut), 82.8% (derived), 82.8% (+-12.5). The standalone adds 1.4 +- 0.2%.
- The two muons lost with the derived window are in the barrel, pT 6.0 GeV at eta 0.35 and pT 4.9 GeV at eta 0.76. The second is kept by +-12.5 ns.
- 2 of 52 is a count. The loss of the cut is better read from section 1 (0.5 to 1.0% of 2594 candidates).

## 3. MinBias, 2750 odd events
| window | region | track fakes | standalone real | other | none | standalone fakes | fakes track + standalone |
|---|---|---|---|---|---|---|---|
| no cut | barrel | 53 | 7 | 248 | 19 | 267 | 320 |
| no cut | overlap | 22 | 5 | 96 | 16 | 112 | 134 |
| no cut | endcap | 335 | 11 | 314 | 116 | 430 | 765 |
| no cut | total | 410 | 23 | 658 | 151 | 809 | 1219 |
| derived | barrel | 53 | 7 | 1 | 0 | 1 | 54 |
| derived | overlap | 22 | 2 | 0 | 0 | 0 | 22 |
| derived | endcap | 335 | 9 | 0 | 11 | 11 | 346 |
| derived | total | 410 | 18 | 1 | 11 | 12 | 422 |
| +-12.5 | barrel | 53 | 7 | 1 | 0 | 1 | 54 |
| +-12.5 | overlap | 22 | 2 | 0 | 0 | 0 | 22 |
| +-12.5 | endcap | 335 | 9 | 0 | 12 | 12 | 347 |
| +-12.5 | total | 410 | 18 | 1 | 12 | 13 | 423 |

- Per event. Standalone fakes 0.294 +- 0.010 without cut, 0.0044 +- 0.0013 with the derived window, 0.0047 +- 0.0013 with +-12.5. Track fakes 0.149 +- 0.007. Sum 0.443, 0.153, 0.154. Errors are sqrt(N) and too small, see objection 2.
- Every candidate has a usable time. The rule "a candidate without time is kept" was used 0 times.
- Time of the three classes without cut, counts in the bins -100, -37.5, -12.5, 12.5, 37.5, 62.5, 100 ns, no entries outside. Real 3, 0, 18, 0, 1, 1. Other 183, 110, 1, 131, 109, 124. None 32, 22, 12, 31, 27, 27.

## 4. The real MinBias candidates that the derived window removes
Five candidates, times +74.9, -49.3, +55.5, -76.2, -75.3 ns. The +-12.5 window removes the same five.

| time | candidate pT, eta | crossing-0 muon in the cone (why it is called real) | muon of another crossing in the cone |
|---|---|---|---|
| +74.9 | 5.9, 1.74 | pT 2.25, made at r = 96 cm, dR 0.11 | pT 5.77, crossing +3, dR 0.04 |
| -49.3 | 8.3, 0.99 | pT 2.10, r = 7 cm, dR 0.18 | pT 7.51, crossing -2, dR 0.03 |
| +55.5 | 6.9, -1.84 | pT 4.61, dR 0.08 | pT 7.70, crossing +2, dR 0.02 |
| -76.2 | 8.3, 0.99 | pT 2.10, r = 7 cm, dR 0.18 | pT 7.51, crossing -3, dR 0.03 |
| -75.3 | 8.3, 0.99 | pT 2.10, r = 7 cm, dR 0.18 | pT 7.51, crossing -3, dR 0.03 |

- All five are muons of another crossing. The time is 25 ns times the crossing, the pT and the direction agree with that muon, and every segment of the candidate has that time.
- They count as real only because a softer muon of crossing 0 lies within 0.2.
- Three of the five are the same pileup muon (pT 7.51, eta 0.97) with the same companion, in three different events. See objection 2.

## 5. Objections to the method
1. **The simulation timing is ideal.** Offsets are 0.0 and -0.2 ns, the core width is 1.8 ns, and the other crossings sit at exact multiples of 25 ns. The derived window of +-6.8 ns is a property of this simulation. In data the chambers have their own offsets and wider times. The +-12.5 ns window gives the same fakes here (13 against 12) and is the safer one to quote.
2. **MinBias events are not independent.** Every true pileup muon above 2 GeV in the MinBias sample appears in more than one event (5142 distinct muons, 43399 rows, about 8 events each), at different crossings. 4985 of them appear in both an even and an odd event. So the MinBias counts have larger errors than sqrt(N), and for MinBias the even and odd halves are not separate samples. The window itself rests on the signal samples (2380 of 2475 candidates). I did not check whether the signal samples share their pileup in the same way.
3. **The label "real" hides muons of other crossings** (section 4). A candidate is real if any crossing-0 muon above 2 GeV is within 0.2, also when a muon of another crossing fits much better. So "the cut loses 5 of 23 real" would be a wrong reading. The 18 left are the in-time ones.
4. **The label "none" hides them too.** 139 of 151 "none" candidates are outside +-12.5 ns, with the same time pattern as "other". They are mostly muons of other crossings that are not in the truth list (below 2 GeV, outside the cone, or beyond crossings -3 to +3). The fakes with no muon at all are about 12.
5. **The efficiency test of section 2 is weak.** The standalone adds 52 muons, so the cut is tested on 52. The number that measures the cut is section 1. There the loss is not all resolution. Of the 51 candidates outside +-6.8 ns (even and odd), many have segments whose times differ by 20 to 140 ns, so they mix segments of two crossings, and a few sit on a decay muon. With 2 usable segments the median is the mean, so one wrong segment moves the time.
6. **After the cut the fakes are track fakes, 410 of 422.** The time cut is on standalone candidates only. The fake rate of track or standalone is then set by the track matching.
7. **The window is derived on candidates from all segments and applied to candidates from unclaimed segments.** These are a different kind (what the track matching left over). The loss on them is measured only by the 52 muons.
8. **Range of crossings.** The truth list has crossings -3 to +3. Whether the simulation has pileup beyond that, and how DT segments of earlier crossings look, I could not tell.
9. Small. DT segments without usable time are 36 of 8226 in the calibration candidates. The percentile edges rest on 12 candidates each side.

## Not checked
- That ms_time is what the HLT would have for a segment, and at what cost.
- The track fake definition of the study (I used the one of the two-paths check). An |eta| cut on candidates (none applied).
- The constants and cut tables, taken as given.
- Pileup sharing in BsToMuMu and ZMM.
- Plots. None made.

## Did I keep to the blind rule
Yes. I did not open the two study folders, STATE.md, the decks, or any git log or diff. I opened no btag or hgcal file. My `ps` listing for the load check showed command lines of btag jobs and of a deck render script, nothing was opened. Own numbers saved at 19:57 PT (out/SAVED-BEFORE-COMPARISON.txt). I committed and pushed nothing.

## Evidence, commands and raw output
```
code/run.sh            8 processes, nice 19, 1 thread each: python3 code/perfile.py <i> 8   -> out/perfile-<i>.log, 110 files, about 3 minutes
python3 code/summarize.py   -> out/summarize.log, out/window.txt, out/eff.csv, out/minbias.csv, out/minbias_time.txt, out/muons_*.csv, out/minbias_candidates.csv
python3 code/extra.py       -> out/extra.log
```
out/summarize.log, in full except the two csv tables, which are sections 2 and 3:
```
BsToMuMu files 45 events 5089 even 2547 odd 2542 candidates 31310 track muons 7690
ZMM files 10 events 853 even 411 odd 442 candidates 5068 track muons 1472
MinBias files 55 events 5500 even 2750 odd 2750 candidates 24549 track muons 1372
usable segments behind the offsets (even): DT 3981, CSC 5888
offset DT -0.014 ns, offset CSC -0.174 ns
even-event candidates: 2475, with a time 2475, without 0
derived window: -6.845 to 6.778 ns. rms of the candidate time 4.40, 16-84% half width 1.84
  even candidates from BsToMuMu 1791
  even candidates from ZMM 589
  even candidates from MinBias 95
even candidates of this kind: 2475 (with time 2475). derived window keeps 2449 = 98.95% , cuts 26
even candidates of this kind: 2475 (with time 2475). fixed window keeps 2462 = 99.47% , cuts 13
   even BsToMuMu: 1791, derived keeps 1774, fixed keeps 1782
   even ZMM: 589, derived keeps 581, fixed keeps 586
   even MinBias: 95, derived keeps 94, fixed keeps 94
odd candidates of this kind: 2594 (with time 2594). derived window keeps 2569 = 99.04% , cuts 25
odd candidates of this kind: 2594 (with time 2594). fixed window keeps 2580 = 99.46% , cuts 14
   odd BsToMuMu: 1870, derived keeps 1851, fixed keeps 1860
   odd ZMM: 620, derived keeps 614, fixed keeps 616
   odd MinBias: 104, derived keeps 104, fixed keeps 104
anchor BsToMuMu true 3720 track found by region [929, 509, 1591] 3029 | all-segment cand pT>3 found [929, 487, 1482] 2898
anchor ZMM true 649 track found by region [231, 102, 301] 634 | all-segment cand pT>3 found [225, 103, 290] 618
anchor MinBias odd events 2750 all-segment cand pT>3: 3306 real 337 | pT>5: 951 real 116 | track fakes 410 track real 257
real: 23 candidates, 0 without time. time 5,25,50,75,95%: -72.7 -1.7 0.5 2.6 50.5. counts in -100,-37.5,-12.5,12.5,37.5,62.5,100: [3, 0, 18, 0, 1, 1] under 0 over 0
other: 658 candidates, 0 without time. time 5,25,50,75,95%: -75.5 -47.3 24.5 50.8 76.6. counts in -100,-37.5,-12.5,12.5,37.5,62.5,100: [183, 110, 1, 131, 109, 124] under 0 over 0
none: 151 candidates, 0 without time. time 5,25,50,75,95%: -75.0 -27.1 23.0 50.7 75.9. counts in -100,-37.5,-12.5,12.5,37.5,62.5,100: [32, 22, 12, 31, 27, 27] under 0 over 0
cut real candidate: event 202 evt 9903 pt 5.9 eta 1.74 phi -1.40 time 74.9 ns
   segments (station, time-offset, usable, nhitphi, claimed): [(4, 74.5, True, 6, 0), (6, 71.9, True, 6, 0), (7, 78.4, True, 6, 0), (8, 75.2, True, 6, 0)]
   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): [(0, 1.09, 1.84, -1.65, 58.4, -2, 0.274), (0, 2.25, 1.66, -1.47, 96.4, 0, 0.11), (0, 5.77, 1.7, -1.39, 0.2, 3, 0.038)]
cut real candidate: event 570 evt 61771 pt 8.3 eta 0.99 phi -2.67 time -49.3 ns
   segments (station, time-offset, usable, nhitphi, claimed): [(0, -49.3, True, 8, 0), (1, -49.0, True, 8, 0), (5, -49.7, True, 6, 0)]
   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): [(0, 7.51, 0.97, -2.64, 0.0, -2, 0.031), (0, 1.08, 0.89, -2.39, 56.2, -1, 0.289), (0, 2.1, 0.84, -2.57, 6.9, 0, 0.175)]
cut real candidate: event 1152 evt 74653 pt 6.9 eta -1.84 phi -1.46 time 55.5 ns
   segments (station, time-offset, usable, nhitphi, claimed): [(4, 47.7, True, 6, 0), (6, 54.4, True, 6, 0), (6, 52.2, True, 6, 0), (6, 55.5, True, 6, 0), (6, 56.6, True, 4, 0), (7, 58.8, True, 6, 0), (8, 57.2, True, 6, 0)]
   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): [(0, 4.61, -1.8, -1.53, 0.1, 0, 0.082), (0, 1.68, -1.76, -1.79, 77.1, 2, 0.344), (0, 7.7, -1.83, -1.44, 0.0, 2, 0.017)]
cut real candidate: event 3182 evt 80983 pt 8.3 eta 0.99 phi -2.67 time -76.2 ns
   segments (station, time-offset, usable, nhitphi, claimed): [(0, -71.3, True, 8, 0), (1, -76.4, True, 8, 0), (5, -76.2, True, 4, 0)]
   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): [(0, 7.51, 0.97, -2.64, 0.0, -3, 0.032), (0, 1.08, 0.89, -2.39, 56.2, -1, 0.29), (0, 2.1, 0.84, -2.57, 6.9, 0, 0.175)]
cut real candidate: event 3678 evt 62979 pt 8.3 eta 0.99 phi -2.67 time -75.3 ns
   segments (station, time-offset, usable, nhitphi, claimed): [(0, -73.7, True, 8, 0), (1, -75.3, True, 8, 0), (5, -77.4, True, 5, 0)]
   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): [(0, 7.51, 0.97, -2.64, 0.0, -3, 0.032), (0, 1.08, 0.89, -2.39, 56.2, -1, 0.289), (0, 2.1, 0.84, -2.57, 6.9, 0, 0.175)]
real candidates cut by the fixed window: 5, times [-76.2, -75.3, -49.3, 55.5, 74.9]
```
out/extra.log, first and last lines (the 51 candidates outside +-6.8 ns are listed in the file):
```
candidates of the calibration kind, even and odd: 5069 | DT segments in them 8226 of which without usable time 36 | candidates with one usable segment 0
candidates of the calibration kind outside +-6.8 ns: 51. columns: sample, parity, time, usable segments, spread of the segment times, cand pT, eta, largest true pT in cone, smallest true r
their times, counts in edges -100,-62.5,-37.5,-12.5,-6.8,6.8,12.5,37.5,62.5,100: [1, 1, 12, 10, 0, 14, 6, 2, 4]
MinBias true pileup muons pT>2 (distinct pt,eta,phi): 5142. seen in more than one event: 5142. of these seen in an even and in an odd event: 4985
rows 43399, rows that belong to a repeated muon 43399
   example (2.592, 3.85, -2.5) [(0, 0, -3, 1), (12, 32, 0, 1), (12, 72, 1, 1), (13, 0, -3, 1), (32, 47, -1, 0), (33, 59, 1, 0), (38, 63, 3, 0), (49, 61, 2, 0), (53, 49, -3, 0), (53, 57, -1, 0), (54, 99, 1, 0)]
```
(example columns: file, event in file, crossing, event parity. One candidate of the list has a time of -140 ns, below the first edge, so the nine counts sum to 50.)

Kept MinBias candidates by class, real, other, none. Derived 18, 1, 11 of 832. Fixed 18, 1, 12 of 832. The "none" kept have pT 5.1 to 10.4 GeV and one of 34.5 GeV.

## Files
- Code. /home/users/yagil/csa28/exchange/muhlt/reviews/check-time-cut-2026-12-15/code/ (perfile.py, summarize.py, extra.py, run.sh, env.sh)
- Tables. /home/users/yagil/csa28/exchange/muhlt/reviews/check-time-cut-2026-12-15/out/ (eff.csv, minbias.csv, window.txt, minbias_time.txt, minbias_candidates.csv, muons_BsToMuMu.csv, muons_ZMM.csv, logs)
- Per-file tables. /ceph/users/yagil/muhlt/check-time-cut/perfile/ (outside the allowed folder, see the first lines)
