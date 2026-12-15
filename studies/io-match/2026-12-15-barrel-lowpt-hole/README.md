# Barrel low-pT hole: why BsToMuMu barrel muons of 3-5 GeV are missed (15 Dec 2026). NOT CHECKED, candidate

Asked by A. Yagil 15 Dec about 09:00 PT, "go w all" (item 2 of the 08:57 reply: break the barrel 3-4 GeV misses down by cause).
Input: union with inside-out seeded by fixed L1 + coord2 scale, studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv (150 files).
Cause labels are the overall-eff ones (order and definitions in studies/io-match/2026-12-14-overall-eff/README.md, "Causes"), not checked.
Sim stations = tp_nst_dt + tp_nst_csc (labelling choice still open with A. Yagil).
Code code/breakdown.py, output out/breakdown.txt and out/barrel_<bin>_cause_x_simstations.csv.

## Result [M, not checked], prompt BsToMuMu barrel 3-4 GeV, 842 muons
- 443 (53%) reach fewer than 2 muon stations in sim (303 none, 140 one). Inside-out needs 2 stations, so they are out of its reach. None of them is found.
- 399 reach 2 or more stations. The union finds 146 of them (37%).
- The 253 reachable misses: 145 have an L1 tracker muon in the cone but fewer than 2 stations pass the segment cuts; 104 have no L1 muon of either kind; 4 have the tracker muon outside the cone.
- 4-5 GeV: 27 of 559 reach < 2 stations. Found 383 of 532 reachable; misses 80 station cuts, 63 no L1.
- 5-10 GeV: found 1002 of 1046 reachable.
