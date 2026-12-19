# MinBias displaced candidates at the same place in different events. 19 Dec 2026. NOT CHECKED
A. Yagil, 19 Dec 12:54 PT, "check hotspots". From point 3 of the blind check reviews/check-grey2-2026-12-19.
Input: the 39 MinBias candidates with ok == 1 and kpt > 10 (both halves, 5500 events), displaced_MinBias.npz of /ceph/users/yagil/muhlt/check-final-2026-12-17, and the MinBias ntuples. Code code/hot.py, log out/hot.log.

## Result
- 18 of the 39 candidates fall into 7 groups of 2 or 3 events at the same eta, phi (within 0.05).
- Events in a group share 80 to 100% of their pileup muons (identical pt, eta, phi), often with the bunch crossing shifted by one. Random pairs of these events share none (median 0). So the same pileup collisions were mixed into several MinBias events. The muon segments are not identical (0 to 2 shared), so this is not a noisy chamber.
- 32 of the 39 candidates have an in-time pileup muon above 1 GeV within dR 0.3, typically 1 to 3 GeV from a pion or kaon decay. Our standalone fit gives it 10 to 250 GeV.
- No candidate has a signal-event simulated particle within 0.3.

## Meaning
These are soft muons from pion and kaon decays in pileup, given far too high a pT by our standalone fit, nearly all at |eta| 1.5 to 2.4. They repeat because the pileup library reuses collisions, so the MinBias events are not independent and the 39 candidates are about 28 different muons.
