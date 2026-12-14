# Inside-out matching, y conditions on top of the option-1 |dx| cut (14 Dec 2026). NOT CHECKED

Request: A. Yagil, 14 Dec 2026 about 11:2x PT, "add loose dy cut. require to be in chanber in y and report failures and by how much".

Input: probe-v11b pilot ntuples, /ceph/users/yagil/muhlt/probe-v11b-pilot/*_numEvent500.root (|dx| window 50 cm, no dy cut, 5 cm chamber preselection, PU200 D128, CMSSW_20_1_0_pre5).
Option-1 |dx| cuts from ../2026-12-14-cut-options/results/option1_cuts.csv (f = 1).

Code: code/y_conditions.py (definitions in its header), code/run.sh. Outputs in out/: summary.txt (every number), dy_cuts.csv,
own_best_measy.csv.gz, inchamber_stations.csv.gz (table behind the failure numbers), eff_other_odd.csv, dy_by_station.png, inchamber_edgey.png.

Choices made by the session, to be confirmed: dy cut at the 99% quantile per station (even events, pooled), in-chamber means edgey < 0 with no margin,
DT segments without a z measurement and DT4 get no dy cut, muon stations counted as in the cut-options study (any segment passing).

Cross-check: the "dx only" row reproduces the cut-options study (425/437 and 788 SingleMuPt10, 311/317 and 682 ZMM; other tracks 793 vs 792 SingleMuPt100
and 838 vs 837 BsToMuMu, from the cut values read at 4 significant digits).

Caveat: failures cannot exceed 5 cm, because the release preselection drops chambers more than 5 cm away. Muons further outside never get a chamber row.
