# Path A (release HLT muons) against Path B (general tracks in L1 standalone windows), v1

Run 13 Dec 2026, 17:17 to 17:20 PT, by a sub-agent of the muhlt session. Design in DESIGN.md, settled by A. Yagil's decisions of 17:13 PT.
CMSSW_20_1_0_pre5, PU200, D128, ntuples /ceph/users/yagil/muhlt/probe-v10, tree probe/t.
Nothing here has been checked independently yet. Every number is a candidate.

## Code and how to rerun
- code/analysis/compare_ab_v1.py does the reproduction check (`repro`) and writes the per-muon and per-object tables (`build`).
- code/analysis/compare_ab_v1_report.py writes the tables and plots (`compare_ab_v1.py report`).
- code/analysis/run_compare_ab_v1.sh runs all three steps. Runtime is about one minute, one process, one thread.
- Windows and surfaces are reused from sa_choice_v8.py. The constants and dphi() are imported from it. Its in-window block and its truth_dr() are copied into in_windows() and truth_dr(). sa_dict() is copied too.
- First-pass plots, with a pT binning too thin for ZMM and TTbar, are kept in earlier/report-pass1/.

## Definitions
- Denominator. Truth muons (tp_*) with pT > 2, |eta| < 2.4 and production radius < 1 cm. Regions by truth |eta| are barrel < 0.83, overlap 0.83 to 1.24 and endcap 1.24 to 2.4.
- Path A objects are all hltPhase2L3Muons entries (l3_*), with no cut. All of them have pT > 2.
- Path B objects are general tracks with pT > 2 inside the windows of at least one prompt (kind 0) L1 SA, counted once per track.
- Path B release list uses l1sa. Path B chosen setup (carries L1 fixes) uses l1sb from probe-v10, the fixed list with duplicate removal.
- Both Path B lists use the same surfaces. These are bmtf MB1, emtf ME2, and omtf ME2 with an MB1 fallback.
- A side column Brel_me2only runs l1sa without the fallback. It gives the same found counts as Brel in every sample and region, so the fallback does not change the release-list results.
- Found. An object of the path lies within dR < 0.05 of the truth muon, with eta and phi at the vertex on both sides.
- Path B is also shown found by the truth link. This means tp_trk is a Path B track.
- Turn-on. The muon must be found and the pT of its nearest object must exceed the threshold (l3_pt for A, track pT for B).
- Mother groups (TTbar). |tp_motherId| 23, 24 or 15 is WZtau. A b or c hadron is bc. Everything else is other.
- In TTbar, other is 26 muons. All 26 have mother id 13, a muon whose generator mother is a muon copy. Their true origin is not in the ntuple.
- Object classes. Each object takes the nearest tp_* muon within dR 0.05, at any radius and any pT.
- The nearest object on a given truth muon is primary. Any further object on the same truth muon is a duplicate.
- A primary object on a muon with r < 1 cm and a mother other than a b or c hadron is matched prompt. One with r >= 1 cm or a b/c mother is matched nonprompt-or-bc.
- An object with no tp_* muon within 0.05 is an extra.
- Pileup muons are not in tp_* (signal interaction only), so objects from pileup muons count as extras for both paths. MinBias is not available yet.
- Intervals are 68% Clopper-Pearson for efficiencies and 68% Garwood for objects per event. Bins with fewer than 10 muons have open markers.

## Reproduction check (passed)
The known R1 numbers of sa-match v8 (l1sb, fallback surfaces, SingleMuPt10) are reproduced with the copied window code.
- Overlap 130 of 134 and endcap 391 of 443. Barrel is 247 of 282, as in v8.
- Their denominator also requires a truth-matched general track. Without that requirement the counts are 130 of 134, 391 of 444 and 247 of 284.
- Source: repro_check.txt and logs/repro.log.

## The found cut, dR < 0.05 (dr_distributions.png, dr_table.csv)
- For each path the minimum dR is either below 0.02 or above 0.3 for almost every muon. So 0.05 sits on a plateau.
- Entries between 0.02 and 0.3 over all five samples are as follows.
  - Path A has 13: TTbar 2, BsToMuMu 11 and none elsewhere.
  - Path B release list has 5: SingleMuPt100 1, TTbar 1, BsToMuMu 3.
  - Path B chosen setup has 8: SingleMuPt100 1, TTbar 1, BsToMuMu 6.
- Path B found by dR and found by the truth link agree for every denominator muon in every sample, for both lists.

## Key table, found counts (dR < 0.05)
Each cell gives found / N, the efficiency and its 68% interval. The main like-for-like comparison is Path A against Path B with the release list.

| sample | group | region | Path A | Path B release list | Path B chosen setup |
|---|---|---|---|---|---|
| SingleMuPt10 | all | all | 612/862, 0.710 [0.694, 0.726] | 634/862, 0.735 [0.720, 0.751] | 801/862, 0.929 [0.919, 0.938] |
| SingleMuPt10 | all | barrel | 78/284, 0.275 [0.247, 0.304] | 259/284, 0.912 [0.892, 0.929] | 261/284, 0.919 [0.900, 0.935] |
| SingleMuPt10 | all | overlap | 109/134, 0.813 [0.774, 0.848] | 101/134, 0.754 [0.711, 0.792] | 130/134, 0.970 [0.947, 0.984] |
| SingleMuPt10 | all | endcap | 425/444, 0.957 [0.945, 0.967] | 274/444, 0.617 [0.593, 0.641] | 410/444, 0.923 [0.909, 0.936] |
| SingleMuPt100 | all | all | 572/830, 0.689 [0.672, 0.705] | 745/830, 0.898 [0.886, 0.908] | 802/830, 0.966 [0.959, 0.973] |
| SingleMuPt100 | all | barrel | 120/346, 0.347 [0.320, 0.374] | 332/346, 0.960 [0.946, 0.970] | 335/346, 0.968 [0.956, 0.978] |
| SingleMuPt100 | all | overlap | 122/144, 0.847 [0.811, 0.878] | 98/144, 0.681 [0.637, 0.721] | 143/144, 0.993 [0.977, 0.999] |
| SingleMuPt100 | all | endcap | 330/340, 0.971 [0.958, 0.980] | 315/340, 0.926 [0.910, 0.941] | 324/340, 0.953 [0.939, 0.964] |
| ZMM | all | all | 434/645, 0.673 [0.653, 0.692] | 579/645, 0.898 [0.884, 0.910] | 624/645, 0.967 [0.959, 0.974] |
| ZMM | all | barrel | 60/238, 0.252 [0.223, 0.283] | 226/238, 0.950 [0.931, 0.964] | 226/238, 0.950 [0.931, 0.964] |
| ZMM | all | overlap | 106/129, 0.822 [0.782, 0.856] | 97/129, 0.752 [0.708, 0.791] | 128/129, 0.992 [0.975, 0.999] |
| ZMM | all | endcap | 268/278, 0.964 [0.949, 0.975] | 256/278, 0.921 [0.901, 0.937] | 270/278, 0.971 [0.957, 0.981] |
| TTbar | all | all | 63/125, 0.504 [0.456, 0.552] | 91/125, 0.728 [0.683, 0.769] | 103/125, 0.824 [0.783, 0.859] |
| TTbar | all | barrel | 19/66, 0.288 [0.229, 0.354] | 53/66, 0.803 [0.742, 0.854] | 54/66, 0.818 [0.758, 0.867] |
| TTbar | all | overlap | 15/25, 0.600 [0.481, 0.710] | 12/25, 0.480 [0.364, 0.598] | 19/25, 0.760 [0.645, 0.850] |
| TTbar | all | endcap | 29/34, 0.853 [0.766, 0.915] | 26/34, 0.765 [0.670, 0.841] | 30/34, 0.882 [0.799, 0.938] |
| TTbar | WZtau | all | 19/37, 0.514 [0.419, 0.607] | 34/37, 0.919 [0.847, 0.963] | 37/37, 1.000 [0.952, 1.000] |
| TTbar | WZtau | barrel | 5/20, 0.250 [0.147, 0.383] | 20/20, 1.000 [0.912, 1.000] | 20/20, 1.000 [0.912, 1.000] |
| TTbar | WZtau | overlap | 4/6, 0.667 [0.386, 0.878] | 4/6, 0.667 [0.386, 0.878] | 6/6, 1.000 [0.737, 1.000] |
| TTbar | WZtau | endcap | 10/11, 0.909 [0.731, 0.984] | 10/11, 0.909 [0.731, 0.984] | 11/11, 1.000 [0.847, 1.000] |
| TTbar | bc | all | 26/62, 0.419 [0.351, 0.491] | 37/62, 0.597 [0.526, 0.664] | 42/62, 0.677 [0.608, 0.741] |
| TTbar | bc | barrel | 9/35, 0.257 [0.179, 0.352] | 25/35, 0.714 [0.618, 0.796] | 25/35, 0.714 [0.618, 0.796] |
| TTbar | bc | overlap | 5/12, 0.417 [0.251, 0.599] | 3/12, 0.250 [0.118, 0.434] | 6/12, 0.500 [0.324, 0.676] |
| TTbar | bc | endcap | 12/15, 0.800 [0.644, 0.906] | 9/15, 0.600 [0.439, 0.745] | 11/15, 0.733 [0.573, 0.856] |
| TTbar | other | all | 18/26, 0.692 [0.577, 0.791] | 20/26, 0.769 [0.657, 0.856] | 24/26, 0.923 [0.831, 0.972] |
| TTbar | other | barrel | 5/11, 0.455 [0.276, 0.643] | 8/11, 0.727 [0.532, 0.871] | 9/11, 0.818 [0.628, 0.934] |
| TTbar | other | overlap | 6/7, 0.857 [0.601, 0.975] | 5/7, 0.714 [0.455, 0.896] | 7/7, 1.000 [0.770, 1.000] |
| TTbar | other | endcap | 7/8, 0.875 [0.644, 0.978] | 7/8, 0.875 [0.644, 0.978] | 8/8, 1.000 [0.795, 1.000] |
| BsToMuMu | all | all | 548/1086, 0.505 [0.489, 0.520] | 319/1086, 0.294 [0.280, 0.308] | 396/1086, 0.365 [0.350, 0.380] |
| BsToMuMu | all | barrel | 81/404, 0.200 [0.180, 0.222] | 141/404, 0.349 [0.325, 0.374] | 144/404, 0.356 [0.332, 0.382] |
| BsToMuMu | all | overlap | 102/203, 0.502 [0.465, 0.540] | 82/203, 0.404 [0.368, 0.441] | 97/203, 0.478 [0.441, 0.515] |
| BsToMuMu | all | endcap | 365/479, 0.762 [0.741, 0.782] | 96/479, 0.200 [0.182, 0.220] | 155/479, 0.324 [0.302, 0.346] |

What it says (not checked).
- Barrel. Path A finds 20 to 35% of barrel muons in every sample. This is the known release barrel L1 tracker muon anomaly in DESIGN.md. Path B finds 80 to 97% there, except in BsToMuMu, where it finds 35%.
- Endcap. Path A is ahead of Path B with the release list in SingleMuPt10, SingleMuPt100, ZMM and BsToMuMu. In TTbar (29/34 against 26/34) the intervals overlap.
  - The gap is largest in SingleMuPt10: 425/444 against 274/444.
  - It is largest of all in BsToMuMu: 365/479 against 96/479.
- The chosen setup closes most of the endcap gap in SingleMuPt10, SingleMuPt100, ZMM and TTbar.
- The chosen setup does not close the gap in BsToMuMu endcap: 155/479 against Path A's 365/479. There Path B loses muons below about 10 GeV (eff_vs_pt_endcap.png).
- The Path B ceiling (a truth-linked track with pT > 2 exists) is 99.3 to 100% everywhere. So the BsToMuMu loss sits in the L1 standalone muons or the windows, not in tracking.
- TTbar W/Z/tau muons: Path A finds 19/37, Path B release 34/37 and Path B chosen 37/37.

## Muons found by one path only (one_path_only.csv)

| sample | region | N | A only, B release | B release only | A only, B chosen | B chosen only |
|---|---|---|---|---|---|---|
| SingleMuPt10 | barrel | 284 | 4 | 185 | 4 | 187 |
| SingleMuPt10 | overlap | 134 | 21 | 13 | 0 | 21 |
| SingleMuPt10 | endcap | 444 | 159 | 8 | 29 | 14 |
| SingleMuPt10 | all | 862 | 184 | 206 | 33 | 222 |
| SingleMuPt100 | barrel | 346 | 5 | 217 | 3 | 218 |
| SingleMuPt100 | overlap | 144 | 34 | 10 | 1 | 22 |
| SingleMuPt100 | endcap | 340 | 22 | 7 | 14 | 8 |
| SingleMuPt100 | all | 830 | 61 | 234 | 18 | 248 |
| ZMM | barrel | 238 | 0 | 166 | 0 | 166 |
| ZMM | overlap | 129 | 19 | 10 | 0 | 22 |
| ZMM | endcap | 278 | 22 | 10 | 8 | 10 |
| ZMM | all | 645 | 41 | 186 | 8 | 198 |
| TTbar | barrel | 66 | 3 | 37 | 2 | 37 |
| TTbar | overlap | 25 | 5 | 2 | 3 | 7 |
| TTbar | endcap | 34 | 6 | 3 | 2 | 3 |
| TTbar | all | 125 | 14 | 42 | 7 | 47 |
| BsToMuMu | barrel | 404 | 32 | 92 | 32 | 95 |
| BsToMuMu | overlap | 203 | 44 | 24 | 34 | 29 |
| BsToMuMu | endcap | 479 | 277 | 8 | 223 | 13 |
| BsToMuMu | all | 1086 | 353 | 124 | 289 | 137 |

## Extra objects (extras.csv, extras_ttbar.png)
TTbar, 200 events. Objects per event, with counts in brackets.
- Extras (no tp_* muon within 0.05): Path A 0.76 (152), Path B release 0.22 (44), Path B chosen 0.235 (47).
- Matched b/c mother with r < 1 cm: A 26, B release 37, B chosen 42.
- Matched r >= 1 cm: A 9, B release 13, B chosen 12.
- Duplicates: A 1, B release 7, B chosen 7.
- Matched prompt in the denominator (not b/c): A 37, B release 54, B chosen 61.
- Path A extras in the other samples are 0.85 to 0.97 per event. Path B extras there are 0.15 to 0.33 per event.
- Most Path A extras have pT 2 to 5 GeV (TTbar 144 of 152). About half of the TTbar Path B extras have pT > 5 GeV (24 of 47 chosen, 24 of 44 release), and 12 have pT > 10 GeV against 1 for Path A (per_object.csv).
- Pileup muons are not in tp_*, so some extras of both paths may be real pileup muons. MinBias is needed for a rate.

## Files
- per_muon_<sample>.csv has one row per denominator truth muon.
- per_object.csv has one row per A object and per B track for each list (path A, Brel, Bfix, Brel_me2only), with its class and subclass.
- efficiency.csv holds integrated rows and rows binned in truth pT and truth |eta|, including the turn-on rules. one_path_only.csv, extras.csv, dr_table.csv and events.csv hold the rest of the numbers.
- Plots are dr_distributions.png, eff_vs_pt_{barrel,overlap,endcap}.png (dotted lines are Path B by truth link), eff_vs_eta.png, turnon_{5,10,20}.png and extras_ttbar.png.

## Not done
- The stricter Path B rule (the L1 SA itself within dR < 0.1 of the truth muon) from DESIGN.md. The 17:13 PT decision set a single found rule, so it was left out.
- Resolution, timing and MinBias.
- No independent recomputation yet.
