# Why fixed L1 + coord2 scale loses 14 muons the fixed L1 finds (15 Dec 2026). NOT CHECKED

Asked by A. Yagil, 15 Dec about 09:00 PT, "go w all" (item 1 of the 08:57 reply: look at the 14 muons coord2 loses).
Input: l1-patch-test part 3 (studies/io-seed/2026-12-15-l1-patch-test/tables-all/truth_muon_changes.csv). The 14 prompt
BsToMuMu truth muons, pT > 2, |eta| < 2.4, with fix_found = 1 and c1_found = 0. Every number here is [M], candidate.

## Bottom line
- All 14 are lost in the TPS cleaning (TPSAlgorithm::cleanAll). In c1 the premuon built on the muon's own L1 track still has
  the same stubs as in fix, but it is discarded. In fix the same premuon is kept.
- Coord2 now enters the stub match quality (barrel: quality = 32 - dcoord1/4, plus 32 - dcoord2/4 when coord2 matches,
  TPSAlgorithm.cc match()). That reorders the premuons that share a stub. Mostly this picks the right track (94 gains),
  sometimes the wrong one (these 14).
- No sign of a units or rounding error in the scale. Where the true track's coord2 matches in c1, the stub and propagated values
  agree in sign and size (deltas 0 to 14).
- Two release features make the losses possible. They are not new in c1, but c1 exposes them.
  1. The barrel coord2 window is at its cap. sigma_coord2 = SIGMAMAX = 15 (2 pi/1024 rad units, about 0.09 rad) in all 30
     barrel stub tests of these true tracks. At 3-5 GeV some true stubs fall just outside (deltas 16, 18, 19, 22, 29).
  2. Equal quality removes both premuons (the "ties" issue of the patch test, c2).
- Odd, not explained. In 4 of the 11 class A cases the winning premuon's track is more than 1 rad away in phi from the lost
  muon, yet it shares the stub address in the same layer. The address is id | phiRegion << 2 | etaRegion << 8
  (DataFormats/L1TMuonPhase2/interface/MuonStub.h 79-87). Not followed up.

## Classes (counts)
| class | count | events |
|---|---|---|
| A. discarded by a kept premuon of higher quality that shares a stub | 11 | 165865, 307847, 225938, 227166, 283760, 232814, 196519, 239684, 305344, 5594, 36339 |
| A1. winner's track within 0.5 rad in phi | 7 | 165865, 307847, 225938, 283760, 196519, 305344, 36339 |
| A2. winner's track more than 1 rad away (see "Odd") | 4 | 227166, 232814, 239684, 5594 |
| B. tie, equal quality, both discarded | 2 | 232546 (Q 34 and 34), 230140 (Q 129 and 129) |
| C. chain, the premuons that beat it were themselves removed in ties | 1 | 50693 |
The c1 tracker muons that replace the lost one nearby (6 cases with one within dR < 0.5) match no truth muon (mindr_tp > 0.03).
The true premuon's quality in c1 against fix: up in 6, down in 6, same in 2. It falls where coord2 matched by chance in fix
(stub coord2 near 0 against a small propagated value) and fails in c1.

## Per muon (out/trace.csv, out/near_tkmu_truth.csv)
| evt | pT, eta | region | fix tk muon qual / stations | true premuon Q fix | Q c1 | c1 decision | winner in c1 (Q) |
|---|---|---|---|---|---|---|---|
| 165865 | 4.86, -0.06 | barrel | 15 / 2 | 97 | 128 | discarded | pt 4.06 eta -0.18 (129) |
| 307847 | 3.83, 0.48 | barrel | 15 / 3 | 97 | 158 | discarded | pt 4.09 eta 0.57 (159) |
| 225938 | 4.06, 0.20 | barrel | 15 / 2 | 97 | 98 | discarded | pt 3.12 eta 0.07 (127) |
| 227166 | 3.91, -0.64 | barrel | 1 / 1 | 34 | 64 | discarded | pt 2.72 eta -0.59 phi -0.04 (65) |
| 283760 | 3.51, 0.94 | overlap | 15 / 3 | 126 | 123 | discarded | pt 4.69 eta 0.90 (129) |
| 232546 | 4.04, -0.23 | barrel | 3 / 1 | 63 | 34 | discarded | tie with pt 2.06 (34) |
| 232814 | 3.80, -0.46 | barrel | 1 / 1 | 35 | 35 | discarded | pt 3.88 eta -0.61 phi 1.39 (65) |
| 50693 | 4.17, 0.39 | barrel | 3 / 1 | 67 | 36 | discarded | chain, winners removed in ties (62, 63, 63) |
| 196519 | 3.64, 0.84 | overlap | 15 / 3 | 126 | 125 | discarded | pt 4.41 eta 0.78 (132) |
| 239684 | 3.25, 0.65 | barrel | 15 / 2 | 94 | 65 | discarded | pt 2.12 eta 0.55 phi 2.90 (66) |
| 230140 | 4.22, 0.14 | barrel | 7 / 2 | 68 | 129 | discarded | tie with pt 3.94 (129) |
| 305344 | 3.53, 0.93 | overlap | 1 / 1 | 32 | 32 | discarded | pt 2.59 eta 1.10 (62) |
| 5594 | 5.13, -0.92 | overlap | 15 / 3 | 127 | 126 | discarded | pt 5.56 eta -0.87 phi -0.25 (157) |
| 36339 | 4.36, -0.22 | barrel | 15 / 3 | 129 | 161 | discarded | pt 4.03 eta -0.25 (184) |

## Method
- code/losses.py, code/truth_of_near.py. Tracker muons of fix and c1 within dR < 0.5 of each lost muon, from the part-3 dumps,
  with their truth match (part-3 tkmu_all.csv.gz).
- code/rerun_fix_c1_verbose_cfg.py, code/run_job.sh. One job, 1 thread, nice 19, the 14 events (out/events.txt) from 12 files
  (out/inputs.txt), fix and c1 only, TPS and trackMatching verbose = 1. 2 min, 1.5 GB. Log and EDM in
  /ceph/users/yagil/muhlt/l1test/coord2-losses/ (tps.log 90 MB, job.log 105 MB).
- Validation (code/validate_rerun.py, out/validate_rerun.log). The rerun's fix and c1 tracker muons equal the part-3 dumps
  for these 14 events, 136 rows, identical.
- code/parse_tps_log.py (copy of the l1-fix-misses parser, module map changed). out/losses_clean.csv, _tracks.csv, _matches.csv.
- code/trace.py. The premuon of each lost muon's L1 track (phi and eta within 0.002 of the fix tracker muon) in fix and c1,
  its stubs, quality and cleaning decision, and the kept c1 premuons sharing a stub ID (out/trace.csv).
- code/coord2_of_true.py. Every stub test of those tracks that passes coord1, fix and c1 side by side (out/coord2_of_true.csv).

## Not done
- No check of the "Odd" item (same stub address on tracks more than 1 rad apart).
- No test of a wider coord2 window (SIGMAMAX) or of "keep both" on ties. Either could keep most of the 94 gains without these losses.
- No independent recomputation.
