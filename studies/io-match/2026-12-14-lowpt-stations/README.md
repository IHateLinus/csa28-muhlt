# Which stations do low-pT fakes reach (14 Dec 2026). NOT CHECKED

Question (A. Yagil ~14:03 PT): low-pT fakes "barely if ever make it to the muon system ... maybe just get into the innermost ones", "the main BG for these are punch through pions", "these BGs will have a 'shower' of hits not just a segment.. so we may use these."

Tracks pT 2-5 GeV in the L1 tracker muon cone (dR < 0.02), stations passing the seeded_io provisional cuts.
Samples: BsToMuMu pilot 500 events (real = prompt signal muon track, fake = trk_tp < 0), MinBias 500 events (all fake).
Code code/stations.py, run code/run.sh, table out/per_track.csv, log out/run.log.

Endcap, tracks with >= 2 passing stations:
- BsToMuMu real 202: outermost station >= 3 for 193, ME1+ME2 only 9.
- MinBias fake 310: outermost >= 3 for 197, ME1+ME2 only 113; all four stations 85.
- BsToMuMu fake 324: outermost >= 3 for 228, ME1+ME2 only 96.
Barrel and overlap have few fakes in the cone passing 2 stations (MinBias 5 and 3).
