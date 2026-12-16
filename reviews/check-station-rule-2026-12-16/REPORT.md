# Independent recompute, six methods, counts only
Written Wed 16 Dec 2026, 12:06 PT. Model claude-opus-5-5. Skill file how-ayagil-works/SKILL.md, 19932 bytes, dated 15 Dec 2026 08:08 (a second copy has the same size and date 1 Jan 1980).

## Commands
    source /ceph/users/yagil/muhlt/blind-2026-12-16-stations/check/code/env.sh
    nice -n 19 python3 check/code/extract.py 0 60                  (test on two files)
    setsid nohup bash check/code/run_all.sh > check/out/extract.log   (110 files, 8 processes, finished 12:04:23 PT)
    python3 check/code/analyse.py > check/out/analyse.log
    python3 check/code/sanity.py ; python3 check/code/ybias.py ; python3 check/code/pivot.py

# Tables by method

### Found, count (percent ± binomial error)

| sample | half | region | true | M1 | P | Q | R | S | T |
|---|---|---|---|---|---|---|---|---|---|
| BsToMuMu | odd | all | 3720 | 2927 (78.68 ± 0.67) | 2974 (79.95 ± 0.66) | 2810 (75.54 ± 0.70) | 3002 (80.70 ± 0.65) | 2939 (79.01 ± 0.67) | 2955 (79.44 ± 0.66) |
| BsToMuMu | odd | barrel | 1377 | 1000 (72.62 ± 1.20) | 987 (71.68 ± 1.21) | 876 (63.62 ± 1.30) | 987 (71.68 ± 1.21) | 960 (69.72 ± 1.24) | 960 (69.72 ± 1.24) |
| BsToMuMu | odd | overlap | 694 | 495 (71.33 ± 1.72) | 514 (74.06 ± 1.66) | 461 (66.43 ± 1.79) | 514 (74.06 ± 1.66) | 506 (72.91 ± 1.69) | 506 (72.91 ± 1.69) |
| BsToMuMu | odd | endcap | 1649 | 1432 (86.84 ± 0.83) | 1473 (89.33 ± 0.76) | 1473 (89.33 ± 0.76) | 1501 (91.02 ± 0.70) | 1473 (89.33 ± 0.76) | 1489 (90.30 ± 0.73) |
| BsToMuMu | even | all | 3676 | none | 2945 (80.11 ± 0.66) | 2770 (75.35 ± 0.71) | 2958 (80.47 ± 0.65) | 2906 (79.05 ± 0.67) | 2915 (79.30 ± 0.67) |
| BsToMuMu | even | barrel | 1410 | none | 998 (70.78 ± 1.21) | 875 (62.06 ± 1.29) | 998 (70.78 ± 1.21) | 966 (68.51 ± 1.24) | 966 (68.51 ± 1.24) |
| BsToMuMu | even | overlap | 661 | none | 494 (74.74 ± 1.69) | 442 (66.87 ± 1.83) | 494 (74.74 ± 1.69) | 487 (73.68 ± 1.71) | 487 (73.68 ± 1.71) |
| BsToMuMu | even | endcap | 1605 | none | 1453 (90.53 ± 0.73) | 1453 (90.53 ± 0.73) | 1466 (91.34 ± 0.70) | 1453 (90.53 ± 0.73) | 1462 (91.09 ± 0.71) |
| ZMM | odd | all | 649 | 620 (95.53 ± 0.81) | 619 (95.38 ± 0.82) | 612 (94.30 ± 0.91) | 619 (95.38 ± 0.82) | 612 (94.30 ± 0.91) | 612 (94.30 ± 0.91) |
| ZMM | odd | barrel | 239 | 227 (94.98 ± 1.41) | 228 (95.40 ± 1.36) | 223 (93.31 ± 1.62) | 228 (95.40 ± 1.36) | 223 (93.31 ± 1.62) | 223 (93.31 ± 1.62) |
| ZMM | odd | overlap | 108 | 102 (94.44 ± 2.20) | 101 (93.52 ± 2.37) | 99 (91.67 ± 2.66) | 101 (93.52 ± 2.37) | 99 (91.67 ± 2.66) | 99 (91.67 ± 2.66) |
| ZMM | odd | endcap | 302 | 291 (96.36 ± 1.08) | 290 (96.03 ± 1.12) | 290 (96.03 ± 1.12) | 290 (96.03 ± 1.12) | 290 (96.03 ± 1.12) | 290 (96.03 ± 1.12) |
| ZMM | even | all | 597 | none | 571 (95.64 ± 0.84) | 560 (93.80 ± 0.99) | 572 (95.81 ± 0.82) | 560 (93.80 ± 0.99) | 560 (93.80 ± 0.99) |
| ZMM | even | barrel | 227 | none | 218 (96.04 ± 1.30) | 211 (92.95 ± 1.70) | 218 (96.04 ± 1.30) | 211 (92.95 ± 1.70) | 211 (92.95 ± 1.70) |
| ZMM | even | overlap | 97 | none | 96 (98.97 ± 1.03) | 92 (94.85 ± 2.25) | 96 (98.97 ± 1.03) | 92 (94.85 ± 2.25) | 92 (94.85 ± 2.25) |
| ZMM | even | endcap | 273 | none | 257 (94.14 ± 1.42) | 257 (94.14 ± 1.42) | 258 (94.51 ± 1.38) | 257 (94.14 ± 1.42) | 257 (94.14 ± 1.42) |

### BsToMuMu in true pT bins

| half | true pT | region | true | M1 | P | Q | R | S | T |
|---|---|---|---|---|---|---|---|---|---|
| odd | 3-4 | all | 1106 | 531 (48.01 ± 1.50) | 595 (53.80 ± 1.50) | 513 (46.38 ± 1.50) | 605 (54.70 ± 1.50) | 595 (53.80 ± 1.50) | 605 (54.70 ± 1.50) |
| odd | 3-4 | barrel | 402 | 111 (27.61 ± 2.23) | 105 (26.12 ± 2.19) | 59 (14.68 ± 1.76) | 105 (26.12 ± 2.19) | 105 (26.12 ± 2.19) | 105 (26.12 ± 2.19) |
| odd | 3-4 | overlap | 224 | 85 (37.95 ± 3.24) | 100 (44.64 ± 3.32) | 64 (28.57 ± 3.02) | 100 (44.64 ± 3.32) | 100 (44.64 ± 3.32) | 100 (44.64 ± 3.32) |
| odd | 3-4 | endcap | 480 | 335 (69.79 ± 2.10) | 390 (81.25 ± 1.78) | 390 (81.25 ± 1.78) | 400 (83.33 ± 1.70) | 390 (81.25 ± 1.78) | 400 (83.33 ± 1.70) |
| odd | 4-5 | all | 762 | 654 (85.83 ± 1.26) | 646 (84.78 ± 1.30) | 600 (78.74 ± 1.48) | 653 (85.70 ± 1.27) | 646 (84.78 ± 1.30) | 652 (85.56 ± 1.27) |
| odd | 4-5 | barrel | 278 | 229 (82.37 ± 2.29) | 226 (81.29 ± 2.34) | 189 (67.99 ± 2.80) | 226 (81.29 ± 2.34) | 226 (81.29 ± 2.34) | 226 (81.29 ± 2.34) |
| odd | 4-5 | overlap | 135 | 108 (80.00 ± 3.44) | 108 (80.00 ± 3.44) | 99 (73.33 ± 3.81) | 108 (80.00 ± 3.44) | 108 (80.00 ± 3.44) | 108 (80.00 ± 3.44) |
| odd | 4-5 | endcap | 349 | 317 (90.83 ± 1.54) | 312 (89.40 ± 1.65) | 312 (89.40 ± 1.65) | 319 (91.40 ± 1.50) | 312 (89.40 ± 1.65) | 318 (91.12 ± 1.52) |
| odd | 5-10 | all | 1415 | 1329 (93.92 ± 0.64) | 1321 (93.36 ± 0.66) | 1293 (91.38 ± 0.75) | 1330 (93.99 ± 0.63) | 1294 (91.45 ± 0.74) | 1294 (91.45 ± 0.74) |
| odd | 5-10 | barrel | 512 | 486 (94.92 ± 0.97) | 482 (94.14 ± 1.04) | 461 (90.04 ± 1.32) | 482 (94.14 ± 1.04) | 462 (90.23 ± 1.31) | 462 (90.23 ± 1.31) |
| odd | 5-10 | overlap | 258 | 231 (89.53 ± 1.91) | 233 (90.31 ± 1.84) | 226 (87.60 ± 2.05) | 233 (90.31 ± 1.84) | 226 (87.60 ± 2.05) | 226 (87.60 ± 2.05) |
| odd | 5-10 | endcap | 645 | 612 (94.88 ± 0.87) | 606 (93.95 ± 0.94) | 606 (93.95 ± 0.94) | 615 (95.35 ± 0.83) | 606 (93.95 ± 0.94) | 606 (93.95 ± 0.94) |
| odd | >10 | all | 437 | 413 (94.51 ± 1.09) | 412 (94.28 ± 1.11) | 404 (92.45 ± 1.26) | 414 (94.74 ± 1.07) | 404 (92.45 ± 1.26) | 404 (92.45 ± 1.26) |
| odd | >10 | barrel | 185 | 174 (94.05 ± 1.74) | 174 (94.05 ± 1.74) | 167 (90.27 ± 2.18) | 174 (94.05 ± 1.74) | 167 (90.27 ± 2.18) | 167 (90.27 ± 2.18) |
| odd | >10 | overlap | 77 | 71 (92.21 ± 3.05) | 73 (94.81 ± 2.53) | 72 (93.51 ± 2.81) | 73 (94.81 ± 2.53) | 72 (93.51 ± 2.81) | 72 (93.51 ± 2.81) |
| odd | >10 | endcap | 175 | 168 (96.00 ± 1.48) | 165 (94.29 ± 1.75) | 165 (94.29 ± 1.75) | 167 (95.43 ± 1.58) | 165 (94.29 ± 1.75) | 165 (94.29 ± 1.75) |
| even | 3-4 | all | 1138 | none | 640 (56.24 ± 1.47) | 547 (48.07 ± 1.48) | 647 (56.85 ± 1.47) | 640 (56.24 ± 1.47) | 647 (56.85 ± 1.47) |
| even | 3-4 | barrel | 440 | none | 134 (30.45 ± 2.19) | 73 (16.59 ± 1.77) | 134 (30.45 ± 2.19) | 134 (30.45 ± 2.19) | 134 (30.45 ± 2.19) |
| even | 3-4 | overlap | 203 | none | 82 (40.39 ± 3.44) | 50 (24.63 ± 3.02) | 82 (40.39 ± 3.44) | 82 (40.39 ± 3.44) | 82 (40.39 ± 3.44) |
| even | 3-4 | endcap | 495 | none | 424 (85.66 ± 1.58) | 424 (85.66 ± 1.58) | 431 (87.07 ± 1.51) | 424 (85.66 ± 1.58) | 431 (87.07 ± 1.51) |
| even | 4-5 | all | 713 | none | 595 (83.45 ± 1.39) | 552 (77.42 ± 1.57) | 597 (83.73 ± 1.38) | 595 (83.45 ± 1.39) | 597 (83.73 ± 1.38) |
| even | 4-5 | barrel | 281 | none | 213 (75.80 ± 2.55) | 183 (65.12 ± 2.84) | 213 (75.80 ± 2.55) | 213 (75.80 ± 2.55) | 213 (75.80 ± 2.55) |
| even | 4-5 | overlap | 127 | none | 105 (82.68 ± 3.36) | 92 (72.44 ± 3.96) | 105 (82.68 ± 3.36) | 105 (82.68 ± 3.36) | 105 (82.68 ± 3.36) |
| even | 4-5 | endcap | 305 | none | 277 (90.82 ± 1.65) | 277 (90.82 ± 1.65) | 279 (91.48 ± 1.60) | 277 (90.82 ± 1.65) | 279 (91.48 ± 1.60) |
| even | 5-10 | all | 1437 | none | 1346 (93.67 ± 0.64) | 1308 (91.02 ± 0.75) | 1350 (93.95 ± 0.63) | 1308 (91.02 ± 0.75) | 1308 (91.02 ± 0.75) |
| even | 5-10 | barrel | 544 | none | 514 (94.49 ± 0.98) | 483 (88.79 ± 1.35) | 514 (94.49 ± 0.98) | 483 (88.79 ± 1.35) | 483 (88.79 ± 1.35) |
| even | 5-10 | overlap | 257 | none | 236 (91.83 ± 1.71) | 229 (89.11 ± 1.94) | 236 (91.83 ± 1.71) | 229 (89.11 ± 1.94) | 229 (89.11 ± 1.94) |
| even | 5-10 | endcap | 636 | none | 596 (93.71 ± 0.96) | 596 (93.71 ± 0.96) | 600 (94.34 ± 0.92) | 596 (93.71 ± 0.96) | 596 (93.71 ± 0.96) |
| even | >10 | all | 388 | none | 364 (93.81 ± 1.22) | 363 (93.56 ± 1.25) | 364 (93.81 ± 1.22) | 363 (93.56 ± 1.25) | 363 (93.56 ± 1.25) |
| even | >10 | barrel | 145 | none | 137 (94.48 ± 1.90) | 136 (93.79 ± 2.00) | 137 (94.48 ± 1.90) | 136 (93.79 ± 2.00) | 136 (93.79 ± 2.00) |
| even | >10 | overlap | 74 | none | 71 (95.95 ± 2.29) | 71 (95.95 ± 2.29) | 71 (95.95 ± 2.29) | 71 (95.95 ± 2.29) | 71 (95.95 ± 2.29) |
| even | >10 | endcap | 169 | none | 156 (92.31 ± 2.05) | 156 (92.31 ± 2.05) | 156 (92.31 ± 2.05) | 156 (92.31 ± 2.05) | 156 (92.31 ± 2.05) |

### MinBias real, count ± error

| half | region | M1 | P | Q | R | S | T |
|---|---|---|---|---|---|---|---|
| odd | all | 199 ± 14.0 | 253 ± 15.8 | 235 ± 15.3 | 254 ± 15.8 | 249 ± 15.7 | 250 ± 15.7 |
| odd | barrel | 71 ± 8.3 | 78 ± 8.7 | 64 ± 7.9 | 78 ± 8.7 | 74 ± 8.5 | 74 ± 8.5 |
| odd | overlap | 36 ± 6.0 | 46 ± 6.7 | 42 ± 6.4 | 46 ± 6.7 | 46 ± 6.7 | 46 ± 6.7 |
| odd | endcap | 92 ± 9.9 | 129 ± 11.6 | 129 ± 11.6 | 130 ± 11.7 | 129 ± 11.6 | 130 ± 11.7 |
| even | all | none | 271 ± 16.5 | 257 ± 16.1 | 272 ± 16.5 | 269 ± 16.5 | 270 ± 16.5 |
| even | barrel | none | 67 ± 8.1 | 55 ± 7.3 | 67 ± 8.1 | 65 ± 8.0 | 65 ± 8.0 |
| even | overlap | none | 45 ± 6.8 | 43 ± 6.7 | 45 ± 6.8 | 45 ± 6.8 | 45 ± 6.8 |
| even | endcap | none | 159 ± 12.8 | 159 ± 12.8 | 160 ± 12.8 | 159 ± 12.8 | 160 ± 12.8 |

### MinBias fake, count ± error

| half | region | M1 | P | Q | R | S | T |
|---|---|---|---|---|---|---|---|
| odd | all | 259 ± 17.7 | 178 ± 13.4 | 129 ± 11.4 | 297 ± 17.1 | 176 ± 13.3 | 288 ± 16.8 |
| odd | barrel | 43 ± 6.8 | 41 ± 6.4 | 17 ± 4.1 | 41 ± 6.4 | 39 ± 6.2 | 39 ± 6.2 |
| odd | overlap | 27 ± 5.2 | 33 ± 5.7 | 8 ± 2.8 | 33 ± 5.7 | 33 ± 5.7 | 33 ± 5.7 |
| odd | endcap | 189 ± 15.1 | 104 ± 10.4 | 104 ± 10.4 | 223 ± 14.9 | 104 ± 10.4 | 216 ± 14.7 |
| even | all | none | 186 ± 13.8 | 146 ± 12.3 | 318 ± 17.8 | 184 ± 13.7 | 311 ± 17.6 |
| even | barrel | none | 30 ± 5.4 | 15 ± 3.9 | 30 ± 5.4 | 28 ± 5.3 | 28 ± 5.3 |
| even | overlap | none | 34 ± 5.8 | 9 ± 3.0 | 34 ± 5.8 | 34 ± 5.8 | 34 ± 5.8 |
| even | endcap | none | 122 ± 11.3 | 122 ± 11.3 | 254 ± 16.1 | 122 ± 11.3 | 249 ± 15.9 |

# Raw output of analyse.py
```
duplicate events 0
file totals {'n': 11442, 'odd': 5734, 'nedm': 5734, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}

## files_check.csv
sample | files | events | odd | even | M1 events | M1 events not in ntuple | odd events without M1 | even events with M1
BsToMuMu | 45 | 5089 | 2542 | 2547 | 2542 | 0 | 0 | 0
ZMM | 10 | 853 | 442 | 411 | 442 | 0 | 0 | 0
MinBias | 55 | 5500 | 2750 | 2750 | 2750 | 0 | 0 | 0

## 1_events_true.csv
sample | half | events | true all | true barrel | true overlap | true endcap
BsToMuMu | odd | 2542 | 3720 | 1377 | 694 | 1649
BsToMuMu | even | 2547 | 3676 | 1410 | 661 | 1605
ZMM | odd | 442 | 649 | 239 | 108 | 302
ZMM | even | 411 | 597 | 227 | 97 | 273
MinBias (same selection) | odd | 2750 | 2 | 1 | 0 | 1
MinBias (same selection) | even | 2750 | 1 | 1 | 0 | 0

## 2a_found.csv
sample | half | region | method | found | true | percent | binomial error
BsToMuMu | odd | all | M1 | 2927 | 3720 | 78.68 | 0.67
BsToMuMu | odd | all | P | 2974 | 3720 | 79.95 | 0.66
BsToMuMu | odd | all | Q | 2810 | 3720 | 75.54 | 0.70
BsToMuMu | odd | all | R | 3002 | 3720 | 80.70 | 0.65
BsToMuMu | odd | all | S | 2939 | 3720 | 79.01 | 0.67
BsToMuMu | odd | all | T | 2955 | 3720 | 79.44 | 0.66
BsToMuMu | odd | barrel | M1 | 1000 | 1377 | 72.62 | 1.20
BsToMuMu | odd | barrel | P | 987 | 1377 | 71.68 | 1.21
BsToMuMu | odd | barrel | Q | 876 | 1377 | 63.62 | 1.30
BsToMuMu | odd | barrel | R | 987 | 1377 | 71.68 | 1.21
BsToMuMu | odd | barrel | S | 960 | 1377 | 69.72 | 1.24
BsToMuMu | odd | barrel | T | 960 | 1377 | 69.72 | 1.24
BsToMuMu | odd | overlap | M1 | 495 | 694 | 71.33 | 1.72
BsToMuMu | odd | overlap | P | 514 | 694 | 74.06 | 1.66
BsToMuMu | odd | overlap | Q | 461 | 694 | 66.43 | 1.79
BsToMuMu | odd | overlap | R | 514 | 694 | 74.06 | 1.66
BsToMuMu | odd | overlap | S | 506 | 694 | 72.91 | 1.69
BsToMuMu | odd | overlap | T | 506 | 694 | 72.91 | 1.69
BsToMuMu | odd | endcap | M1 | 1432 | 1649 | 86.84 | 0.83
BsToMuMu | odd | endcap | P | 1473 | 1649 | 89.33 | 0.76
BsToMuMu | odd | endcap | Q | 1473 | 1649 | 89.33 | 0.76
BsToMuMu | odd | endcap | R | 1501 | 1649 | 91.02 | 0.70
BsToMuMu | odd | endcap | S | 1473 | 1649 | 89.33 | 0.76
BsToMuMu | odd | endcap | T | 1489 | 1649 | 90.30 | 0.73
BsToMuMu | even | all | P | 2945 | 3676 | 80.11 | 0.66
BsToMuMu | even | all | Q | 2770 | 3676 | 75.35 | 0.71
BsToMuMu | even | all | R | 2958 | 3676 | 80.47 | 0.65
BsToMuMu | even | all | S | 2906 | 3676 | 79.05 | 0.67
BsToMuMu | even | all | T | 2915 | 3676 | 79.30 | 0.67
BsToMuMu | even | barrel | P | 998 | 1410 | 70.78 | 1.21
BsToMuMu | even | barrel | Q | 875 | 1410 | 62.06 | 1.29
BsToMuMu | even | barrel | R | 998 | 1410 | 70.78 | 1.21
BsToMuMu | even | barrel | S | 966 | 1410 | 68.51 | 1.24
BsToMuMu | even | barrel | T | 966 | 1410 | 68.51 | 1.24
BsToMuMu | even | overlap | P | 494 | 661 | 74.74 | 1.69
BsToMuMu | even | overlap | Q | 442 | 661 | 66.87 | 1.83
BsToMuMu | even | overlap | R | 494 | 661 | 74.74 | 1.69
BsToMuMu | even | overlap | S | 487 | 661 | 73.68 | 1.71
BsToMuMu | even | overlap | T | 487 | 661 | 73.68 | 1.71
BsToMuMu | even | endcap | P | 1453 | 1605 | 90.53 | 0.73
BsToMuMu | even | endcap | Q | 1453 | 1605 | 90.53 | 0.73
BsToMuMu | even | endcap | R | 1466 | 1605 | 91.34 | 0.70
BsToMuMu | even | endcap | S | 1453 | 1605 | 90.53 | 0.73
BsToMuMu | even | endcap | T | 1462 | 1605 | 91.09 | 0.71
ZMM | odd | all | M1 | 620 | 649 | 95.53 | 0.81
ZMM | odd | all | P | 619 | 649 | 95.38 | 0.82
ZMM | odd | all | Q | 612 | 649 | 94.30 | 0.91
ZMM | odd | all | R | 619 | 649 | 95.38 | 0.82
ZMM | odd | all | S | 612 | 649 | 94.30 | 0.91
ZMM | odd | all | T | 612 | 649 | 94.30 | 0.91
ZMM | odd | barrel | M1 | 227 | 239 | 94.98 | 1.41
ZMM | odd | barrel | P | 228 | 239 | 95.40 | 1.36
ZMM | odd | barrel | Q | 223 | 239 | 93.31 | 1.62
ZMM | odd | barrel | R | 228 | 239 | 95.40 | 1.36
ZMM | odd | barrel | S | 223 | 239 | 93.31 | 1.62
ZMM | odd | barrel | T | 223 | 239 | 93.31 | 1.62
ZMM | odd | overlap | M1 | 102 | 108 | 94.44 | 2.20
ZMM | odd | overlap | P | 101 | 108 | 93.52 | 2.37
ZMM | odd | overlap | Q | 99 | 108 | 91.67 | 2.66
ZMM | odd | overlap | R | 101 | 108 | 93.52 | 2.37
ZMM | odd | overlap | S | 99 | 108 | 91.67 | 2.66
ZMM | odd | overlap | T | 99 | 108 | 91.67 | 2.66
ZMM | odd | endcap | M1 | 291 | 302 | 96.36 | 1.08
ZMM | odd | endcap | P | 290 | 302 | 96.03 | 1.12
ZMM | odd | endcap | Q | 290 | 302 | 96.03 | 1.12
ZMM | odd | endcap | R | 290 | 302 | 96.03 | 1.12
ZMM | odd | endcap | S | 290 | 302 | 96.03 | 1.12
ZMM | odd | endcap | T | 290 | 302 | 96.03 | 1.12
ZMM | even | all | P | 571 | 597 | 95.64 | 0.84
ZMM | even | all | Q | 560 | 597 | 93.80 | 0.99
ZMM | even | all | R | 572 | 597 | 95.81 | 0.82
ZMM | even | all | S | 560 | 597 | 93.80 | 0.99
ZMM | even | all | T | 560 | 597 | 93.80 | 0.99
ZMM | even | barrel | P | 218 | 227 | 96.04 | 1.30
ZMM | even | barrel | Q | 211 | 227 | 92.95 | 1.70
ZMM | even | barrel | R | 218 | 227 | 96.04 | 1.30
ZMM | even | barrel | S | 211 | 227 | 92.95 | 1.70
ZMM | even | barrel | T | 211 | 227 | 92.95 | 1.70
ZMM | even | overlap | P | 96 | 97 | 98.97 | 1.03
ZMM | even | overlap | Q | 92 | 97 | 94.85 | 2.25
ZMM | even | overlap | R | 96 | 97 | 98.97 | 1.03
ZMM | even | overlap | S | 92 | 97 | 94.85 | 2.25
ZMM | even | overlap | T | 92 | 97 | 94.85 | 2.25
ZMM | even | endcap | P | 257 | 273 | 94.14 | 1.42
ZMM | even | endcap | Q | 257 | 273 | 94.14 | 1.42
ZMM | even | endcap | R | 258 | 273 | 94.51 | 1.38
ZMM | even | endcap | S | 257 | 273 | 94.14 | 1.42
ZMM | even | endcap | T | 257 | 273 | 94.14 | 1.42

## 2b_found_ptbins_BsToMuMu.csv
half | true pT | region | method | found | true | percent | binomial error
odd | 3-4 | all | M1 | 531 | 1106 | 48.01 | 1.50
odd | 3-4 | all | P | 595 | 1106 | 53.80 | 1.50
odd | 3-4 | all | Q | 513 | 1106 | 46.38 | 1.50
odd | 3-4 | all | R | 605 | 1106 | 54.70 | 1.50
odd | 3-4 | all | S | 595 | 1106 | 53.80 | 1.50
odd | 3-4 | all | T | 605 | 1106 | 54.70 | 1.50
odd | 3-4 | barrel | M1 | 111 | 402 | 27.61 | 2.23
odd | 3-4 | barrel | P | 105 | 402 | 26.12 | 2.19
odd | 3-4 | barrel | Q | 59 | 402 | 14.68 | 1.76
odd | 3-4 | barrel | R | 105 | 402 | 26.12 | 2.19
odd | 3-4 | barrel | S | 105 | 402 | 26.12 | 2.19
odd | 3-4 | barrel | T | 105 | 402 | 26.12 | 2.19
odd | 3-4 | overlap | M1 | 85 | 224 | 37.95 | 3.24
odd | 3-4 | overlap | P | 100 | 224 | 44.64 | 3.32
odd | 3-4 | overlap | Q | 64 | 224 | 28.57 | 3.02
odd | 3-4 | overlap | R | 100 | 224 | 44.64 | 3.32
odd | 3-4 | overlap | S | 100 | 224 | 44.64 | 3.32
odd | 3-4 | overlap | T | 100 | 224 | 44.64 | 3.32
odd | 3-4 | endcap | M1 | 335 | 480 | 69.79 | 2.10
odd | 3-4 | endcap | P | 390 | 480 | 81.25 | 1.78
odd | 3-4 | endcap | Q | 390 | 480 | 81.25 | 1.78
odd | 3-4 | endcap | R | 400 | 480 | 83.33 | 1.70
odd | 3-4 | endcap | S | 390 | 480 | 81.25 | 1.78
odd | 3-4 | endcap | T | 400 | 480 | 83.33 | 1.70
odd | 4-5 | all | M1 | 654 | 762 | 85.83 | 1.26
odd | 4-5 | all | P | 646 | 762 | 84.78 | 1.30
odd | 4-5 | all | Q | 600 | 762 | 78.74 | 1.48
odd | 4-5 | all | R | 653 | 762 | 85.70 | 1.27
odd | 4-5 | all | S | 646 | 762 | 84.78 | 1.30
odd | 4-5 | all | T | 652 | 762 | 85.56 | 1.27
odd | 4-5 | barrel | M1 | 229 | 278 | 82.37 | 2.29
odd | 4-5 | barrel | P | 226 | 278 | 81.29 | 2.34
odd | 4-5 | barrel | Q | 189 | 278 | 67.99 | 2.80
odd | 4-5 | barrel | R | 226 | 278 | 81.29 | 2.34
odd | 4-5 | barrel | S | 226 | 278 | 81.29 | 2.34
odd | 4-5 | barrel | T | 226 | 278 | 81.29 | 2.34
odd | 4-5 | overlap | M1 | 108 | 135 | 80.00 | 3.44
odd | 4-5 | overlap | P | 108 | 135 | 80.00 | 3.44
odd | 4-5 | overlap | Q | 99 | 135 | 73.33 | 3.81
odd | 4-5 | overlap | R | 108 | 135 | 80.00 | 3.44
odd | 4-5 | overlap | S | 108 | 135 | 80.00 | 3.44
odd | 4-5 | overlap | T | 108 | 135 | 80.00 | 3.44
odd | 4-5 | endcap | M1 | 317 | 349 | 90.83 | 1.54
odd | 4-5 | endcap | P | 312 | 349 | 89.40 | 1.65
odd | 4-5 | endcap | Q | 312 | 349 | 89.40 | 1.65
odd | 4-5 | endcap | R | 319 | 349 | 91.40 | 1.50
odd | 4-5 | endcap | S | 312 | 349 | 89.40 | 1.65
odd | 4-5 | endcap | T | 318 | 349 | 91.12 | 1.52
odd | 5-10 | all | M1 | 1329 | 1415 | 93.92 | 0.64
odd | 5-10 | all | P | 1321 | 1415 | 93.36 | 0.66
odd | 5-10 | all | Q | 1293 | 1415 | 91.38 | 0.75
odd | 5-10 | all | R | 1330 | 1415 | 93.99 | 0.63
odd | 5-10 | all | S | 1294 | 1415 | 91.45 | 0.74
odd | 5-10 | all | T | 1294 | 1415 | 91.45 | 0.74
odd | 5-10 | barrel | M1 | 486 | 512 | 94.92 | 0.97
odd | 5-10 | barrel | P | 482 | 512 | 94.14 | 1.04
odd | 5-10 | barrel | Q | 461 | 512 | 90.04 | 1.32
odd | 5-10 | barrel | R | 482 | 512 | 94.14 | 1.04
odd | 5-10 | barrel | S | 462 | 512 | 90.23 | 1.31
odd | 5-10 | barrel | T | 462 | 512 | 90.23 | 1.31
odd | 5-10 | overlap | M1 | 231 | 258 | 89.53 | 1.91
odd | 5-10 | overlap | P | 233 | 258 | 90.31 | 1.84
odd | 5-10 | overlap | Q | 226 | 258 | 87.60 | 2.05
odd | 5-10 | overlap | R | 233 | 258 | 90.31 | 1.84
odd | 5-10 | overlap | S | 226 | 258 | 87.60 | 2.05
odd | 5-10 | overlap | T | 226 | 258 | 87.60 | 2.05
odd | 5-10 | endcap | M1 | 612 | 645 | 94.88 | 0.87
odd | 5-10 | endcap | P | 606 | 645 | 93.95 | 0.94
odd | 5-10 | endcap | Q | 606 | 645 | 93.95 | 0.94
odd | 5-10 | endcap | R | 615 | 645 | 95.35 | 0.83
odd | 5-10 | endcap | S | 606 | 645 | 93.95 | 0.94
odd | 5-10 | endcap | T | 606 | 645 | 93.95 | 0.94
odd | >10 | all | M1 | 413 | 437 | 94.51 | 1.09
odd | >10 | all | P | 412 | 437 | 94.28 | 1.11
odd | >10 | all | Q | 404 | 437 | 92.45 | 1.26
odd | >10 | all | R | 414 | 437 | 94.74 | 1.07
odd | >10 | all | S | 404 | 437 | 92.45 | 1.26
odd | >10 | all | T | 404 | 437 | 92.45 | 1.26
odd | >10 | barrel | M1 | 174 | 185 | 94.05 | 1.74
odd | >10 | barrel | P | 174 | 185 | 94.05 | 1.74
odd | >10 | barrel | Q | 167 | 185 | 90.27 | 2.18
odd | >10 | barrel | R | 174 | 185 | 94.05 | 1.74
odd | >10 | barrel | S | 167 | 185 | 90.27 | 2.18
odd | >10 | barrel | T | 167 | 185 | 90.27 | 2.18
odd | >10 | overlap | M1 | 71 | 77 | 92.21 | 3.05
odd | >10 | overlap | P | 73 | 77 | 94.81 | 2.53
odd | >10 | overlap | Q | 72 | 77 | 93.51 | 2.81
odd | >10 | overlap | R | 73 | 77 | 94.81 | 2.53
odd | >10 | overlap | S | 72 | 77 | 93.51 | 2.81
odd | >10 | overlap | T | 72 | 77 | 93.51 | 2.81
odd | >10 | endcap | M1 | 168 | 175 | 96.00 | 1.48
odd | >10 | endcap | P | 165 | 175 | 94.29 | 1.75
odd | >10 | endcap | Q | 165 | 175 | 94.29 | 1.75
odd | >10 | endcap | R | 167 | 175 | 95.43 | 1.58
odd | >10 | endcap | S | 165 | 175 | 94.29 | 1.75
odd | >10 | endcap | T | 165 | 175 | 94.29 | 1.75
even | 3-4 | all | P | 640 | 1138 | 56.24 | 1.47
even | 3-4 | all | Q | 547 | 1138 | 48.07 | 1.48
even | 3-4 | all | R | 647 | 1138 | 56.85 | 1.47
even | 3-4 | all | S | 640 | 1138 | 56.24 | 1.47
even | 3-4 | all | T | 647 | 1138 | 56.85 | 1.47
even | 3-4 | barrel | P | 134 | 440 | 30.45 | 2.19
even | 3-4 | barrel | Q | 73 | 440 | 16.59 | 1.77
even | 3-4 | barrel | R | 134 | 440 | 30.45 | 2.19
even | 3-4 | barrel | S | 134 | 440 | 30.45 | 2.19
even | 3-4 | barrel | T | 134 | 440 | 30.45 | 2.19
even | 3-4 | overlap | P | 82 | 203 | 40.39 | 3.44
even | 3-4 | overlap | Q | 50 | 203 | 24.63 | 3.02
even | 3-4 | overlap | R | 82 | 203 | 40.39 | 3.44
even | 3-4 | overlap | S | 82 | 203 | 40.39 | 3.44
even | 3-4 | overlap | T | 82 | 203 | 40.39 | 3.44
even | 3-4 | endcap | P | 424 | 495 | 85.66 | 1.58
even | 3-4 | endcap | Q | 424 | 495 | 85.66 | 1.58
even | 3-4 | endcap | R | 431 | 495 | 87.07 | 1.51
even | 3-4 | endcap | S | 424 | 495 | 85.66 | 1.58
even | 3-4 | endcap | T | 431 | 495 | 87.07 | 1.51
even | 4-5 | all | P | 595 | 713 | 83.45 | 1.39
even | 4-5 | all | Q | 552 | 713 | 77.42 | 1.57
even | 4-5 | all | R | 597 | 713 | 83.73 | 1.38
even | 4-5 | all | S | 595 | 713 | 83.45 | 1.39
even | 4-5 | all | T | 597 | 713 | 83.73 | 1.38
even | 4-5 | barrel | P | 213 | 281 | 75.80 | 2.55
even | 4-5 | barrel | Q | 183 | 281 | 65.12 | 2.84
even | 4-5 | barrel | R | 213 | 281 | 75.80 | 2.55
even | 4-5 | barrel | S | 213 | 281 | 75.80 | 2.55
even | 4-5 | barrel | T | 213 | 281 | 75.80 | 2.55
even | 4-5 | overlap | P | 105 | 127 | 82.68 | 3.36
even | 4-5 | overlap | Q | 92 | 127 | 72.44 | 3.96
even | 4-5 | overlap | R | 105 | 127 | 82.68 | 3.36
even | 4-5 | overlap | S | 105 | 127 | 82.68 | 3.36
even | 4-5 | overlap | T | 105 | 127 | 82.68 | 3.36
even | 4-5 | endcap | P | 277 | 305 | 90.82 | 1.65
even | 4-5 | endcap | Q | 277 | 305 | 90.82 | 1.65
even | 4-5 | endcap | R | 279 | 305 | 91.48 | 1.60
even | 4-5 | endcap | S | 277 | 305 | 90.82 | 1.65
even | 4-5 | endcap | T | 279 | 305 | 91.48 | 1.60
even | 5-10 | all | P | 1346 | 1437 | 93.67 | 0.64
even | 5-10 | all | Q | 1308 | 1437 | 91.02 | 0.75
even | 5-10 | all | R | 1350 | 1437 | 93.95 | 0.63
even | 5-10 | all | S | 1308 | 1437 | 91.02 | 0.75
even | 5-10 | all | T | 1308 | 1437 | 91.02 | 0.75
even | 5-10 | barrel | P | 514 | 544 | 94.49 | 0.98
even | 5-10 | barrel | Q | 483 | 544 | 88.79 | 1.35
even | 5-10 | barrel | R | 514 | 544 | 94.49 | 0.98
even | 5-10 | barrel | S | 483 | 544 | 88.79 | 1.35
even | 5-10 | barrel | T | 483 | 544 | 88.79 | 1.35
even | 5-10 | overlap | P | 236 | 257 | 91.83 | 1.71
even | 5-10 | overlap | Q | 229 | 257 | 89.11 | 1.94
even | 5-10 | overlap | R | 236 | 257 | 91.83 | 1.71
even | 5-10 | overlap | S | 229 | 257 | 89.11 | 1.94
even | 5-10 | overlap | T | 229 | 257 | 89.11 | 1.94
even | 5-10 | endcap | P | 596 | 636 | 93.71 | 0.96
even | 5-10 | endcap | Q | 596 | 636 | 93.71 | 0.96
even | 5-10 | endcap | R | 600 | 636 | 94.34 | 0.92
even | 5-10 | endcap | S | 596 | 636 | 93.71 | 0.96
even | 5-10 | endcap | T | 596 | 636 | 93.71 | 0.96
even | >10 | all | P | 364 | 388 | 93.81 | 1.22
even | >10 | all | Q | 363 | 388 | 93.56 | 1.25
even | >10 | all | R | 364 | 388 | 93.81 | 1.22
even | >10 | all | S | 363 | 388 | 93.56 | 1.25
even | >10 | all | T | 363 | 388 | 93.56 | 1.25
even | >10 | barrel | P | 137 | 145 | 94.48 | 1.90
even | >10 | barrel | Q | 136 | 145 | 93.79 | 2.00
even | >10 | barrel | R | 137 | 145 | 94.48 | 1.90
even | >10 | barrel | S | 136 | 145 | 93.79 | 2.00
even | >10 | barrel | T | 136 | 145 | 93.79 | 2.00
even | >10 | overlap | P | 71 | 74 | 95.95 | 2.29
even | >10 | overlap | Q | 71 | 74 | 95.95 | 2.29
even | >10 | overlap | R | 71 | 74 | 95.95 | 2.29
even | >10 | overlap | S | 71 | 74 | 95.95 | 2.29
even | >10 | overlap | T | 71 | 74 | 95.95 | 2.29
even | >10 | endcap | P | 156 | 169 | 92.31 | 2.05
even | >10 | endcap | Q | 156 | 169 | 92.31 | 2.05
even | >10 | endcap | R | 156 | 169 | 92.31 | 2.05
even | >10 | endcap | S | 156 | 169 | 92.31 | 2.05
even | >10 | endcap | T | 156 | 169 | 92.31 | 2.05

## 3_minbias.csv
half | region | method | real | err | fake | err | events with a fake | most fakes in one event | fakes per 1000 events | err
odd | all | M1 | 199 | 14.0 | 259 | 17.7 | 225 | 4 | 94.18 | 6.43
odd | all | P | 253 | 15.8 | 178 | 13.4 | 172 | 2 | 64.73 | 4.86
odd | all | Q | 235 | 15.3 | 129 | 11.4 | 125 | 2 | 46.91 | 4.16
odd | all | R | 254 | 15.8 | 297 | 17.1 | 285 | 3 | 108.00 | 6.20
odd | all | S | 249 | 15.7 | 176 | 13.3 | 170 | 2 | 64.00 | 4.83
odd | all | T | 250 | 15.7 | 288 | 16.8 | 276 | 3 | 104.73 | 6.13
odd | barrel | M1 | 71 | 8.3 | 43 | 6.8 | 41 | 2 | 15.64 | 2.48
odd | barrel | P | 78 | 8.7 | 41 | 6.4 | 41 | 1 | 14.91 | 2.31
odd | barrel | Q | 64 | 7.9 | 17 | 4.1 | 17 | 1 | 6.18 | 1.49
odd | barrel | R | 78 | 8.7 | 41 | 6.4 | 41 | 1 | 14.91 | 2.31
odd | barrel | S | 74 | 8.5 | 39 | 6.2 | 39 | 1 | 14.18 | 2.25
odd | barrel | T | 74 | 8.5 | 39 | 6.2 | 39 | 1 | 14.18 | 2.25
odd | overlap | M1 | 36 | 6.0 | 27 | 5.2 | 27 | 1 | 9.82 | 1.88
odd | overlap | P | 46 | 6.7 | 33 | 5.7 | 33 | 1 | 12.00 | 2.08
odd | overlap | Q | 42 | 6.4 | 8 | 2.8 | 8 | 1 | 2.91 | 1.03
odd | overlap | R | 46 | 6.7 | 33 | 5.7 | 33 | 1 | 12.00 | 2.08
odd | overlap | S | 46 | 6.7 | 33 | 5.7 | 33 | 1 | 12.00 | 2.08
odd | overlap | T | 46 | 6.7 | 33 | 5.7 | 33 | 1 | 12.00 | 2.08
odd | endcap | M1 | 92 | 9.9 | 189 | 15.1 | 166 | 3 | 68.73 | 5.49
odd | endcap | P | 129 | 11.6 | 104 | 10.4 | 100 | 2 | 37.82 | 3.78
odd | endcap | Q | 129 | 11.6 | 104 | 10.4 | 100 | 2 | 37.82 | 3.78
odd | endcap | R | 130 | 11.7 | 223 | 14.9 | 215 | 3 | 81.09 | 5.43
odd | endcap | S | 129 | 11.6 | 104 | 10.4 | 100 | 2 | 37.82 | 3.78
odd | endcap | T | 130 | 11.7 | 216 | 14.7 | 208 | 3 | 78.55 | 5.36
even | all | P | 271 | 16.5 | 186 | 13.8 | 179 | 3 | 67.64 | 5.00
even | all | Q | 257 | 16.1 | 146 | 12.3 | 141 | 3 | 53.09 | 4.46
even | all | R | 272 | 16.5 | 318 | 17.8 | 302 | 3 | 115.64 | 6.48
even | all | S | 269 | 16.5 | 184 | 13.7 | 177 | 3 | 66.91 | 4.98
even | all | T | 270 | 16.5 | 311 | 17.6 | 296 | 3 | 113.09 | 6.40
even | barrel | P | 67 | 8.1 | 30 | 5.4 | 30 | 1 | 10.91 | 1.98
even | barrel | Q | 55 | 7.3 | 15 | 3.9 | 15 | 1 | 5.45 | 1.40
even | barrel | R | 67 | 8.1 | 30 | 5.4 | 30 | 1 | 10.91 | 1.98
even | barrel | S | 65 | 8.0 | 28 | 5.3 | 28 | 1 | 10.18 | 1.91
even | barrel | T | 65 | 8.0 | 28 | 5.3 | 28 | 1 | 10.18 | 1.91
even | overlap | P | 45 | 6.8 | 34 | 5.8 | 34 | 1 | 12.36 | 2.11
even | overlap | Q | 43 | 6.7 | 9 | 3.0 | 9 | 1 | 3.27 | 1.09
even | overlap | R | 45 | 6.8 | 34 | 5.8 | 34 | 1 | 12.36 | 2.11
even | overlap | S | 45 | 6.8 | 34 | 5.8 | 34 | 1 | 12.36 | 2.11
even | overlap | T | 45 | 6.8 | 34 | 5.8 | 34 | 1 | 12.36 | 2.11
even | endcap | P | 159 | 12.8 | 122 | 11.3 | 117 | 3 | 44.36 | 4.12
even | endcap | Q | 159 | 12.8 | 122 | 11.3 | 117 | 3 | 44.36 | 4.12
even | endcap | R | 160 | 12.8 | 254 | 16.1 | 241 | 3 | 92.36 | 5.85
even | endcap | S | 159 | 12.8 | 122 | 11.3 | 117 | 3 | 44.36 | 4.12
even | endcap | T | 160 | 12.8 | 249 | 15.9 | 237 | 3 | 90.55 | 5.78

## 4a_paired_found_BsToMuMu.csv
pair | half | region | true | found P | found other | gained by P | lost by P | net | err | net percent of true | err
P - M1 | odd | all | 3720 | 2974 | 2927 | 136 | 89 | 47 | 15.0 | 1.26 | 0.40
P - M1 | odd | barrel | 1377 | 987 | 1000 | 17 | 30 | -13 | 6.8 | -0.94 | 0.50
P - M1 | odd | overlap | 694 | 514 | 495 | 37 | 18 | 19 | 7.4 | 2.74 | 1.06
P - M1 | odd | endcap | 1649 | 1473 | 1432 | 82 | 41 | 41 | 11.0 | 2.49 | 0.67
P - Q | odd | all | 3720 | 2974 | 2810 | 164 | 0 | 164 | 12.5 | 4.41 | 0.34
P - Q | odd | barrel | 1377 | 987 | 876 | 111 | 0 | 111 | 10.1 | 8.06 | 0.73
P - Q | odd | overlap | 694 | 514 | 461 | 53 | 0 | 53 | 7.0 | 7.64 | 1.01
P - Q | odd | endcap | 1649 | 1473 | 1473 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - Q | even | all | 3676 | 2945 | 2770 | 175 | 0 | 175 | 12.9 | 4.76 | 0.35
P - Q | even | barrel | 1410 | 998 | 875 | 123 | 0 | 123 | 10.6 | 8.72 | 0.75
P - Q | even | overlap | 661 | 494 | 442 | 52 | 0 | 52 | 6.9 | 7.87 | 1.05
P - Q | even | endcap | 1605 | 1453 | 1453 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - R | odd | all | 3720 | 2974 | 3002 | 0 | 28 | -28 | 5.3 | -0.75 | 0.14
P - R | odd | barrel | 1377 | 987 | 987 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - R | odd | overlap | 694 | 514 | 514 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - R | odd | endcap | 1649 | 1473 | 1501 | 0 | 28 | -28 | 5.2 | -1.70 | 0.32
P - R | even | all | 3676 | 2945 | 2958 | 0 | 13 | -13 | 3.6 | -0.35 | 0.10
P - R | even | barrel | 1410 | 998 | 998 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - R | even | overlap | 661 | 494 | 494 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - R | even | endcap | 1605 | 1453 | 1466 | 0 | 13 | -13 | 3.6 | -0.81 | 0.22
P - S | odd | all | 3720 | 2974 | 2939 | 35 | 0 | 35 | 5.9 | 0.94 | 0.16
P - S | odd | barrel | 1377 | 987 | 960 | 27 | 0 | 27 | 5.1 | 1.96 | 0.37
P - S | odd | overlap | 694 | 514 | 506 | 8 | 0 | 8 | 2.8 | 1.15 | 0.41
P - S | odd | endcap | 1649 | 1473 | 1473 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00
P - S | even | all | 3676 | 2945 | 2906 | 39 | 0 | 39 | 6.2 | 1.06 | 0.17
P - S | even | barrel | 1410 | 998 | 966 | 32 | 0 | 32 | 5.6 | 2.27 | 0.40
P - S | even | overlap | 661 | 494 | 487 | 7 | 0 | 7 | 2.6 | 1.06 | 0.40
P - S | even | endcap | 1605 | 1453 | 1453 | 0 | 0 | 0 | 0.0 | 0.00 | 0.00

## 4b_paired_minbias.csv
pair | half | region | fake P | fake other | difference | err | real P | real other | difference | err
P - M1 | odd | all | 178 | 259 | -81 | 16.7 | 253 | 199 | 54 | 8.4
P - M1 | odd | barrel | 41 | 43 | -2 | 4.7 | 78 | 71 | 7 | 2.6
P - M1 | odd | overlap | 33 | 27 | 6 | 5.8 | 46 | 36 | 10 | 4.0
P - M1 | odd | endcap | 104 | 189 | -85 | 14.7 | 129 | 92 | 37 | 6.5
P - Q | odd | all | 178 | 129 | 49 | 6.9 | 253 | 235 | 18 | 4.5
P - Q | odd | barrel | 41 | 17 | 24 | 4.9 | 78 | 64 | 14 | 3.7
P - Q | odd | overlap | 33 | 8 | 25 | 5.0 | 46 | 42 | 4 | 2.0
P - Q | odd | endcap | 104 | 104 | 0 | 0.0 | 129 | 129 | 0 | 0.0
P - Q | even | all | 186 | 146 | 40 | 6.3 | 271 | 257 | 14 | 4.0
P - Q | even | barrel | 30 | 15 | 15 | 3.9 | 67 | 55 | 12 | 3.5
P - Q | even | overlap | 34 | 9 | 25 | 5.0 | 45 | 43 | 2 | 1.4
P - Q | even | endcap | 122 | 122 | 0 | 0.0 | 159 | 159 | 0 | 0.0
P - R | odd | all | 178 | 297 | -119 | 10.7 | 253 | 254 | -1 | 1.0
P - R | odd | barrel | 41 | 41 | 0 | 0.0 | 78 | 78 | 0 | 0.0
P - R | odd | overlap | 33 | 33 | 0 | 0.0 | 46 | 46 | 0 | 0.0
P - R | odd | endcap | 104 | 223 | -119 | 10.7 | 129 | 130 | -1 | 1.0
P - R | even | all | 186 | 318 | -132 | 11.4 | 271 | 272 | -1 | 1.0
P - R | even | barrel | 30 | 30 | 0 | 0.0 | 67 | 67 | 0 | 0.0
P - R | even | overlap | 34 | 34 | 0 | 0.0 | 45 | 45 | 0 | 0.0
P - R | even | endcap | 122 | 254 | -132 | 11.4 | 159 | 160 | -1 | 1.0
P - S | odd | all | 178 | 176 | 2 | 1.4 | 253 | 249 | 4 | 2.0
P - S | odd | barrel | 41 | 39 | 2 | 1.4 | 78 | 74 | 4 | 2.0
P - S | odd | overlap | 33 | 33 | 0 | 0.0 | 46 | 46 | 0 | 0.0
P - S | odd | endcap | 104 | 104 | 0 | 0.0 | 129 | 129 | 0 | 0.0
P - S | even | all | 186 | 184 | 2 | 1.4 | 271 | 269 | 2 | 1.4
P - S | even | barrel | 30 | 28 | 2 | 1.4 | 67 | 65 | 2 | 1.4
P - S | even | overlap | 34 | 34 | 0 | 0.0 | 45 | 45 | 0 | 0.0
P - S | even | endcap | 122 | 122 | 0 | 0.0 | 159 | 159 | 0 | 0.0

## 5a_region_migration.csv
sample | half | true region | track region | muons found by P
BsToMuMu | odd | barrel | barrel | 987
BsToMuMu | odd | barrel | overlap | 0
BsToMuMu | odd | barrel | endcap | 0
BsToMuMu | odd | overlap | barrel | 0
BsToMuMu | odd | overlap | overlap | 514
BsToMuMu | odd | overlap | endcap | 0
BsToMuMu | odd | endcap | barrel | 0
BsToMuMu | odd | endcap | overlap | 0
BsToMuMu | odd | endcap | endcap | 1473
BsToMuMu | even | barrel | barrel | 998
BsToMuMu | even | barrel | overlap | 0
BsToMuMu | even | barrel | endcap | 0
BsToMuMu | even | overlap | barrel | 0
BsToMuMu | even | overlap | overlap | 493
BsToMuMu | even | overlap | endcap | 1
BsToMuMu | even | endcap | barrel | 0
BsToMuMu | even | endcap | overlap | 0
BsToMuMu | even | endcap | endcap | 1453
ZMM | odd | barrel | barrel | 228
ZMM | odd | barrel | overlap | 0
ZMM | odd | barrel | endcap | 0
ZMM | odd | overlap | barrel | 0
ZMM | odd | overlap | overlap | 101
ZMM | odd | overlap | endcap | 0
ZMM | odd | endcap | barrel | 0
ZMM | odd | endcap | overlap | 0
ZMM | odd | endcap | endcap | 290
ZMM | even | barrel | barrel | 218
ZMM | even | barrel | overlap | 0
ZMM | even | barrel | endcap | 0
ZMM | even | overlap | barrel | 0
ZMM | even | overlap | overlap | 96
ZMM | even | overlap | endcap | 0
ZMM | even | endcap | barrel | 0
ZMM | even | endcap | overlap | 0
ZMM | even | endcap | endcap | 257

## 5b_true_region_rule.csv
sample | half | true region | true | found P | of these in another track region | found P with true region in station rule | gained | lost | found if cuts also use the true region
BsToMuMu | odd | all | 3720 | 2974 | 0 | 2974 | 0 | 0 | 2974
BsToMuMu | odd | barrel | 1377 | 987 | 0 | 987 | 0 | 0 | 987
BsToMuMu | odd | overlap | 694 | 514 | 0 | 514 | 0 | 0 | 514
BsToMuMu | odd | endcap | 1649 | 1473 | 0 | 1473 | 0 | 0 | 1473
BsToMuMu | even | all | 3676 | 2945 | 1 | 2945 | 0 | 0 | 2945
BsToMuMu | even | barrel | 1410 | 998 | 0 | 998 | 0 | 0 | 998
BsToMuMu | even | overlap | 661 | 494 | 1 | 494 | 0 | 0 | 494
BsToMuMu | even | endcap | 1605 | 1453 | 0 | 1453 | 0 | 0 | 1453
ZMM | odd | all | 649 | 619 | 0 | 619 | 0 | 0 | 619
ZMM | odd | barrel | 239 | 228 | 0 | 228 | 0 | 0 | 228
ZMM | odd | overlap | 108 | 101 | 0 | 101 | 0 | 0 | 101
ZMM | odd | endcap | 302 | 290 | 0 | 290 | 0 | 0 | 290
ZMM | even | all | 597 | 571 | 0 | 571 | 0 | 0 | 571
ZMM | even | barrel | 227 | 218 | 0 | 218 | 0 | 0 | 218
ZMM | even | overlap | 97 | 96 | 0 | 96 | 0 | 0 | 96
ZMM | even | endcap | 273 | 257 | 0 | 257 | 0 | 0 | 257

## 6a_pulls_linked_tracks.csv
station | track pT | tracks | px med | px width | ax med | ax width | with y | py med | py width | ay med | ay width
MB1 | 3-5 | 832 | -0.02 | 0.92 | 0.04 | 1.21 | 747 | -0.05 | 1.13 | 0.09 | 1.35
MB1 | 5-10 | 1176 | -0.04 | 0.83 | 0.02 | 0.89 | 1045 | 0.12 | 0.59 | -0.06 | 0.93
MB1 | >10 | 844 | 0.04 | 1.52 | 0.01 | 0.92 | 777 | -0.70 | 0.61 | 0.52 | 0.99
MB2 | 3-5 | 648 | -0.03 | 0.94 | -0.00 | 1.17 | 603 | -0.01 | 1.24 | 0.04 | 1.35
MB2 | 5-10 | 1045 | -0.06 | 0.87 | 0.06 | 0.82 | 963 | 0.09 | 0.79 | -0.06 | 0.88
MB2 | >10 | 811 | -0.00 | 0.96 | 0.01 | 0.76 | 757 | -0.69 | 0.52 | 0.43 | 0.87
MB3 | 3-5 | 384 | 0.08 | 1.06 | -0.10 | 1.51 | 362 | -0.15 | 1.03 | 0.21 | 1.64
MB3 | 5-10 | 878 | -0.04 | 0.93 | 0.03 | 0.86 | 836 | 0.05 | 0.84 | -0.00 | 0.99
MB3 | >10 | 701 | -0.01 | 0.66 | 0.07 | 0.94 | 646 | -0.27 | 0.72 | 0.04 | 1.04
MB4 | 3-5 | 107 | -0.05 | 0.93 | -0.36 | 2.12 | 0 | few | few | few | few
MB4 | 5-10 | 793 | -0.04 | 0.90 | 0.04 | 1.06 | 0 | few | few | few | few
MB4 | >10 | 647 | 0.03 | 0.69 | 0.08 | 0.86 | 0 | few | few | few | few
ME1 | 3-5 | 1730 | -0.01 | 0.68 | 0.01 | 0.94 | 1730 | -0.08 | 1.06 | 0.07 | 1.16
ME1 | 5-10 | 1482 | 0.03 | 0.63 | -0.02 | 0.94 | 1482 | -0.07 | 0.88 | 0.02 | 0.99
ME1 | >10 | 1014 | 0.00 | 0.45 | 0.00 | 0.91 | 1014 | 0.10 | 0.71 | 0.03 | 0.97
ME2 | 3-5 | 1650 | 0.01 | 0.72 | 0.01 | 0.93 | 1650 | 0.01 | 0.94 | -0.02 | 0.83
ME2 | 5-10 | 1469 | 0.03 | 0.70 | -0.04 | 0.85 | 1469 | -0.05 | 0.84 | 0.01 | 0.81
ME2 | >10 | 1013 | -0.02 | 0.45 | 0.05 | 0.91 | 1013 | 0.22 | 0.65 | 0.07 | 0.84
ME3 | 3-5 | 1551 | -0.00 | 0.76 | -0.04 | 0.99 | 1551 | -0.00 | 0.93 | 0.06 | 0.87
ME3 | 5-10 | 1334 | -0.05 | 0.69 | -0.05 | 0.81 | 1334 | -0.01 | 0.81 | 0.05 | 0.83
ME3 | >10 | 930 | 0.04 | 0.46 | 0.06 | 0.84 | 930 | 0.18 | 0.59 | -0.06 | 0.84
ME4 | 3-5 | 1412 | 0.01 | 0.75 | -0.02 | 1.00 | 1412 | 0.02 | 0.89 | 0.08 | 0.89
ME4 | 5-10 | 1244 | -0.05 | 0.69 | -0.02 | 0.83 | 1244 | 0.02 | 0.77 | 0.01 | 0.79
ME4 | >10 | 852 | 0.03 | 0.44 | 0.03 | 0.77 | 852 | 0.17 | 0.55 | -0.04 | 0.86

## 6b_stations_matched.csv
sample | stations matched | L1-linked tracks with trk_tp>=0 | L1-linked tracks with trk_tp<0
BsToMuMu | 0 | 169 | 2608
BsToMuMu | 1 | 389 | 420
BsToMuMu | 2 | 894 | 200
BsToMuMu | 3 | 1920 | 264
BsToMuMu | 4 | 2816 | 338
BsToMuMu | 5 | 8 | 1
ZMM | 0 | 1 | 406
ZMM | 1 | 20 | 64
ZMM | 2 | 148 | 24
ZMM | 3 | 434 | 47
ZMM | 4 | 594 | 50
MinBias | 0 | 0 | 2388
MinBias | 1 | 1 | 373
MinBias | 2 | 2 | 175
MinBias | 3 | 0 | 258
MinBias | 4 | 1 | 331

## 6c_duplicates.csv
method | sample | true muons with more than one muon within 0.05
M1 | BsToMuMu | 6
M1 | ZMM | 0
M1 | MinBias extra muons within 0.05 of another | 2
P | BsToMuMu | 5
P | ZMM | 0
P | MinBias extra muons within 0.05 of another | 1
Q | BsToMuMu | 4
Q | ZMM | 0
Q | MinBias extra muons within 0.05 of another | 1
R | BsToMuMu | 5
R | ZMM | 0
R | MinBias extra muons within 0.05 of another | 1
S | BsToMuMu | 5
S | ZMM | 0
S | MinBias extra muons within 0.05 of another | 1
T | BsToMuMu | 5
T | ZMM | 0
T | MinBias extra muons within 0.05 of another | 1

## 6d_L1_linked_track_exists.csv
sample | half | region | true | with L1-linked track pT>3 within 0.05
BsToMuMu | odd | all | 3720 | 3080
BsToMuMu | odd | barrel | 1377 | 1030
BsToMuMu | odd | overlap | 694 | 543
BsToMuMu | odd | endcap | 1649 | 1507
BsToMuMu | even | all | 3676 | 3047
BsToMuMu | even | barrel | 1410 | 1046
BsToMuMu | even | overlap | 661 | 526
BsToMuMu | even | endcap | 1605 | 1475
ZMM | odd | all | 649 | 620
ZMM | odd | barrel | 239 | 228
ZMM | odd | overlap | 108 | 102
ZMM | odd | endcap | 302 | 290
ZMM | even | all | 597 | 572
ZMM | even | barrel | 227 | 218
ZMM | even | overlap | 97 | 96
ZMM | even | endcap | 273 | 258

```
# Raw output of sanity.py
```
my crossing minus stored state (cm), tracks linked to a true muon: station, pT, n, dx median, dx half width, dy median, dy half width
MB1 3-5 1488 -0.22 9.49 0.20 5.38
MB1 5-10 1451 0.25 6.72 -1.87 3.88
MB1 >10 1030 -0.10 4.73 8.52 9.63
MB2 3-5 1223 0.10 6.70 0.51 4.45
MB2 5-10 1287 0.40 4.63 -1.98 3.37
MB2 >10 963 -0.09 2.86 6.61 8.03
MB3 3-5 659 0.16 2.85 0.31 2.36
MB3 5-10 1106 -0.04 1.36 -0.58 1.06
MB3 >10 836 0.01 0.49 0.93 1.52
MB4 3-5 193 -0.90 5.70 0.14 4.82
MB4 5-10 1039 0.03 1.96 -0.05 1.71
MB4 >10 792 0.02 0.46 0.16 0.51
ME1 3-5 4871 0.03 1.90 0.01 0.60
ME1 5-10 3604 -0.01 0.92 0.03 0.28
ME1 >10 2570 -0.00 0.27 -0.02 0.17
ME2 3-5 2437 0.02 2.49 0.01 1.30
ME2 5-10 1845 0.01 1.42 0.11 1.13
ME2 >10 1281 0.00 0.48 -0.17 4.04
ME3 3-5 2220 -0.00 2.43 -0.04 1.26
ME3 5-10 1723 -0.01 1.46 0.12 0.80
ME3 >10 1206 0.01 0.48 -0.26 2.01
ME4 3-5 2032 0.01 2.55 -0.05 1.55
ME4 5-10 1575 -0.00 1.50 0.06 0.73
ME4 >10 1101 0.01 0.50 -0.23 0.93
pairs outside / inside the ok table {'MB1': (4, 3969), 'MB2': (0, 3473), 'MB3': (0, 2601), 'MB4': (0, 2024), 'ME1': (0, 11045), 'ME2': (0, 5563), 'ME3': (1, 5149), 'ME4': (0, 4708)}
M1 BsToMuMu L1 within 0.025 3680
M1 BsToMuMu muons 3709
M1 BsToMuMu that trk pt<=3 17
M1 BsToMuMu trk within 0.01 3672
M1 MinBias L1 within 0.025 452
M1 MinBias muons 458
M1 MinBias that trk pt<=3 1
M1 MinBias trk within 0.01 451
M1 ZMM L1 within 0.025 753
M1 ZMM muons 755
M1 ZMM that trk pt<=3 1
M1 ZMM trk within 0.01 747
M1 pt / trk pt: 1, 50, 99 percentile [0.98197752 1.00000179 1.04112671] off by >1% 312 of 4870
fakes M1 odd hadron or other 223
fakes M1 odd muon bx0 pt>2 2
fakes M1 odd no link 29
fakes M1 odd no track 5
fakes P even hadron or other 144
fakes P even muon bx0 pt>2 2
fakes P even no link 40
fakes P odd hadron or other 141
fakes P odd muon bx0 pt>2 4
fakes P odd no link 33
P muons within 0.05 of a true muon {('BsToMuMu', 'trk_tp>=0'): 5919, ('BsToMuMu', 'trk_tp<0'): 5, ('ZMM', 'trk_tp>=0'): 1190}
```
# Raw output of ybias.py
```
MB1, global z of crossing minus stored state, medians in cm. with tables | with plain sinh(eta)
3 5 eta sign -1 753 [ 0.31 29.77]
3 5 eta sign 1 735 [  0.2  -32.24]
5 10 eta sign -1 704 [2.1 6.6]
5 10 eta sign 1 747 [-2.07 -6.31]
10 20 eta sign -1 204 [-6.96  1.48]
10 20 eta sign 1 227 [ 6.32 -1.46]
20 40 eta sign -1 169 [-12.98   0.21]
20 40 eta sign 1 172 [13.99 -0.21]
40 1000000000.0 eta sign -1 129 [-14.16   0.07]
40 1000000000.0 eta sign 1 129 [13.94 -0.08]
local y along z:  [-1.  1.]
Bt[0] first bins [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0721, -9.1322, 41.3892], [0.0714, -9.0232, 41.0609], [0.0733, -8.5947, 39.2994], [0.0757, -9.4439, 42.4876], [0.0829, -9.1685, 40.2451], [0.0901, -9.0123, 38.0136], [0.0758, -8.5978, 37.276], [0.0807, -8.8045, 37.7519], [0.0695, -8.3309, 36.6725], [0.0688, -8.286, 36.6108], [0.0772, -8.9585, 38.7439], [0.0701, -8.1856, 36.224], [0.0785, -8.7713, 37.9774], [0.0721, -8.5125, 37.2607], [0.072, -8.3202, 36.4977], [0.0692, -8.1853, 36.0027], [0.0617, -6.9962, 31.5921], [0.0388, -4.7655, 23.9551]]
```
# Raw look at tables.npz
```
A all zero though ok: []
Bt all zero though ok: [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1), (8, 17), (8, 18), (8, 19)]
Ad all zero though ok: []
Bd all zero though ok: [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1), (3, 0), (3, 1)]
S all zero though ok: []
Sd all zero though ok: []
Bt0 median per station table [0.071, 0.05, 0.007, 0.002, 0.014, 0.001, 0.001, 0.001, 0.0]
D above 100: [[0, 0], [0, 0], [0, 0], [0, 15], [0, 0], [0, 0], [0, 0], [0, 0]]
```
# Raw output of extract.py, all files
```
35 BsToMuMu {'n': 120, 'odd': 59, 'nedm': 59, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
49 ZMM {'n': 83, 'odd': 42, 'nedm': 42, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
42 BsToMuMu {'n': 114, 'odd': 55, 'nedm': 55, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
21 BsToMuMu {'n': 111, 'odd': 57, 'nedm': 57, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
0 BsToMuMu {'n': 100, 'odd': 54, 'nedm': 54, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
14 BsToMuMu {'n': 117, 'odd': 54, 'nedm': 54, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
28 BsToMuMu {'n': 129, 'odd': 64, 'nedm': 64, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
7 BsToMuMu {'n': 116, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
36 BsToMuMu {'n': 107, 'odd': 52, 'nedm': 52, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
50 ZMM {'n': 88, 'odd': 45, 'nedm': 45, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
43 BsToMuMu {'n': 109, 'odd': 54, 'nedm': 54, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
22 BsToMuMu {'n': 110, 'odd': 61, 'nedm': 61, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
15 BsToMuMu {'n': 113, 'odd': 60, 'nedm': 60, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
29 BsToMuMu {'n': 120, 'odd': 54, 'nedm': 54, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
8 BsToMuMu {'n': 111, 'odd': 51, 'nedm': 51, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
1 BsToMuMu {'n': 115, 'odd': 58, 'nedm': 58, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
44 BsToMuMu {'n': 101, 'odd': 54, 'nedm': 54, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
37 BsToMuMu {'n': 111, 'odd': 52, 'nedm': 52, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
51 ZMM {'n': 82, 'odd': 43, 'nedm': 43, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
9 BsToMuMu {'n': 16, 'odd': 8, 'nedm': 8, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
23 BsToMuMu {'n': 113, 'odd': 51, 'nedm': 51, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
30 BsToMuMu {'n': 107, 'odd': 58, 'nedm': 58, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
16 BsToMuMu {'n': 141, 'odd': 79, 'nedm': 79, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
45 ZMM {'n': 82, 'odd': 44, 'nedm': 44, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
2 BsToMuMu {'n': 135, 'odd': 72, 'nedm': 72, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
52 ZMM {'n': 81, 'odd': 42, 'nedm': 42, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
10 BsToMuMu {'n': 97, 'odd': 40, 'nedm': 40, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
24 BsToMuMu {'n': 104, 'odd': 53, 'nedm': 53, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
46 ZMM {'n': 89, 'odd': 45, 'nedm': 45, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
17 BsToMuMu {'n': 109, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
31 BsToMuMu {'n': 121, 'odd': 63, 'nedm': 63, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
38 BsToMuMu {'n': 98, 'odd': 48, 'nedm': 48, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
3 BsToMuMu {'n': 112, 'odd': 48, 'nedm': 48, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
53 ZMM {'n': 87, 'odd': 43, 'nedm': 43, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
11 BsToMuMu {'n': 131, 'odd': 66, 'nedm': 66, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
25 BsToMuMu {'n': 133, 'odd': 62, 'nedm': 62, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
54 ZMM {'n': 81, 'odd': 44, 'nedm': 44, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
47 ZMM {'n': 91, 'odd': 48, 'nedm': 48, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
32 BsToMuMu {'n': 124, 'odd': 68, 'nedm': 68, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
18 BsToMuMu {'n': 126, 'odd': 71, 'nedm': 71, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
39 BsToMuMu {'n': 121, 'odd': 65, 'nedm': 65, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
4 BsToMuMu {'n': 124, 'odd': 59, 'nedm': 59, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
12 BsToMuMu {'n': 119, 'odd': 62, 'nedm': 62, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
26 BsToMuMu {'n': 117, 'odd': 57, 'nedm': 57, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
55 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
48 ZMM {'n': 89, 'odd': 46, 'nedm': 46, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
40 BsToMuMu {'n': 109, 'odd': 45, 'nedm': 45, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
19 BsToMuMu {'n': 121, 'odd': 55, 'nedm': 55, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
33 BsToMuMu {'n': 93, 'odd': 51, 'nedm': 51, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
5 BsToMuMu {'n': 126, 'odd': 60, 'nedm': 60, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
13 BsToMuMu {'n': 123, 'odd': 62, 'nedm': 62, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
34 BsToMuMu {'n': 98, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
27 BsToMuMu {'n': 131, 'odd': 73, 'nedm': 73, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
41 BsToMuMu {'n': 111, 'odd': 59, 'nedm': 59, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
20 BsToMuMu {'n': 122, 'odd': 63, 'nedm': 63, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
6 BsToMuMu {'n': 103, 'odd': 55, 'nedm': 55, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
70 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
84 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
77 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
63 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
56 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
98 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
91 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
71 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
78 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
57 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
99 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
105 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
85 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
72 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
58 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
100 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
106 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
79 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
73 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
86 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
92 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
101 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
59 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
80 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
87 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
93 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
60 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
81 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
88 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
94 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
61 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
82 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
62 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
89 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
83 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
102 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
74 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
75 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
90 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
103 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
95 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
104 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
96 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
76 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
97 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
64 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
65 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
66 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
67 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
68 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
69 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
107 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
108 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
109 MinBias {'n': 100, 'odd': 50, 'nedm': 50, 'extra': 0, 'oddmiss': 0, 'evenin': 0, 'missch': 0, 'idbad': 0}
ALLDONE Wed Dec 16 12:04:23 PST 2026
```

# Readings of the definitions, checks and remarks

## Errors
- Found counts have binomial errors.
- MinBias errors are sqrt(sum n_i^2 - (sum n_i)^2 / N), with n_i the count in event i and N the events. The paired difference uses the same formula with d_i, the difference in event i.
- Paired found errors are sqrt(gained + lost - net^2 / true).

## My readings
- Cs or Ct is never empty in position_cuts.csv. It is "inf" where there is no cut. I took inf as no cut.
- ms_det is written as CSC = 2, from chambers.csv.
- The cuts use the pT bin and the region of the track.
- Question 5. First reading, only the number of stations needed uses the true region. Second reading, the cuts use it too. The counts are the same.
- The key "scale" in tables.npz is 0.95. I took it as the 0.95 already written in the definitions and did not apply it twice.

## Checks of my matching
- All 5734 odd events have M1. No even event has it. No event is duplicated. Every segment has a chamber in chambers.csv with the same station.
- Pull widths of the nearest segment, for tracks linked to a true muon, are 0.4 to 1.5 in x and 0.5 to 1.2 in y (out/6a).
- My crossing point agrees with the stored crossing (io_ch_x, io_ch_y) with medians below 1 cm in x everywhere, and below 0.3 cm in y for CSC. DT y is off, see below.
- Found by P through a track that is not linked to a true muon: 5 of 5924 in BsToMuMu, 0 of 1190 in ZMM.

## What looks wrong or uneven
1. The position table has a y offset in the inner DT stations. In MB1 the crossing is 14 cm too far in |z| above 20 GeV, 6 to 7 cm at 10-20 GeV, and 2 cm too near at 5-10 GeV. With plain sinh(eta) the offset is 0.2 cm or less above 20 GeV. The constant term Bt0 is about 0.07 in MB1 and 0.05 in MB2 and does not vanish at high pT. The formula as written gives this. The wide Ct cuts for MB1 (53 at 10-200 GeV, 197 above 200 GeV) let these segments through. I did not test the effect on the counts. It touches P, Q, R, S and T alike, and not M1.
2. Bt is zero in the first two eta bins (|eta| < 0.1) of all DT stations, and in bins 17 to 19 of the CSC ring 1 and 4 table, although ok is true there.
3. P and R are the same by definition in barrel and overlap. P, Q and S are the same in the endcap. S and P are the same below 5 GeV. The zeros in table 4 come from this.
4. M1 has no explicit L1 condition in the definitions. Of its muons, 3680 of 3709 (BsToMuMu), 753 of 755 (ZMM) and 452 of 458 (MinBias) lie within 0.025 of an L1 muon.
5. M1 cuts on its own pT, the others on trk_pt. 19 of 4870 M1 muons with a track within 0.01 have trk_pt of 3 GeV or less.
6. A fake here is any muon with no true muon above 2 GeV nearby. A muon from a decay below 2 GeV, or from another bunch crossing, counts as fake for every method. By the stored track link, none of the fakes is such a muon (no "muon other" line in sanity.log). 4 (P odd), 2 (P even) and 2 (M1) fakes are linked to an in-time muon above 2 GeV that lies further than 0.05. A hadron that decayed in flight is in the class "hadron or other", so this link does not show how many fakes contain a real muon from such a decay.
7. The definitions do not say on which events the tables and cuts were made. If it was on one of the two halves, that half is not independent for P to T. The odd and even counts of P agree within the errors.
8. 640 of 3720 (odd) and 629 of 3676 (even) true BsToMuMu muons have no L1-linked track above 3 GeV within 0.05. No station rule can recover these.
