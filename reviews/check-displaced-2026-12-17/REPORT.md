# Independent recompute of displaced and prompt standalone muon counts

Written 17 Dec 2026, 07:33 PT, by Claude Opus 5.5 (claude-opus-5-5).
Skill file how-ayagil-works/SKILL.md, 19932 bytes, file date 1980-01-01 00:00 (the date stamp as stored).
Only DEFINITIONS.md, the input files and the ntuples named in files.txt were used. Nothing else of the project was opened.

## 1. What was run
- `pilot.sh` runs one file of GUN2, one of MinBias and two of GUN1 with the vector code (`fast.py`, `run.py`) and the slow one-by-one code (`slow.py`).
- `slow_match.py` checks the track to segment matching of section 7 on one MinBias file.
- `full.sh` runs all 70 files, 12 one-thread processes, nice 19, detached. Then `tables.py main ""` makes T1 to T6.
- `alt.sh` repeats everything with other readings or settings (section 5). `look.py`, `look2.py`, `chance.py`, `cmp.py` are the critical look. `report_tables.py` made the tables below.
- All events were found in the stored tracks. GUN1 4500, GUN2 3600, MinBias 5500 events.

## 2. The two codes agree
Candidates on the pilot files, every candidate of one code has its partner in the other.

| file | first pass | second pass | unmatched | largest diff in q/pT, B1 | B2 | B3 | largest diff in d (cm) |
|---|---|---|---|---|---|---|---|
| GUN1 pt3-10-1 | 791 | 162 | 0 | 3e-14 | 3e-9 | 5e-8 | 2e-7 |
| GUN1 pt30-100-1 | 914 | 89 | 0 | 1e-14 | 4e-9 | 2e-7 | 4e-7 |
| GUN2 pt2-40-1 | 1098 | 13 | 0 | 9e-15 | 1e-9 | 8e-10 | 9e-8 |
| MinBias first file | 40 | 22 | 0 | 1e-15 | 4e-13 | 2e-12 | 2e-11 |

Section 7 on one MinBias file. 6752 tracks, 0 differ in stations, L1 match or rule. 80 claimed segments in both.
Both codes were written by me from the same text, so a misreading would be in both.

## 3. Readings taken where the text is open
1. Second pass, |eta_b - eta_a| < 0.6. Taken with the eta as defined, also when a segment has no z. The other reading (only if both have z) changes nothing in T1 to T4. It adds at most one event to a row of T5.
2. "Candidates of the second pass alone" is ambiguous in T2, since B2 and B3 give them different q/pT. Column 2nd uses the B2 value. T2.csv also has 2nd_k3 with the B3 value.
3. B3 has the same candidates as B2, with the same eta and phi. So B2 and B3 are always equal in T1.
4. Section 5 does not say if the d prior enters chi2. I left it out. It is (d/10000 cm)^2, below 0.005.
5. u in section 5 is taken from the k of the current pass, from the first pass on.
6. A station left out in section 5 can be the first one. Then the next one gives phi_1 and the cell of M.
7. The L1 condition in T5 and T6 is asked of the same object that passes the pT cut. "Not real" is asked of an object that passes all conditions of the row.
8. L1 standalone uses all l1sa_* entries of both values of l1sa_kind.
9. T6 also has a row with both conditions together, no good track and L1.
10. Region edges. 0.83 counts as overlap, 1.24 as overlap.
11. Every candidate of the first pass had a valid refit, so none is lost in B2.
12. Errors on counts are binomial. Errors of median and width in T3 are from 300 bootstrap samples.

## 4. Main tables
The csv files hold all rows, with odd and even events, all regions, and the errors.

### T1. Muons found at any pT, odd events, tp_pt > 3

| sample | region | dxy | muons | B1 | B2 | B3 | 2nd | S0 | S1 | S2 | L1SA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GUN1 | all | 0-5 | 464 | 442 | 451 | 451 | 12 | 457 | 456 | 450 | 364 |
| GUN1 | all | 5-10 | 460 | 427 | 436 | 436 | 10 | 441 | 444 | 434 | 343 |
| GUN1 | all | 10-20 | 884 | 822 | 851 | 851 | 41 | 860 | 857 | 851 | 625 |
| GUN1 | all | 20-30 | 802 | 707 | 759 | 759 | 82 | 765 | 754 | 771 | 518 |
| GUN1 | all | 30-50 | 1716 | 1236 | 1513 | 1513 | 354 | 1631 | 1427 | 1644 | 1115 |
| GUN1 | all | 20-50 | 2518 | 1943 | 2272 | 2272 | 436 | 2396 | 2181 | 2415 | 1633 |
| GUN1 | all | all | 4326 | 3634 | 4010 | 4010 | 499 | 4154 | 3938 | 4150 | 2965 |
| GUN1 | barrel | 0-5 | 158 | 144 | 148 | 148 | 4 | 152 | 151 | 153 | 136 |
| GUN1 | barrel | 5-10 | 160 | 140 | 144 | 144 | 4 | 150 | 149 | 147 | 141 |
| GUN1 | barrel | 10-20 | 296 | 267 | 276 | 276 | 13 | 282 | 278 | 282 | 261 |
| GUN1 | barrel | 20-30 | 290 | 244 | 260 | 260 | 26 | 270 | 272 | 273 | 245 |
| GUN1 | barrel | 30-50 | 619 | 512 | 552 | 552 | 60 | 560 | 565 | 578 | 506 |
| GUN1 | barrel | 20-50 | 909 | 756 | 812 | 812 | 86 | 830 | 837 | 851 | 751 |
| GUN1 | barrel | all | 1523 | 1307 | 1380 | 1380 | 107 | 1414 | 1415 | 1433 | 1289 |
| GUN1 | overlap | 0-5 | 88 | 81 | 85 | 85 | 4 | 87 | 87 | 85 | 69 |
| GUN1 | overlap | 5-10 | 70 | 60 | 63 | 63 | 3 | 63 | 65 | 65 | 40 |
| GUN1 | overlap | 10-20 | 158 | 145 | 149 | 149 | 5 | 153 | 153 | 156 | 101 |
| GUN1 | overlap | 20-30 | 146 | 127 | 139 | 139 | 12 | 141 | 139 | 141 | 100 |
| GUN1 | overlap | 30-50 | 268 | 202 | 248 | 248 | 57 | 261 | 257 | 260 | 212 |
| GUN1 | overlap | 20-50 | 414 | 329 | 387 | 387 | 69 | 402 | 396 | 401 | 312 |
| GUN1 | overlap | all | 730 | 615 | 684 | 684 | 81 | 705 | 701 | 707 | 522 |
| GUN1 | endcap | 0-5 | 218 | 217 | 218 | 218 | 4 | 218 | 218 | 212 | 159 |
| GUN1 | endcap | 5-10 | 230 | 227 | 229 | 229 | 3 | 228 | 230 | 222 | 162 |
| GUN1 | endcap | 10-20 | 430 | 410 | 426 | 426 | 23 | 425 | 426 | 413 | 263 |
| GUN1 | endcap | 20-30 | 366 | 336 | 360 | 360 | 44 | 354 | 343 | 357 | 173 |
| GUN1 | endcap | 30-50 | 829 | 522 | 713 | 713 | 237 | 810 | 605 | 806 | 397 |
| GUN1 | endcap | 20-50 | 1195 | 858 | 1073 | 1073 | 281 | 1164 | 948 | 1163 | 570 |
| GUN1 | endcap | all | 2073 | 1712 | 1946 | 1946 | 311 | 2035 | 1822 | 2010 | 1154 |
| GUN2 | all | all | 3364 | 3269 | 3279 | 3279 | 26 | 3304 | 3314 | 3268 | 2788 |
| GUN2 | barrel | all | 1100 | 1046 | 1050 | 1050 | 5 | 1062 | 1068 | 1060 | 1006 |
| GUN2 | overlap | all | 568 | 534 | 539 | 539 | 8 | 551 | 552 | 554 | 388 |
| GUN2 | endcap | all | 1696 | 1689 | 1690 | 1690 | 13 | 1691 | 1694 | 1654 | 1394 |

### T2. Muons given a pT above 10, odd events, all regions

| sample | dxy | tp_pt | muons | B1 | B2 | B3 | 2nd | S0 | S1 | S2 | L1SA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GUN1 | 0-5 | 2-5 | 46 | 0 | 2 | 2 | 0 | 1 | 0 | 0 | 0 |
| GUN1 | 0-5 | 5-10 | 114 | 24 | 20 | 23 | 1 | 21 | 20 | 8 | 25 |
| GUN1 | 0-5 | 10-15 | 34 | 29 | 24 | 26 | 0 | 31 | 31 | 28 | 26 |
| GUN1 | 0-5 | 15-20 | 24 | 23 | 21 | 24 | 0 | 23 | 23 | 23 | 21 |
| GUN1 | 0-5 | 10-20 | 58 | 52 | 45 | 50 | 0 | 54 | 54 | 51 | 47 |
| GUN1 | 0-5 | 20-30 | 92 | 89 | 85 | 88 | 1 | 92 | 92 | 88 | 87 |
| GUN1 | 0-5 | 30-40 | 20 | 20 | 20 | 19 | 0 | 19 | 19 | 19 | 19 |
| GUN1 | 0-5 | 30-100 | 154 | 146 | 140 | 143 | 1 | 152 | 152 | 145 | 145 |
| GUN1 | 5-20 | 2-5 | 126 | 6 | 6 | 7 | 1 | 7 | 4 | 1 | 2 |
| GUN1 | 5-20 | 5-10 | 286 | 65 | 60 | 60 | 1 | 61 | 51 | 36 | 53 |
| GUN1 | 5-20 | 10-15 | 118 | 76 | 87 | 86 | 2 | 95 | 84 | 85 | 67 |
| GUN1 | 5-20 | 15-20 | 118 | 94 | 106 | 105 | 1 | 115 | 105 | 112 | 90 |
| GUN1 | 5-20 | 10-20 | 236 | 170 | 193 | 191 | 3 | 210 | 189 | 197 | 157 |
| GUN1 | 5-20 | 20-30 | 234 | 184 | 208 | 219 | 8 | 225 | 203 | 217 | 186 |
| GUN1 | 5-20 | 30-40 | 58 | 47 | 53 | 55 | 2 | 54 | 52 | 52 | 46 |
| GUN1 | 5-20 | 30-100 | 462 | 387 | 414 | 431 | 13 | 448 | 424 | 426 | 381 |
| GUN1 | 20-50 | 2-5 | 264 | 19 | 9 | 14 | 4 | 12 | 14 | 4 | 4 |
| GUN1 | 20-50 | 5-10 | 610 | 131 | 128 | 147 | 35 | 149 | 150 | 80 | 152 |
| GUN1 | 20-50 | 10-15 | 214 | 50 | 140 | 152 | 25 | 163 | 97 | 147 | 113 |
| GUN1 | 20-50 | 15-20 | 194 | 65 | 159 | 161 | 35 | 183 | 110 | 175 | 128 |
| GUN1 | 20-50 | 10-20 | 408 | 115 | 299 | 313 | 60 | 346 | 207 | 322 | 241 |
| GUN1 | 20-50 | 20-30 | 420 | 180 | 346 | 354 | 48 | 401 | 262 | 392 | 271 |
| GUN1 | 20-50 | 30-40 | 134 | 68 | 110 | 117 | 6 | 127 | 90 | 119 | 89 |
| GUN1 | 20-50 | 30-100 | 816 | 438 | 694 | 722 | 51 | 770 | 518 | 755 | 556 |
| GUN1 | all | 2-5 | 436 | 25 | 17 | 23 | 5 | 20 | 18 | 5 | 6 |
| GUN1 | all | 5-10 | 1010 | 220 | 208 | 230 | 37 | 231 | 221 | 124 | 230 |
| GUN1 | all | 10-15 | 366 | 155 | 251 | 264 | 27 | 289 | 212 | 260 | 206 |
| GUN1 | all | 15-20 | 336 | 182 | 286 | 290 | 36 | 321 | 238 | 310 | 239 |
| GUN1 | all | 10-20 | 702 | 337 | 537 | 554 | 63 | 610 | 450 | 570 | 445 |
| GUN1 | all | 20-30 | 746 | 453 | 639 | 661 | 57 | 718 | 557 | 697 | 544 |
| GUN1 | all | 30-40 | 212 | 135 | 183 | 191 | 8 | 200 | 161 | 190 | 154 |
| GUN1 | all | 30-100 | 1432 | 971 | 1248 | 1296 | 65 | 1370 | 1094 | 1326 | 1082 |
| GUN2 | all | 2-5 | 280 | 1 | 8 | 10 | 1 | 5 | 1 | 1 | 2 |
| GUN2 | all | 5-10 | 462 | 51 | 80 | 103 | 0 | 60 | 42 | 64 | 88 |
| GUN2 | all | 10-15 | 408 | 348 | 276 | 297 | 0 | 329 | 342 | 287 | 282 |
| GUN2 | all | 15-20 | 462 | 451 | 407 | 420 | 0 | 450 | 458 | 434 | 417 |
| GUN2 | all | 10-20 | 870 | 799 | 683 | 717 | 0 | 779 | 800 | 721 | 699 |
| GUN2 | all | 20-30 | 922 | 904 | 825 | 859 | 1 | 906 | 910 | 882 | 849 |
| GUN2 | all | 30-40 | 928 | 907 | 823 | 861 | 2 | 916 | 921 | 879 | 850 |
| GUN2 | all | 30-100 | 928 | 907 | 823 | 861 | 2 | 916 | 921 | 879 | 850 |

### T2. Muons given a pT above 20, odd events, all regions

| sample | dxy | tp_pt | muons | B1 | B2 | B3 | 2nd | S0 | S1 | S2 | L1SA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GUN1 | 0-5 | 2-5 | 46 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| GUN1 | 0-5 | 5-10 | 114 | 3 | 10 | 7 | 1 | 1 | 1 | 1 | 8 |
| GUN1 | 0-5 | 10-15 | 34 | 1 | 9 | 6 | 0 | 1 | 0 | 0 | 14 |
| GUN1 | 0-5 | 15-20 | 24 | 8 | 13 | 14 | 0 | 7 | 6 | 8 | 16 |
| GUN1 | 0-5 | 10-20 | 58 | 9 | 22 | 20 | 0 | 8 | 6 | 8 | 30 |
| GUN1 | 0-5 | 20-30 | 92 | 73 | 72 | 71 | 1 | 79 | 79 | 71 | 76 |
| GUN1 | 0-5 | 30-40 | 20 | 19 | 18 | 17 | 0 | 18 | 18 | 18 | 16 |
| GUN1 | 0-5 | 30-100 | 154 | 143 | 132 | 139 | 1 | 149 | 147 | 141 | 140 |
| GUN1 | 5-20 | 2-5 | 126 | 2 | 5 | 4 | 1 | 3 | 1 | 0 | 1 |
| GUN1 | 5-20 | 5-10 | 286 | 18 | 28 | 14 | 1 | 12 | 12 | 2 | 20 |
| GUN1 | 5-20 | 10-15 | 118 | 30 | 29 | 23 | 0 | 14 | 20 | 4 | 42 |
| GUN1 | 5-20 | 15-20 | 118 | 47 | 47 | 44 | 1 | 42 | 49 | 25 | 60 |
| GUN1 | 5-20 | 10-20 | 236 | 77 | 76 | 67 | 1 | 56 | 69 | 29 | 102 |
| GUN1 | 5-20 | 20-30 | 234 | 91 | 171 | 172 | 7 | 184 | 121 | 169 | 156 |
| GUN1 | 5-20 | 30-40 | 58 | 30 | 46 | 49 | 2 | 53 | 37 | 48 | 43 |
| GUN1 | 5-20 | 30-100 | 462 | 279 | 389 | 402 | 13 | 443 | 335 | 410 | 359 |
| GUN1 | 20-50 | 2-5 | 264 | 8 | 6 | 7 | 4 | 7 | 5 | 2 | 3 |
| GUN1 | 20-50 | 5-10 | 610 | 51 | 36 | 51 | 12 | 44 | 44 | 8 | 92 |
| GUN1 | 20-50 | 10-15 | 214 | 29 | 49 | 46 | 4 | 32 | 58 | 10 | 77 |
| GUN1 | 20-50 | 15-20 | 194 | 29 | 89 | 77 | 12 | 73 | 72 | 52 | 98 |
| GUN1 | 20-50 | 10-20 | 408 | 58 | 138 | 123 | 16 | 105 | 130 | 62 | 175 |
| GUN1 | 20-50 | 20-30 | 420 | 63 | 278 | 276 | 34 | 276 | 146 | 291 | 219 |
| GUN1 | 20-50 | 30-40 | 134 | 16 | 103 | 108 | 3 | 104 | 39 | 111 | 70 |
| GUN1 | 20-50 | 30-100 | 816 | 110 | 666 | 681 | 42 | 707 | 174 | 722 | 478 |
| GUN1 | all | 2-5 | 436 | 10 | 12 | 12 | 5 | 11 | 6 | 2 | 4 |
| GUN1 | all | 5-10 | 1010 | 72 | 74 | 72 | 14 | 57 | 57 | 11 | 120 |
| GUN1 | all | 10-15 | 366 | 60 | 87 | 75 | 4 | 47 | 78 | 14 | 133 |
| GUN1 | all | 15-20 | 336 | 84 | 149 | 135 | 13 | 122 | 127 | 85 | 174 |
| GUN1 | all | 10-20 | 702 | 144 | 236 | 210 | 17 | 169 | 205 | 99 | 307 |
| GUN1 | all | 20-30 | 746 | 227 | 521 | 519 | 42 | 539 | 346 | 531 | 451 |
| GUN1 | all | 30-40 | 212 | 65 | 167 | 174 | 5 | 175 | 94 | 177 | 129 |
| GUN1 | all | 30-100 | 1432 | 532 | 1187 | 1222 | 56 | 1299 | 656 | 1273 | 977 |
| GUN2 | all | 2-5 | 280 | 0 | 4 | 4 | 0 | 0 | 1 | 0 | 2 |
| GUN2 | all | 5-10 | 462 | 2 | 37 | 20 | 0 | 8 | 3 | 5 | 29 |
| GUN2 | all | 10-15 | 408 | 13 | 92 | 67 | 0 | 26 | 6 | 26 | 144 |
| GUN2 | all | 15-20 | 462 | 126 | 177 | 169 | 0 | 119 | 77 | 104 | 267 |
| GUN2 | all | 10-20 | 870 | 139 | 269 | 236 | 0 | 145 | 83 | 130 | 411 |
| GUN2 | all | 20-30 | 922 | 786 | 662 | 645 | 0 | 750 | 794 | 648 | 738 |
| GUN2 | all | 30-40 | 928 | 893 | 779 | 792 | 2 | 886 | 904 | 826 | 835 |
| GUN2 | all | 30-100 | 928 | 893 | 779 | 792 | 2 | 886 | 904 | 826 | 835 |

### T3. q/pT times true q pT, median, odd events, all regions

| sample | dxy | tp_pt | B1 | B2 | B3 | S0 | S1 | S2 |
|---|---|---|---|---|---|---|---|---|
| GUN1 | 0-5 | 3-10 | 0.975 +- 0.015 | 1.031 +- 0.024 | 1.001 +- 0.013 | 0.976 +- 0.014 | 0.991 +- 0.017 | 1.044 +- 0.012 |
| GUN1 | 0-5 | 10-30 | 0.976 +- 0.018 | 0.874 +- 0.042 | 0.878 +- 0.022 | 0.983 +- 0.019 | 0.982 +- 0.015 | 1.043 +- 0.018 |
| GUN1 | 0-5 | 30-100 | 0.933 +- 0.086 | 0.888 +- 0.066 | 0.785 +- 0.055 | 0.956 +- 0.030 | 1.036 +- 0.060 | 1.071 +- 0.032 |
| GUN1 | 5-20 | 3-10 | 0.981 +- 0.013 | 0.989 +- 0.015 | 0.973 +- 0.015 | 0.959 +- 0.011 | 0.991 +- 0.011 | 1.040 +- 0.013 |
| GUN1 | 5-20 | 10-30 | 1.045 +- 0.122 | 0.904 +- 0.019 | 0.904 +- 0.024 | 0.953 +- 0.024 | 1.022 +- 0.042 | 1.049 +- 0.017 |
| GUN1 | 5-20 | 30-100 | 1.262 +- 0.557 | 0.660 +- 0.027 | 0.719 +- 0.025 | 1.026 +- 0.027 | 1.830 +- 0.079 | 1.068 +- 0.017 |
| GUN1 | 20-50 | 3-10 | 1.029 +- 0.037 | 0.988 +- 0.008 | 0.976 +- 0.011 | 0.946 +- 0.008 | 0.993 +- 0.024 | 1.040 +- 0.007 |
| GUN1 | 20-50 | 10-30 | 1.556 +- 0.096 | 0.863 +- 0.024 | 0.938 +- 0.025 | 1.018 +- 0.016 | 1.438 +- 0.066 | 1.056 +- 0.013 |
| GUN1 | 20-50 | 30-100 | 2.480 +- 1.583 | 0.728 +- 0.025 | 0.781 +- 0.021 | 1.037 +- 0.030 | 3.994 +- 0.210 | 1.060 +- 0.019 |
| GUN1 | all | 3-10 | 0.992 +- 0.011 | 0.992 +- 0.007 | 0.982 +- 0.009 | 0.954 +- 0.005 | 0.991 +- 0.009 | 1.040 +- 0.005 |
| GUN1 | all | 10-30 | 1.084 +- 0.052 | 0.889 +- 0.015 | 0.912 +- 0.016 | 0.995 +- 0.010 | 1.081 +- 0.035 | 1.049 +- 0.009 |
| GUN1 | all | 30-100 | 1.032 +- 0.232 | 0.712 +- 0.021 | 0.764 +- 0.015 | 1.020 +- 0.016 | 2.380 +- 0.098 | 1.066 +- 0.012 |
| GUN2 | all | 3-10 | 0.989 +- 0.006 | 1.016 +- 0.009 | 0.988 +- 0.008 | 1.001 +- 0.007 | 1.008 +- 0.005 | 1.045 +- 0.012 |
| GUN2 | all | 10-30 | 0.988 +- 0.003 | 0.912 +- 0.016 | 0.968 +- 0.011 | 1.001 +- 0.005 | 1.010 +- 0.004 | 1.058 +- 0.007 |
| GUN2 | all | 30-100 | 0.991 +- 0.005 | 0.771 +- 0.027 | 0.853 +- 0.019 | 0.999 +- 0.008 | 1.013 +- 0.005 | 1.058 +- 0.015 |

### T3. q/pT times true q pT, half of the 16 to 84 percentile width, odd events, all regions

| sample | dxy | tp_pt | B1 | B2 | B3 | S0 | S1 | S2 |
|---|---|---|---|---|---|---|---|---|
| GUN1 | 0-5 | 3-10 | 0.162 +- 0.030 | 0.335 +- 0.066 | 0.235 +- 0.040 | 0.219 +- 0.020 | 0.159 +- 0.014 | 0.210 +- 0.021 |
| GUN1 | 0-5 | 10-30 | 0.198 +- 0.023 | 0.494 +- 0.053 | 0.360 +- 0.041 | 0.187 +- 0.017 | 0.161 +- 0.019 | 0.264 +- 0.033 |
| GUN1 | 0-5 | 30-100 | 0.787 +- 0.072 | 1.014 +- 0.124 | 0.636 +- 0.092 | 0.368 +- 0.065 | 0.501 +- 0.068 | 0.346 +- 0.085 |
| GUN1 | 5-20 | 3-10 | 0.262 +- 0.020 | 0.295 +- 0.030 | 0.240 +- 0.021 | 0.176 +- 0.012 | 0.200 +- 0.013 | 0.188 +- 0.010 |
| GUN1 | 5-20 | 10-30 | 0.969 +- 0.073 | 0.560 +- 0.030 | 0.435 +- 0.025 | 0.356 +- 0.028 | 0.610 +- 0.037 | 0.266 +- 0.015 |
| GUN1 | 5-20 | 30-100 | 3.249 +- 0.194 | 1.012 +- 0.104 | 0.711 +- 0.095 | 0.770 +- 0.063 | 1.976 +- 0.106 | 0.438 +- 0.036 |
| GUN1 | 20-50 | 3-10 | 0.586 +- 0.045 | 0.279 +- 0.019 | 0.280 +- 0.015 | 0.234 +- 0.011 | 0.370 +- 0.013 | 0.183 +- 0.006 |
| GUN1 | 20-50 | 10-30 | 2.316 +- 0.082 | 0.573 +- 0.027 | 0.501 +- 0.023 | 0.488 +- 0.042 | 1.260 +- 0.034 | 0.291 +- 0.014 |
| GUN1 | 20-50 | 30-100 | 7.139 +- 0.266 | 0.861 +- 0.070 | 0.656 +- 0.044 | 1.150 +- 0.079 | 4.778 +- 0.352 | 0.446 +- 0.022 |
| GUN1 | all | 3-10 | 0.401 +- 0.020 | 0.293 +- 0.016 | 0.266 +- 0.012 | 0.219 +- 0.006 | 0.290 +- 0.012 | 0.187 +- 0.005 |
| GUN1 | all | 10-30 | 1.768 +- 0.060 | 0.552 +- 0.019 | 0.466 +- 0.016 | 0.386 +- 0.019 | 1.009 +- 0.034 | 0.276 +- 0.008 |
| GUN1 | all | 30-100 | 5.305 +- 0.165 | 0.962 +- 0.059 | 0.669 +- 0.035 | 0.900 +- 0.049 | 3.249 +- 0.138 | 0.434 +- 0.018 |
| GUN2 | all | 3-10 | 0.126 +- 0.009 | 0.231 +- 0.013 | 0.236 +- 0.013 | 0.180 +- 0.011 | 0.137 +- 0.008 | 0.195 +- 0.011 |
| GUN2 | all | 10-30 | 0.152 +- 0.005 | 0.599 +- 0.016 | 0.422 +- 0.012 | 0.201 +- 0.006 | 0.128 +- 0.004 | 0.268 +- 0.007 |
| GUN2 | all | 30-100 | 0.163 +- 0.007 | 0.646 +- 0.031 | 0.533 +- 0.026 | 0.208 +- 0.009 | 0.124 +- 0.005 | 0.327 +- 0.014 |

### T3. q/pT times true q pT, share above 0, odd events, all regions

| sample | dxy | tp_pt | B1 | B2 | B3 | S0 | S1 | S2 |
|---|---|---|---|---|---|---|---|---|
| GUN1 | 0-5 | 3-10 | 1.000 +- 0.000 | 0.923 +- 0.021 | 0.961 +- 0.015 | 0.994 +- 0.006 | 0.994 +- 0.006 | 0.987 +- 0.009 |
| GUN1 | 0-5 | 10-30 | 0.972 +- 0.014 | 0.945 +- 0.019 | 0.973 +- 0.013 | 1.000 +- 0.000 | 1.000 +- 0.000 | 0.986 +- 0.010 |
| GUN1 | 0-5 | 30-100 | 0.864 +- 0.028 | 0.820 +- 0.031 | 0.887 +- 0.026 | 0.921 +- 0.022 | 0.921 +- 0.022 | 0.973 +- 0.013 |
| GUN1 | 5-20 | 3-10 | 0.961 +- 0.010 | 0.930 +- 0.013 | 0.971 +- 0.009 | 0.987 +- 0.006 | 0.992 +- 0.005 | 0.995 +- 0.004 |
| GUN1 | 5-20 | 10-30 | 0.814 +- 0.018 | 0.906 +- 0.014 | 0.944 +- 0.011 | 0.955 +- 0.010 | 0.955 +- 0.010 | 0.967 +- 0.008 |
| GUN1 | 5-20 | 30-100 | 0.571 +- 0.024 | 0.800 +- 0.019 | 0.885 +- 0.015 | 0.849 +- 0.017 | 0.848 +- 0.017 | 0.925 +- 0.013 |
| GUN1 | 20-50 | 3-10 | 0.880 +- 0.013 | 0.938 +- 0.009 | 0.962 +- 0.007 | 0.977 +- 0.005 | 0.974 +- 0.006 | 0.995 +- 0.002 |
| GUN1 | 20-50 | 10-30 | 0.615 +- 0.019 | 0.890 +- 0.011 | 0.925 +- 0.009 | 0.915 +- 0.010 | 0.917 +- 0.010 | 0.973 +- 0.006 |
| GUN1 | 20-50 | 30-100 | 0.509 +- 0.019 | 0.823 +- 0.014 | 0.902 +- 0.011 | 0.812 +- 0.014 | 0.826 +- 0.014 | 0.934 +- 0.009 |
| GUN1 | all | 3-10 | 0.922 +- 0.008 | 0.934 +- 0.007 | 0.965 +- 0.005 | 0.982 +- 0.004 | 0.982 +- 0.004 | 0.994 +- 0.002 |
| GUN1 | all | 10-30 | 0.729 +- 0.013 | 0.901 +- 0.008 | 0.936 +- 0.007 | 0.937 +- 0.006 | 0.939 +- 0.006 | 0.972 +- 0.004 |
| GUN1 | all | 30-100 | 0.571 +- 0.014 | 0.815 +- 0.011 | 0.895 +- 0.008 | 0.836 +- 0.010 | 0.844 +- 0.010 | 0.935 +- 0.007 |
| GUN2 | all | 3-10 | 1.000 +- 0.000 | 0.954 +- 0.009 | 0.970 +- 0.007 | 0.988 +- 0.004 | 0.989 +- 0.004 | 0.993 +- 0.003 |
| GUN2 | all | 10-30 | 0.994 +- 0.002 | 0.892 +- 0.007 | 0.962 +- 0.005 | 0.991 +- 0.002 | 0.990 +- 0.002 | 0.978 +- 0.004 |
| GUN2 | all | 30-100 | 0.992 +- 0.003 | 0.865 +- 0.011 | 0.941 +- 0.008 | 0.978 +- 0.005 | 0.978 +- 0.005 | 0.963 +- 0.006 |

### T4. GUN1, tp_pt > 3, all events, muons with the object

| region | dxy | muons | l3 | trk | B1 | B1_L1 |
|---|---|---|---|---|---|---|
| all | 0-1 | 158 | 3 | 54 | 154 | 95 |
| all | 1-5 | 768 | 1 | 146 | 728 | 518 |
| all | 5-10 | 866 | 0 | 85 | 800 | 555 |
| all | 10-20 | 1760 | 0 | 31 | 1618 | 1094 |
| all | 20-50 | 5096 | 0 | 0 | 3913 | 2351 |
| all | all | 8648 | 4 | 316 | 7213 | 4613 |
| barrel | 0-1 | 40 | 0 | 20 | 37 | 28 |
| barrel | 1-5 | 270 | 0 | 41 | 249 | 185 |
| barrel | 5-10 | 306 | 0 | 28 | 265 | 205 |
| barrel | 10-20 | 654 | 0 | 18 | 582 | 452 |
| barrel | 20-50 | 1807 | 0 | 0 | 1507 | 1049 |
| barrel | all | 3077 | 0 | 107 | 2640 | 1919 |
| overlap | 0-1 | 36 | 0 | 13 | 35 | 19 |
| overlap | 1-5 | 136 | 0 | 25 | 124 | 75 |
| overlap | 5-10 | 140 | 0 | 8 | 126 | 65 |
| overlap | 10-20 | 288 | 0 | 3 | 263 | 161 |
| overlap | 20-50 | 864 | 0 | 0 | 694 | 368 |
| overlap | all | 1464 | 0 | 49 | 1242 | 688 |
| endcap | 0-1 | 82 | 3 | 21 | 82 | 48 |
| endcap | 1-5 | 362 | 1 | 80 | 355 | 258 |
| endcap | 5-10 | 420 | 0 | 49 | 409 | 285 |
| endcap | 10-20 | 818 | 0 | 10 | 773 | 481 |
| endcap | 20-50 | 2425 | 0 | 0 | 1712 | 934 |
| endcap | all | 4107 | 4 | 160 | 3331 | 2006 |

### T5. MinBias, events of 5500 with at least one, in brackets events with one that is not real

| method | segments | pass | L1 | > 3 | > 5 | > 10 | > 20 |
|---|---|---|---|---|---|---|---|
| B2 | all | first | any | 770 (67) | 265 (20) | 67 (11) | 44 (7) |
| B2 | all | first | L1 | 42 (0) | 40 (0) | 21 (0) | 7 (0) |
| B2 | all | second | any | 213 (145) | 68 (43) | 37 (28) | 20 (15) |
| B2 | all | second | L1 | 9 (6) | 2 (1) | 2 (1) | 0 (0) |
| B2 | all | either | any | 942 (202) | 328 (62) | 101 (38) | 64 (22) |
| B2 | all | either | L1 | 51 (6) | 42 (1) | 23 (1) | 7 (0) |
| B2 | unclaimed | first | any | 265 (60) | 68 (19) | 28 (10) | 23 (6) |
| B2 | unclaimed | first | L1 | 1 (0) | 1 (0) | 1 (0) | 1 (0) |
| B2 | unclaimed | second | any | 208 (145) | 69 (44) | 35 (27) | 20 (15) |
| B2 | unclaimed | second | L1 | 5 (4) | 0 (0) | 0 (0) | 0 (0) |
| B2 | unclaimed | either | any | 450 (197) | 136 (63) | 63 (37) | 43 (21) |
| B2 | unclaimed | either | L1 | 6 (4) | 1 (0) | 1 (0) | 1 (0) |
| B3 | all | first | any | 878 (111) | 337 (42) | 83 (25) | 43 (16) |
| B3 | all | first | L1 | 44 (0) | 41 (0) | 22 (0) | 12 (0) |
| B3 | all | second | any | 234 (163) | 99 (70) | 55 (45) | 29 (24) |
| B3 | all | second | L1 | 10 (6) | 2 (1) | 1 (0) | 1 (0) |
| B3 | all | either | any | 1062 (270) | 427 (111) | 136 (70) | 72 (40) |
| B3 | all | either | L1 | 54 (6) | 43 (1) | 23 (0) | 13 (0) |
| B3 | unclaimed | first | any | 333 (96) | 101 (40) | 39 (24) | 25 (16) |
| B3 | unclaimed | first | L1 | 1 (0) | 1 (0) | 1 (0) | 1 (0) |
| B3 | unclaimed | second | any | 225 (163) | 100 (71) | 54 (45) | 28 (24) |
| B3 | unclaimed | second | L1 | 6 (4) | 0 (0) | 0 (0) | 0 (0) |
| B3 | unclaimed | either | any | 534 (256) | 199 (111) | 93 (69) | 53 (40) |
| B3 | unclaimed | either | L1 | 7 (4) | 1 (0) | 1 (0) | 1 (0) |

### T6. MinBias, events of 5500 with at least one, in brackets events with one that is not real

| method | condition | > 3 | > 5 | > 10 | > 20 |
|---|---|---|---|---|---|
| S0 | any | 5140 (5033) | 4339 (4198) | 2600 (2500) | 1656 (1583) |
| S0 | no_good_track | 5091 (5031) | 4282 (4196) | 2578 (2500) | 1638 (1582) |
| S0 | L1 | 96 (21) | 94 (21) | 49 (15) | 24 (8) |
| S0 | no_good_track_and_L1 | 40 (21) | 40 (21) | 27 (15) | 13 (8) |
| S1 | any | 4500 (4281) | 3181 (2980) | 1526 (1449) | 857 (831) |
| S1 | no_good_track | 4371 (4281) | 3057 (2980) | 1493 (1449) | 850 (831) |
| S1 | L1 | 71 (7) | 70 (6) | 43 (4) | 9 (3) |
| S1 | no_good_track_and_L1 | 18 (7) | 18 (6) | 12 (4) | 4 (3) |
| S2 | any | 5185 (5125) | 4619 (4546) | 3550 (3478) | 631 (600) |
| S2 | no_good_track | 5155 (5125) | 4585 (4546) | 3532 (3478) | 620 (600) |
| S2 | L1 | 67 (13) | 57 (10) | 27 (5) | 7 (0) |
| S2 | no_good_track_and_L1 | 26 (13) | 17 (10) | 9 (5) | 0 (0) |

## 5. What a reader should know
1. **MinBias compares methods with different inputs.** B2 and B3 use only segments inside +-12.5 ns. That is 17 of 99 segments per event. S0, S1, S2 give an object above 3 GeV in 82 to 94 percent of events, and in nearly all of these events one is not real. Without the time window the B methods also explode. Events above 3 GeV go from 942 to 4031 for B2 and from 1062 to 4291 for B3. Not real goes from 202 to 3748 and from 270 to 4035. So a large part of the gap between T5 and T6 may come from the time window. I could not test this on the S side. DEFINITIONS.md does not say if the S methods use any time cut. In the guns, which have no pileup, removing the window changes the found counts of B1, B2, B3 by at most 0.3 percent.
2. **The removal of good tracks also differs.** T5 removes segments that a good track claims. T6 removes tracks within dR 0.3 of a good track. These are different operations.
3. **B2 and B3 give too high a pT, also for prompt muons.** In GUN2 at 30 to 40 GeV the median of q/pT times true is 0.771 +- 0.027 for B2 and 0.853 +- 0.019 for B3. B1, S0, S1 are within 1.3 percent of 1. The width is 0.65 and 0.53, against 0.12 to 0.21 for B1, S0, S1. So for prompt muons B2 and B3 are worse than B1 in pT. At 30 to 40 GeV the share above 10 GeV is 907 for B1, 823 for B2, 861 for B3 of 928. Prompt muons of 10 to 15 GeV are put above 20 GeV 13 times by B1, 92 by B2, 67 by B3, of 408.
4. **Part of the B2 bias comes from the choice of the pair.** The refit takes the pair with the smallest error of k. The error is computed with u = |k|, so a small fitted |k| gets a small error and wins. I ranked the pairs by the error at one common u = 0.05 as a test. The B2 median at 30 to 40 GeV in GUN2 moves from 0.771 to 0.879, in GUN1 at 30 to 100 GeV from 0.712 to 0.812. The width gets larger. B3 hardly moves (0.853 to 0.862). So part of the bias is in the fits themselves.
5. **B1 and S1 lose the momentum at large dxy.** At dxy 20 to 50 and 30 to 100 GeV the B1 charge is right in 51 percent, so B1 then has no charge information. Its found count stays high. "Found at any pT" (T1) hides this. T2 and T3 must be read with T1.
6. **The cone costs the B methods and S1 muons at large dxy.** The phi of a B candidate is not corrected for the start distance. For dxy above 20 the nearest B2 object is 0.27 away in the median, 90 percent are within 0.45. S0 and S2 are at 0.06 and 0.04. Opening the cone from 0.5 to 0.7 gives B2 135 more muons of 4326, B1 152, S1 176, S0 33, S2 45. It is an unequal condition in T1 and T2.
7. **The phi of the second pass is the phi at the station.** It has no bending correction. Soft muons bend by more than 0.5 there. In MinBias this calls real second-pass muons not real, and it can break or make an L1 match. With phi taken back to the beam line with k2 and d2 the second pass with L1 above 3 GeV goes from 9 (6 not real) to 2 (0 not real). The same correction on the first pass makes things worse for prompt muons (B2 found 3279 to 3179 in GUN2), because d is poorly measured. First-pass events with L1 that are not real go from 0 to 5.
8. **No wrong muon in the cone in the guns.** The two muons are always more than 3.1 apart in dR. Duplicates matter a little. 4.4 percent of the muons found by B2 in GUN1 have more than one object, 0.5 percent for B1 and S0. T2 takes the highest pT, which favours B2 and B3. The nearest object differs in 103 of 4010 muons.
9. **L1 standalone has two entries for most muons.** 83 percent of the found muons in GUN1 and 90 percent in GUN2 have more than one l1sa_* object. T2 takes the highest of them, so its pT is biased up.
10. **The dxy bins of T4 mix in the start radius.** Of 158 muons with dxy below 1 cm, 90 start more than 20 cm from the beam line. The low track count there (54 of 158) is due to this at least in part. l3_* is nearly empty in GUN1, 4 of 8648. Only 6 muons have dxy below 1 and start within 2 cm. So GUN1 cannot tell how l3 does for muons near the beam line.
11. **tp_pt bins.** GUN1 was made in three pT slices of equal size, 3-10, 10-30, 30-100. Its 2-5 bin holds only 3-5 GeV. GUN2 ends at 40 GeV, so its 30-100 bin is its 30-40 bin. The totals over pT depend on this mix. GUN1 and GUN2 rows of the same pT bin are not like for like at 2-5 and 30-100.
12. **Gaps in the constants.** Pair (7,8) is switched off. DT pair (1,2) has no constants at |eta| 0.2 to 0.3. At 1.1 to 1.2 few pairs exist. There is nothing above 2.4. In GUN1 at |eta| 1.04 to 1.2, B1 finds 241 and B2 276 of 296, S0 284. At 2.2 to 2.4, B1 finds 269 and B2 356 of 414, S0 392.
13. **Chance matches in MinBias are small but count for S.** With the true muons of the next event, 308 of 16319 S0 objects above 3 GeV are called real. 1524 are called real with the right event. For the first pass of B2 it is 17 against 748 of 815.
14. **Even against odd.** Found shares agree within 1 percentage point for B1, B2, B3, S0, S1, S2, and within 2.1 for the second pass alone and L1. I see no sign that tuning on even events helps the odd ones. MinBias uses all events, also the even ones.
15. **Charge.** In both guns the median for q = +1 and q = -1 agrees within 0.03. No charge bias was found.
16. **Small counts.** T5 with L1 above 10 GeV has 23 events for both B2 and B3. After removing claimed segments 1 event is left. Nothing can be said on a difference there.

## 6. Not done
- The stored tracks S0, S1, S2 were taken as they are. They were not remade.
- The tables and windows made on even events were not remade.
- Nothing was deleted. Two early pilot logs with errors are still in check/log (pilot_.log, pilot_driver.log).
