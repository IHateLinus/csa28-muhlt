# Option C rerun of the displaced and combined numbers. 20 Dec 2026. NOT CHECKED
A. Yagil, 19 Dec read 14:23 PT, "c" (hot spots fix), and 20 Dec about 10:08 PT, "rerun".
Option C: a displaced muon keeps Kalman pT > 3 (the track search starts from it), takes the pT of its tracker track when one is found, needs a tracker track at |eta| >= 1.5, and its pT must be above 3.
- code/gun_c.py, out/gun_c.log. Displaced gun table, pT spread, MinBias events. Before and after C from the same code.
- code/sigev.py, code/runsig.sh, out/sigev.log, out/runsig.log. Tracker track search for the BsToMuMu and ZMM displaced candidates (105 and 21, odd events, L1 standalone within 0.6), 8 jobs of 2 threads, 10:10 to 10:20 PT. Output /ceph/users/yagil/muhlt/displaced-track-v1/sig.
- code/ruleb_c.py (copy of 2026-12-17-combined/code/ruleb.py, changes marked OPTION C), out/ruleb_c.csv, out/ruleb_c.log. Prompt table under rule B.

## Result
Gun, found of 4326: with L1 2873 (66.4%) to 2765 (63.9%), without L1 3969 (91.7%) to 3717 (85.9%). The loss is at |eta| >= 1.5.
Prompt under rule B: one BsToMuMu muon at 3-4 GeV lost in every new column. Z and MinBias fakes unchanged.
MinBias events with a displaced muon with L1 above 3, 5, 10, 20 GeV: 28, 16, 1, 1 to 27, 15, 1, 1.
