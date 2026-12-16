# Light track-to-segment matching (15 Dec 2026). NOT CHECKED
Question. Can a formula replace the stepping propagation of the release matcher (50 ms) and find the same muons?
Method. code/light_match.py header. Bending table per station in |eta| and 1/pT, straight line to the plane of each chamber, pull cuts f = 0.99 unchanged, at least 2 DT/CSC stations. Tables from even BsToMuMu events, counts on odd.
Module. code/light-match/Muhlt/LightMatch (CMSSW producer, output one station mask per track). Build code/light-match/build.sh.

Results, 45 BsToMuMu files, odd events, 3720 muons. MinBias 50 odd events only.
| | full propagation | formula |
|---|---|---|
| muons found | 3054 | 3105 |
| barrel, overlap, endcap | 965, 499, 1590 | 953, 535, 1617 |
| MinBias candidates in 50 events | 20 | 26 |
| CPU ms per event | 49.9 | 0.06 (350 events, two runs 0.063 and 0.057) |

- The full propagation count equals the checked number, 3054.
- The module and the python agree on the same 350 events, 24527 tracks, 853932 pairs, 647 tracks found.
- The formula opens the cuts a little, because its own imprecision is added to the expected error. A comparison at the same number of muons needs the large MinBias sample (code/run_full.sh, starts after the direction cut).
- The formula was adjusted three times while looking at the odd BsToMuMu events (ME1/1 table, own error).
- The module writes no muon object. The release matcher does.
- out/pilot and out/pilot2 are the two earlier versions.

## Large sample, 15 Dec 16:30 PT. NOT CHECKED
Odd events, 3720 BsToMuMu muons and 2750 MinBias events. All cuts of the formula multiplied by one scale (code/light_match_scale.py, logs out/scale-*.log).
| | muons found | MinBias candidates |
|---|---|---|
| full propagation | 3054 | 1034 |
| formula, same cuts | 3105 | 1207 |
| formula, cuts times 0.90 | 3062 | 1035 |
- At the same number of muons the candidates are the same. By region, full against formula at 0.90. Barrel 965 and 939, overlap 499 and 523, endcap 1590 and 1600.
- The scale was chosen on the odd events, and the formula was adjusted on them before.
- 1034 is v14. v13 gave 1015, because v13 dropped some tracks whose segments were won by another track.
