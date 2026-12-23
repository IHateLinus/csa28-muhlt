# Type 2 in the menu code, plan (22 Dec 2026, written about 18:30 PT)
His order (via the master 14:0x PT, his words 18:10 and 18:16 PT): port type 2, then type 3. No release L2 modules as stand-ins.
Type 2 = DESIGN.md item 2: L1 standalone muon, standalone fit with the beam spot on the segments left by type 1, then the HLT track, search windows twice the 98% ones, track pT, a standalone without a track is not used (rule B).

## Done
- Tables exported to out/type2_tables.txt (code/export_tables.py). Read back equal to the npz bit for bit (out/export_tables.log).

## What the C++ does, every step copied from the python named
1. Segments in time: DT and CSC segments with phi, time within 12.5 ns after the offsets (sa.py, as type 1 already does).
2. Left by type 1: drop the segments that type-1 muons with an L1 tracker muon use (objects.py: claimed by in-out = station rule and L1 match).
3. Pairs of segments in two stations, windows, curvature fit with 4 fixed iterations, chi2 < 20 below 10 GeV in |eta| < 0.8 else 10 (light_sa.py, sa.py).
4. Candidates: pairs linked by shared segments, pT and direction from the pair confirmed by most stations, then smallest error ('support', sa.py). SA pT > 3.
5. L1 standalone muon (l1tSAMuonsGmt prompt and displaced) within |deta| < 0.3 and |dphi| < 0.1 of the first segment (count.py).
6. HLT track above 3 GeV, not already a type-1 muon, within twice the 98% windows in dphi, deta, dk, smallest sum of squares; one track used once (cone.py box 2, count.py).
7. The muon = that track, matched segments = the standalone's segments. Track chi2/ndof < 2.04 below 200 GeV (DESIGN.md All).

## Choices for him (proposals)
- A. Where: inside MuhltPromptMuons (V3, option type2, off by default), one output collection with a per-muon type vector (1, 2, 4). Simpler than a second module plus a merger. Paths, isolation and the global fit then see type 2 muons with no change.
- B. Validation: plain pre5 area (same tracks as the probe ntuples the python read), muon by muon against the python on the same ZMM, BsToMuMu and MinBias events. Then the full ZMM PF test and CPU in menu-v1-52259 against the release.
- C. Builds: one new plain-pre5 area copied from menu-v1-v3rho plus the menu-v1-52259 rebuild after validation, each scram -j 4, about 20 min.
