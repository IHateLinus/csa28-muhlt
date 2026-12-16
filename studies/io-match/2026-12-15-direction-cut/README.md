# Direction cut on matched segments, 15 Dec 2026. NOT CHECKED
Question. Does a cut on the segment direction remove false candidates without losing muons? Asked by A. Yagil, "run the dir cut as suggested".
Method in the header of code/dir_scan.py. Cuts from even events, numbers from odd. Release propagation, pull cut f = 0.99, tracks above 3 GeV. Full table out/full.log.

| 2750 MinBias events, 3720 BsToMuMu muons | pull only | with direction, x and y, q = 0.98 |
|---|---|---|
| muons found | 3054 | 3015 |
| MinBias candidates | 1034 | 648 |
| real muons | 266 | 262 |
| hadrons that decay to a muon | 113 | 90 |
| other hadrons, or no particle | 655 | 296 |
