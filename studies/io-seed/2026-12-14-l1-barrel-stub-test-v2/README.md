# Barrel GMT stub eta test, v2: low-pT barrel muons (BsToMuMu) and fake L1 tracker muons (MinBias) (14 Dec 2026)

NOT CHECKED. Candidate result. No independent recomputation yet.

Request. Extension of studies/io-seed/2026-12-14-l1-barrel-stub-test (v1) to BsToMuMu and MinBias, approved by A. Yagil 14 Dec ~15:50 PT ("3. yes").
Made 15:55 to 16:05 PT by a sub-agent (Opus 5.5) on cgpu-1, CPU only.
Conditions. CMSSW_20_1_0_pre5, PU200, D128, RelVal GEN-SIM-DIGI-RAW. Same release area and build as v1
(/ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5, patch code/patch.diff, parameter barrelTpsEtaFromZ).
(a) = released GMT stubs and tracker muons rerun, (b) = barrel tps stub eta from z and k (patch). Same job, same events.
SingleMuPt100 and SingleMuPt10 are in v1 and were not rerun.

## Bottom line [M, NOT CHECKED]
- BsToMuMu, barrel truth muons with pT >= 2 GeV. Found with an L1 tracker muon within dR < 0.02 in 21/134 (0.16) in (a) and 72/134 (0.54) in (b).
  No muon is lost by (b). 51 are found only in (b).
- The gain is at 3 GeV and above. Barrel 3-5 GeV goes from 4/41 to 21/41, 5-10 GeV from 13/40 to 39/40, > 10 GeV from 4/14 to 12/14.
- Weak spot. Barrel 2-3 GeV is 0/39 in both (a) and (b), and barrel 3-5 GeV stays at 0.51 in (b). The fix does not recover the lowest-pT barrel muons. Why is not studied here.
- Endcap is unchanged muon by muon (162/194 in both). Overlap gains 3 muons (40 to 43 of 74), none lost.
- MinBias, fake L1 tracker muons per event (no generator muon within 0.02). 2.655 in (a) and 2.680 in (b), difference +0.025 [0.000, 0.055] (68% bootstrap). No material difference in total.
  Composition moves. Overlap goes up by 0.055 per event (18 to 29 fakes, 11 new in (b), none lost). Endcap goes down by 0.035 (483 to 476). Barrel is flat in count (20 vs 21) but only 6 are common, 14 only in (a), 15 only in (b).
  Above 5 GeV L1 pT, 23 fakes in (a) and 21 in (b).
- BsToMuMu fakes per event go down, 3.475 to 3.020, difference -0.455 [-0.530, -0.375]. Most of it in the barrel (-0.130) and the endcap (-0.275).
- MinBias "fake" includes real muons from pion and kaon decays in flight and from pileup, since these are not in genParticles. It is a count of tk muons with no generator muon, not a count of fake muons.
- Validation. Rerun (a) reproduces the stored L1 tracker muons exactly in all 4 files (every event, every column), and the stored tps and kmtf stubs too.

## 1. Inputs and jobs
- Files: the first two (sorted by name) of each sample directory, 100 events each (out/input_<tag>.txt).
  BsToMuMu 00916ac8-620f-4370-8ab7-ce7fa6aae2a3, 01be2cce-a64f-4fb8-b8a8-2afccad24c73 (RelValBsToMuMu_14TeV).
  MinBias 001505d3-c952-49ad-821a-d7f30aced04c, 0076f946-f89a-49c7-97e8-5e750152f450 (RelValMinBias_14TeV).
- Config code/rerun_tkmu_cfg.py and dump code/dump.py are unchanged copies of the v1 files. code/run_job.sh is the v1 script with the paths changed.
  code/launch.sh starts one job (setsid nohup nice -n 19, nThreads 1, OMP/OPENBLAS/MKL 1). Two cmsRun at a time.
  Before the jobs, all yagil processes held about 46 GB resident. Each job used about 1.5 GB and 0.75 to 1.5 min.
- EDM outputs /ceph/users/yagil/muhlt/l1test/out-v2/<tag>_numEvent100.root (4 files, 2.3 to 4.6 MB). Logs out/<tag>.log.
- code/run_dump_analyze.sh runs dump.py per file, the v1 analyze.py per file (validation, out/<tag>/ana_v1/), then the new code/analyze_v2.py per sample over both files (out/BsToMuMu/, out/MinBias/).

## 2. Validation of (a) [M] (out/<tag>/ana_v1/validation.txt)
Stored versus rerun (a), per event and in order, every column (as v1).
| file | stored tk muons = (a) | events differing | tps stubs stored = (a) | kmtf stubs stored = (a) = (b) | barrel tps stubs changed by (b) |
|---|---|---|---|---|---|
| BsToMuMu-f1 | 469 | 0 of 100 | 1614, 0 differ | 255, 0 differ | 255, only eta1 and eta2 |
| BsToMuMu-f2 | 450 | 0 of 100 | 1429, 0 differ | 215, 0 differ | 215, only eta1 and eta2 |
| MinBias-f1 | 254 | 0 of 100 | 970, 0 differ | 57, 0 differ | 57, only eta1 and eta2 |
| MinBias-f2 | 277 | 0 of 100 | 990, 0 differ | 45, 0 differ | 45, only eta1 and eta2 |
The stored collection also gives exactly the (a) result for every truth muon and the same fake set (out/<sample>/summary.txt).

## 3. BsToMuMu, truth muons found (a) vs (b) [M, NOT CHECKED] (out/BsToMuMu/eff_region_ptbin.csv)
200 events. Truth muon = generator muon, status 1, |pdgId| 13, from the signal event (genParticles). 496 truth muons,
barrel 147, overlap 74, endcap 194, |eta| >= 2.4 81. Region by truth |eta|. Found = an L1 tracker muon within dR < 0.02 of the truth direction at the vertex. 68% Clopper-Pearson.
| region | truth pT [GeV] | n | (a) found | (a) frac [68% CP] | (b) found | (b) frac [68% CP] | only (a) | only (b) |
|---|---|---|---|---|---|---|---|---|
| barrel | < 2 (underflow) | 13 | 0 | 0.00 [0.00, 0.13] | 0 | 0.00 [0.00, 0.13] | 0 | 0 |
| barrel | 2-3 | 39 | 0 | 0.00 [0.00, 0.05] | 0 | 0.00 [0.00, 0.05] | 0 | 0 |
| barrel | 3-5 | 41 | 4 | 0.10 [0.05, 0.17] | 21 | 0.51 [0.42, 0.60] | 0 | 17 |
| barrel | 5-10 | 40 | 13 | 0.33 [0.25, 0.42] | 39 | 0.98 [0.92, 1.00] | 0 | 26 |
| barrel | > 10 | 14 | 4 | 0.29 [0.15, 0.46] | 12 | 0.86 [0.70, 0.95] | 0 | 8 |
| overlap | < 2 | 15 | 0 | 0.00 [0.00, 0.12] | 0 | 0.00 [0.00, 0.12] | 0 | 0 |
| overlap | 2-3 | 7 | 2 | counts only | 2 | counts only | 0 | 0 |
| overlap | 3-5 | 23 | 13 | 0.57 [0.44, 0.68] | 14 | 0.61 [0.48, 0.72] | 0 | 1 |
| overlap | 5-10 | 22 | 19 | 0.86 [0.75, 0.94] | 20 | 0.91 [0.80, 0.97] | 0 | 1 |
| overlap | > 10 | 7 | 6 | counts only | 7 | counts only | 0 | 1 |
| endcap | < 2 | 19 | 1 | 0.05 [0.01, 0.16] | 1 | 0.05 [0.01, 0.16] | 0 | 0 |
| endcap | 2-3 | 33 | 30 | 0.91 [0.83, 0.96] | 30 | 0.91 [0.83, 0.96] | 0 | 0 |
| endcap | 3-5 | 64 | 59 | 0.92 [0.87, 0.96] | 59 | 0.92 [0.87, 0.96] | 0 | 0 |
| endcap | 5-10 | 61 | 57 | 0.93 [0.89, 0.97] | 57 | 0.93 [0.89, 0.97] | 0 | 0 |
| endcap | > 10 | 17 | 15 | 0.88 [0.75, 0.96] | 15 | 0.88 [0.75, 0.96] | 0 | 0 |
| abs eta >= 2.4 | all | 81 | 1 | | 1 | | 0 | 0 |
Muon by muon list of the 54 muons found only in (b): out/BsToMuMu/truth_only_a_or_b.csv (stations of the (b) tk muon: barrel 1:3, 2:18, 3:16, 4:14).
Plots: out/BsToMuMu/eff_vs_abseta.png (truth pT >= 2 GeV), eff_vs_pt_barrel.png, eff_vs_pt_overlap.png, eff_vs_pt_endcap.png
(under and overflow bins drawn and counted in each series' colour, tables in the matching csv).

## 4. Fake L1 tracker muons per event (a) vs (b) [M, NOT CHECKED] (out/<sample>/fakes_per_event.csv, fakes_paired.csv)
Fake = L1 tracker muon with no generator muon (any pT, any |eta|) within dR < 0.02. Region by the tk muon |eta()|. L1 pT = tk muon pt().
68% interval = 16-84% percentiles of 2000 bootstrap resamples of the 200 events (seed 12345), (b) - (a) on the same resampled events.
Paired: a tk muon is the same object in (a) and (b) when (file, event, hwPt, hwEta, hwPhi) agree (as v1 fake_pairs.py).
No tk muon has L1 pT < 2 GeV, so the underflow rows are empty.

MinBias, 200 events. 4 generator muons in all, all with pT < 2 GeV, none found in (a) or (b).
| region | L1 pT [GeV] | (a) fakes | (a) per event [68%] | (b) fakes | (b) per event [68%] | (b) - (a) [68%] | common | only (a) | only (b) |
|---|---|---|---|---|---|---|---|---|---|
| all | all | 531 | 2.655 [2.530, 2.775] | 536 | 2.680 [2.560, 2.795] | +0.025 [0.000, 0.055] | 505 | 26 | 31 |
| all | 2-5 | 508 | 2.540 | 515 | 2.575 | +0.035 [0.005, 0.065] | 484 | 24 | 31 |
| all | 5-10 | 22 | 0.110 | 20 | 0.100 | -0.010 [-0.015, -0.005] | 20 | 2 | 0 |
| all | > 10 | 1 | 0.005 | 1 | 0.005 | 0 | 1 | 0 | 0 |
| barrel | all | 20 | 0.100 [0.075, 0.125] | 21 | 0.105 [0.080, 0.125] | +0.005 [-0.020, 0.030] | 6 | 14 | 15 |
| barrel | 2-5 / 5-10 / > 10 | 17 / 3 / 0 | | 19 / 2 / 0 | | | | 13 / 1 / 0 | 15 / 0 / 0 |
| overlap | all | 18 | 0.090 [0.065, 0.110] | 29 | 0.145 [0.115, 0.175] | +0.055 [0.040, 0.075] | 18 | 0 | 11 |
| overlap | 2-5 / 5-10 / > 10 | 16 / 2 / 0 | | 27 / 2 / 0 | | | | 0 / 0 / 0 | 11 / 0 / 0 |
| endcap | all | 483 | 2.415 [2.300, 2.530] | 476 | 2.380 [2.265, 2.490] | -0.035 [-0.055, -0.015] | 471 | 12 | 5 |
| endcap | 2-5 / 5-10 / > 10 | 465 / 17 / 1 | | 459 / 16 / 1 | | | | 11 / 1 / 0 | 5 / 0 / 0 |
| abs eta >= 2.4 | all | 10 | 0.050 | 10 | 0.050 | 0 | 10 | 0 | 0 |
Barrel stubs in MinBias fakes. (a) endcap 14 with a barrel stub, (b) 6. (b) overlap 15 with a barrel stub, (a) 2.

BsToMuMu, 200 events (same definition; real muons of the signal event are not fakes).
| region | (a) fakes | (a) per event [68%] | (b) fakes | (b) per event [68%] | (b) - (a) [68%] | common | only (a) | only (b) |
|---|---|---|---|---|---|---|---|---|
| all | 695 | 3.475 [3.310, 3.625] | 604 | 3.020 [2.875, 3.155] | -0.455 [-0.530, -0.375] | 541 | 154 | 63 |
| barrel | 78 | 0.390 [0.335, 0.440] | 52 | 0.260 [0.220, 0.300] | -0.130 [-0.185, -0.075] | 15 | 63 | 37 |
| overlap | 52 | 0.260 [0.220, 0.300] | 44 | 0.220 [0.185, 0.255] | -0.040 [-0.075, -0.005] | 27 | 25 | 17 |
| endcap | 557 | 2.785 [2.650, 2.915] | 502 | 2.510 [2.375, 2.635] | -0.275 [-0.320, -0.230] | 493 | 64 | 9 |
| all, L1 pT 5-10 | 23 | 0.115 | 27 | 0.135 | +0.020 [0.005, 0.035] | 20 | 3 | 7 |
| all, L1 pT > 10 | 1 | 0.005 | 1 | 0.005 | 0 | 1 | 0 | 0 |
Barrel stubs in BsToMuMu fakes. Endcap fakes with a barrel stub, (a) 67, (b) 8.
Events at the GMT cap of 12 tk muons, BsToMuMu (a) 3, (b) 1. MinBias 0 and 0.
Bootstrap percentiles move in steps of 1/200 = 0.005 per event, so intervals of rows with a few fakes are coarse. Rows with fewer than about 10 fakes are counts only.

## Choices made here (for A. Yagil)
1. Files: the first two by name in each sample directory.
2. Truth matching, regions, fake definition, tk muon identity: unchanged from v1 (dR < 0.02 to the truth direction at the vertex, truth |eta| regions 0.83, 1.24, 2.4).
   For 2-3 GeV muons the L1 track direction at the vertex is still the right comparison, but dR < 0.02 was tuned on higher pT. Not varied.
3. Fake regions by the tk muon |eta()| (as v1 fakes.csv), L1 pT from pt().
4. The |eta| plot uses truth pT >= 2 GeV. The pT plots use the table bins, < 2 as underflow, > 10 as overflow.
5. Bootstrap: 2000 resamples of events, seed 12345, 16-84%, paired for (b) - (a).

## Not done
- No independent recomputation. The key numbers can be recomputed from out/<tag>/<tag>_tkmu.csv and _gen.csv alone.
- Why barrel 2-3 GeV is 0/39 in both (a) and (b), and why (b) reaches only 0.51 at 3-5 GeV, is not studied (range-out before MB2, the matching sigma, the station requirement, or dR < 0.02 are candidates, not tested).
- MinBias fakes are not split into decay-in-flight muons, pileup muons and true fakes (no sim-track truth in the dump).
- Only 200 events per sample. No retuning of the TPS sigma tables. No downstream HLT rerun.
- No git commit or push. STATE.md not updated.

## Update 14 Dec 2026, 16:26 to 16:36 PT. Cone dR < 0.025, L1 charge, barrel pT bins 3-4 and 4-5 [M, NOT CHECKED]
Decisions of A. Yagil, 14 Dec 2026 about 16:24 PT. "Dr<0.025 cone." "add the charge when can".
"maybe add a bin of 3-4, 4-5 given the steepness".
Made by a sub-agent (Opus 5.5) on cgpu-1, CPU only, one python process at a time. The text above is kept as it was (dR < 0.02).
Here "released L1" is (a) and "fixed L1" is (b).

What changed
- code/dump.py (identical to v1). Charge column = m.phCharge() = (-1)^hwCharge(), was m.charge() = 0 always. New last column hwCharge.
  Redumped from the same EDM files (v1 code/run_redump.sh). Old csv and dump.log in out/<tag>/earlier/charge0-dr0p02/.
  v1 code/check_redump.py (v1 out/check_redump.txt): all other columns identical, row by row, in all 4 files. ALL OK.
- code/analyze.py (identical to v1) and code/analyze_v2.py. DR_CONE = 0.025 for found and for fakes.
  Truth pT bins < 2, 2-3, 3-4, 4-5, 5-10, > 10 in the tables of every region, plus the sum 3-5 (comparable with before).
  Barrel efficiency vs pT plot uses < 2 (underflow), 2-3, 3-4, 4-5, 5-10, > 10 (overflow). Overlap and endcap plots keep 3-5.
  New charge_region.csv. Legend "released L1", "fixed L1" outside the axes, k/n in series colour for under/overflow and n < 10.
- Old outputs in out/BsToMuMu/earlier/dr0p02/, out/MinBias/earlier/dr0p02/, out/<tag>/ana_v1/earlier/dr0p02/, out/earlier/dr0p02/.
  Code as it was before: code/earlier/charge0-dr0p02/. Rerun by v1 code/run_reanalyze.sh.
- code/compare_dr.py writes out/compare_dr0p02_dr0p025.md, old and new side by side for all 4 samples, with gained and lost truth muons paired.

Cone 0.02 to 0.025. No material change.
- BsToMuMu. One barrel truth muon (4-5 GeV) more is found by both released and fixed L1. Barrel 3-5 released 4/41 to 5/41,
  fixed 21/41 to 22/41. Barrel all pT released 21/147 to 22/147, fixed 72/147 to 73/147. Overlap and endcap identical.
  Fakes go down by 1 in both (released 695 to 694, 3.470 [3.305, 3.620] per event; fixed 604 to 603, 3.015 [2.870, 3.150]; both barrel 2-5 GeV).
  Difference fixed - released unchanged, -0.455 [-0.530, -0.375].
- MinBias. Identical in every row (4 generator muons, all pT < 2, none found; fakes 531 and 536).
- No muon is lost.

BsToMuMu barrel, truth pT bins (out/BsToMuMu/eff_region_ptbin.csv, eff_vs_pt_barrel.png), 68% Clopper-Pearson
| truth pT [GeV] | n | released L1 | frac [68% CP] | fixed L1 | frac [68% CP] | only fixed |
|---|---|---|---|---|---|---|
| < 2 (underflow) | 13 | 0 | 0.00 [0.00, 0.13] | 0 | 0.00 [0.00, 0.13] | 0 |
| 2-3 | 39 | 0 | 0.00 [0.00, 0.05] | 0 | 0.00 [0.00, 0.05] | 0 |
| 3-4 | 22 | 0 | 0.00 [0.00, 0.08] | 4 | 0.18 [0.10, 0.30] | 4 |
| 4-5 | 19 | 5 | 0.26 [0.15, 0.40] | 18 | 0.95 [0.84, 0.99] | 13 |
| 5-10 | 40 | 13 | 0.33 [0.24, 0.42] | 39 | 0.97 [0.92, 1.00] | 26 |
| > 10 (overflow) | 14 | 4 | 0.29 [0.15, 0.45] | 12 | 0.86 [0.70, 0.95] | 8 |
No muon is found only by released L1. The fixed L1 efficiency rises from 3-4 to 4-5 GeV. Why is not studied.

Charge (out/<sample>/charge_region.csv). For each found truth muon, the tk muon nearest in dR inside the cone has the truth charge in every case.
Every found muon has exactly one tk muon in the cone (checked on the BsToMuMu csv, released 225 and fixed 279).
BsToMuMu released L1: barrel 22/22, overlap 40/40, endcap 162/162, all 225/225. Fixed L1: 73/73, 43/43, 162/162, 279/279.
MinBias: no truth muon is found, so no charge test. No wrong charge anywhere.
