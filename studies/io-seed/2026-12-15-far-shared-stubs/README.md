# Far-away premuons sharing a stub with a lost muon (15 Dec 2026). NOT CHECKED, candidate

Asked by A. Yagil 15 Dec 09:18 PT, "do all" (item 1: the odd finding of studies/io-seed/2026-12-15-coord2-losses, where in 4 of
the 14 coord2 losses, evts 227166, 232814, 239684, 5594, the winning premuon's track is more than 1 rad away in phi from the lost
muon, yet shares its stub address).
Code code/far_cases.py, output out/far_cases.txt. Inputs, read only: the verbose rerun of the coord2-losses study in
/ceph/users/yagil/muhlt/l1test/coord2-losses/ (losses_stubs.csv, losses_tkmu.csv, parsed/losses_matches.csv). No new job was run.

## Answer: no emulator issue. The two tracks really point to the same stub. The "1 rad" is the difference of their phi at the vertex
- The stub address is unique. Address = id | phiRegion << 2 | etaRegion << 8, with a 4-bit two's complement for negative eta
  regions (DataFormats/L1TMuonPhase2/interface/MuonStub.h 79-87). Recomputed for all 364 stubs of the 14 events: 360 (event,
  collection, layer, address) groups, 0 groups with two different stubs.
- The cleaning compares these addresses layer by layer, with 4095 for "no stub" (TPSAlgorithm.cc cleanMuon 733-761, default 4095 in
  PreTrackMatchedMuon.h 43-47). That is consistent, no collision path.
- In all 4 cases the winner and the lost muon have opposite charge, and both are low-pT (2.1 to 5.6 GeV). Opposite charges bend in
  opposite directions in the solenoid, so two tracks far apart at the vertex land on the same stub. Both match the stub in coord1
  within the window:
  - 227166: winner q -1, pT 2.72, phi -0.035 at vertex; lost muon q +1, pT 3.84, phi +2.270. Both propagate to coord1 231, stub 227
    (global phi 1.393), |d| 4, sigma 15.
  - 232814: winner q -1, pT 3.88, phi +1.389, propagated 355; lost q +1, pT 3.84, phi +2.949, propagated 349. Stub 347 (phi 2.131).
  - 239684: winner q -1, pT 2.12, phi +2.895, propagated -297; lost q +1, pT 3.25, phi -0.782, propagated -298. Stub -297 (phi -1.827).
  - 5594: winner q +1, pT 5.56, phi -0.249, propagated -123 / -126; lost q -1, pT 5.19, phi -1.298, propagated -124 / -121. Stubs
    -116 / -118 (phi -0.71).
- For scale [I], a track's position angle at the coil (r = 3 m, B = 3.8 T) is asin(r / 2R), R = pT / (0.3 B): 0.95 rad at 2.1 GeV,
  0.69 at 2.7 GeV, 0.45 at 3.9 GeV, 0.34 at 5.2 GeV, and it grows further to the muon stations. Bends of 0.5 to 1.5 rad at MB1/MB2
  for 2-6 GeV tracks are physical.
- So these 4 belong with the other 7 class A losses: a different track that reaches the same stub wins the cleaning. The coord2-losses
  README read the phi at the vertex as if it were the phi at the station.

## Observation, not followed up (outside this item)
- coord2 decides 3 of the 4: the winner's coord2 matches (227166, 232814, 5594 layers 1 and 2) and the lost muon's does not or
  matches worse. In 232814 the lost muon's propagated coord2 is -83 against a stub coord2 of +83, an exact sign flip, and the winner
  (opposite charge) has +80. Either the stub was made by the other particle, or the bend sign convention differs between the stub and
  the propagation for some wheel or charge. 4 events cannot tell. A count over many true muons (sign of stub coord2 against sign of
  propagated coord2, by wheel and charge) would.

## Not done
- No independent recomputation. No new job.
