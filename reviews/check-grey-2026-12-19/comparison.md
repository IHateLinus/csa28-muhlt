# Blind check of the grey numbers, 19 Dec 2026. Comparison with mine

Checker: Opus 5.5, fresh agent, given only DEFINITIONS.md and the saved inputs. Its report is report.md (verbatim), its code and logs are in check/.

Mine: studies/io-match/2026-12-17-combined/out/ruleb.csv (rule B, bins, release L1 column), studies/io-match/2026-12-17-prompt-no-l1/out/nol1.csv (pairs), studies/iso/2026-12-19-iso-cut-0.25/out/iso_0.25_odd.csv (isolation).

## Agree count for count
- BsToMuMu found, all bins: release, New all, New all with L1 > 3.5. ZMM all five sets.
- MinBias fakes, all bins, all five sets (259, 159, 194, 108, 129).
- Pairs, BsToMuMu and ZMM, all five sets (902, 941, 1015, 938, 1010 and 237, 245, 249, 245, 249).
- Isolation < 0.25, all eight classes and the even W/Z row.

## One difference, from my definitions
New L1 only, BsToMuMu 5-10 GeV: mine 1356, checker 1355. The same muon in New L1 only with L1 > 3.5 (1353 against 1352), so the totals are 3079 against 3078 and 2989 against 2988.
Cause: in ruleb.py the displaced muons of the L1-only set are dropped near the L1 muons only (objs(TL)). The checker dropped them near all muons with a track (its reading 2, which it flagged as the main ambiguity). DEFINITIONS.md did not say which. Mine follows the L1-only design, where muons without L1 do not exist. Printed values: 95.8% either way, 82.8% against 82.7%.

## Other points of the checker
No other faults. Its readings 1, 3 to 12 are those of my code or change nothing (reading 1 checked by itself, 0 differences).
