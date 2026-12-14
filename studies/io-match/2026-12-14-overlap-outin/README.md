# Inside-out matching against the outside-in path (Path B), per prompt muon (14 Dec 2026). NOT CHECKED

Request: A. Yagil 14 Dec 2026 about 12:2x PT, "agree w recommendation 1. we can also check while at it it it was alrady found by the out-in.
(I suspect the out-in first may be the better place to start due to its relative sparcity is this correct?)".
Code code/overlap.py (definitions in its header; Path B windows from code/analysis/compare_ab_v1.py, unchanged), code/run.sh.
Outputs out/: per_muon.csv, overlap_by_sample.csv, overlap_by_sample_region.csv, overlap_by_sample_ptbin.csv, summary.txt.
out/run-pathbug.log: first run failed on a wrong repository path, fixed.
Caveat: inside-out below 15 GeV uses provisional loose cuts (flat dx 99.5% = 28 to 47 cm, dy 99.5%), so its low-pT efficiency is an upper
side and comes with about 5 other tracks per event; no low-pT selection exists yet.
