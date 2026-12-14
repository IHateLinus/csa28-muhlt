# dx operating point from muons above 10 or 15 GeV, maximum efficiency (14 Dec 2026). NOT CHECKED

Request: A. Yagil, 14 Dec 2026 about 11:5x PT, "we define the dx operating point for muons w pT>10 (or maybe 15)GeV. here we need max eff.
the lower pT we will do with tighter (additional) cut(s) against fakes". GE1/1 and GE2/1 removed (his 11:48 "remove GE1/2"); DT and CSC only.
Code: code/dx_highpt.py (cuts, all-pT efficiency, eff vs pT plot), code/above_thr.py (muons and other tracks above the threshold,
against no dx cut). Outputs: out/summary.txt, cuts.csv, eff_other_odd.csv, eff_vs_pt_odd.csv, above_thr_odd.csv, eff_vs_pt.png, logs.
Session choices to confirm: "max eff" taken as the 99.5% quantile and as the largest value (q = 1); dy cut at 99.5% from the same muons.
Caveats: SingleMuPt10 sits at the 10 GeV edge (1472 of its even-event rows are in 9 to 11 GeV), so the pT > 10 cuts are set by ~10 GeV muons.
Above 15 GeV the muons are SingleMuPt100, ZMM and a few BsToMuMu; 15 to 30 GeV is thin. Quantiles come from 250 to 530 muons per station.
