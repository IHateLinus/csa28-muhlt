# Where the release finds muons that ours misses, both on the fixed L1. 16 Dec 2026. NOT CHECKED
Asked by A. Yagil, 16 Dec, "lets compare the release and ours on the fixed L1 and on the same events and check where we fail and release do better and understand why".
Odd events, 45 BsToMuMu, 10 ZMM, 55 MinBias files. True muons prompt, pT > 3, |eta| < 2.4. Selections and found rule of 2026-12-15-final-table, reproduced exactly (2927 and 2810 of 3720, 620 and 612 of 649, all paired cells).
Ours = global track with segments in two stations, direction cut, matched to the fixed L1. No standalone muon.

| BsToMuMu | barrel | overlap | endcap | all |
|---|---|---|---|---|
| true muons | 1377 | 694 | 1649 | 3720 |
| only release | 128 | 56 | 41 | 225 |
| only ours | 4 | 22 | 82 | 108 |
| cause, one station or none with an own segment | 83 | 32 | 2 | 117 |
| cause, own segment fails the position cut | 28 | 7 | 22 | 57 |
| cause, own segment fails the direction cut | 14 | 11 | 7 | 32 |
| cause, no global track above 3 GeV | 3 | 6 | 5 | 14 |
| cause, L1 link | 0 | 0 | 5 | 5 |
ZMM, 11 only release. 6 one station, 5 no global track.

The release needs one matched station (hltPhase2L3MuonsNoID, minNumberOfMatches 1), ours needs two.

DIAGNOSTIC on the same odd events, ours with one station in place of two, all else the same. Muons found / fakes in 2750 MinBias events.
| | muons | release | ours, two stations | ours, one station |
|---|---|---|---|---|
| barrel | 1377 | 1000 / 43 | 876 / 17 | 987 / 41 |
| overlap | 694 | 495 / 27 | 461 / 8 | 514 / 33 |
| endcap | 1649 | 1432 / 189 | 1473 / 104 | 1501 / 223 |
One station in barrel and overlap with two in the endcap adds up to 2974 / 178, release 2927 / 259. This combination was picked after looking at these events. It needs a test on even events and his decision.

Own segment = linked to the true muon in simulation, within 50 cm of the track. The order of the causes is the order of the steps, a muon is counted once, at its first failure.
Files. code/trace.py (out/muons.csv, objects.csv), code/tables.py (out/tables.txt), code/why.py (out/why.txt, lost_segments.csv, muons_reach.csv). Run after source of two-paths-consistent/code/env.sh.
