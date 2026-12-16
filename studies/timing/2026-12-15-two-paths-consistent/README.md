# One consistent set of numbers for the two muon paths. 15 Dec 2026. NOT CHECKED
Asked by A. Yagil, "compare like w like", "use results from the two path diagrams for everything consistently. timing etc."
Every number of a path comes from the same chain. R is the release as shipped. N is our own matching with the direction cut, run in CMSSW as one chain.
N all goes to the downstream modules. N trigger is N all that also matches an L1 tracker muon as released (pt > 2, dR < 0.025).

| | R, the release | N, all muons | N, trigger decision |
|---|---|---|---|
| BsToMuMu muons found of 3720 | 2176, 58.5 +- 0.8 % | 3029, 81.4 +- 0.6 % | 2203, 59.2 +- 0.8 % |
| barrel of 1377 | 336, 24 % | 929, 67 % | 320, 23 % |
| overlap of 694 | 421, 61 % | 509, 73 % | 409, 59 % |
| endcap of 1649 | 1419, 86 % | 1591, 96 % | 1474, 89 % |
| ZMM muons found of 649 | 446, 69 +- 2 % | 634, 98 +- 1 % | 446, 69 +- 2 % |
| MinBias, real muons per event | 0.053 +- 0.004 (145) | 0.093 +- 0.006 (257) | 0.070 +- 0.005 (193) |
| MinBias, fakes per event | 0.079 +- 0.006 (218) | 0.149 +- 0.007 (410) | 0.043 +- 0.004 (119) |
| MinBias events with a muon > 3 GeV, of 2750 | 305, 11.1 +- 0.6 % | 575, 20.9 +- 0.8 % | 290, 10.5 +- 0.6 % |
| > 5 GeV | 72, 2.6 +- 0.3 % | 110, 4.0 +- 0.4 % | 64, 2.3 +- 0.3 % |
| > 10 GeV | 6 events | 11 events | 7 events |
| > 20 GeV | 1 event | 1 event | 1 event |
| CPU ms per event, BsToMuMu / MinBias | | one chain serves both uses | same chain |
| unpacking CSC, DT | 5.9 / 5.6 | 5.9 / 5.5 | same |
| unpacking GEM | 3.5 / 3.5 | 3.5 / 3.4 | same |
| hits and segments CSC, DT, RPC | 13.3 / 11.8 | 13.4 / 11.4 | same |
| hits and segments GEM | 23.0 / 23.0 | 23.7 / 23.1 | same |
| L2 | 2.2 / 0.6 | not in the design | |
| private tracking | 62.4 / 37.4 | not in the design | |
| matching, merging, fits, ID | 8.3 / 1.7 | 0.08 / 0.07, matching and muon object | same, L1 match included |
| standalone muon | uses L2 | empty, being built by another agent | empty |
| SUM without isolation | 118.6 / 83.5 | 46.6 / 43.5, no standalone muon yet | same |
| SUM without GEM hits and segments | empty, R as released uses GEM | 22.9 / 20.4, no standalone muon yet | same |
| isolation, private tracking | 207 / 43 | empty, not built | empty |
| global tracking | not charged | not charged | not charged |

Same for all columns. Events within each row, inputs, release and geometry, pT > 3 GeV, rules for found (dR 0.05) and fake, the L1 muons as released, muon unpacking, hits and segments, CPU, 1 thread, every module on every event.
Different. R starts from L1 muons, makes its own tracks and applies its muon ID. N takes the stored global tracks and needs global tracking in every event. N has no standalone muon, no fit and no isolation yet.
Errors are one sigma. Physics rows use odd events only. Times use the first 300 events of each sample, odd and even. The event fractions are not trigger rates.

## Muons found, region and pT bin (true pT, GeV)

| BsToMuMu | pT | muons | R | N all | N trigger |
|---|---|---|---|---|---|
| barrel | 3-4 | 402 | 28, 7 +- 1 % | 76, 19 +- 2 % | 19, 5 +- 1 % |
| barrel | 4-5 | 278 | 73, 26 +- 3 % | 202, 73 +- 3 % | 70, 25 +- 3 % |
| barrel | 5-10 | 512 | 184, 36 +- 2 % | 477, 93 +- 1 % | 180, 35 +- 2 % |
| barrel | >10 | 185 | 51, 28 +- 3 % | 174, 94 +- 2 % | 51, 28 +- 3 % |
| barrel | all | 1377 | 336, 24 +- 1 % | 929, 67 +- 1 % | 320, 23 +- 1 % |
| overlap | 3-4 | 224 | 73, 33 +- 3 % | 83, 37 +- 3 % | 58, 26 +- 3 % |
| overlap | 4-5 | 135 | 100, 74 +- 4 % | 111, 82 +- 3 % | 94, 70 +- 4 % |
| overlap | 5-10 | 258 | 191, 74 +- 3 % | 239, 93 +- 2 % | 196, 76 +- 3 % |
| overlap | >10 | 77 | 57, 74 +- 5 % | 76, 99 +- 1 % | 61, 79 +- 5 % |
| overlap | all | 694 | 421, 61 +- 2 % | 509, 73 +- 2 % | 409, 59 +- 2 % |
| endcap | 3-4 | 480 | 322, 67 +- 2 % | 449, 94 +- 1 % | 390, 81 +- 2 % |
| endcap | 4-5 | 349 | 317, 91 +- 2 % | 339, 97 +- 1 % | 312, 89 +- 2 % |
| endcap | 5-10 | 645 | 613, 95 +- 1 % | 630, 98 +- 1 % | 607, 94 +- 1 % |
| endcap | >10 | 175 | 167, 95 +- 2 % | 173, 99 +- 1 % | 165, 94 +- 2 % |
| endcap | all | 1649 | 1419, 86 +- 1 % | 1591, 96 +- 0 % | 1474, 89 +- 1 % |
| all | 3-4 | 1106 | 423, 38 +- 1 % | 608, 55 +- 1 % | 467, 42 +- 1 % |
| all | 4-5 | 762 | 490, 64 +- 2 % | 652, 86 +- 1 % | 476, 62 +- 2 % |
| all | 5-10 | 1415 | 988, 70 +- 1 % | 1346, 95 +- 1 % | 983, 69 +- 1 % |
| all | >10 | 437 | 275, 63 +- 2 % | 423, 97 +- 1 % | 277, 63 +- 2 % |
| all | all | 3720 | 2176, 58 +- 1 % | 3029, 81 +- 1 % | 2203, 59 +- 1 % |

| ZMM | pT | muons | R | N all | N trigger |
|---|---|---|---|---|---|
| barrel | 3-4 | 1 | 0 | 1 | 0 |
| barrel | 4-5 | 0 | 0 | 0 | 0 |
| barrel | 5-10 | 4 | 1 | 4 | 1 |
| barrel | >10 | 234 | 75, 32 +- 3 % | 226, 97 +- 1 % | 76, 32 +- 3 % |
| barrel | all | 239 | 76, 32 +- 3 % | 231, 97 +- 1 % | 77, 32 +- 3 % |
| overlap | 3-4 | 1 | 0 | 0 | 0 |
| overlap | 4-5 | 0 | 0 | 0 | 0 |
| overlap | 5-10 | 0 | 0 | 0 | 0 |
| overlap | >10 | 107 | 80, 75 +- 4 % | 102, 95 +- 2 % | 79, 74 +- 4 % |
| overlap | all | 108 | 80, 74 +- 4 % | 102, 94 +- 2 % | 79, 73 +- 4 % |
| endcap | 3-4 | 2 | 2 | 2 | 2 |
| endcap | 4-5 | 1 | 1 | 1 | 1 |
| endcap | 5-10 | 6 | 6 | 6 | 6 |
| endcap | >10 | 293 | 281, 96 +- 1 % | 292, 100 +- 0 % | 281, 96 +- 1 % |
| endcap | all | 302 | 290, 96 +- 1 % | 301, 100 +- 0 % | 290, 96 +- 1 % |
| all | 3-4 | 4 | 2 | 3 | 2 |
| all | 4-5 | 1 | 1 | 1 | 1 |
| all | 5-10 | 10 | 7 | 10 | 7 |
| all | >10 | 634 | 436, 69 +- 2 % | 620, 98 +- 1 % | 436, 69 +- 2 % |
| all | all | 649 | 446, 69 +- 2 % | 634, 98 +- 1 % | 446, 69 +- 2 % |

Below 20 muons only counts are given.

## What was done
- Direction at the chamber from a second table of the same formula (code/match.py). Distance to the release propagation on x, in units of its own direction error. Median 0.04 to 0.27 by station, 99 % below 0.5 to 2.8.
- Tables from even events of the 7 signal samples. Pull scale 0.95, chosen on even events (MinBias candidates nearest to the release propagation, 1111 against 1079, 1032 at 0.90; BsToMuMu muons 3006 against 3010). The earlier 0.90 was chosen on odd events.
- Direction cuts at q = 0.98 of own segments, even events, with our own matching. q is taken over from the direction-cut study. 33 of 240 thresholds come from all pT bins together, 133 from the pT bin, 15 have few or no entries.
- Effect of the direction cut on odd events: muons 3068 to 3029, fakes 820 to 410.
- The form of the position formula was adjusted on odd BsToMuMu events in the earlier study. This is inherited.
- Counting each true muon once changes the real muons from 257 to 256 (N all), 193 to 192 (N trigger), 145 to 144 (R).
- N trigger against R on the same BsToMuMu muons. Only N 136, only R 109. Barrel 6 and 22, overlap 37 and 49, endcap 93 and 38.

## Module
code/Muhlt/LightMatchDir, build code/build.sh. It writes a reco::Muon for each track with at least 2 stations, with the reference to the track, the stations, and the matched segments with references. It also writes the station mask of every track and the L1 match of every muon.
Check against the python on the 600 timing events (out/compare_module.txt). 1127849 tracks, 40844 of them above 3 GeV, no different station mask. 543 muons, same segments, same L1 match, same pT.
Same check for R. The muons of the timing jobs have the same pT list as the stored l3_* in 600 of 600 events.
Segment arbitration flags, energy and quality are not filled.

## Timing
8 jobs, 17:27 to 17:47 PT, 4 started together, N ends first. cgpu-1, nice 19, load 9 to 18 of 256. Repeats agree within 4 % for every sum. First event left out. R is today_cfg.py of the two-chains study, unchanged.
Unpacker output is not used in either path, the release hit modules read simulated digis. No RPC unpacker is in the path.
In the menu R runs only after its L1 filter. Here every module runs on every event for both.

## Files
code/ derive.py (tables, scale, cuts), evaluate.py (physics), n_cfg.py, run_one.sh, production.sh, times.py, compare_module.py.
out/ tables.npz, tables.txt, derive.log, evaluate.log, found.csv, minbias.csv, minbias_cells.csv, event_fractions.csv, times.csv, times.txt, modules.csv, compare_module.txt, timing/.
/ceph/users/yagil/muhlt/two-paths-consistent/ build area, jobs/ (logs and ROOT outputs).
