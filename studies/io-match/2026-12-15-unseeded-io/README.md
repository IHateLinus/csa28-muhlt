# Unseeded inside-out (15 Dec 2026). NOT CHECKED
A. Yagil 15 Dec ~12:02 PT: "can do all muons all the time for everything as they are so rare.."; ~12:10 "so we reset, we do muon reco independent of L1 seeding. but based on hits and tracks".
- Signal: from overall-eff-coord2 run-20261215-0853 ana-l1tkc1/per_muon_overall.csv, IO unseeded = track pT > 3 and io (>= 2 stations with a passing segment, provisional cuts). BsToMuMu > 3 GeV: IO seeded 5560, IO all tracks 5913, union seeded 5864, union all tracks 6081 of 7396.
- MinBias: code/extract_unseeded.py (one change, tracks stored with no L1 seed condition), out/run-20261215-1204 (55 files, 5500 events). code/count_minbias.py writes out/minbias_objects_unseeded.csv.
  Validation: the seeded counts reproduce ana-l1tkc1/minbias_objects.csv exactly (pT > 3: OI 286, IO 1188, union 1272).
  Result pT > 3: IO all tracks 6281 objects = 1.14 per event (seeded 0.22). pT > 5: 0.17 (0.04). pT > 10: 0.012 (0.005). pT > 20: equal.
- The truth_muon column is not usable: the ntuple truth list has only 2223 muons in 5500 MinBias events, so origins (decay in flight, heavy flavour, fake) are not classified yet.
- Caveat: the station cuts were set for L1-seeded tracks; without the seed they are loose at 3-5 GeV.
