# Low-pT inside-out matching, first look at the variables (14 Dec 2026). NOT CHECKED, measurement only, no cut chosen

Request: A. Yagil 14 Dec 2026, three pT regions handled separately (low < 10, medium 10-200, high > 200 GeV), "agree" (about 12:06 PT) to
doing the low-pT matching study next. Code code/lowpt_vars.py (definitions in its header), run with code/run.sh.
Outputs out/: summary.txt, station_best.csv.gz, track_table.csv.gz, vars_DT.png, vars_CSC.png, nstations.png.
out/run-bug-dupindex.log is a first run with a duplicate-index bug (samples concatenated without a fresh index, so the best-segment
selection picked rows of several samples; station counts up to 35). Fixed by ignore_index; its numbers are void.
All events used (first look). Cuts, when chosen, will be set on even events and tested on odd ones.
