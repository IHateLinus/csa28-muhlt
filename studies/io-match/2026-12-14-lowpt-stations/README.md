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

## Shower measures stored in the ntuple (code/shower.py, out/per_track_station_shower.csv). NOT CHECKED
Endcap, >= 2 passing stations, CSC. Segments in the 50 cm window, in ME1:
- BsToMuMu real reaching ME3/4 (189): 1 segment for 78 (41%).
- MinBias fake ME1-2 only (113): 1 segment for 32 (28%).
- MinBias fake reaching ME3/4 (186): 1 segment for 75 (40%), same as real muons.
Hits on the best segment (max 6, one per CSC layer): 6 hits for 71% of real, 53% of ME1-2-only fakes.
Weak separation. io_ch_nseg has a peak at 4 in all classes, not understood (ME1/1a-b duplication?), not used.
Raw hit counts around the track are not stored.
