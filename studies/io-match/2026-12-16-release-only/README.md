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

## Later, 09:22 PT. Do they stop early, and one station only at low pT? NOT CHECKED
His questions, "could it be bc they stop earlier?", "should we allow for 1 station IFF pT is low?".
Stop early (code/stop.py, out/stop.txt). 67 of the 83 barrel losses with one station cross at most two DT/CSC stations in simulation, 119 of 872 barrel muons both chains find. At 3 to 4 GeV, of 31 that cross two or more DT stations, 16 leave 8 hits or fewer in the last one (control 9 of 57). So partly yes at low pT. The other 15 leave a full set of hits there. The hit count assumes 12 hits per earlier station, so it is approximate.
One station by pT (code/rule_pt.py, out/rule_pt.txt). Even events are ours only, the release with the fixed L1 was run on odd.
| muons / fakes in 2750 MinBias events | even, of 3676 | odd, of 3720 |
|---|---|---|
| two stations everywhere | 2770 / 146 | 2810 / 129 |
| one station in barrel and overlap, pT < 5 | 2905 / 184 | 2939 / 176 |
| one station in barrel and overlap, all pT | 2944 / 186 | 2974 / 178 |
| one station everywhere, pT < 5 | 2913 / 311 | 2955 / 288 |
| release, fixed L1 | not run | 2927 / 259 |
MinBias has few tracks above 5 GeV, so the fakes at high pT need a jet sample.

## Later, 12:10 PT. Station rule CHECKED
Blind recompute with its own matching code, reviews/check-station-rule-2026-12-16. All station rule counts agree, muon by muon, except 2 even muons where my count followed only one of two tracks. Corrected even counts, one station in barrel and overlap at all pT 2945, below 5 GeV 2906, one station everywhere below 5 GeV 2915. The causes and the stop-early numbers were not recomputed. A. Yagil chose one station in barrel and overlap, two in the endcap (16 Dec, "last row makes sense indeed. yes for 1A").

## Later, 13:00 PT. Does the release find the muons we still miss? NOT CHECKED
His question, "how does the current release find these" (the 312 without L1 match and the 286 with no segment in the path). code/missed_vs_release.py, out/missed_vs_release.txt. Odd BsToMuMu, new z table, station rule, standalone pT > 5, fixed L1.
Mostly it does not. Of our 718 missed muons it finds 63. 5 of the 312, 10 of the 286, 24 of 58 whose own segment fails a cut, 16 of 20 endcap tracks with one station, 7 of 30 without a global track, 1 of 12 other.
Reason for the 312. Its track search starts from the same L1 muons. Reason for the 286. 160 cross no DT or CSC station in simulation, 251 have no fixed L1 muon within 0.2.
How it gets the few it finds was not traced.

## Later, 13:09 PT. Can software recover the muons without an L1 match? NOT CHECKED
His question, "but the lack of L1 match can be recovered by the SW out-in, no?". code/nol1_recovery.py, out/nol1_recovery.txt, odd events.
Of the 312, our tracks without L1 find 312 (station rule) or 222 (two stations), our standalone alone on all segments 199 (pT > 3). 206 are in an event where another true muon of ours has its L1 match.
Second muon without L1, first one with. BsToMuMu events with exactly two true muons, 1376. Both found 888 with L1 on both, 1028 with two stations for the second, 1079 with the station rule. MinBias events (2750) with two or more muon objects 25, 78, 130. No mass, charge or vertex cut. The L1 menu is not applied.
