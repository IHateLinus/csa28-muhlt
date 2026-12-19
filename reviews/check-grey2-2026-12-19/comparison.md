# Blind check of the last grey numbers and of isolation plus impact parameter, 19 Dec 2026. Comparison with mine

Checker: Opus 5.5, fresh agent, given only DEFINITIONS.md and the saved inputs. Its report is report.md (verbatim), its code and logs are in check/.

## Part A, MinBias displaced events (slide 3 line). Agree.
Above 20 GeV, 24 without L1 and 1 with the L1 standalone muon within 0.6, of 5500. Above 10 GeV, 39 and 1. Mine: studies/io-match/2026-12-17-displaced-l1/README.md, the same four numbers. The 17 Dec checker also got 24 and 1 (reviews/check-final-2026-12-17/report.md, G3).

## Part C, isolation and impact parameter together. Agree count for count.
All nine classes, all four columns, equal studies/iso/2026-12-19-iso-ip/out/isoip_odd.csv.

## Part B, slide 4 pT spread table. One definition difference, fixed in v5.
Mine (v4) counted ours without the cut kpt > 3, which the design and DEFINITIONS have. 5 endcap muons with standalone pT 1.1 to 2.9 GeV were in v4 and are not in the checker's set (2182 against 2177). With kpt > 3 added (decks/muhlt-design-2026-12-19-v5-draft/code/build.py), every N, track count and spread equals the checker's to 0.1%.
| region | N | has a track | standalone | track if found | offline |
|---|---|---|---|---|---|
| barrel | 922 | 159 | 31.9 | 28.5 | 22.9 |
| overlap | 349 | 114 | 43.6 | 29.5 | 25.0 |
| endcap | 906 | 717 | 42.1 | 11.2 | 15.9 |
| all | 2177 | 990 | 35.6 | 21.4 | 20.5 |
Printed values that changed from v4: endcap N 911 to 906, offline all 21% to 20%.
The slide 3 line "41% of our muons get a track" is 1179 of 2873 without the kpt cut, the checked 17 Dec count with the cut is 2866 found. It stays 41%.

## Other points of the checker
Point 3 (the MinBias candidates above 10 GeV sit at |eta| 1.5 to 2.4 and repeat at nearly the same eta and phi in different events) is new and open. Its other readings are those of my code or change nothing.
