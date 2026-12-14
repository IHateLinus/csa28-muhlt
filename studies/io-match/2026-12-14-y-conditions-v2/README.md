# Inside-out matching v2: 99.5% cuts, dx flat or binned in pT, dy cut or in-chamber y, GEM rows (14 Dec 2026). NOT CHECKED

Request: A. Yagil, 14 Dec 2026 about 11:4x PT, "try 1 with 99.5 and 2 w chamber only and compare / dx as a function of pT. 99.5 eff based / GE1/2 need plot(s)".
Input: the probe-v11b pilot ntuples (see ../2026-12-14-y-conditions/README.md). Code: code/y_cond_v2.py (definitions in its header), code/run.sh.
Outputs in out/: summary.txt, dx_cuts_flat.csv, dx_cuts_vs_pt.csv, dy_cuts.csv, eff_other_odd.csv (with paired differences), gem_rows.csv,
dx_vs_pt.png, gem_rows.png.

Session choices to confirm: pT bins of equal population with at least 200 entries (the edges then follow the samples' pT, 10 and 100 GeV);
a 99.5% quantile from 200 to 850 entries is set by the largest 1 to 4 values, and low-pT cuts of 30 to 48 cm sit near the 50 cm window.

GE1/1 and GE2/1: no segments are built. GEMSegmentBuilder.cc lines 140-143 run the GE1/1 and GE2/1 algorithm only when enableGE12 is true,
its default is false (line 36), and HLT_75e33/modules/hltGemSegments_cfi.py does not set it. Our gemSegments clone inherits the default.
