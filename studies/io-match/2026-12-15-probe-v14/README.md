# Ntuple version 14, pilot (15 Dec 2026). NOT CHECKED independently

Request. A. Yagil 15 Dec about 13:48 PT, "yes" to a new version with segment direction, chamber id and pileup truth, one-file pilot first.
Code code/probe-v14 (header lists every new branch). Build area /ceph/users/yagil/muhlt/v14. Outputs /ceph/users/yagil/muhlt/probe-v14-pilot.

## Pilot, 100 BsToMuMu and 100 MinBias events, one file each
- With the old settings all 173 old branches are identical on 20 events (out/compare-v13-v14-bs20.txt).
- With the new settings every old segment row within 50 cm is there. Every matched segment is found in the new full segment list at the same place (15610 and 13892, none missing).
- 6.5 to 7 minutes and 2.7 GB per file of 100 events, 14 MB output.

## New settings for a production
- Segments stored out to 100 cm, before 50.
- Tracks without any matched segment keep their chambers. Needed for the random-match control.

## What the pilot shows (small counts)
- Version 13 silently dropped tracks whose segments were all won by another track (arbitrateMuons of the release builder). With the pull cut this changes little. Objects 166 against 163 (BsToMuMu) and 45 against 45 (MinBias). No signal muon changes (124 of 141).
- Pileup truth is in the files. 98.5% of tracks above 3 GeV have a particle.
- Real in-time pileup muons with pT > 3 and |eta| < 2.4. 27 and 31 in 100 events each, 0.29 +- 0.04 per event. 11 and 17 of them are made within 1 cm of the beam line.
- The 45 MinBias pull objects (f = 0.99). 13 real muons, 3 pions or kaons with a stored decay to a muon, 25 hadrons or other, 4 without a particle (out/pilot-objects.txt).
- Direction residual over its error, true muons 1.9 at the 90% point and 5.3 at 99%. Segments on other tracks have a median of 6. No cut on it was tested.

## Note
The L1 set in the ntuple is the fixed L1 without the coord2 fix, as in version 13. The coord2 L1 muons come from the separate dumps.
