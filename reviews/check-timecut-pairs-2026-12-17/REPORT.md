Thu 17 Dec 2026 07:29 PT
Model claude-opus-5-5. Skill how-ayagil-works SKILL.md, 19932 bytes, file date 1980-01-01 (the sync sets that date).

# Independent recompute of time window and muon pairs

All numbers are measured by my own code from the inputs folder and the 110 ntuples. Odd events are the test. No expected number was given to me.

## 1. Main points
- My vector code and my one-by-one code agree on everything, on all 110 files.
- Z = 0.713 cm, from 1285 found pairs of opposite charge, even events. The bootstrap band is 0.65 to 0.735. Six pairs lie above Z.
- W removes many fakes and few true muons. Odd MinBias fakes go 857 to 288 for M3, 450 to 198 for M2, 416 to 166 for M4, 167 to 150 for M1. The true muon loss in BsToMuMu is 17, 12, 29 and 6 of 3720. No true muon is lost in ZMM for M1, M2, M3, and 2 of 649 for M4.
- W gives most for muons without an L1 match. With an L1 match asked (M1) it changes little.
- A is empty in a whole class of events. No A row exists in any event whose highest L1 muon is below 3.5 GeV (0 of 1899 MinBias, 0 of 363 BsToMuMu, 0 of 34 ZMM odd events with the highest L1 muon below 3.49). B runs in those events, and finds M1 muons in 86, 98 and 0 of them. The definitions do not say this. The plain A against B tables in section 4 are therefore not like for like.
- In the same events (highest L1 muon at 3.5 GeV or more) M1 and A find the same number of true muons within errors (BsToMuMu 2905 against 2927, -22 +- 12). M1 has 112 fakes against 259. In all events M1 looks better by 1.5 +- 0.4 %, and that comes from the events where A has nothing.
- On BsToMuMu pairs P1 is below PA, 868 against 894 events after the mass cut, -26 +- 9, about 3 sigma.
- M3 with W finds 222 +- 19 more true muons than A in the same BsToMuMu events (3149 against 2927 of 3488), with 171 against 259 fakes. This compares no L1 condition with an L1 condition.
- The MinBias pair counts after charge and dz are 3 to 17 events of 2750. They do not rank A against B, and show only that W removes events (P3 from 17 to 7, P2 from 12 to 7 in odd events).
- In the mass ranges the MinBias counts are 0 to 4. They say nothing about which option is better.

## 2. Commands
In check/code, after `source setup.sh`.
- Pilot. `python3 stage1_match.py <sample> <file> <out>` and the same with `slow`, first file of each sample.
- Full. `setsid nohup bash run_all.sh`, 10 processes, one thread each, nice 19, about 2 minutes. Log in check/log/run_all.log.
- `python3 gate.py 3.4999`, and `checks4.py` to `checks7.py` for the gate of A. Their output is in check/out. explore.py only printed to the screen.
- `python3 cmp.py`, `python3 stage2_counts.py`, `python3 stage2_slow.py`, `python3 explore.py`, `python3 checks.py`, `python3 checks2.py`, `python3 make_report.py`.
- Nothing was deleted. My first script was called select.py, which hid a Python module of that name. I renamed it. No result came from the failed start.

## 3. Cross-check of the two codes
- Station match. 12,495,392 decisions (track, station, without or with W) on all 110 files. 78,167 of them are matches. 0 disagree.
- Counts. A second one-by-one version of sections 2 and 3 gives the same Z and 360 of 360 equal counts.
- Limit. Both versions were written by me from the same reading of the definitions, and the station match versions share the reading of the csv and npz files. The check finds coding slips. It does not find a wrong reading.

## 4. Muons, section 2
Errors. Binomial for efficiency. For fakes the square root of the sum over events of (fakes in the event) squared. For differences the paired error on the same events.

BsToMuMu, odd events, found (efficiency % +- error)

|method|barrel, of 1377|overlap, of 694|endcap, of 1649|all, of 3720|
|---|---|---|---|---|
|A|1000 (72.6 +- 1.2)|495 (71.3 +- 1.7)|1432 (86.8 +- 0.8)|2927 (78.7 +- 0.7)|
|M1|992 (72.0 +- 1.2)|515 (74.2 +- 1.7)|1474 (89.4 +- 0.8)|2981 (80.1 +- 0.7)|
|M1W|988 (71.8 +- 1.2)|513 (73.9 +- 1.7)|1474 (89.4 +- 0.8)|2975 (80.0 +- 0.7)|
|M2|1048 (76.1 +- 1.1)|563 (81.1 +- 1.5)|1592 (96.5 +- 0.4)|3203 (86.1 +- 0.6)|
|M2W|1039 (75.5 +- 1.2)|561 (80.8 +- 1.5)|1591 (96.5 +- 0.5)|3191 (85.8 +- 0.6)|
|M3|1105 (80.2 +- 1.1)|596 (85.9 +- 1.3)|1592 (96.5 +- 0.4)|3293 (88.5 +- 0.5)|
|M3W|1092 (79.3 +- 1.1)|593 (85.4 +- 1.3)|1591 (96.5 +- 0.5)|3276 (88.1 +- 0.5)|
|M4|943 (68.5 +- 1.3)|517 (74.5 +- 1.7)|1592 (96.5 +- 0.4)|3052 (82.0 +- 0.6)|
|M4W|923 (67.0 +- 1.3)|509 (73.3 +- 1.7)|1591 (96.5 +- 0.5)|3023 (81.3 +- 0.6)|

ZMM, odd events, found (efficiency % +- error)

|method|barrel, of 239|overlap, of 108|endcap, of 302|all, of 649|
|---|---|---|---|---|
|A|227 (95.0 +- 1.4)|102 (94.4 +- 2.2)|291 (96.4 +- 1.1)|620 (95.5 +- 0.8)|
|M1|228 (95.4 +- 1.4)|101 (93.5 +- 2.4)|290 (96.0 +- 1.1)|619 (95.4 +- 0.8)|
|M1W|228 (95.4 +- 1.4)|101 (93.5 +- 2.4)|290 (96.0 +- 1.1)|619 (95.4 +- 0.8)|
|M2|236 (98.7 +- 0.7)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|641 (98.8 +- 0.4)|
|M2W|236 (98.7 +- 0.7)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|641 (98.8 +- 0.4)|
|M3|237 (99.2 +- 0.6)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|642 (98.9 +- 0.4)|
|M3W|237 (99.2 +- 0.6)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|642 (98.9 +- 0.4)|
|M4|231 (96.7 +- 1.2)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|636 (98.0 +- 0.5)|
|M4W|229 (95.8 +- 1.3)|104 (96.3 +- 1.8)|301 (99.7 +- 0.3)|634 (97.7 +- 0.6)|

MinBias, odd, 2750 events, fakes +- error (real)

|method|barrel|overlap|endcap|all|
|---|---|---|---|---|
|A|43 +- 7 (71)|27 +- 5 (36)|189 +- 16 (92)|259 +- 18 (199)|
|M1|33 +- 6 (78)|30 +- 5 (46)|104 +- 11 (129)|167 +- 13 (253)|
|M1W|31 +- 6 (78)|27 +- 5 (46)|92 +- 10 (129)|150 +- 13 (253)|
|M2|67 +- 8 (80)|46 +- 7 (55)|337 +- 20 (140)|450 +- 23 (275)|
|M2W|45 +- 7 (79)|29 +- 5 (55)|124 +- 12 (140)|198 +- 15 (274)|
|M3|226 +- 16 (87)|294 +- 18 (59)|337 +- 20 (140)|857 +- 35 (286)|
|M3W|92 +- 10 (86)|72 +- 9 (59)|124 +- 12 (140)|288 +- 19 (285)|
|M4|53 +- 7 (68)|26 +- 5 (51)|337 +- 20 (140)|416 +- 22 (259)|
|M4W|31 +- 6 (65)|11 +- 3 (51)|124 +- 12 (140)|166 +- 13 (256)|

Effect of W. W can only remove muons, so nothing can be gained.

|method|half|Bs true muons gained / lost|ZMM gained / lost|MinBias fakes change|MinBias real change|
|---|---|---|---|---|---|
|M1|odd|0 / 6 of 3720 (-0.16 +- 0.07 %)|0 / 0 of 649 (0.00 +- 0.00 %)|-17 +- 4|0|
|M1|even|0 / 10 of 3676 (-0.27 +- 0.09 %)|0 / 0 of 597 (0.00 +- 0.00 %)|-16 +- 4|0|
|M2|odd|0 / 12 of 3720 (-0.32 +- 0.09 %)|0 / 0 of 649 (0.00 +- 0.00 %)|-252 +- 17|-1|
|M2|even|0 / 20 of 3676 (-0.54 +- 0.12 %)|0 / 0 of 597 (0.00 +- 0.00 %)|-234 +- 16|0|
|M3|odd|0 / 17 of 3720 (-0.46 +- 0.11 %)|0 / 0 of 649 (0.00 +- 0.00 %)|-569 +- 27|-1|
|M3|even|0 / 17 of 3676 (-0.46 +- 0.11 %)|0 / 0 of 597 (0.00 +- 0.00 %)|-579 +- 27|0|
|M4|odd|0 / 29 of 3720 (-0.78 +- 0.14 %)|0 / 2 of 649 (-0.31 +- 0.22 %)|-250 +- 17|-3|
|M4|even|0 / 24 of 3676 (-0.65 +- 0.13 %)|0 / 1 of 597 (-0.17 +- 0.17 %)|-228 +- 16|-4|

Options against method A.

|option minus A, odd|Bs gained / lost (%)|ZMM gained / lost (%)|MinBias fakes|MinBias real|
|---|---|---|---|---|
|M1|137 / 83 (+1.5 +- 0.4)|4 / 5 (-0.2 +- 0.5)|-92 +- 17|54|
|M1W|134 / 86 (+1.3 +- 0.4)|4 / 5 (-0.2 +- 0.5)|-109 +- 17|54|
|M2|354 / 78 (+7.4 +- 0.5)|26 / 5 (+3.2 +- 0.8)|+191 +- 24|76|
|M2W|345 / 81 (+7.1 +- 0.5)|26 / 5 (+3.2 +- 0.8)|-61 +- 18|75|
|M3|444 / 78 (+9.8 +- 0.6)|27 / 5 (+3.4 +- 0.9)|+598 +- 34|87|
|M3W|430 / 81 (+9.4 +- 0.6)|27 / 5 (+3.4 +- 0.9)|+29 +- 20|86|
|M4|327 / 202 (+3.4 +- 0.6)|25 / 9 (+2.5 +- 0.9)|+157 +- 24|60|
|M4W|321 / 225 (+2.6 +- 0.6)|25 / 11 (+2.2 +- 0.9)|-93 +- 18|57|

Even events, the events the tables were made on.

BsToMuMu, even events, found (efficiency % +- error)

|method|barrel, of 1410|overlap, of 661|endcap, of 1605|all, of 3676|
|---|---|---|---|---|
|M1|1001 (71.0 +- 1.2)|496 (75.0 +- 1.7)|1453 (90.5 +- 0.7)|2950 (80.2 +- 0.7)|
|M1W|992 (70.4 +- 1.2)|496 (75.0 +- 1.7)|1452 (90.5 +- 0.7)|2940 (80.0 +- 0.7)|
|M2|1057 (75.0 +- 1.2)|541 (81.8 +- 1.5)|1550 (96.6 +- 0.5)|3148 (85.6 +- 0.6)|
|M2W|1038 (73.6 +- 1.2)|541 (81.8 +- 1.5)|1549 (96.5 +- 0.5)|3128 (85.1 +- 0.6)|
|M3|1115 (79.1 +- 1.1)|564 (85.3 +- 1.4)|1550 (96.6 +- 0.5)|3229 (87.8 +- 0.5)|
|M3W|1099 (77.9 +- 1.1)|564 (85.3 +- 1.4)|1549 (96.5 +- 0.5)|3212 (87.4 +- 0.5)|
|M4|944 (67.0 +- 1.3)|495 (74.9 +- 1.7)|1550 (96.6 +- 0.5)|2989 (81.3 +- 0.6)|
|M4W|924 (65.5 +- 1.3)|492 (74.4 +- 1.7)|1549 (96.5 +- 0.5)|2965 (80.7 +- 0.7)|

ZMM, even events, found (efficiency % +- error)

|method|barrel, of 227|overlap, of 97|endcap, of 273|all, of 597|
|---|---|---|---|---|
|M1|218 (96.0 +- 1.3)|96 (99.0 +- 1.0)|257 (94.1 +- 1.4)|571 (95.6 +- 0.8)|
|M1W|218 (96.0 +- 1.3)|96 (99.0 +- 1.0)|257 (94.1 +- 1.4)|571 (95.6 +- 0.8)|
|M2|223 (98.2 +- 0.9)|97 (100.0 +- 0.0)|272 (99.6 +- 0.4)|592 (99.2 +- 0.4)|
|M2W|223 (98.2 +- 0.9)|97 (100.0 +- 0.0)|272 (99.6 +- 0.4)|592 (99.2 +- 0.4)|
|M3|224 (98.7 +- 0.8)|97 (100.0 +- 0.0)|272 (99.6 +- 0.4)|593 (99.3 +- 0.3)|
|M3W|224 (98.7 +- 0.8)|97 (100.0 +- 0.0)|272 (99.6 +- 0.4)|593 (99.3 +- 0.3)|
|M4|217 (95.6 +- 1.4)|96 (99.0 +- 1.0)|272 (99.6 +- 0.4)|585 (98.0 +- 0.6)|
|M4W|217 (95.6 +- 1.4)|95 (97.9 +- 1.4)|272 (99.6 +- 0.4)|584 (97.8 +- 0.6)|

MinBias, even, 2750 events, fakes +- error (real)

|method|barrel|overlap|endcap|all|
|---|---|---|---|---|
|M1|28 +- 5 (67)|30 +- 5 (49)|122 +- 12 (159)|180 +- 14 (275)|
|M1W|27 +- 5 (67)|24 +- 5 (49)|113 +- 11 (159)|164 +- 13 (275)|
|M2|54 +- 7 (68)|50 +- 7 (51)|359 +- 21 (177)|463 +- 24 (296)|
|M2W|36 +- 6 (68)|28 +- 5 (51)|165 +- 14 (177)|229 +- 16 (296)|
|M3|210 +- 15 (72)|336 +- 20 (54)|359 +- 21 (177)|905 +- 36 (303)|
|M3W|81 +- 9 (72)|80 +- 9 (54)|165 +- 14 (177)|326 +- 20 (303)|
|M4|41 +- 6 (57)|30 +- 5 (45)|359 +- 21 (177)|430 +- 23 (279)|
|M4W|23 +- 5 (55)|14 +- 4 (43)|165 +- 14 (177)|202 +- 15 (275)|

Odd and even agree within the errors. There is no sign that the cuts are fitted to the even events.

## 5. Pairs, section 3
The denominators are 1365 (odd) and 1371 (even) BsToMuMu events, 254 and 228 ZMM events. The last bin of BsToMuMu and the Bs bin of ZMM are empty by physics.

BsToMuMu, odd, 1365 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|PA|910 (66.7 +- 1.3 %)|902 (66.1 +- 1.3 %)|894 (65.5 +- 1.3 %)|1 (0.1 +- 0.1 %)|
|P1|883 (64.7 +- 1.3 %)|876 (64.2 +- 1.3 %)|868 (63.6 +- 1.3 %)|1 (0.1 +- 0.1 %)|
|P1W|881 (64.5 +- 1.3 %)|874 (64.0 +- 1.3 %)|866 (63.4 +- 1.3 %)|1 (0.1 +- 0.1 %)|
|P2|1022 (74.9 +- 1.2 %)|1014 (74.3 +- 1.2 %)|1003 (73.5 +- 1.2 %)|1 (0.1 +- 0.1 %)|
|P2W|1014 (74.3 +- 1.2 %)|1006 (73.7 +- 1.2 %)|995 (72.9 +- 1.2 %)|1 (0.1 +- 0.1 %)|
|P3|1072 (78.5 +- 1.1 %)|1064 (77.9 +- 1.1 %)|1052 (77.1 +- 1.1 %)|1 (0.1 +- 0.1 %)|
|P3W|1065 (78.0 +- 1.1 %)|1057 (77.4 +- 1.1 %)|1045 (76.6 +- 1.1 %)|1 (0.1 +- 0.1 %)|

ZMM, odd, 254 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|PA|237 (93.3 +- 1.6 %)|237 (93.3 +- 1.6 %)|0 (0.0 +- 0.0 %)|237 (93.3 +- 1.6 %)|
|P1|235 (92.5 +- 1.7 %)|235 (92.5 +- 1.7 %)|0 (0.0 +- 0.0 %)|235 (92.5 +- 1.7 %)|
|P1W|235 (92.5 +- 1.7 %)|235 (92.5 +- 1.7 %)|0 (0.0 +- 0.0 %)|235 (92.5 +- 1.7 %)|
|P2|250 (98.4 +- 0.8 %)|250 (98.4 +- 0.8 %)|0 (0.0 +- 0.0 %)|250 (98.4 +- 0.8 %)|
|P2W|250 (98.4 +- 0.8 %)|250 (98.4 +- 0.8 %)|0 (0.0 +- 0.0 %)|250 (98.4 +- 0.8 %)|
|P3|250 (98.4 +- 0.8 %)|250 (98.4 +- 0.8 %)|0 (0.0 +- 0.0 %)|250 (98.4 +- 0.8 %)|
|P3W|250 (98.4 +- 0.8 %)|250 (98.4 +- 0.8 %)|0 (0.0 +- 0.0 %)|250 (98.4 +- 0.8 %)|

MinBias, odd, 2750 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|PA|61|7|0|4|
|P1|25|3|0|1|
|P1W|24|3|0|1|
|P2|78|12|0|1|
|P2W|43|7|0|1|
|P3|130|17|1|4|
|P3W|63|7|0|1|


|odd events, difference (gained / lost)|Bs, mass 4.5-6.5|ZMM, mass > 12|MinBias allowed pair|MinBias charge, dz|
|---|---|---|---|---|
|P1 - PA|-26 +- 8.9 (27 / 53)|-2 +- 2.0 (1 / 3)|-36 +- 7.6 (11 / 47)|-4 +- 2.0 (0 / 4)|
|P1W - PA|-28 +- 8.9 (26 / 54)|-2 +- 2.0 (1 / 3)|-37 +- 7.7 (11 / 48)|-4 +- 2.0 (0 / 4)|
|P2 - PA|+109 +- 14.1 (158 / 49)|+13 +- 4.3 (16 / 3)|+17 +- 10.0 (59 / 42)|+5 +- 3.6 (9 / 4)|
|P2W - PA|+101 +- 13.9 (151 / 50)|+13 +- 4.3 (16 / 3)|-18 +- 8.6 (28 / 46)|+0 +- 2.8 (4 / 4)|
|P3 - PA|+158 +- 15.4 (207 / 49)|+13 +- 4.3 (16 / 3)|+69 +- 12.0 (107 / 38)|+10 +- 4.2 (14 / 4)|
|P3W - PA|+151 +- 15.3 (201 / 50)|+13 +- 4.3 (16 / 3)|+2 +- 9.4 (45 / 43)|+0 +- 2.8 (4 / 4)|
|P1W - P1|-2 +- 1.4 (0 / 2)|+0 +- 0.0 (0 / 0)|-1 +- 1.0 (0 / 1)|+0 +- 0.0 (0 / 0)|
|P2W - P2|-8 +- 2.8 (0 / 8)|+0 +- 0.0 (0 / 0)|-35 +- 5.9 (0 / 35)|-5 +- 2.2 (0 / 5)|
|P3W - P3|-7 +- 2.6 (0 / 7)|+0 +- 0.0 (0 / 0)|-67 +- 8.1 (0 / 67)|-10 +- 3.2 (0 / 10)|

BsToMuMu, even, 1371 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|P1|882 (64.3 +- 1.3 %)|877 (64.0 +- 1.3 %)|866 (63.2 +- 1.3 %)|1 (0.1 +- 0.1 %)|
|P1W|875 (63.8 +- 1.3 %)|870 (63.5 +- 1.3 %)|859 (62.7 +- 1.3 %)|1 (0.1 +- 0.1 %)|
|P2|1010 (73.7 +- 1.2 %)|1003 (73.2 +- 1.2 %)|987 (72.0 +- 1.2 %)|1 (0.1 +- 0.1 %)|
|P2W|995 (72.6 +- 1.2 %)|988 (72.1 +- 1.2 %)|972 (70.9 +- 1.2 %)|1 (0.1 +- 0.1 %)|
|P3|1062 (77.5 +- 1.1 %)|1055 (77.0 +- 1.1 %)|1039 (75.8 +- 1.2 %)|1 (0.1 +- 0.1 %)|
|P3W|1050 (76.6 +- 1.1 %)|1043 (76.1 +- 1.2 %)|1027 (74.9 +- 1.2 %)|1 (0.1 +- 0.1 %)|

ZMM, even, 228 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|P1|209 (91.7 +- 1.8 %)|209 (91.7 +- 1.8 %)|0 (0.0 +- 0.0 %)|209 (91.7 +- 1.8 %)|
|P1W|209 (91.7 +- 1.8 %)|209 (91.7 +- 1.8 %)|0 (0.0 +- 0.0 %)|209 (91.7 +- 1.8 %)|
|P2|222 (97.4 +- 1.1 %)|222 (97.4 +- 1.1 %)|0 (0.0 +- 0.0 %)|222 (97.4 +- 1.1 %)|
|P2W|222 (97.4 +- 1.1 %)|222 (97.4 +- 1.1 %)|0 (0.0 +- 0.0 %)|222 (97.4 +- 1.1 %)|
|P3|223 (97.8 +- 1.0 %)|223 (97.8 +- 1.0 %)|0 (0.0 +- 0.0 %)|223 (97.8 +- 1.0 %)|
|P3W|223 (97.8 +- 1.0 %)|223 (97.8 +- 1.0 %)|0 (0.0 +- 0.0 %)|223 (97.8 +- 1.0 %)|

MinBias, even, 2750 events

|option|allowed pair|+ charge, dz|+ mass 4.5-6.5|+ mass > 12|
|---|---|---|---|---|
|P1|32|6|0|1|
|P1W|32|6|0|1|
|P2|73|7|0|1|
|P2W|48|7|0|1|
|P3|125|11|1|2|
|P3W|68|8|1|1|


## 6. Readings of unclear points
- D index. The order of the regions and of ptbin in D is not written. I took barrel, overlap, endcap and the order of the pT list.
- Edges. pT bins and regions include their lower edge.
- |trk_eta| above 2.6 uses bin 51. No selected muon is there, so the reading does not matter.
- Valid time. The rule is written for DT only, so every CSC time counts as valid. No CSC segment has 0 or -998, so the reading does not matter. The test for a DT time of 0 or -998 is on the stored time, before adding 0.014.
- Two stations means two different s. DT 1 and CSC 1 count as two.
- Fakes in the region of the muon eta, true muons in the region of tp_eta.
- Section 2 does not ask for the same charge or for two different muons. I did not either.
- MinBias truth has no cut on where the muon was made. Muons from decays in flight count as real. If truth is limited to within 1 cm of the beam, 11 of 199 real muons of A become fakes, 23 of 253 for M1, 29 of 285 for M3 with W.
- Z is taken with linear interpolation, from allowed pairs. Without the L1 condition Z is 0.712. With the next higher or lower pair it is 0.719 or 0.704.
- Z of 0.735 changes no odd count. Z of 0.65 changes P3 in MinBias from 17 to 13, and its mass above 12 count from 4 to 1.

## 7. What a reader should know
Conditions that are not equal between A and B
- Event gate of A. How I found it. M1 gains 87 and loses 16 against A in BsToMuMu events with one true muon, and gains 49 and loses 66 in events with two. The same low muon is found by A only when another L1 muon of the event is above 3.5 GeV. The lowest leading L1 pT of any event with an A row is 3.50 GeV. I think A starts only when the event has an L1 muon of at least 3.5 GeV (inferred). Method B has no such condition. Either ask it of both, or say on the result that B also runs where A does not. The table below has the main counts with the same gate on both. File same_event_gate_odd.csv.

|odd events with leading L1 >= 3.5 GeV|sample|option|total (events for MinBias)|A or PA|option count|difference|
|---|---|---|---|---|---|---|
|true muons found|BsToMuMu|M1|3488|2927|2905|-22 +- 12.0|
|true muons found|BsToMuMu|M1W|3488|2927|2901|-26 +- 12.1|
|true muons found|BsToMuMu|M2|3488|2927|3086|+159 +- 17.5|
|true muons found|BsToMuMu|M2W|3488|2927|3076|+149 +- 17.4|
|true muons found|BsToMuMu|M3|3488|2927|3161|+234 +- 19.4|
|true muons found|BsToMuMu|M3W|3488|2927|3149|+222 +- 19.2|
|true muons found|BsToMuMu|M4|3488|2927|2945|+18 +- 20.5|
|true muons found|BsToMuMu|M4W|3488|2927|2916|-11 +- 20.9|
|true muons found|ZMM|M1|646|620|619|-1 +- 3.0|
|true muons found|ZMM|M1W|646|620|619|-1 +- 3.0|
|true muons found|ZMM|M2|646|620|638|+18 +- 5.2|
|true muons found|ZMM|M2W|646|620|638|+18 +- 5.2|
|true muons found|ZMM|M3|646|620|639|+19 +- 5.3|
|true muons found|ZMM|M3W|646|620|639|+19 +- 5.3|
|true muons found|ZMM|M4|646|620|633|+13 +- 5.5|
|true muons found|ZMM|M4W|646|620|631|+11 +- 5.7|
|fakes|MinBias|M1|851|259|112|-147 +- 14.9|
|fakes|MinBias|M1W|851|259|104|-155 +- 15.1|
|fakes|MinBias|M2|851|259|206|-53 +- 16.8|
|fakes|MinBias|M2W|851|259|132|-127 +- 15.5|
|fakes|MinBias|M3|851|259|349|+90 +- 21.9|
|fakes|MinBias|M3W|851|259|171|-88 +- 16.5|
|fakes|MinBias|M4|851|259|179|-80 +- 17.1|
|fakes|MinBias|M4W|851|259|106|-153 +- 16.1|
|pairs mass_4.5_6.5|BsToMuMu|P1|1318|894|867|-27 +- 8.9|
|pairs mass_4.5_6.5|BsToMuMu|P1W|1318|894|865|-29 +- 8.8|
|pairs mass_4.5_6.5|BsToMuMu|P2|1318|894|1000|+106 +- 14.0|
|pairs mass_4.5_6.5|BsToMuMu|P2W|1318|894|992|+98 +- 13.8|
|pairs mass_4.5_6.5|BsToMuMu|P3|1318|894|1047|+153 +- 15.3|
|pairs mass_4.5_6.5|BsToMuMu|P3W|1318|894|1040|+146 +- 15.2|
|pairs mass_gt12|ZMM|P1|254|237|235|-2 +- 2.0|
|pairs mass_gt12|ZMM|P1W|254|237|235|-2 +- 2.0|
|pairs mass_gt12|ZMM|P2|254|237|250|+13 +- 4.3|
|pairs mass_gt12|ZMM|P2W|254|237|250|+13 +- 4.3|
|pairs mass_gt12|ZMM|P3|254|237|250|+13 +- 4.3|
|pairs mass_gt12|ZMM|P3W|254|237|250|+13 +- 4.3|
|events pair|MinBias|P1|851|61|18|-43 +- 7.0|
|events pair|MinBias|P1W|851|61|17|-44 +- 7.0|
|events pair|MinBias|P2|851|61|62|+1 +- 9.2|
|events pair|MinBias|P2W|851|61|35|-26 +- 8.1|
|events pair|MinBias|P3|851|61|104|+43 +- 10.8|
|events pair|MinBias|P3W|851|61|53|-8 +- 8.8|
|events charge_dz|MinBias|P1|851|7|3|-4 +- 2.0|
|events charge_dz|MinBias|P1W|851|7|3|-4 +- 2.0|
|events charge_dz|MinBias|P2|851|7|11|+4 +- 3.5|
|events charge_dz|MinBias|P2W|851|7|6|-1 +- 2.6|
|events charge_dz|MinBias|P3|851|7|16|+9 +- 4.1|
|events charge_dz|MinBias|P3W|851|7|6|-1 +- 2.6|

- L1. A asks for an L1 match. M2, M3 and M4 do not. Only M1 asks for L1 per muon like A. The gain of M2 and M3 over A mixes a different muon selection with dropping L1. In BsToMuMu odd, M3 minus M1 is 312 muons, M1 minus A is 54 (in the same events -22).
- Pairs. All muons of A count as matched to L1, so PA is in effect two L1 muons. P1 is the same. P2 and P3 accept one L1 muon and one without. Compare PA with P1 for the method, and P1 with P2 and P3 for the L1 condition.
- The L1 statement for A is confirmed. 3680 of 3709 A muons in BsToMuMu have an l1tkfix muon above 2 GeV within 0.025, and 3707 within 0.3. For the other L1 list in the ntuple (l1tk) it is only 2858. A was evidently run on l1tkfix, the same list as B.
- Time. W is applied to B only. The inputs do not say whether A uses any time information. A against B with W may therefore compare unequal use of time.
- Muon |eta|. A has no muon above 2.4 among its MinBias fakes. B has 15 of 857 (M3) and 2 of 288 (M3 with W). Small.
- A exists for odd events only, so it has no even cross-check. The edge at 3.5 GeV described above is the only pattern of missing events I found.

The time window
- The time window is as good as the simulated times. For matched segments of true muons in BsToMuMu the middle 68 % is -3.1 to 3.8 ns in CSC and -3.6 to 2.4 ns in DT. About 2 % of CSC (302 of 15392) and 2.7 % of DT (218 of 8214) lie outside the window. The window is wide compared with the core. Data may have worse times or other offsets, which this sample cannot show.
- The corrections +0.174 and +0.014 ns are negligible next to 12.5 ns.
- In MinBias 71 % of the matched CSC segments on tracks that are not real muons are outside the window (4652 of 6588), and 55 % in DT (443 of 799). That is why W works. The loss of true muons is nearly all in the barrel and overlap.
- 2901 of 63020 DT segments with phi have no valid time and stay. This is small.

The pair counts
- One MinBias event of 2750 is 0.036 % of crossings. Read as one crossing each at about 30 MHz, one event is about 11 kHz (inferred). Counts of 1 to 4 events have errors of 50 to 100 %. Many more MinBias events are needed before a pair option is chosen on rate.
- Z is set by BsToMuMu alone (0.723 there, 0.055 in ZMM). 0.7 cm is loose. With 0.2 cm P3 with W keeps 923 of 1057 signal events in BsToMuMu and goes from 7 to 5 MinBias events. This is a choice for A. Yagil, I changed nothing.
- Z comes from six pairs above the cut. Its band moves the P3 MinBias count by several events.
- The dz cut is made on P3 and then used for all options including A. The dz of A agrees with the dz of the nearest track (68 % within 0.0001 cm in BsToMuMu), so this is fair.
- After charge and dz every option has 2 MinBias muon pairs with both muons real (odd events). All other passing pairs have at least one fake.

The tables
- D repeats the same values in many places, for example DT station 3 with 8.86 and 19.37 for several pT bins and regions. They look like stand-in values where there were few muons. Above 200 GeV the DT 1 and 2 angle cuts are 22 to 70 sigma, so there is in effect no angle cut. The samples have too few such muons to tell whether this matters.
- The chamber numbers, stations and rings of chambers.csv agree with the ntuple for all 1.18 million segments.
- All efficiencies include tracks that were not found. 3683 of 3720 true muons in BsToMuMu odd have a global track above 3 GeV within 0.05. That is the ceiling for B.

Not done. I did not check how the tables and cuts were made, or what A does inside. I did not test real data, other pileup, or displaced muons. This sample asks for muons within 1 cm of the beam.
